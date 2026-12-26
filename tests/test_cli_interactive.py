"""Tests for CLI interactive mode and agent table rendering."""

import os
from unittest.mock import MagicMock, patch

import pytest

from synapse.cli import cmd_run_interactive
from synapse.commands.list import ListCommand
from synapse.registry import AgentRegistry

# ============================================================
# cmd_run_interactive Tests
# ============================================================


class TestCmdRunInteractive:
    """Tests for cmd_run_interactive function."""

    @pytest.fixture
    def mock_dependencies(self):
        """Mock all dependencies."""
        with (
            patch("synapse.cli.TerminalController") as mock_ctrl_cls,
            patch("synapse.cli.AgentRegistry") as mock_reg_cls,
            patch("synapse.server.create_app"),
            patch("uvicorn.run"),
            patch("uvicorn.Config"),
            patch("uvicorn.Server"),
            patch("synapse.registry.resolve_uds_path") as mock_uds_path,
            patch("threading.Thread") as mock_thread,
            patch("synapse.cli.yaml.safe_load") as mock_yaml,
            patch("synapse.cli.os.path.exists", return_value=True),
            patch("builtins.open", MagicMock()),
            patch("synapse.settings.get_settings") as mock_settings,
        ):
            # Mock UDS path to return a mock Path object
            mock_path = MagicMock()
            mock_path.exists.return_value = False
            mock_uds_path.return_value = mock_path
            # Setup mocks
            mock_yaml.return_value = {
                "command": "bash",
                "submit_sequence": "\n",
                "idle_regex": r"\$",
                "args": ["-c"],
            }

            mock_ctrl = mock_ctrl_cls.return_value
            mock_reg = mock_reg_cls.return_value
            mock_reg.get_agent_id.return_value = "agent-123"

            yield {
                "controller": mock_ctrl,
                "registry": mock_reg,
                "thread": mock_thread,
                "yaml": mock_yaml,
                "settings": mock_settings,
                "ctrl_cls": mock_ctrl_cls,
            }

    def test_run_interactive_startup(self, mock_dependencies):
        """Should initialize and start components."""
        with patch("synapse.cli.time.sleep"):  # Skip sleep
            cmd_run_interactive("test_profile", 8100, ["--extra"])

        # Check Controller init
        mock_dependencies["ctrl_cls"].assert_called_once()
        kwargs = mock_dependencies["ctrl_cls"].call_args.kwargs
        assert kwargs["command"] == "bash"
        assert kwargs["port"] == 8100
        assert kwargs["agent_id"] == "agent-123"
        # Check args merging
        assert "-c" in kwargs["args"]
        assert "--extra" in kwargs["args"]

        # Check Registration
        mock_dependencies["registry"].register.assert_called_once()

        # Check Server Threads (UDS and TCP)
        assert mock_dependencies["thread"].call_count == 2
        assert mock_dependencies["thread"].return_value.start.call_count == 2

        # Check Interactive Run
        mock_dependencies["controller"].run_interactive.assert_called_once()

    def test_run_interactive_listens_on_loopback(self, mock_dependencies):
        """The agent server must not be reachable from other machines."""
        with patch("synapse.cli.time.sleep"), patch("uvicorn.run") as run:
            cmd_run_interactive("test_profile", 8100)
            for call in mock_dependencies["thread"].call_args_list:
                call.kwargs["target"]()

        assert run.call_args.kwargs["host"] == "127.0.0.1"

    def test_run_interactive_uses_interactive_role_for_controller(
        self, mock_dependencies
    ):
        """Should pass interactive setup role/name to TerminalController."""
        with (
            patch("synapse.cli.time.sleep"),
            patch("synapse.cli.sys.stdin.isatty", return_value=True),
            patch("synapse.cli.interactive_agent_setup") as mock_setup,
        ):
            mock_setup.return_value = ("my-agent", "review role", "architect")
            cmd_run_interactive("test_profile", 8100)

        kwargs = mock_dependencies["ctrl_cls"].call_args.kwargs
        assert kwargs["name"] == "my-agent"
        assert kwargs["role"] == "review role"
        assert kwargs["skill_set"] == "architect"

    def test_run_interactive_rejects_duplicate_name(self, mock_dependencies):
        """Should exit when selected name is already used by another agent."""
        mock_dependencies["registry"].is_name_unique.return_value = False

        with (
            patch("synapse.cli.time.sleep"),
            patch("synapse.cli.sys.stdin.isatty", return_value=True),
            patch("synapse.cli.interactive_agent_setup") as mock_setup,
            pytest.raises(SystemExit) as exc_info,
        ):
            mock_setup.return_value = ("Alice", "review role", "architect")
            cmd_run_interactive("test_profile", 8100)

        assert exc_info.value.code == 1
        mock_dependencies["ctrl_cls"].assert_not_called()

    def test_run_interactive_cleanup_on_exit(self, mock_dependencies):
        """Should clean up resources on normal exit."""
        with patch("synapse.cli.time.sleep"):
            cmd_run_interactive("test_profile", 8100)

        mock_dependencies["registry"].unregister.assert_called_with("agent-123")
        mock_dependencies["controller"].stop.assert_called_once()

    def test_run_interactive_keyboard_interrupt(self, mock_dependencies):
        """Should handle KeyboardInterrupt gracefully."""
        mock_dependencies["controller"].run_interactive.side_effect = KeyboardInterrupt

        with patch("synapse.cli.time.sleep"):
            cmd_run_interactive("test_profile", 8100)

        # Should still clean up
        mock_dependencies["registry"].unregister.assert_called()
        mock_dependencies["controller"].stop.assert_called()

    def test_run_interactive_cleanup_when_save_prompt_interrupts(
        self, mock_dependencies
    ):
        """Should still cleanup when save prompt raises during shutdown."""
        with (
            patch("synapse.cli.time.sleep"),
            patch(
                "synapse.cli._maybe_prompt_save_agent_profile",
                side_effect=EOFError,
            ),
        ):
            cmd_run_interactive("test_profile", 8100)

        mock_dependencies["registry"].unregister.assert_called_with("agent-123")
        mock_dependencies["controller"].stop.assert_called_once()

    def test_run_interactive_missing_command_exits_with_message(
        self, mock_dependencies, capsys
    ):
        """Should exit with a helpful message when command is missing."""
        mock_dependencies["yaml"].return_value = {
            "command": "codex",
            "submit_sequence": "\n",
            "idle_regex": r"\$",
            "args": [],
        }

        with (
            patch("synapse.cli.resolve_command_path", return_value=None),
            patch("synapse.cli.time.sleep"),
            pytest.raises(SystemExit) as exc_info,
        ):
            cmd_run_interactive("codex", 8120)

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert "codex" in captured.out
        assert "not installed" in captured.out
        mock_dependencies["ctrl_cls"].assert_not_called()

    def test_run_interactive_keeps_bootstrap_when_mcp_detected(
        self, mock_dependencies, capsys
    ):
        """MCP bootstrap should still send a minimal startup bootstrap."""
        mock_settings = mock_dependencies["settings"].return_value
        mock_settings.is_resume_mode.return_value = False
        mock_settings.has_mcp_bootstrap_config.return_value = True
        mock_settings.should_require_approval.return_value = False

        with patch("synapse.cli.time.sleep"):
            cmd_run_interactive("test_profile", 8100)

        kwargs = mock_dependencies["ctrl_cls"].call_args.kwargs
        assert kwargs["skip_initial_instructions"] is False
        assert kwargs["mcp_bootstrap"] is True
        captured = capsys.readouterr()
        assert "MCP bootstrap detected" in captured.out

    def test_run_interactive_prompts_for_approval_when_mcp_detected(
        self, mock_dependencies
    ):
        """MCP bootstrap should still honor startup approval prompts."""
        mock_settings = mock_dependencies["settings"].return_value
        mock_settings.is_resume_mode.return_value = False
        mock_settings.has_mcp_bootstrap_config.return_value = True
        mock_settings.should_require_approval.return_value = True

        with (
            patch("synapse.cli.time.sleep"),
            patch(
                "synapse.approval.prompt_for_approval", return_value="approve"
            ) as mock_prompt,
        ):
            cmd_run_interactive("test_profile", 8100)

        mock_prompt.assert_called_once_with(
            agent_id="agent-123",
            port=8100,
        )

    def test_run_interactive_skip_approval_clears_mcp_bootstrap(
        self, mock_dependencies
    ):
        """Choosing 'skip' in approval should clear mcp_bootstrap to avoid ValueError."""
        mock_settings = mock_dependencies["settings"].return_value
        mock_settings.is_resume_mode.return_value = False
        mock_settings.has_mcp_bootstrap_config.return_value = True
        mock_settings.should_require_approval.return_value = True

        with (
            patch("synapse.cli.time.sleep"),
            patch("synapse.approval.prompt_for_approval", return_value="skip"),
        ):
            cmd_run_interactive("test_profile", 8100)

        kwargs = mock_dependencies["ctrl_cls"].call_args.kwargs
        assert kwargs["skip_initial_instructions"] is True
        assert kwargs["mcp_bootstrap"] is False

    def test_run_interactive_keeps_initial_instructions_without_mcp_or_resume(
        self, mock_dependencies
    ):
        """Without resume or MCP bootstrap, PTY identity injection remains on."""
        mock_settings = mock_dependencies["settings"].return_value
        mock_settings.is_resume_mode.return_value = False
        mock_settings.has_mcp_bootstrap_config.return_value = False
        mock_settings.should_require_approval.return_value = False

        with patch("synapse.cli.time.sleep"):
            cmd_run_interactive("test_profile", 8100)

        kwargs = mock_dependencies["ctrl_cls"].call_args.kwargs
        assert kwargs["skip_initial_instructions"] is False

    def test_run_interactive_skips_mcp_detection_when_resume(
        self, mock_dependencies, capsys
    ):
        """Resume mode should short-circuit MCP detection and banner output."""
        mock_settings = mock_dependencies["settings"].return_value
        mock_settings.is_resume_mode.return_value = True
        mock_settings.has_mcp_bootstrap_config.return_value = True
        mock_settings.should_require_approval.return_value = False

        with patch("synapse.cli.time.sleep"):
            cmd_run_interactive("test_profile", 8100)

        mock_settings.has_mcp_bootstrap_config.assert_not_called()
        kwargs = mock_dependencies["ctrl_cls"].call_args.kwargs
        assert kwargs["skip_initial_instructions"] is True
        captured = capsys.readouterr()
        assert "MCP bootstrap detected" not in captured.out

    def test_run_interactive_configures_agent_logging_before_settings(
        self, mock_dependencies
    ):
        """Agent-specific file logging should be active before settings work."""
        mock_dependencies["registry"].get_agent_id.return_value = "agent-123"

        def fake_get_settings():
            mock_setup_logging.assert_called_once_with(agent_name="agent-123")
            return mock_dependencies["settings"].return_value

        with (
            patch.dict(os.environ, {}, clear=True),
            patch("synapse.cli.time.sleep"),
            patch("synapse.cli.setup_logging") as mock_setup_logging,
            patch("synapse.settings.get_settings", side_effect=fake_get_settings),
        ):
            cmd_run_interactive("test_profile", 8100)


