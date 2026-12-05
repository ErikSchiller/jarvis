"""Recurring reminders — written first (TDD red), then implemented.
Traces to FR-12 (reminders can repeat) in docs/software-engineering/requirements.md.
Black-box cases BB-01 … BB-12 are listed in docs/07-blackbox.csv."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from jarvis.skills.tasks import TaskSkill, next_occurrence

MAD = ZoneInfo("Europe/Madrid")


def at(y, m, d, h=9, mi=0):
    return datetime(y, m, d, h, mi, tzinfo=MAD)


# ---------------------------------------------------------------- next_occurrence (pure rule)
def test_daily_moves_one_day():                                   # BB-01
    assert next_occurrence(at(2026, 11, 5), "daily") == at(2026, 11, 6)


def test_weekly_moves_seven_days():                               # BB-02
    assert next_occurrence(at(2026, 11, 5), "weekly") == at(2026, 11, 12)


def test_weekdays_thursday_goes_to_friday():                      # BB-03
    assert next_occurrence(at(2026, 11, 5), "weekdays") == at(2026, 11, 6)


def test_weekdays_friday_skips_weekend_to_monday():               # BB-04 boundary
    assert next_occurrence(at(2026, 11, 6), "weekdays") == at(2026, 11, 9)


def test_weekdays_saturday_goes_to_monday():                      # BB-05 boundary
    assert next_occurrence(at(2026, 11, 7), "weekdays") == at(2026, 11, 9)


def test_monthly_same_day_next_month():                           # BB-06
    assert next_occurrence(at(2026, 11, 5), "monthly") == at(2026, 12, 5)


def test_monthly_31st_clamps_to_end_of_february():                # BB-07 boundary
    assert next_occurrence(at(2027, 1, 31), "monthly") == at(2027, 2, 28)


def test_monthly_31st_in_leap_year_gives_29th():                  # BB-08 boundary
    assert next_occurrence(at(2028, 1, 31), "monthly") == at(2028, 2, 29)


def test_monthly_keeps_original_day_after_short_month():          # no drift: 31 Jan → 28 Feb → 31 Mar
    assert next_occurrence(at(2027, 1, 31), "monthly", after=at(2027, 2, 28)) == at(2027, 3, 31)


def test_december_rolls_over_to_next_year():                      # BB-09 boundary
    assert next_occurrence(at(2026, 12, 15), "monthly") == at(2027, 1, 15)


def test_daily_keeps_local_time_across_dst_change():              # BB-10 boundary (clocks go back 25 Oct 2026)
    nxt = next_occurrence(at(2026, 10, 24), "daily")
    assert (nxt.hour, nxt.minute) == (9, 0)
    assert nxt.utcoffset() == timedelta(hours=1)


def test_catches_up_after_jarvis_was_off():                       # BB-11: first occurrence strictly after `after`
    assert next_occurrence(at(2026, 11, 1), "daily", after=at(2026, 11, 5, 9, 30)) == at(2026, 11, 6)


@pytest.mark.parametrize("bad", ["yearly", "", "Daily!"])
def test_unknown_repeat_rejected(bad):                            # BB-12 invalid class
    with pytest.raises(ValueError, match="repeat"):
        next_occurrence(at(2026, 11, 5), bad)


# ---------------------------------------------------------------- inside the tasks skill
@pytest.fixture
def tasks(db):
    return TaskSkill(db, MAD)


def test_repeating_reminder_reschedules_instead_of_finishing(tasks):
    now = at(2026, 11, 5, 8)
    tasks.run("add_task", {"text": "Gym", "remind_at": "2026-11-05T09:00:00", "repeat": "weekdays"}, now)
    assert [r["text"] for r in tasks.due_reminders(at(2026, 11, 5, 9, 1))] == ["Gym"]
    row = tasks.open_tasks()[0]
    assert row["repeat"] == "weekdays" and row["reminded"] == 0
    assert datetime.fromisoformat(row["remind_at"]) == at(2026, 11, 6)


def test_completing_a_repeating_task_moves_to_next_time(tasks):
    now = at(2026, 11, 5, 8)
    tasks.run("add_task", {"text": "Water plants", "remind_at": "2026-11-05T09:00:00", "repeat": "daily"}, now)
    out = tasks.run("complete_task", {"task_id": 1}, at(2026, 11, 5, 10))
    assert "next" in out.lower()
    assert tasks.open_tasks()[0]["done"] == 0


def test_repeat_without_time_rejected(tasks):
    with pytest.raises(ValueError, match="time"):
        tasks.run("add_task", {"text": "Gym", "repeat": "daily"}, at(2026, 11, 5))


def test_completing_before_reminder_time_skips_that_occurrence(tasks):
    """Regression test for DEF-02: done at 08:00 for an 18:00 routine → next is tomorrow 18:00, not today."""
    tasks.run("add_task", {"text": "Gym", "remind_at": "2026-11-05T18:00:00", "repeat": "daily"}, at(2026, 11, 5, 7))
    tasks.run("complete_task", {"task_id": 1}, at(2026, 11, 5, 8))
    assert datetime.fromisoformat(tasks.open_tasks()[0]["remind_at"]) == at(2026, 11, 6, 18)


def test_ticking_a_repeating_task_in_the_panel_keeps_it_open(settings, db):
    from conftest import FakeClient
    from fastapi.testclient import TestClient
    from jarvis.server import create_app

    c = TestClient(create_app(settings, db, client=FakeClient()))
    TaskSkill(db, MAD).run("add_task", {"text": "Stretch", "remind_at": "2030-01-01T07:00:00", "repeat": "daily"},
                           at(2026, 11, 5))
    c.patch("/api/tasks/1", json={"done": True})
    row = c.get("/api/tasks").json()[0]
    assert row["done"] == 0 and row["remind_at"] == "2030-01-02T06:00:00+00:00"


# ---------------------------------------------------------------- basis paths of next_occurrence (Brick 7 §5)
def test_returns_start_when_it_is_already_after_the_given_time():   # P2: loop condition false at once
    assert next_occurrence(at(2026, 11, 5), "daily", after=at(2026, 11, 4)) == at(2026, 11, 5)


def test_catch_up_loop_stops_at_safety_limit(monkeypatch):           # P8: step limit reached
    import jarvis.skills.tasks as tasks_module

    monkeypatch.setattr(tasks_module, "MAX_STEPS", 3)
    assert next_occurrence(at(2026, 11, 5), "daily", after=at(2030, 1, 1)) == at(2026, 11, 8)


def test_weekday_routine_created_on_saturday_starts_monday(tasks):
    """Regression test for DEF-06: a weekdays routine whose first time is on a weekend must not fire that weekend."""
    tasks.run("add_task", {"text": "Gym", "remind_at": "2026-12-05T18:00:00", "repeat": "weekdays"}, at(2026, 12, 5, 11))
    assert datetime.fromisoformat(tasks.open_tasks()[0]["remind_at"]) == at(2026, 12, 7, 18)
