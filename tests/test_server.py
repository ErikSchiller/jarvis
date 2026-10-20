from conftest import FakeClient, text
from fastapi.testclient import TestClient

from jarvis.server import create_app


def make(settings, db, *script):
    return TestClient(create_app(settings, db, client=FakeClient(*script)))


def test_page_and_health(settings, db):
    c = make(settings, db)
    assert "Jarvis" in c.get("/").text
    assert c.get("/api/health").json()["ok"] is True


def test_chat_round_trip(settings, db):
    c = make(settings, db, text("Hello!"))
    assert c.post("/api/chat", json={"message": "hi"}).json()["reply"] == "Hello!"
    assert len(c.get("/api/history").json()) == 2
    c.delete("/api/history")
    assert c.get("/api/history").json() == []


def test_empty_message_rejected(settings, db):
    assert make(settings, db).post("/api/chat", json={"message": "  "}).status_code == 400
