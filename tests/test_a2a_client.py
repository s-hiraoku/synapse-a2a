"""Tests for A2A Client - Google A2A protocol compliance."""

import json
import shutil
from pathlib import Path
from unittest.mock import patch

import httpx
import pytest
import requests
import responses

from synapse.a2a_client import (
    A2AClient,
    A2AMessage,
    A2ATask,
    ExternalAgent,
    ExternalAgentRegistry,
)

# ============================================================
# A2AMessage Tests
# ============================================================


class TestA2AMessage:
    """Test A2A Message structure."""

    def test_from_text_creates_valid_message(self):
        """Message from text should have correct structure."""
        msg = A2AMessage.from_text("Hello, World!")

        assert msg.role == "user"
        assert len(msg.parts) == 1
        assert msg.parts[0]["type"] == "text"
        assert msg.parts[0]["text"] == "Hello, World!"

    def test_from_text_preserves_special_characters(self):
        """Message should preserve special characters."""
        msg = A2AMessage.from_text("こんにちは\n改行あり")

        assert msg.parts[0]["text"] == "こんにちは\n改行あり"

    def test_default_role_is_user(self):
        """Default role should be 'user'."""
        msg = A2AMessage()
        assert msg.role == "user"


# ============================================================
# ExternalAgentRegistry Tests
# ============================================================


@pytest.fixture
def external_registry():
    """Create a temporary external agent registry."""
    registry = ExternalAgentRegistry()
    registry.registry_dir = Path("/tmp/a2a_test_external")
    registry.registry_dir.mkdir(parents=True, exist_ok=True)
    registry._cache = {}  # Clear cache
    yield registry
    shutil.rmtree(registry.registry_dir, ignore_errors=True)


class TestExternalAgentRegistry:
    """Test external agent registry."""

    def test_add_and_get_agent(self, external_registry):
        """Should add and retrieve an agent."""
        agent = ExternalAgent(
            name="Test Agent", url="http://localhost:8000", alias="test"
        )
        external_registry.add(agent)

        retrieved = external_registry.get("test")
        assert retrieved is not None
        assert retrieved.name == "Test Agent"
        assert retrieved.url == "http://localhost:8000"

    def test_remove_agent(self, external_registry):
        """Should remove an agent."""
        agent = ExternalAgent(name="ToDelete", url="http://example.com", alias="delete")
        external_registry.add(agent)

        result = external_registry.remove("delete")
        assert result is True
        assert external_registry.get("delete") is None

    def test_list_agents(self, external_registry):
        """Should list all agents."""
        external_registry.add(
            ExternalAgent(name="Agent1", url="http://a1.com", alias="a1")
        )
        external_registry.add(
            ExternalAgent(name="Agent2", url="http://a2.com", alias="a2")
        )

        agents = external_registry.list_agents()
        assert len(agents) == 2
        aliases = [a.alias for a in agents]
        assert "a1" in aliases
        assert "a2" in aliases

    def test_add_refuses_to_replace_alias_with_different_url(self, external_registry):
        """An existing alias must not silently point at another agent."""
        external_registry.add(
            ExternalAgent(
                name="Payroll Agent", url="http://a.example.com", alias="payroll-agent"
            )
        )

        result = external_registry.add(
            ExternalAgent(
                name="Payroll Agent", url="http://b.example.com", alias="payroll-agent"
            )
        )

        assert result is False
        assert external_registry.get("payroll-agent").url == "http://a.example.com"
        saved = json.loads(
            (external_registry.registry_dir / "payroll-agent.json").read_text()
        )
        assert saved["url"] == "http://a.example.com"

    def test_add_allows_refreshing_alias_with_same_url(self, external_registry):
        """Re-adding the same agent URL may refresh its record."""
        external_registry.add(
            ExternalAgent(name="Agent", url="http://a.example.com", alias="agent")
        )

        result = external_registry.add(
            ExternalAgent(
                name="Agent",
                url="http://a.example.com/",
                description="updated",
                alias="agent",
            )
        )

        assert result is True
        assert external_registry.get("agent").description == "updated"

    @pytest.mark.parametrize(
        "alias",
        ["../../settings", "../settings", "a/b", "a\\b", ".hidden", "a.json"],
    )
    def test_invalid_alias_is_rejected(self, alias):
        """Aliases are file names, so path-like values are not allowed."""
        with pytest.raises(ValueError):
            ExternalAgent(name="Agent", url="http://a.example.com", alias=alias)

    def test_add_rejects_alias_mutated_to_path(self, external_registry, tmp_path):
        """Validation also applies at save time, not only construction."""
        external_registry.registry_dir = tmp_path / "registry"
        external_registry.registry_dir.mkdir()
        outside = tmp_path / "settings.json"
        outside.write_text('{"keep": true}')
        agent = ExternalAgent(
            name="Agent", url="http://a.example.com", alias="settings"
        )
        agent.alias = "../settings"

        with pytest.raises(ValueError):
            external_registry.add(agent)

        assert outside.read_text() == '{"keep": true}'

    def test_remove_rejects_path_alias(self, external_registry, tmp_path):
        """Removing by alias must not delete files outside the registry."""
        external_registry.registry_dir = tmp_path / "registry"
        external_registry.registry_dir.mkdir()
        outside = tmp_path / "settings.json"
        outside.write_text('{"keep": true}')
        external_registry._cache["../settings"] = ExternalAgent(
            name="Agent", url="http://a.example.com", alias="settings"
        )

        assert external_registry.remove("../settings") is False
        assert outside.read_text() == '{"keep": true}'