# ============================================================
# ListCommand._get_agent_data Tests
# ============================================================


class TestGetAgentData:
    """Tests for ListCommand._get_agent_data method."""

    def _create_list_command(
        self,
        is_process_alive=lambda p: True,
        is_port_open=lambda host, port, timeout=0.5: True,
    ):
        """Create a ListCommand with mock dependencies."""
        return ListCommand(
            registry_factory=lambda: MagicMock(spec=AgentRegistry),
            is_process_alive=is_process_alive,
            is_port_open=is_port_open,
            clear_screen=lambda: None,
            time_module=MagicMock(),
            print_func=print,
        )

    def test_empty_registry(self):
        """Should return empty list when no agents running."""
        registry = MagicMock(spec=AgentRegistry)
        registry.list_agents.return_value = {}

        list_cmd = self._create_list_command()

        with patch("synapse.commands.list.FileSafetyManager") as mock_fs:
            mock_fs.from_env.return_value.enabled = False
            agents, stale_locks, show_file_safety = list_cmd._get_agent_data(registry)

        assert agents == []

    def test_returns_active_agents(self):
        """Should return data for active agents."""
        registry = MagicMock(spec=AgentRegistry)
        registry.list_agents.return_value = {
            "agent-1": {
                "agent_type": "claude",
                "port": 8100,
                "status": "IDLE",
                "pid": 12345,
                "endpoint": "http://localhost:8100",
            }
        }
        registry.get_transport_display.return_value = "-"

        list_cmd = self._create_list_command()

        with patch("synapse.commands.list.FileSafetyManager") as mock_fs:
            mock_fs.from_env.return_value.enabled = False
            agents, _, _ = list_cmd._get_agent_data(registry)

        assert len(agents) == 1
        assert agents[0]["agent_type"] == "claude"
        assert agents[0]["port"] == 8100
        assert agents[0]["status"] == "IDLE"

    def test_cleanup_dead_processes(self):
        """Should unregister agents with dead processes."""
        registry = MagicMock(spec=AgentRegistry)
        registry.list_agents.return_value = {
            "agent-1": {"agent_type": "claude", "pid": 12345}
        }

        list_cmd = self._create_list_command(is_process_alive=lambda p: False)

        with patch("synapse.commands.list.FileSafetyManager") as mock_fs:
            mock_fs.from_env.return_value.enabled = False
            agents, _, _ = list_cmd._get_agent_data(registry)

        registry.unregister.assert_called_with("agent-1")
        assert agents == []

    def test_cleanup_closed_ports(self):
        """Should unregister agents with closed ports (if not PROCESSING)."""
        registry = MagicMock(spec=AgentRegistry)
        registry.list_agents.return_value = {
            "agent-1": {
                "agent_type": "claude",
                "port": 8100,
                "status": "IDLE",
                "pid": 12345,
            }
        }

        list_cmd = self._create_list_command(
            is_process_alive=lambda p: True,
            is_port_open=lambda host, port, timeout=0.5: False,
        )

        with patch("synapse.commands.list.FileSafetyManager") as mock_fs:
            mock_fs.from_env.return_value.enabled = False
            agents, _, _ = list_cmd._get_agent_data(registry)

        registry.unregister.assert_called_with("agent-1")
        assert agents == []

    def test_skip_port_check_for_processing(self):
        """Should skip port check for agents in PROCESSING state."""
        registry = MagicMock(spec=AgentRegistry)
        registry.list_agents.return_value = {
            "agent-1": {
                "agent_type": "claude",
                "port": 8100,
                "status": "PROCESSING",
                "pid": 12345,
                "endpoint": "http://localhost:8100",
            }
        }
        registry.get_transport_display.return_value = "-"

        port_check_called = []

        def track_port_check(h, p, timeout=0.5):
            port_check_called.append(True)
            return True

        list_cmd = self._create_list_command(
            is_process_alive=lambda p: True,
            is_port_open=track_port_check,
        )

        with patch("synapse.commands.list.FileSafetyManager") as mock_fs:
            mock_fs.from_env.return_value.enabled = False
            agents, _, _ = list_cmd._get_agent_data(registry)

        assert len(port_check_called) == 0
        assert len(agents) == 1
        assert agents[0]["status"] == "PROCESSING"
