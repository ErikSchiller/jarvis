from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from conftest import FakeClient, text, tool
from fastapi.testclient import TestClient

from jarvis.brain import Brain
from jarvis.server import create_app
from jarvis.skills.notes import MemorySkill, NoteSkill

NOW = datetime(2026, 10, 20, 12, 0, tzinfo=ZoneInfo("Europe/Madrid"))


def test_notes_crud_and_search(db):
    n = NoteSkill(db)
    assert "#1" in n.run("save_note", {"title": "Brick 3 ideas", "body": "Use incremental model"}, NOW)
    n.run("save_note", {"title": "Groceries", "body": "milk, eggs"}, NOW)
    assert "Brick 3" in n.run("search_notes", {"query": "incremental"}, NOW)
    assert "Groceries" not in n.run("search_notes", {"query": "incremental"}, NOW)
    n.run("append_to_note", {"note_id": 2, "text": "bread"}, NOW)
    assert "bread" in n.run("read_note", {"note_id": 2}, NOW)
    n.run("delete_note", {"note_id": 2}, NOW)
    assert n.run("search_notes", {"query": "milk"}, NOW) == "No notes found."
    assert "#1 Brick 3 ideas" in n.context(NOW)


def test_memory_goes_into_every_prompt(settings, db):
    m = MemorySkill(db)
    m.run("remember", {"fact": "Erik prefers short answers"}, NOW)
    assert m.run("remember", {"fact": "erik prefers short answers"}, NOW) == "Already remembered."
    client = FakeClient(text("ok"))
    Brain(settings, db, [m], client=client).reply("hi")
    assert "Erik prefers short answers" in client.messages.calls[0]["system"]


def test_forget_and_update(db):
    m = MemorySkill(db)
    m.run("remember", {"fact": "Lives in Madrid"}, NOW)
    m.run("update_memory", {"memory_id": 1, "fact": "Lives in Madrid, Spain"}, NOW)
    assert "Spain" in m.context(NOW)
    m.run("forget", {"memory_id": 1}, NOW)
    with pytest.raises(ValueError):
        m.run("forget", {"memory_id": 1}, NOW)


def test_claude_remembers_end_to_end(settings, db):
    client = FakeClient(tool("remember", {"fact": "Has a dog called Max"}), text("Got it."))
    c = TestClient(create_app(settings, db, client=client))
    assert c.post("/api/chat", json={"message": "remember my dog is Max"}).json()["reply"] == "Got it."
    assert c.get("/api/memories").json()[0]["fact"] == "Has a dog called Max"
    assert set(c.get("/api/health").json()["skills"]) == {"tasks", "notes", "memory"}
