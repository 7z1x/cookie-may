import json

import pytest
from fastapi.testclient import TestClient

from app import rag
from app.main import app

SESSION = "a" * 36
REPORT = {"results": [{"question": "test", "answer": "test"}]}


@pytest.fixture
def web(monkeypatch):
    monkeypatch.setenv("WEBHOOK_SECRET", "test-secret")
    monkeypatch.setattr(rag, "answer", lambda message, history=None: f"reply: {message}")
    return TestClient(app)


def test_session_keeps_only_6_messages(web, fake_redis):
    for i in range(5):
        web.post("/chat", json={"message": str(i), "session_id": SESSION})

    history = json.loads(fake_redis[f"chat:{SESSION}"])
    assert len(history) == 6
    assert history[0]["text"] == "2"


def test_websocket_answers_and_rejects_bad_messages(web):
    with web.websocket_connect("/ws") as ws:
        ws.send_text("not json")
        assert "error" in ws.receive_json()
        ws.send_json({"message": "hello", "session_id": SESSION})
        assert ws.receive_json() == {"answer": "reply: hello"}


@pytest.mark.parametrize("headers", [{}, {"X-Webhook-Secret": "wrong"}])
def test_webhook_rejects_wrong_secret(web, fake_redis, headers):
    assert web.post("/webhook/evaluations", json=REPORT, headers=headers).status_code == 401
    assert fake_redis == {}


def test_webhook_saves_report(web, fake_redis):
    headers = {"X-Webhook-Secret": "test-secret"}
    response = web.post("/webhook/evaluations", json=REPORT, headers=headers)

    assert response.json() == {"received": 1}
    assert "evaluation:latest" in fake_redis


def test_page_and_images_are_served(web):
    assert web.get("/").status_code == 200
    assert web.get("/front/hoodie.webp").status_code == 200
