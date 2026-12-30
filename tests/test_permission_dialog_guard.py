"""Remote messages must not be typed into an open permission dialog."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from synapse.reply_stack import get_reply_stack
from synapse.server import create_app
from synapse.task_store import task_store


@pytest.fixture
def client_and_controller(monkeypatch, tmp_path):
    monkeypatch.setenv("SYNAPSE_CANVAS_DB_PATH", str(tmp_path / "canvas.db"))
    task_store._tasks.clear()
    get_reply_stack().clear()

    controller = MagicMock()
    controller.status = "PROCESSING"
    controller.agent_ready = True
    controller.get_context.return_value = ""
    controller.write.return_value = True
    app = create_app(controller, MagicMock(), "synapse-dummy-8191", 8191, "\n")
    client = TestClient(
        app, base_url="http://localhost:8191", client=("127.0.0.1", 50000)
    )
    yield client, controller

    task_store._tasks.clear()
    get_reply_stack().clear()


def _body(text="hello", **metadata):
    return {
        "message": {"role": "user", "parts": [{"type": "text", "text": text}]},
        "metadata": metadata,
    }


def _create_waiting_task(client, controller, *, permission: bool) -> str:
    response = client.post("/tasks/send", json=_body("read the file"))
    assert response.status_code == 200
    task_id = response.json()["task"]["id"]
    if permission:
        task_store.update_metadata(
            task_id, "permission", {"pty_context": "Allow once?"}
        )
    task_store.update_status(task_id, "input_required")
    controller.status = "WAITING"
    controller.write.reset_mock()
    return task_id


def test_reply_is_not_typed_into_permission_dialog(client_and_controller):
    client, controller = client_and_controller
    task_id = _create_waiting_task(client, controller, permission=True)

    response = client.post("/tasks/send", json=_body("ok", in_reply_to=task_id))

    assert response.status_code == 409
    controller.write.assert_not_called()
    task = task_store.get(task_id)
    assert task.status == "input_required"
    assert task.artifacts == []


def test_new_message_is_not_typed_into_permission_dialog(client_and_controller):
    client, controller = client_and_controller
    _create_waiting_task(client, controller, permission=True)

    response = client.post("/tasks/send", json=_body("ok"))

    assert response.status_code == 409
    controller.write.assert_not_called()


def test_reply_to_non_permission_input_still_works(client_and_controller):
    client, controller = client_and_controller
    task_id = _create_waiting_task(client, controller, permission=False)

    response = client.post(
        "/tasks/send", json=_body("here is the answer", in_reply_to=task_id)
    )

    assert response.status_code == 200
    controller.write.assert_called()
