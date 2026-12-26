"""Requests from other websites must not reach Canvas or an agent."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from synapse.auth import reset_auth_config
from synapse.canvas.server import create_app as create_canvas_app
from synapse.server import app as standalone_app
from synapse.server import create_app as create_agent_app

EVIL = "https://evil.example"


@pytest.fixture(params=["canvas", "agent", "standalone"])
def client(request, tmp_path, monkeypatch):
    monkeypatch.setenv("SYNAPSE_CANVAS_DB_PATH", str(tmp_path / "canvas.db"))
    monkeypatch.delenv("SYNAPSE_AUTH_ENABLED", raising=False)
    monkeypatch.delenv("SYNAPSE_ALLOW_LOCALHOST", raising=False)
    reset_auth_config()
    if request.param == "canvas":
        app = create_canvas_app(db_path=str(tmp_path / "canvas.db"))
    elif request.param == "agent":
        app = create_agent_app(MagicMock(), MagicMock(), "synapse-dummy-8190", 8190)
    else:
        app = standalone_app
    yield TestClient(app, base_url="http://localhost:3000", client=("127.0.0.1", 50000))
    reset_auth_config()


@pytest.mark.parametrize("origin", [EVIL, "null", "http://localhost:4000"])
def test_cross_origin_write_is_rejected(client, origin):
    response = client.post("/tasks/send", content=b"{}", headers={"Origin": origin})
    assert response.status_code == 403


@pytest.mark.parametrize("origin", [None, "http://localhost:3000"])
def test_cli_and_same_origin_writes_pass(client, origin):
    headers = {"Origin": origin} if origin else {}
    assert client.post("/no-such-route", headers=headers).status_code in (404, 405)


@pytest.mark.parametrize("host", ["evil.example:3000", "", "localhost.evil.example"])
def test_dns_rebinding_is_rejected(client, host):
    assert client.get("/", headers={"Host": host}).status_code == 403


def test_forwarded_header_cannot_hide_dns_rebinding(client):
    """Uvicorn replaces the client address with X-Forwarded-For from localhost."""
    client._transport.app = ProxyHeadersMiddleware(
        client.app, trusted_hosts="127.0.0.1"
    )
    headers = {
        "Host": "evil.example:3000",
        "Origin": "http://evil.example:3000",
        "X-Forwarded-For": "198.51.100.17",
    }
    assert client.post("/tasks/send", headers=headers).status_code == 403


def test_proxied_remote_caller_needs_a_key(client, monkeypatch, request):
    if "canvas" in request.node.name:
        pytest.skip("Canvas has no authentication")
    monkeypatch.setenv("SYNAPSE_AUTH_ENABLED", "true")
    monkeypatch.setenv("SYNAPSE_API_KEYS", "k")
    reset_auth_config()
    client._transport.app = ProxyHeadersMiddleware(
        client.app, trusted_hosts="127.0.0.1"
    )
    headers = {"Host": "agents.example.com", "X-Forwarded-For": "198.51.100.17"}
    assert client.get("/status", headers=headers).status_code == 401
    headers["X-API-Key"] = "k"
    assert client.get("/status", headers=headers).status_code == 200


@pytest.mark.parametrize("host", ["localhost:3000", "127.0.0.1:3000", "[::1]:3000"])
def test_loopback_hosts_pass(client, host):
    assert client.get("/", headers={"Host": host}).status_code != 403


def test_proxy_host_is_allowed_when_localhost_needs_a_key(client, monkeypatch, request):
    if "canvas" in request.node.name:
        pytest.skip("Canvas has no authentication")
    monkeypatch.setenv("SYNAPSE_AUTH_ENABLED", "true")
    monkeypatch.setenv("SYNAPSE_API_KEYS", "k")
    monkeypatch.setenv("SYNAPSE_ALLOW_LOCALHOST", "false")
    reset_auth_config()
    headers = {"Host": "agents.example.com"}
    assert client.get("/status", headers=headers).status_code == 401
