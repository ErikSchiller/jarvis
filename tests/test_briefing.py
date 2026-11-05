"""Daily briefing — traces to FR-11 (summary of the day when Jarvis opens).
Black-box cases BB-13 … BB-18 (when does a reminder count as today / overdue / later?) in docs/07-blackbox.csv."""
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from conftest import FakeClient
from fastapi.testclient import TestClient

from jarvis.server import create_app
from jarvis.skills.tasks import TaskSkill

MAD = ZoneInfo("Europe/Madrid")
NOW = datetime(2026, 11, 5, 8, 30, tzinfo=MAD)   # Thursday morning


@pytest.fixture
def tasks(db):
    t = TaskSkill(db, MAD, "Erik")
    early = datetime(2026, 11, 1, 8, 0, tzinfo=MAD)            # create everything "in the past"
    t.run("add_task", {"text": "Pay rent", "remind_at": "2026-11-04T10:00:00"}, early)   # yesterday
    t.run("add_task", {"text": "Gym", "remind_at": "2026-11-05T18:00:00", "repeat": "weekdays"}, early)
    t.run("add_task", {"text": "Call bank", "remind_at": "2026-11-05T09:00:00"}, early)
    t.run("add_task", {"text": "Dentist", "remind_at": "2026-11-06T00:00:00"}, early)    # tomorrow 00:00
    t.run("add_task", {"text": "Buy protein"}, early)
    return t


def section(text, title):
    if f"**{title}**" not in text:
        return []
    block = text.split(f"**{title}**\n", 1)[1].split("\n**", 1)[0]
    return [line for line in block.splitlines() if line.startswith("- ")]


def test_greets_by_name_and_date(tasks):
    assert tasks.briefing(NOW).startswith("Good morning, Erik. Here's your Thursday 5 November:")


def test_today_lists_times_in_order(tasks):
    assert section(tasks.briefing(NOW), "Today") == ["- 09:00 Call bank", "- 18:00 Gym (repeats weekdays)"]


def test_past_reminder_not_done_is_overdue(tasks):                  # BB-13
    assert section(tasks.briefing(NOW), "Overdue") == ["- Pay rent (was Wed 04 Nov 10:00)"]


def test_midnight_tomorrow_is_not_today(tasks):                     # BB-16 boundary
    text = tasks.briefing(NOW)
    assert "Dentist" not in text and "2 more tasks" in text


def test_reminder_exactly_now_counts_as_today(db):                  # BB-14 boundary
    t = TaskSkill(db, MAD)
    t.run("add_task", {"text": "Stand-up", "remind_at": "2026-11-05T08:30:00"}, datetime(2026, 11, 5, 8, 0, tzinfo=MAD))
    assert section(t.briefing(NOW), "Today") == ["- 08:30 Stand-up"]


def test_reminder_one_minute_ago_is_overdue(db):                    # BB-15 boundary
    t = TaskSkill(db, MAD)
    t.run("add_task", {"text": "Pills", "remind_at": "2026-11-05T08:29:00"}, datetime(2026, 11, 5, 8, 0, tzinfo=MAD))
    assert section(t.briefing(NOW), "Overdue") == ["- Pills (was Thu 05 Nov 08:29)"]


def test_last_minute_of_day_is_today(db):                           # BB-17 boundary
    t = TaskSkill(db, MAD)
    t.run("add_task", {"text": "Journal", "remind_at": "2026-11-05T23:59:00"}, NOW)
    assert section(t.briefing(NOW), "Today") == ["- 23:59 Journal"]


def test_empty_list_says_clean_slate(db):                           # BB-18
    assert "clean slate" in TaskSkill(db, MAD).briefing(NOW)


@pytest.mark.parametrize("hour,word", [(11, "morning"), (12, "afternoon"), (18, "afternoon"), (19, "evening")])
def test_greeting_changes_with_time_of_day(db, hour, word):
    assert TaskSkill(db, MAD).briefing(NOW.replace(hour=hour)).startswith(f"Good {word}")


def test_briefing_endpoint_once_per_day(settings, db):
    c = TestClient(create_app(settings, db, client=FakeClient()))
    assert c.get("/api/briefing").json()["text"].startswith("Good")
    assert c.get("/api/briefing").json()["text"] is None
    assert c.get("/api/briefing", params={"force": 1}).json()["text"]


def test_missed_weekly_routine_is_not_shown_as_today(db):
    """Regression test for DEF-04: a weekly routine last due Monday (Jarvis was closed) belongs to next Monday."""
    t = TaskSkill(db, MAD)
    t.run("add_task", {"text": "Weekly review", "remind_at": "2026-11-02T18:00:00", "repeat": "weekly"},
          datetime(2026, 11, 1, 8, 0, tzinfo=MAD))
    text = t.briefing(NOW)                      # Thursday 5 Nov — next review is Monday 9 Nov
    assert section(text, "Today") == [] and "1 more task" in text
