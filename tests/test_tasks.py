from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from conftest import FakeClient, text, tool
from fastapi.testclient import TestClient

from jarvis.brain import Brain
from jarvis.server import create_app
from jarvis.skills.tasks import TaskSkill

MAD = ZoneInfo("Europe/Madrid")
NOW = datetime(2026, 10, 20, 12, 0, tzinfo=MAD)


@pytest.fixture
def tasks(db):
    return TaskSkill(db)


def test_add_list_complete(tasks):
    assert "#1" in tasks.run("add_task", {"text": "Write Brick 3"}, NOW)
    assert "[ ] #1 Write Brick 3" in tasks.run("list_tasks", {}, NOW)
    tasks.run("complete_task", {"task_id": 1}, NOW)
    assert tasks.run("list_tasks", {}, NOW) == "No tasks."
    assert "[x] #1" in tasks.run("list_tasks", {"include_done": True}, NOW)


def test_reminder_is_local_time_and_fires_once(tasks):
    out = tasks.run("add_task", {"text": "Call mum", "remind_at": "2026-10-20T12:30:00"}, NOW)
    assert "12:30" in out
    assert tasks.due_reminders(NOW) == []
    due = tasks.due_reminders(NOW + timedelta(minutes=31))
    assert [d["text"] for d in due] == ["Call mum"]
    assert tasks.due_reminders(NOW + timedelta(minutes=32)) == []


def test_reminder_in_past_rejected(tasks):
    with pytest.raises(ValueError, match="past"):
        tasks.run("add_task", {"text": "x", "remind_at": "2026-10-19T09:00:00"}, NOW)


def test_set_and_remove_reminder(tasks):
    tasks.run("add_task", {"text": "Gym"}, NOW)
    assert "set to" in tasks.run("set_reminder", {"task_id": 1, "remind_at": "2026-10-21T08:00:00"}, NOW)
    assert "removed" in tasks.run("set_reminder", {"task_id": 1, "remind_at": None}, NOW)


def test_unknown_task(tasks):
    with pytest.raises(ValueError, match="no task 9"):
        tasks.run("complete_task", {"task_id": 9}, NOW)


def test_context_lists_open_tasks(tasks):
    assert tasks.context(NOW) == "The user has no open tasks."
    tasks.run("add_task", {"text": "Buy milk"}, NOW)
    assert "#1 Buy milk" in tasks.context(NOW)


def test_claude_adds_task_end_to_end(settings, db):
    client = FakeClient(tool("add_task", {"text": "Buy milk"}), text("Added."))
    out = Brain(settings, db, [TaskSkill(db)], client=client).reply("add buy milk")
    assert out["actions"][0]["tool"] == "add_task"
    assert db.query("SELECT text FROM tasks") == [{"text": "Buy milk"}]


def test_task_endpoints(settings, db):
    c = TestClient(create_app(settings, db, client=FakeClient()))
    assert "tasks" in c.get("/api/health").json()["skills"]
    TaskSkill(db).run("add_task", {"text": "A"}, NOW)
    assert c.get("/api/tasks").json()[0]["text"] == "A"
    c.patch("/api/tasks/1", json={"done": True})
    assert c.get("/api/tasks").json()[0]["done"] == 1
    c.delete("/api/tasks/1")
    assert c.get("/api/tasks").json() == []
    assert c.get("/api/reminders/due").json() == []


def test_delete_task_by_chat(tasks):
    """Found by coverage (Brick 7 §3): delete_task had no test."""
    tasks.run("add_task", {"text": "Old idea"}, NOW)
    assert tasks.run("delete_task", {"task_id": 1}, NOW) == "Deleted #1 Old idea"
    assert tasks.run("list_tasks", {"include_done": True}, NOW) == "No tasks."


@pytest.mark.parametrize("text", ["", "   "])
def test_empty_task_text_rejected(tasks, text):
    with pytest.raises(ValueError, match="empty"):
        tasks.run("add_task", {"text": text}, NOW)
