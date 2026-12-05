"""Tasks & reminders skill."""
from __future__ import annotations

import calendar
from datetime import datetime, timedelta, timezone, tzinfo
from typing import Any
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..storage import Storage, utcnow
from .base import Skill, parse_local

_ID = {"type": "integer", "description": "The task id, as shown in the task list."}
_WHEN = {
    "type": "string",
    "description": "Exact local date-time in ISO 8601, e.g. 2026-10-21T09:00:00. Work it out from the current time.",
}


REPEATS = ("daily", "weekdays", "weekly", "monthly")
SATURDAY = 5          # datetime.weekday(): Monday = 0 … Sunday = 6
MAX_STEPS = 50_000    # safety stop for the catch-up loop (~137 years of daily steps)


def add_months(at: datetime, months: int) -> datetime:
    """Same day `months` later, clamped to the last day of shorter months (31 Jan + 1 → 28/29 Feb)."""
    index = at.month - 1 + months
    year, month = at.year + index // 12, index % 12 + 1
    day = min(at.day, calendar.monthrange(year, month)[1])
    return at.replace(year=year, month=month, day=day)


def next_occurrence(at: datetime, repeat: str, after: datetime | None = None) -> datetime:
    """First time strictly after `after` (default: `at`) at which a reminder repeating from `at` fires.

    Steps are done in local wall-clock time, so "every day at 9:00" stays at 9:00 across daylight-saving
    changes. Monthly reminders are counted from the original date, so the 31st doesn't drift to the 28th.
    """
    if repeat not in REPEATS:
        raise ValueError(f"unknown repeat '{repeat}' (use one of: {', '.join(REPEATS)})")
    after = at if after is None else after
    nxt, step = at, 0
    while nxt <= after and step < MAX_STEPS:
        step += 1
        if repeat == "monthly":
            nxt = add_months(at, step)
        elif repeat == "weekly":
            nxt = nxt + timedelta(weeks=1)
        else:
            nxt = nxt + timedelta(days=1)
            while repeat == "weekdays" and nxt.weekday() >= SATURDAY:
                nxt = nxt + timedelta(days=1)
    return nxt


class TaskPatch(BaseModel):
    done: bool


