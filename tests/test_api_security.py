"""The API has no authentication, so by default it must only serve this machine."""

import importlib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import servers.api.v1.main as api

ROOT = Path(__file__).parent.parent


@pytest.fixture
def client(monkeypatch):
    """Build a client for the app as configured by the given environment."""

    def build(**env):
        for name in ("CORS_ORIGINS", "ALLOWED_HOSTS"):
            monkeypatch.delenv(name, raising=False)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        return TestClient(importlib.reload(api).app, base_url="http://localhost:8000")

    yield build
    monkeypatch.undo()
    importlib.reload(api)


@pytest.mark.parametrize("host", ["localhost:8000", "127.0.0.1:8000"])
def test_local_hosts_are_served(client, host):
    assert client().get("/health", headers={"Host": host}).status_code == 200


@pytest.mark.parametrize("host", ["evil.example", "192.168.1.20:8000", "localhost.evil.example"])
def test_other_hosts_are_refused(client, host):
    assert client().get("/health", headers={"Host": host}).status_code == 400


@pytest.mark.parametrize("origin", ["http://localhost:3000", "http://127.0.0.1:5173"])
def test_local_origins_are_allowed(client, origin):
    response = client().get("/health", headers={"Origin": origin})
    assert response.headers["access-control-allow-origin"] == origin


@pytest.mark.parametrize("origin", ["https://evil.example", "http://localhost.evil.example", "null"])
def test_other_origins_are_not_allowed(client, origin):
    response = client().get("/health", headers={"Origin": origin})
    assert "access-control-allow-origin" not in response.headers


def test_access_can_be_opened_explicitly(client):
    opened = client(CORS_ORIGINS="https://app.example, https://b.example", ALLOWED_HOSTS="api.example")
    response = opened.get("/health", headers={"Host": "api.example", "Origin": "https://b.example"})
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "https://b.example"
    assert opened.get("/health").status_code == 200, "localhost must keep working"


def test_launchers_stay_on_this_machine():
    assert "0.0.0.0" not in (ROOT / "launcher" / "start_api.cmd").read_text()
    assert '"127.0.0.1:8000:8000"' in (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