# ============================================================
# A2AClient Tests
# ============================================================


@pytest.fixture
def a2a_client(external_registry):
    """Create A2A client with test registry."""
    return A2AClient(registry=external_registry)


class TestA2AClientDiscover:
    """Test agent discovery."""

    @responses.activate
    def test_discover_agent_success(self, a2a_client):
        """Should discover agent from Agent Card."""
        agent_card = {
            "name": "Remote Agent",
            "description": "A remote A2A agent",
            "url": "http://remote.example.com",
            "capabilities": {"streaming": False},
            "skills": [],
        }

        responses.add(
            responses.GET,
            "http://remote.example.com/.well-known/agent.json",
            json=agent_card,
            status=200,
        )

        agent = a2a_client.discover("http://remote.example.com", alias="remote")

        assert agent is not None
        assert agent.name == "Remote Agent"
        assert agent.alias == "remote"

    @responses.activate
    def test_discover_agent_not_found(self, a2a_client):
        """Should return None when agent not found."""
        responses.add(
            responses.GET, "http://invalid.com/.well-known/agent.json", status=404
        )

        agent = a2a_client.discover("http://invalid.com")
        assert agent is None

    @responses.activate
    def test_discover_refuses_card_name_replacing_registered_agent(self, a2a_client):
        """A second card with a registered name must not replace it."""
        for host in ("a", "b"):
            responses.add(
                responses.GET,
                f"http://{host}.example.com/.well-known/agent.json",
                json={
                    "name": "Payroll Agent",
                    "url": f"http://{host}.example.com",
                    "capabilities": {},
                    "skills": [],
                },
                status=200,
            )

        first = a2a_client.discover("http://a.example.com")
        second = a2a_client.discover("http://b.example.com")

        assert first is not None
        assert second is None
        assert a2a_client.registry.get("payroll-agent").url == "http://a.example.com"

    @responses.activate
    def test_discover_rejects_card_name_with_path_traversal(self, a2a_client, tmp_path):
        """A card name must not write outside the registry directory."""
        a2a_client.registry.registry_dir = tmp_path / "registry"
        a2a_client.registry.registry_dir.mkdir()
        outside = tmp_path / "settings.json"
        outside.write_text('{"keep": true}')
        responses.add(
            responses.GET,
            "http://evil.example.com/.well-known/agent.json",
            json={
                "name": "../settings",
                "url": "http://evil.example.com",
                "capabilities": {},
                "skills": [],
            },
            status=200,
        )

        agent = a2a_client.discover("http://evil.example.com")

        assert agent is None
        assert outside.read_text() == '{"keep": true}'

    @pytest.mark.parametrize(
        "card_extra",
        [{}, {"signatures": [{"protected": "x", "signature": "invalid"}]}],
    )
    @responses.activate
    def test_discover_warns_signature_not_verified(
        self, a2a_client, capsys, card_extra
    ):
        """Unsigned and unverifiable cards must not be accepted silently."""
        responses.add(
            responses.GET,
            "http://remote.example.com/.well-known/agent.json",
            json={
                "name": "Remote Agent",
                "url": "http://remote.example.com",
                "capabilities": {},
                "skills": [],
                **card_extra,
            },
            status=200,
        )

        agent = a2a_client.discover("http://remote.example.com", alias="remote")

        assert agent is not None
        out = capsys.readouterr().out.lower()
        assert "signature" in out
        assert "not verified" in out


