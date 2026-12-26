import argparse
import json
import os
import sys
import threading
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

import uvicorn
import yaml
from fastapi import Depends, FastAPI

from synapse.a2a_compat import create_a2a_router
from synapse.auth import load_auth_config, require_auth
from synapse.browser_guard import BrowserGuardMiddleware
from synapse.controller import TerminalController
from synapse.logging_config import setup_logging
from synapse.registry import AgentRegistry, resolve_uds_path
from synapse.status import PROCESSING, evaluate_readiness
from synapse.utils import resolve_command_path

# Global controller and registry instances (for standalone mode)
controller: TerminalController | None = None
registry: AgentRegistry | None = None
current_agent_id: str | None = None
agent_port: int = 8100
agent_profile: str = "claude"
submit_sequence: str = "\n"  # Default submit sequence


def _decode_profile_escape(value: str | None) -> str:
    """Decode YAML-style escape sequences from profile strings."""
    if not value:
        return ""
    return value.encode().decode("unicode_escape")


def load_profile(profile_name: str) -> dict:
    """Load agent profile configuration from YAML file."""
    profile_path = os.path.join(
        os.path.dirname(__file__), "profiles", f"{profile_name}.yaml"
    )
    if not os.path.exists(profile_path):
        raise FileNotFoundError(f"Profile {profile_name} not found")

    with open(profile_path) as f:
        result = yaml.safe_load(f)
        if not isinstance(result, dict):
            raise ValueError(f"Profile {profile_name} must be a dictionary")
        return result


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan context manager for startup and shutdown events."""
    global \
        controller, \
        registry, \
        current_agent_id, \
        agent_port, \
        agent_profile, \
        submit_sequence

    # Get profile and port from environment variables (set by CLI args)
    profile_name = os.environ.get("SYNAPSE_PROFILE", agent_profile)
    agent_port = int(os.environ.get("SYNAPSE_PORT", str(agent_port)))
    agent_profile = profile_name

    # Get tool args from environment (JSON-encoded)
    tool_args_str = os.environ.get("SYNAPSE_TOOL_ARGS", "")
    tool_args: list[str] = []
    if tool_args_str:
        try:
            parsed = json.loads(tool_args_str)
            if isinstance(parsed, list):
                tool_args = parsed
            else:
                import logging

                logging.warning(
                    "SYNAPSE_TOOL_ARGS is not a JSON array, ignoring: %s",
                    tool_args_str,
                )
        except (json.JSONDecodeError, ValueError, TypeError):
            import logging

            logging.warning(
                "SYNAPSE_TOOL_ARGS contains invalid JSON, ignoring: %s",
                tool_args_str,
            )

    profile = load_profile(profile_name)

    command = profile.get("command")
    if not command:
        print(f"Error: Profile '{profile_name}' is missing 'command' field.")
        sys.exit(1)
    if not resolve_command_path(command):
        print(f"Error: Required command '{command}' is not installed or not on PATH.")
        print("  Hint: Install it and try again.")
        sys.exit(1)

    # Load submit sequence from profile (decode escape sequences)
    submit_sequence = _decode_profile_escape(profile.get("submit_sequence", "\n"))

    # Parse idle detection config (with backward compatibility)
    idle_detection = profile.get("idle_detection", {})
    if not idle_detection:
        # Legacy mode: Use top-level idle_regex
        idle_regex = profile.get("idle_regex")
        if idle_regex:
            idle_detection = {
                "strategy": "pattern",
                "pattern": idle_regex,
                "timeout": 1.5,
            }

    # Parse waiting detection config
    waiting_detection = profile.get("waiting_detection", {})

    # Merge profile args with CLI tool args
    profile_args = profile.get("args", [])
    all_args = profile_args + tool_args

    # Merge profile env with system env
    env = os.environ.copy()
    if "env" in profile:
        env.update(profile["env"])

    # Registry Registration (before controller to pass agent_id)
    registry = AgentRegistry()
    current_agent_id = registry.get_agent_id(profile_name, agent_port)
    setup_logging(agent_name=current_agent_id)

    # Set sender identification environment variables for child processes
    # These are used by CLI tools (a2a.py) to auto-detect sender info
    env["SYNAPSE_AGENT_ID"] = current_agent_id
    env["SYNAPSE_AGENT_TYPE"] = profile_name
    env["SYNAPSE_PORT"] = str(agent_port)

    # Per-profile write delay (None = use default WRITE_PROCESSING_DELAY)
    write_delay = profile.get("write_delay")
    submit_retry_delay = profile.get("submit_retry_delay")
    bracketed_paste = profile.get("bracketed_paste", False)
    typing_char_delay = profile.get("typing_char_delay")
    typing_max_chars = profile.get("typing_max_chars")
    submit_confirm_timeout = profile.get("submit_confirm_timeout")
    submit_confirm_poll_interval = profile.get("submit_confirm_poll_interval")
    submit_confirm_retries = profile.get("submit_confirm_retries")
    long_submit_confirm_timeout = profile.get("long_submit_confirm_timeout")
    long_submit_confirm_retries = profile.get("long_submit_confirm_retries")

    # Auto-approve configuration: runtime WAITING detection auto-response
    auto_approve_config = profile.get("auto_approve", {})
    interrupt_raw = profile.get("interrupt", {})
    interrupt_config: dict[str, Any] | None = None
    if isinstance(interrupt_raw, dict) and interrupt_raw:
        normalized_mode = str(interrupt_raw.get("default_mode", "signal")).lower()
        if normalized_mode not in {"pty", "signal"}:
            normalized_mode = "signal"
        try:
            normalized_repeat = max(1, int(interrupt_raw.get("pty_repeat", 1)))
        except (TypeError, ValueError):
            normalized_repeat = 1
        interrupt_config = {
            "default_mode": normalized_mode,
            "pty_repeat": normalized_repeat,
            "graceful_supported": bool(interrupt_raw.get("graceful_supported", False)),
        }
    # Read permission responses BEFORE clearing config (needed for manual approve/deny API)
    approve_response = _decode_profile_escape(
        auto_approve_config.get("runtime_response", "")
    )
    deny_response = _decode_profile_escape(auto_approve_config.get("deny_response", ""))
    if os.environ.get("SYNAPSE_AUTO_APPROVE") == "false":
        auto_approve_config = {}

    controller = TerminalController(
        command=profile["command"],
        args=all_args,
        idle_detection=idle_detection if idle_detection else None,
        waiting_detection=waiting_detection if waiting_detection else None,
        idle_regex=(
            profile.get("idle_regex") if not idle_detection else None
        ),  # Backward compat
        env=env,
        agent_id=current_agent_id,
        agent_type=profile_name,
        submit_seq=submit_sequence,
        port=agent_port,
        registry=registry,
        write_delay=write_delay,
        submit_retry_delay=submit_retry_delay,
        bracketed_paste=bracketed_paste,
        typing_char_delay=typing_char_delay,
        typing_max_chars=typing_max_chars,
        submit_confirm_timeout=submit_confirm_timeout,
        submit_confirm_poll_interval=submit_confirm_poll_interval,
        submit_confirm_retries=submit_confirm_retries,
        long_submit_confirm_timeout=long_submit_confirm_timeout,
        long_submit_confirm_retries=long_submit_confirm_retries,
        auto_approve=auto_approve_config if auto_approve_config else None,
        interrupt_config=interrupt_config,
    )
    controller.start()

    register_kwargs: dict[str, Any] = {
        "status": PROCESSING,
        "spawned_by": os.environ.get("SYNAPSE_SPAWNED_BY") or None,
    }
    renderer_available = getattr(controller, "renderer_available", None)
    if isinstance(renderer_available, bool):
        register_kwargs["renderer_available"] = renderer_available
    registry.register(
        current_agent_id,
        profile_name,
        agent_port,
        **register_kwargs,
    )

    # Add Google A2A compatible routes
    a2a_router = create_a2a_router(
        controller,
        profile_name,
        agent_port,
        submit_sequence,
        current_agent_id,
        registry,
        approve_response=approve_response,
        deny_response=deny_response,
    )
    app.include_router(a2a_router)

    grpc_server = None
    if os.environ.get("SYNAPSE_GRPC_ENABLED", "").lower() == "true":
        from synapse.grpc_server import create_grpc_server

        raw_grpc_port = os.environ.get("SYNAPSE_GRPC_PORT")
        grpc_port = int(raw_grpc_port) if raw_grpc_port else None
        grpc_server, _ = create_grpc_server(
            controller,
            profile_name,
            agent_port,
            grpc_port=grpc_port,
            submit_seq=submit_sequence,
            agent_id=current_agent_id,
        )
        if grpc_server:
            grpc_server.start()
            print(f"gRPC server available at: localhost:{grpc_port or agent_port + 1}")

    print(f"Started agent: {profile['command']}")
    print(f"Registered Agent ID: {current_agent_id}")
    print(f"Submit sequence: {repr(submit_sequence)}")
    print(
        f"Agent Card available at: http://localhost:{agent_port}/.well-known/agent.json"
    )

    # Note: Initial instructions are sent by controller._send_identity_instruction()
    # when the agent first reaches IDLE state (detected by idle_regex)

    yield  # Application runs here

    # Shutdown
    if grpc_server:
        grpc_server.stop(grace=0)
    if controller:
        controller.stop()
    if registry and current_agent_id:
        registry.unregister(current_agent_id)


# Global app instance for standalone mode
def _trusts_localhost() -> bool:
    config = load_auth_config()
    return not config.enabled or config.allow_localhost


app = FastAPI(
    title="Synapse A2A Server",
    description="CLI agent wrapper with Google A2A protocol compatibility",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(BrowserGuardMiddleware, trusts_localhost=_trusts_localhost)


def create_app(
    ctrl: TerminalController,
    reg: AgentRegistry,
    agent_id: str,
    port: int,
    submit_seq: str = "\n",
    agent_type: str = "claude",
    approve_response: str = "",
    deny_response: str = "",
) -> FastAPI:
    """Create a FastAPI app with external controller and registry."""
    new_app = FastAPI(
        title="Synapse A2A Server",
        description="CLI agent wrapper with Google A2A protocol compatibility",
        version="1.0.0",
    )
    new_app.add_middleware(BrowserGuardMiddleware, trusts_localhost=_trusts_localhost)

    @new_app.get("/status", tags=["Synapse Original"])
    async def get_status(_: Any = Depends(require_auth)) -> dict:
        """Get agent status (Synapse original API)"""
        if not ctrl:
            return {"status": "NOT_STARTED", "context": ""}
        readiness = evaluate_readiness(ctrl.status)
        return {
            "status": ctrl.status,
            "lifecycle": readiness.lifecycle.value,
            "ready": readiness.ready,
            "readiness_reason": readiness.reason,
            "context": ctrl.get_context()[-2000:],
        }

    a2a_router = create_a2a_router(
        ctrl,
        agent_type,
        port,
        submit_seq,
        agent_id,
        reg,
        approve_response=approve_response,
        deny_response=deny_response,
    )
    new_app.include_router(a2a_router)

    return new_app


@app.get("/status")
async def get_status(_: Any = Depends(require_auth)) -> dict:
    """Get the current status of the agent and recent output context."""
    if not controller:
        return {"status": "NOT_STARTED", "context": ""}

    readiness = evaluate_readiness(controller.status)
    return {
        "status": controller.status,
        "lifecycle": readiness.lifecycle.value,
        "ready": readiness.ready,
        "readiness_reason": readiness.reason,
        "context": controller.get_context()[-2000:],  # Return last 2000 chars
    }


def run_dual_server(
    app: FastAPI,
    host: str,
    port: int,
    agent_id: str | None = None,
    log_level: str = "info",
    **ssl_config: Any,
) -> None:
    """Run both TCP and UDS servers."""
    # TCP Server Config
    tcp_config = uvicorn.Config(
        app, host=host, port=port, log_level=log_level, **ssl_config
    )
    tcp_server = uvicorn.Server(tcp_config)

    # UDS Server Config
    uds_path = None
    uds_server = None
    if agent_id:
        # Directory created by resolve_uds_path with correct permissions
        uds_path = resolve_uds_path(agent_id)
        if uds_path.exists():
            uds_path.unlink()

        uds_config = uvicorn.Config(
            app, uds=str(uds_path), log_level=log_level, **ssl_config
        )
        uds_config.lifespan = "off"
        uds_server = uvicorn.Server(uds_config)

    def run_tcp() -> None:
        tcp_server.run()

    if uds_server:
        # Run UDS server in a separate thread
        uds_thread = threading.Thread(target=uds_server.run, daemon=True)
        uds_thread.start()
        print(f"UDS listener started at: {uds_path}")

    # Run TCP server in main thread (blocking)
    run_tcp()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Synapse A2A Server")
    parser.add_argument(
        "--profile",
        default="claude",
        help="Agent profile (claude, codex, gemini, dummy)",
    )
    parser.add_argument("--port", type=int, default=8100, help="Server port")
    parser.add_argument(
        "--host", default="127.0.0.1", help="Server host (default: localhost only)"
    )
    parser.add_argument("--ssl-cert", default=None, help="SSL certificate file path")
    parser.add_argument("--ssl-key", default=None, help="SSL private key file path")
    parser.add_argument(
        "--grpc",
        action="store_true",
        help="Start optional gRPC server alongside REST",
    )
    parser.add_argument(
        "--grpc-port",
        type=int,
        default=None,
        help="gRPC server port (default: REST port + 1)",
    )
    args = parser.parse_args()

    # Set environment variables for startup_event
    os.environ["SYNAPSE_PROFILE"] = args.profile
    os.environ["SYNAPSE_PORT"] = str(args.port)
    if args.grpc:
        os.environ["SYNAPSE_GRPC_ENABLED"] = "true"
        if args.grpc_port is not None:
            os.environ["SYNAPSE_GRPC_PORT"] = str(args.grpc_port)

    # Resolve agent_id for UDS path
    registry = AgentRegistry()
    agent_id = registry.get_agent_id(args.profile, args.port)

    # Configure SSL if certificates provided
    ssl_config = {}
    if args.ssl_cert and args.ssl_key:
        if not os.path.isfile(args.ssl_cert):
            print(f"Error: SSL certificate not found: {args.ssl_cert}")
            sys.exit(1)
        if not os.path.isfile(args.ssl_key):
            print(f"Error: SSL key not found: {args.ssl_key}")
            sys.exit(1)
        ssl_config["ssl_certfile"] = args.ssl_cert
        ssl_config["ssl_keyfile"] = args.ssl_key
        os.environ["SYNAPSE_USE_HTTPS"] = "true"
        print(f"HTTPS enabled with certificate: {args.ssl_cert}")

    run_dual_server(
        app, host=args.host, port=args.port, agent_id=agent_id, **ssl_config
    )
