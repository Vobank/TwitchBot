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


def test_another_site_cannot_overwrite_the_bot_token_or_read_it(client, tmp_path):
    evil = {"Origin": "https://evil.example", "Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "no-cors"}
    r = client.post("/save", data='{"bot_token": "oauth:attacker"}', content_type="text/plain", headers=evil)
    assert r.status_code == 403
    assert not (tmp_path / "config.json").exists()
    assert client.get("/config", headers={"Host": "evil.example:5005"}).status_code == 403   # DNS rebinding
    assert client.post("/start", headers=evil).status_code == 403