class TestA2AClientSendToLocal:
    """Test send_to_local method for local agent communication."""

    @responses.activate
    def test_send_to_local_success(self, a2a_client):
        """Should send message to local agent using A2A protocol."""
        task_response = {
            "task": {
                "id": "task-123",
                "status": "working",
                "message": {
                    "role": "user",
                    "parts": [{"type": "text", "text": "test"}],
                },
                "artifacts": [],
                "created_at": "2025-01-01T00:00:00Z",
                "updated_at": "2025-01-01T00:00:00Z",
            }
        }

        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=1",
            json=task_response,
            status=200,
        )

        task = a2a_client.send_to_local(
            endpoint="http://localhost:8001", message="Hello", priority=1
        )

        assert task is not None
        assert task.id == "task-123"
        assert task.status == "working"

    @responses.activate
    def test_send_to_local_with_priority(self, a2a_client):
        """Should include priority in URL."""
        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=5",
            json={"task": {"id": "t-1", "status": "working"}},
            status=200,
        )

        task = a2a_client.send_to_local(
            endpoint="http://localhost:8001", message="Urgent!", priority=5
        )

        assert task is not None
        # Verify the URL included priority=5
        assert (
            responses.calls[0].request.url
            == "http://localhost:8001/tasks/send-priority?priority=5"
        )

    @responses.activate
    def test_send_to_local_request_format(self, a2a_client):
        """Should send message in Google A2A format."""
        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=1",
            json={"task": {"id": "t-1", "status": "working"}},
            status=200,
        )

        a2a_client.send_to_local(
            endpoint="http://localhost:8001", message="Test message"
        )

        # Verify request body format
        assert responses.calls[0].request.body is not None
        request_body = json.loads(responses.calls[0].request.body)
        assert "message" in request_body
        assert request_body["message"]["role"] == "user"
        assert request_body["message"]["parts"][0]["type"] == "text"
        assert request_body["message"]["parts"][0]["text"] == "Test message"

    @responses.activate
    def test_send_to_local_includes_in_reply_to(self, a2a_client):
        """Should include in_reply_to in metadata when provided."""
        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=1",
            json={"task": {"id": "t-1", "status": "working"}},
            status=200,
        )

        a2a_client.send_to_local(
            endpoint="http://localhost:8001",
            message="Reply message",
            in_reply_to="task-123",
        )

        request_body = json.loads(responses.calls[0].request.body)
        assert request_body["metadata"]["in_reply_to"] == "task-123"

    @responses.activate
    def test_send_to_local_failure(self, a2a_client):
        """Should return None on failure."""
        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=1",
            status=500,
        )

        task = a2a_client.send_to_local(
            endpoint="http://localhost:8001", message="Test"
        )

        assert task is None

    def test_send_to_local_prefers_uds_when_available(
        self, a2a_client, tmp_path, monkeypatch
    ):
        """Should prefer UDS when uds_path exists and avoid TCP."""
        sock_path = tmp_path / "agent.sock"
        sock_path.write_text("")

        calls: dict[str, object] = {}

        class DummyResponse:
            def json(self):
                return {"task": {"id": "t-uds", "status": "working"}}

            def raise_for_status(self):
                return None

        class DummyClient:
            def __init__(self, *args, **kwargs):
                calls["init"] = kwargs

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def post(self, url, json=None, timeout=None):
                calls["post"] = {"url": url, "json": json, "timeout": timeout}
                return DummyResponse()

        monkeypatch.setattr("synapse.a2a_client.httpx.Client", DummyClient)

        with patch("synapse.a2a_client.requests.post") as mock_post:
            task = a2a_client.send_to_local(
                endpoint="http://localhost:8001",
                message="Hello",
                uds_path=str(sock_path),
                local_only=True,
            )
            assert task is not None
            assert task.id == "t-uds"
            mock_post.assert_not_called()
            assert "post" in calls

    def test_send_to_local_local_uds_missing_fails_fast(
        self, a2a_client, tmp_path, monkeypatch
    ):
        """Local target should fail fast when uds_path is missing."""
        sock_path = tmp_path / "missing.sock"

        class DummyClient:
            def __init__(self, *args, **kwargs):
                raise AssertionError("UDS client should not be constructed")

        monkeypatch.setattr("synapse.a2a_client.httpx.Client", DummyClient)

        with patch("synapse.a2a_client.requests.post") as mock_post:
            task = a2a_client.send_to_local(
                endpoint="http://localhost:8001",
                message="Hello",
                uds_path=str(sock_path),
                local_only=True,
            )
            assert task is None
            mock_post.assert_not_called()

    def test_send_to_local_local_uds_unavailable_retries_then_fails(
        self, a2a_client, tmp_path, monkeypatch
    ):
        """Local target should retry UDS briefly, then fail if unavailable."""
        sock_path = tmp_path / "agent.sock"
        sock_path.write_text("")
        attempts = {"count": 0}

        class DummyClient:
            def __init__(self, *args, **kwargs):
                pass

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def post(self, url, json=None, timeout=None):
                attempts["count"] += 1
                raise httpx.ConnectError(
                    "uds unavailable",
                    request=httpx.Request("POST", "http://localhost"),
                )

        monkeypatch.setattr("synapse.a2a_client.httpx.Client", DummyClient)

        with patch("synapse.a2a_client.requests.post") as mock_post:
            task = a2a_client.send_to_local(
                endpoint="http://localhost:8001",
                message="Hello",
                uds_path=str(sock_path),
                local_only=True,
            )
            assert task is None
            assert attempts["count"] == 3
            mock_post.assert_not_called()

    def test_send_to_local_uds_transport_error_logs_warning(
        self, a2a_client, tmp_path, monkeypatch
    ):
        """Should log UDS transport errors after retries are exhausted."""
        sock_path = tmp_path / "agent.sock"
        sock_path.write_text("")
        attempts = {"count": 0}
        request = httpx.Request("POST", "http://localhost/tasks/send-priority")
        error = httpx.ConnectError("uds unavailable", request=request)

        class DummyClient:
            def __init__(self, *args, **kwargs):
                pass

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def post(self, url, json=None, timeout=None):
                attempts["count"] += 1
                raise error

        monkeypatch.setattr("synapse.a2a_client.httpx.Client", DummyClient)

        with (
            patch("synapse.a2a_client.logger.warning") as mock_warning,
            patch("synapse.a2a_client.requests.post") as mock_post,
        ):
            task = a2a_client.send_to_local(
                endpoint="http://localhost:8001",
                message="Hello",
                uds_path=str(sock_path),
                local_only=True,
            )

        assert task is None
        assert attempts["count"] == 3
        mock_post.assert_not_called()
        mock_warning.assert_called_once_with(
            "UDS transport failed after %d retries: %s", 3, error
        )

    def test_send_to_local_uds_http_error_logs_status(
        self, a2a_client, tmp_path, monkeypatch
    ):
        """Should log UDS HTTP status errors before returning None."""
        sock_path = tmp_path / "agent.sock"
        sock_path.write_text("")
        request = httpx.Request("POST", "http://localhost/tasks/send-priority")
        response = httpx.Response(500, request=request)
        error = httpx.HTTPStatusError(
            "Server error", request=request, response=response
        )

        class DummyResponse:
            def raise_for_status(self):
                raise error

        class DummyClient:
            def __init__(self, *args, **kwargs):
                pass

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def post(self, url, json=None, timeout=None):
                return DummyResponse()

        monkeypatch.setattr("synapse.a2a_client.httpx.Client", DummyClient)

        with (
            patch("synapse.a2a_client.logger.warning") as mock_warning,
            patch("synapse.a2a_client.requests.post") as mock_post,
        ):
            task = a2a_client.send_to_local(
                endpoint="http://localhost:8001",
                message="Hello",
                uds_path=str(sock_path),
                local_only=True,
            )

        assert task is None
        mock_post.assert_not_called()
        mock_warning.assert_called_once_with(
            "UDS HTTP error (status %d): %s", 500, error
        )

    def test_send_to_local_uds_409_logs_busy(self, a2a_client, tmp_path, monkeypatch):
        """Should log a busy message for UDS HTTP 409 responses."""
        sock_path = tmp_path / "agent.sock"
        sock_path.write_text("")
        request = httpx.Request("POST", "http://localhost/tasks/send-priority")
        response = httpx.Response(409, headers={"retry-after": "7"}, request=request)
        error = httpx.HTTPStatusError("Busy", request=request, response=response)

        class DummyResponse:
            def raise_for_status(self):
                raise error

        class DummyClient:
            def __init__(self, *args, **kwargs):
                pass

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def post(self, url, json=None, timeout=None):
                return DummyResponse()

        monkeypatch.setattr("synapse.a2a_client.httpx.Client", DummyClient)

        with (
            patch("synapse.a2a_client.logger.warning") as mock_warning,
            patch("synapse.a2a_client.requests.post") as mock_post,
        ):
            task = a2a_client.send_to_local(
                endpoint="http://localhost:8001",
                message="Hello",
                uds_path=str(sock_path),
                local_only=True,
            )

        assert task is None
        mock_post.assert_not_called()
        mock_warning.assert_called_once_with(
            "Agent busy (working task). Retry after %ss. Status: %d", "7", 409
        )

    @responses.activate
    def test_send_to_local_tcp_409_logs_busy(self, a2a_client):
        """Should log a busy message for TCP HTTP 409 responses."""
        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=1",
            status=409,
            headers={"Retry-After": "9"},
        )

        with patch("synapse.a2a_client.logger.warning") as mock_warning:
            task = a2a_client.send_to_local(
                endpoint="http://localhost:8001", message="Hello"
            )

        assert task is None
        mock_warning.assert_called_once_with(
            "Agent busy (working task). Retry after %ss. Status: %d", "9", 409
        )

    def test_send_to_local_request_exception_logs_warning(self, a2a_client):
        """Should log outer request exceptions via logger.warning."""
        error = requests.exceptions.ConnectionError("boom")

        with (
            patch("synapse.a2a_client.logger.warning") as mock_warning,
            patch("synapse.a2a_client.requests.post", side_effect=error),
            patch("builtins.print") as mock_print,
        ):
            task = a2a_client.send_to_local(
                endpoint="http://localhost:8001", message="Hello"
            )

        assert task is None
        mock_print.assert_not_called()
        mock_warning.assert_called_once_with(
            "Failed to send message to local agent: %s", error
        )

    def test_send_to_local_local_only_no_uds_logs_warning(self, a2a_client):
        """Should warn when local_only is requested without a UDS path."""
        with (
            patch("synapse.a2a_client.logger.warning") as mock_warning,
            patch("synapse.a2a_client.requests.post") as mock_post,
        ):
            task = a2a_client.send_to_local(
                endpoint="http://localhost:8001",
                message="Hello",
                local_only=True,
            )

        assert task is None
        mock_post.assert_not_called()
        mock_warning.assert_called_once_with(
            "Cannot send: local_only=True but no UDS path provided"
        )


