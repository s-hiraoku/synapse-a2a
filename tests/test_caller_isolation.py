"""Access control between callers, and loopback-only listeners."""

from __future__ import annotations

import runpy
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from synapse.auth import reset_auth_config
from synapse.reply_stack import get_reply_stack
from synapse.server import create_app
from synapse.task_store import task_store

A = {"X-API-Key": "key-a"}
B = {"X-API-Key": "key-b"}


@pytest.fixture
def app(monkeypatch, tmp_path):
    monkeypatch.setenv("SYNAPSE_AUTH_ENABLED", "true")
    monkeypatch.setenv("SYNAPSE_API_KEYS", "key-a,key-b")
    monkeypatch.delenv("SYNAPSE_ALLOW_LOCALHOST", raising=False)
    monkeypatch.setenv("SYNAPSE_CANVAS_DB_PATH", str(tmp_path / "canvas.db"))
    reset_auth_config()
    task_store._tasks.clear()
    get_reply_stack().clear()

    controller = MagicMock()
    controller.status = "PROCESSING"
    controller.agent_ready = True
    controller.get_context.return_value = "secret screen"
    controller.write.return_value = True
    yield create_app(controller, MagicMock(), "synapse-dummy-8190", 8190, "\n")

    task_store._tasks.clear()
    get_reply_stack().clear()
    reset_auth_config()


@pytest.fixture
def remote(app):
    """A caller on another machine."""
    return TestClient(app, client=("192.0.2.10", 50000))


@pytest.fixture
def local(app):
    return TestClient(
        app, base_url="http://localhost:8190", client=("127.0.0.1", 50000)
    )


def body(text="hello", **metadata):
    return {
        "message": {"role": "user", "parts": [{"type": "text", "text": text}]},
        "metadata": metadata,
    }


@pytest.fixture
def task_a(remote):
    response = remote.post("/tasks/send", json=body("PIN-A"), headers=A)
    assert response.status_code == 200
    return response.json()["task"]["id"]


def test_owner_reads_task_and_other_key_gets_404(remote, local, task_a):
    response = remote.get(f"/tasks/{task_a}", headers=A)
    assert response.status_code == 200
    assert "owner" not in response.json()
    assert remote.get(f"/tasks/{task_a}", headers=B).status_code == 404
    assert local.get(f"/tasks/{task_a}").status_code == 200


def test_list_shows_only_own_tasks(remote, local, task_a):
    assert [t["id"] for t in remote.get("/tasks", headers=A).json()] == [task_a]
    assert remote.get("/tasks", headers=B).json() == []
    assert [t["id"] for t in local.get("/tasks").json()] == [task_a]


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get", "/tasks/{id}/subscribe"),
        ("post", "/tasks/{id}/cancel"),
        ("post", "/tasks/{id}/approve"),
        ("post", "/tasks/{id}/reject"),
        ("post", "/tasks/{id}/permission/approve"),
        ("post", "/tasks/{id}/permission/deny"),
    ],
)
def test_other_key_cannot_act_on_task(remote, task_a, method, path):
    response = getattr(remote, method)(path.format(id=task_a), headers=B)
    assert response.status_code == 404
    assert task_store.get(task_a).status == "working"


def test_other_key_cannot_record_reply_or_change_history(remote, task_a):
    reply = remote.post(f"/tasks/{task_a}/reply", json={"message": "x"}, headers=B)
    assert reply.status_code == 404
    with patch("synapse.a2a_compat.history_manager") as history:
        response = remote.post(
            "/history/update",
            json={"task_id": task_a, "status": "completed"},
            headers=B,
        )
    assert response.status_code == 404
    history.update_observation_status.assert_not_called()


@pytest.mark.parametrize("length", [8, 36])
def test_other_key_cannot_inject_through_in_reply_to(app, remote, task_a, length):
    task_store.update_status(task_a, "completed")
    response = remote.post(
        "/tasks/send", json=body("NOTE-B", in_reply_to=task_a[:length]), headers=B
    )
    assert response.status_code == 404
    assert task_store.get(task_a).artifacts == []