class TaskSkill(Skill):
    name = "tasks"
    schema = """
    CREATE TABLE IF NOT EXISTS tasks (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        text       TEXT NOT NULL,
        done       INTEGER NOT NULL DEFAULT 0,
        remind_at  TEXT,               -- UTC ISO 8601, NULL = no reminder
        reminded   INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL,
        done_at    TEXT
    );
    """
    tools = [
        {
            "name": "add_task",
            "description": "Add a task to the user's list. Use remind_at when they want to be reminded at a time "
            "('remind me to…', 'tomorrow at 9…').",
            "input_schema": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Short task description."},
                    "remind_at": _WHEN,
                    "repeat": {"type": "string", "enum": ["daily", "weekdays", "weekly", "monthly"],
                               "description": "Repeat the reminder ('every day', 'every Monday', …). Needs remind_at."},
                },
                "required": ["text"],
            },
        },
        {
            "name": "list_tasks",
            "description": "List the user's tasks with ids, status and reminder times.",
            "input_schema": {
                "type": "object",
                "properties": {"include_done": {"type": "boolean", "description": "Also show finished tasks."}},
            },
        },
        {
            "name": "complete_task",
            "description": "Mark a task as done.",
            "input_schema": {"type": "object", "properties": {"task_id": _ID}, "required": ["task_id"]},
        },
        {
            "name": "delete_task",
            "description": "Delete a task permanently.",
            "input_schema": {"type": "object", "properties": {"task_id": _ID}, "required": ["task_id"]},
        },
        {
            "name": "set_reminder",
            "description": "Set, change or remove (remind_at = null) the reminder of an existing task.",
            "input_schema": {
                "type": "object",
                "properties": {"task_id": _ID, "remind_at": {**_WHEN, "type": ["string", "null"]}},
                "required": ["task_id", "remind_at"],
            },
        },
    ]

    def __init__(self, db: Storage, tz: tzinfo = ZoneInfo("Europe/Madrid"), user_name: str = "") -> None:
        super().__init__(db)
        self.tz = tz
        self.user_name = user_name
        db.add_column("tasks", "repeat", "TEXT")

    # ---- helpers -----------------------------------------------------
    def _get(self, task_id: int) -> dict[str, Any]:
        rows = self.db.query("SELECT * FROM tasks WHERE id = ?", (int(task_id),))
        if not rows:
            raise ValueError(f"there is no task {task_id}")
        return rows[0]

    @staticmethod
    def _to_utc(value: str | None, now: datetime) -> str | None:
        if not value:
            return None
        return parse_local(value, now).astimezone(timezone.utc).isoformat(timespec="seconds")

    @staticmethod
    def _local(utc_iso: str | None, now: datetime) -> str:
        if not utc_iso:
            return ""
        return datetime.fromisoformat(utc_iso).astimezone(now.tzinfo).strftime("%a %d %b %H:%M")

    def _line(self, t: dict[str, Any], now: datetime) -> str:
        mark = "x" if t["done"] else " "
        when = f" — reminder {self._local(t['remind_at'], now)}" if t["remind_at"] and not t["done"] else ""
        when += f" (repeats {t['repeat']})" if t.get("repeat") and not t["done"] else ""
        return f"[{mark}] #{t['id']} {t['text']}{when}"

    def open_tasks(self) -> list[dict[str, Any]]:
        return self.db.query(
            "SELECT * FROM tasks WHERE done = 0 ORDER BY remind_at IS NULL, remind_at, id"
        )

    def _reschedule(self, task: dict[str, Any], now: datetime) -> str:
        """Move a repeating task to its next reminder time; returns the new time (UTC ISO)."""
        current = datetime.fromisoformat(task["remind_at"]).astimezone(self.tz)
        # max(): ticking a routine *before* its time must skip that occurrence too (defect DEF-02)
        nxt = next_occurrence(current, task["repeat"], max(now, current))
        nxt = nxt.astimezone(timezone.utc).isoformat(timespec="seconds")
        self.db.execute("UPDATE tasks SET remind_at = ?, reminded = 0 WHERE id = ?", (nxt, task["id"]))
        return nxt

    # ---- tools -------------------------------------------------------
    def run(self, tool: str, args: dict[str, Any], now: datetime) -> str:
        if tool == "add_task":
            text = (args.get("text") or "").strip()
            if not text:
                raise ValueError("task text is empty")
            remind = self._to_utc(args.get("remind_at"), now)
            if remind and datetime.fromisoformat(remind) < now:
                raise ValueError("that reminder time is in the past")
            repeat = args.get("repeat") or None
            if repeat and not remind:
                raise ValueError("a repeating reminder needs a time")
            if repeat and repeat not in REPEATS:
                raise ValueError(f"unknown repeat '{repeat}'")
            if repeat == "weekdays":
                first = datetime.fromisoformat(remind).astimezone(self.tz)
                if first.weekday() >= SATURDAY:   # first time on a weekend → Monday (DEF-06)
                    remind = next_occurrence(first, "weekdays").astimezone(timezone.utc).isoformat(timespec="seconds")
            cur = self.db.execute(
                "INSERT INTO tasks (text, remind_at, repeat, created_at) VALUES (?, ?, ?, ?)",
                (text, remind, repeat, utcnow()),
            )
            extra = f", reminder {self._local(remind, now)}" if remind else ""
            return f"Added task #{cur.lastrowid}: {text}{extra}"

        if tool == "list_tasks":
            sql = "SELECT * FROM tasks ORDER BY done, id" if args.get("include_done") else None
            rows = self.db.query(sql) if sql else self.open_tasks()
            return "\n".join(self._line(t, now) for t in rows) or "No tasks."

        if tool == "complete_task":
            t = self._get(args["task_id"])
            if t["repeat"] and t["remind_at"]:
                nxt = self._reschedule(t, now)
                return f"Done for now: #{t['id']} {t['text']} — next {self._local(nxt, now)}"
            self.db.execute("UPDATE tasks SET done = 1, done_at = ? WHERE id = ?", (utcnow(), t["id"]))
            return f"Done: #{t['id']} {t['text']}"

        if tool == "delete_task":
            t = self._get(args["task_id"])
            self.db.execute("DELETE FROM tasks WHERE id = ?", (t["id"],))
            return f"Deleted #{t['id']} {t['text']}"

        if tool == "set_reminder":
            t = self._get(args["task_id"])
            remind = self._to_utc(args.get("remind_at"), now)
            self.db.execute("UPDATE tasks SET remind_at = ?, reminded = 0 WHERE id = ?", (remind, t["id"]))
            return f"Reminder for #{t['id']} " + (f"set to {self._local(remind, now)}" if remind else "removed")

        raise ValueError(f"unknown tool {tool}")

    def context(self, now: datetime) -> str | None:
        rows = self.open_tasks()
        if not rows:
            return "The user has no open tasks."
        shown = "\n".join(self._line(t, now) for t in rows[:15])
        more = f"\n(+{len(rows) - 15} more)" if len(rows) > 15 else ""
        return f"Open tasks:\n{shown}{more}"

    # ---- reminders ---------------------------------------------------
    def due_reminders(self, now: datetime) -> list[dict[str, Any]]:
        """Reminders whose time has come; each is returned once."""
        now_utc = now.astimezone(timezone.utc).isoformat(timespec="seconds")
        rows = self.db.query(
            "SELECT * FROM tasks WHERE done = 0 AND reminded = 0 AND remind_at IS NOT NULL AND remind_at <= ?",
            (now_utc,),
        )
        for r in rows:
            if r["repeat"]:
                self._reschedule(r, now)
            else:
                self.db.execute("UPDATE tasks SET reminded = 1 WHERE id = ?", (r["id"],))
        return rows

    # ---- daily briefing ----------------------------------------------
    def briefing(self, now: datetime) -> str:
        """A short plan for the day: reminders still to come today, overdue ones, and what else is open."""
        now = now.astimezone(self.tz)
        end_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        today, overdue, other = [], [], 0
        for t in self.open_tasks():
            when = datetime.fromisoformat(t["remind_at"]).astimezone(self.tz) if t["remind_at"] else None
            if when is not None and t["repeat"] and when < now:
                when = next_occurrence(when, t["repeat"], now)   # missed routine → its next time (DEF-04)
            if when is None or when >= end_of_day:
                other += 1
            elif when >= now:
                today.append((when, t))
            else:
                overdue.append((when, t))

        part = "morning" if now.hour < 12 else "afternoon" if now.hour < 19 else "evening"
        name = f", {self.user_name}" if self.user_name and self.user_name != "there" else ""
        lines = [f"Good {part}{name}. Here's your {now:%A} {now.day} {now:%B}:"]  # %-d isn't portable to Windows
        if today:
            lines.append("**Today**")
            for when, t in sorted(today, key=lambda x: x[0]):
                rep = f" (repeats {t['repeat']})" if t["repeat"] else ""
                lines.append(f"- {when:%H:%M} {t['text']}{rep}")
        if overdue:
            lines.append("**Overdue**")
            lines += [f"- {t['text']} (was {when:%a %d %b %H:%M})" for when, t in sorted(overdue, key=lambda x: x[0])]
        if other:
            lines.append(f"Also on your list: {other} more task{'s' if other != 1 else ''} with no reminder today.")
        if not (today or overdue or other):
            lines.append("Nothing on your list today — a clean slate.")
        return "\n".join(lines)

    # ---- web ---------------------------------------------------------
    def router(self) -> APIRouter:
        r = APIRouter(prefix="/api")
        skill = self

        @r.get("/tasks")
        def list_tasks() -> list[dict[str, Any]]:
            return self.db.query("SELECT * FROM tasks ORDER BY done, remind_at IS NULL, remind_at, id")

        @r.patch("/tasks/{task_id}")
        def patch(task_id: int, body: TaskPatch) -> dict[str, bool]:
            rows = self.db.query("SELECT * FROM tasks WHERE id = ?", (task_id,))
            if not rows:
                raise HTTPException(404)
            if body.done and rows[0]["repeat"] and rows[0]["remind_at"]:   # ticking a routine = done for now
                skill._reschedule(rows[0], datetime.now(skill.tz))
                return {"ok": True}
            self.db.execute(
                "UPDATE tasks SET done = ?, done_at = ? WHERE id = ?",
                (int(body.done), utcnow() if body.done else None, task_id),
            )
            return {"ok": True}

        @r.delete("/tasks/{task_id}")
        def delete(task_id: int) -> dict[str, bool]:
            self.db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return {"ok": True}

        @r.get("/briefing")
        def briefing(force: bool = False) -> dict[str, Any]:
            """Return today's briefing the first time it's asked for each day (or always with force=1)."""
            now = datetime.now(skill.tz)
            today = now.date().isoformat()
            if not force and self.db.get_state("briefing_date") == today:
                return {"text": None}
            self.db.set_state("briefing_date", today)
            return {"text": skill.briefing(now)}

        @r.get("/reminders/due")
        def due() -> list[dict[str, Any]]:
            return skill.due_reminders(datetime.now(timezone.utc))

        return r