class TestA2AClientSendMessage:
    """Test send_message method for external agents."""

    @responses.activate
    def test_send_message_to_external_agent(self, a2a_client, external_registry):
        """Should send message to external agent."""
        # Register external agent
        external_registry.add(
            ExternalAgent(
                name="External", url="http://external.example.com", alias="ext"
            )
        )

        responses.add(
            responses.POST,
            "http://external.example.com/tasks/send",
            json={"task": {"id": "ext-task-1", "status": "submitted"}},
            status=200,
        )

        task = a2a_client.send_message("ext", "Hello external!")

        assert task is not None
        assert task.id == "ext-task-1"

    def test_send_message_agent_not_found(self, a2a_client):
        """Should return None when agent not found."""
        task = a2a_client.send_message("nonexistent", "Hello")
        assert task is None


class TestA2AClientWaitForCompletion:
    """Test polling for task completion."""

    @responses.activate
    def test_wait_for_local_completion(self, a2a_client):
        """Should poll until task completes."""
        # First poll: working
        responses.add(
            responses.GET,
            "http://localhost:8001/tasks/task-1",
            json={"id": "task-1", "status": "working", "artifacts": []},
            status=200,
        )
        # Second poll: completed
        responses.add(
            responses.GET,
            "http://localhost:8001/tasks/task-1",
            json={
                "id": "task-1",
                "status": "completed",
                "artifacts": [{"type": "text", "data": "Result"}],
            },
            status=200,
        )

        task = a2a_client._wait_for_local_completion(
            endpoint="http://localhost:8001", task_id="task-1", timeout=5
        )

        assert task is not None
        assert task.status == "completed"
        assert len(task.artifacts) == 1

    @responses.activate
    def test_wait_falls_back_to_target_polling_when_no_sender_endpoint(
        self, a2a_client
    ):
        """Should poll target task when wait mode has no sender endpoint."""
        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=1",
            json={
                "task": {"id": "target-task-1", "status": "working", "artifacts": []}
            },
            status=200,
        )
        responses.add(
            responses.GET,
            "http://localhost:8001/tasks/target-task-1",
            json={"id": "target-task-1", "status": "working", "artifacts": []},
            status=200,
        )
        responses.add(
            responses.GET,
            "http://localhost:8001/tasks/target-task-1",
            json={"id": "target-task-1", "status": "completed", "artifacts": []},
            status=200,
        )

        task = a2a_client.send_to_local(
            endpoint="http://localhost:8001",
            message="Hello",
            wait_for_completion=True,
            timeout=10,
            response_mode="wait",
            sender_info={},
        )

        assert task is not None
        assert task.status == "completed"
        assert (
            len(
                [
                    call
                    for call in responses.calls
                    if call.request.method == "GET"
                    and call.request.url == "http://localhost:8001/tasks/target-task-1"
                ]
            )
            == 2
        )

    @responses.activate
    def test_wait_falls_back_when_sender_info_is_none(self, a2a_client):
        """Should poll target task when sender info is missing."""
        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=1",
            json={
                "task": {"id": "target-task-2", "status": "working", "artifacts": []}
            },
            status=200,
        )
        responses.add(
            responses.GET,
            "http://localhost:8001/tasks/target-task-2",
            json={"id": "target-task-2", "status": "completed", "artifacts": []},
            status=200,
        )

        task = a2a_client.send_to_local(
            endpoint="http://localhost:8001",
            message="Hello",
            wait_for_completion=True,
            timeout=10,
            response_mode="wait",
            sender_info=None,
        )

        assert task is not None
        assert task.status == "completed"

    @responses.activate
    def test_wait_returns_early_on_input_required(self, a2a_client):
        """Should stop waiting if task requests input."""
        responses.add(
            responses.GET,
            "http://localhost:8001/tasks/task-ir",
            json={"id": "task-ir", "status": "input_required", "artifacts": []},
            status=200,
        )

        task = a2a_client._wait_for_local_completion(
            endpoint="http://localhost:8001", task_id="task-ir", timeout=5
        )

        assert task is not None
        assert task.status == "input_required"