def test_owner_cannot_append_to_finished_task(remote, task_a):
    task_store.update_status(task_a, "completed")
    response = remote.post(
        "/tasks/send", json=body("late", in_reply_to=task_a), headers=A
    )
    assert response.status_code == 409
    assert task_store.get(task_a).artifacts == []


def test_local_agent_can_still_reply(local, task_a):
    task_store.update_status(task_a, "completed")
    response = local.post("/tasks/send", json=body("follow-up", in_reply_to=task_a))
    assert response.status_code == 200
    assert len(task_store.get(task_a).artifacts) == 1


def test_priority_and_create_record_owner(remote):
    sent = remote.post("/tasks/send-priority?priority=5", json=body(), headers=A)
    created = remote.post("/tasks/create", json=body(), headers=A)
    for response in (sent, created):
        task_id = response.json()["task"]["id"]
        assert remote.get(f"/tasks/{task_id}", headers=A).status_code == 200
        assert remote.get(f"/tasks/{task_id}", headers=B).status_code == 404


def test_reply_stack_hides_other_callers(remote, local, task_a):
    get_reply_stack().set(
        "agent-a", {"receiver_task_id": task_a, "message_preview": "PIN-A"}
    )
    assert remote.get("/reply-stack/list", headers=B).json()["targets"] == []
    for action in ("get", "pop"):
        for query in ("", "?sender_id=agent-a"):
            path = f"/reply-stack/{action}{query}"
            assert remote.get(path, headers=B).status_code == 404
    assert remote.get("/reply-stack/list", headers=A).json()["sender_ids"] == [
        "agent-a"
    ]
    assert local.get("/reply-stack/pop").json()["message_preview"] == "PIN-A"


def test_reply_stack_defaults_to_newest_accessible_entry(remote, task_a):
    task_store.update_status(task_a, "completed")
    task_b = remote.post("/tasks/send", json=body(), headers=B).json()["task"]["id"]
    for name, task_id in (("agent-a", task_a), ("agent-b", task_b)):
        get_reply_stack().set(
            name, {"receiver_task_id": task_id, "message_preview": name}
        )
    for action in ("get", "pop"):
        response = remote.get(f"/reply-stack/{action}", headers=A)
        assert response.json()["message_preview"] == "agent-a"
    assert get_reply_stack().list_senders() == ["agent-b"]


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/status"),
        ("GET", "/canvas/cards"),
        ("GET", "/canvas/cards/x"),
        ("POST", "/canvas/cards"),
        ("DELETE", "/canvas/cards/x"),
    ],
)
def test_remote_caller_without_key_is_rejected(remote, method, path):
    response = remote.request(method, path)
    assert response.status_code == 401
    assert "secret screen" not in response.text


def test_status_and_cards_with_key_or_from_localhost(remote, local):
    assert remote.get("/status", headers=A).status_code == 200
    assert remote.get("/canvas/cards", headers=A).status_code == 200
    assert local.get("/status").status_code == 200
    assert local.get("/canvas/cards").status_code == 200


def test_canvas_module_listens_on_loopback():
    with (
        patch("uvicorn.run") as run,
        patch("synapse.canvas.server.create_app"),
        patch("sys.argv", ["canvas", "--port", "3999"]),
    ):
        runpy.run_module("synapse.canvas", run_name="__main__")
    assert run.call_args.kwargs["host"] == "127.0.0.1"


def test_grpc_listens_on_loopback():
    from synapse import grpc_server

    with (
        patch.object(grpc_server, "GRPC_AVAILABLE", True),
        patch.object(grpc_server, "grpc", create=True) as grpc,
        patch.object(grpc_server, "a2a_pb2_grpc", None, create=True),
    ):
        grpc_server.create_grpc_server(MagicMock(), "dummy", 8190)
    grpc.server.return_value.add_insecure_port.assert_called_once_with("127.0.0.1:8191")
