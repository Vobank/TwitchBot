"""Smoke tests for panel.py (Flask). bot.py is not imported: it needs config.json and a Twitch connection."""
import os
import sys

import pytest

pytest.importorskip("flask")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import panel  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(panel, "CONFIG_FILE", str(tmp_path / "config.json"))
    return panel.app.test_client()


def test_index_renders(client):
    assert client.get("/").status_code == 200


def test_state_when_bot_not_started(client):
    data = client.get("/state").get_json()
    assert data["running"] is False
    assert isinstance(data["log"], list)


def test_config_roundtrip_keeps_unicode(client):
    cfg = {"channel": "test", "commands": {"привет": "Здравствуйте!"}}
    assert client.post("/save", json=cfg).get_json() == {"ok": True}
    assert client.get("/config").get_json() == cfg