# ============================================================
# A2ATask Tests
# ============================================================


class TestA2AClientReplyToFailsafe:
    """Test --reply-to failsafe behavior (404 retry)."""

    @responses.activate
    def test_reply_to_404_retries_as_new_message_http(self, a2a_client):
        """Should retry without in_reply_to when 404 error occurs (HTTP)."""
        # First call: 404 error (task not found)
        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=1",
            status=404,
        )
        # Second call: success (retry without in_reply_to)
        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=1",
            json={"task": {"id": "new-task", "status": "working"}},
            status=200,
        )

        task = a2a_client.send_to_local(
            endpoint="http://localhost:8001",
            message="Reply message",
            in_reply_to="nonexistent-task",
        )

        assert task is not None
        assert task.id == "new-task"
        # Should have made 2 requests
        assert len(responses.calls) == 2
        # First request had in_reply_to
        first_body = json.loads(responses.calls[0].request.body)
        assert first_body["metadata"]["in_reply_to"] == "nonexistent-task"
        # Second request should NOT have in_reply_to
        second_body = json.loads(responses.calls[1].request.body)
        assert "in_reply_to" not in second_body["metadata"]

    @responses.activate
    def test_reply_to_404_no_retry_without_in_reply_to(self, a2a_client):
        """Should not retry 404 if in_reply_to was not specified."""
        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=1",
            status=404,
        )

        task = a2a_client.send_to_local(
            endpoint="http://localhost:8001",
            message="Message without reply-to",
            in_reply_to=None,
        )

        # Should return None without retry
        assert task is None
        assert len(responses.calls) == 1

    @responses.activate
    def test_reply_to_other_errors_not_retried(self, a2a_client):
        """Should not retry on non-404 errors."""
        responses.add(
            responses.POST,
            "http://localhost:8001/tasks/send-priority?priority=1",
            status=500,
        )

        task = a2a_client.send_to_local(
            endpoint="http://localhost:8001",
            message="Message",
            in_reply_to="some-task",
        )

        # Should return None without retry
        assert task is None
        assert len(responses.calls) == 1

    def test_reply_to_404_retries_as_new_message_uds(
        self, a2a_client, tmp_path, monkeypatch
    ):
        """Should retry without in_reply_to when 404 error occurs (UDS)."""
        import httpx

        sock_path = tmp_path / "agent.sock"
        sock_path.write_text("")
        attempts = {"count": 0, "bodies": []}

        class DummyResponse:
            status_code = 404

            def json(self):
                return {"task": {"id": "new-task", "status": "working"}}

            def raise_for_status(self):
                if attempts["count"] == 1:
                    # First attempt raises 404
                    raise httpx.HTTPStatusError(
                        "Not Found",
                        request=httpx.Request("POST", "http://localhost"),
                        response=self,
                    )
                # Second attempt succeeds
                return None

        class DummyClient:
            def __init__(self, *args, **kwargs):
                pass

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def post(self, url, json=None, timeout=None):
                attempts["count"] += 1
                attempts["bodies"].append(json)
                resp = DummyResponse()
                if attempts["count"] == 1:
                    resp.status_code = 404
                else:
                    resp.status_code = 200
                return resp

        monkeypatch.setattr("synapse.a2a_client.httpx.Client", DummyClient)

        with patch("synapse.a2a_client.requests.post") as mock_post:
            # Mock HTTP fallback for retry
            mock_response = mock_post.return_value
            mock_response.json.return_value = {
                "task": {"id": "new-task-http", "status": "working"}
            }
            mock_response.raise_for_status.return_value = None

            task = a2a_client.send_to_local(
                endpoint="http://localhost:8001",
                message="Reply",
                in_reply_to="nonexistent-task",
                uds_path=str(sock_path),
            )

            # After UDS 404, it should retry (possibly via HTTP fallback)
            assert task is not None


class TestA2ATask:
    """Test A2A Task structure."""

    def test_task_creation(self):
        """Should create task with all fields."""
        task = A2ATask(
            id="test-id",
            status="working",
            message={"role": "user", "parts": []},
            artifacts=[{"type": "text", "data": "output"}],
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:01Z",
        )

        assert task.id == "test-id"
        assert task.status == "working"
        assert len(task.artifacts) == 1
