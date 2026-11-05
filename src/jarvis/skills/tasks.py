"""Tasks & reminders skill."""
from __future__ import annotations

import calendar
from datetime import datetime, timedelta, timezone, tzinfo
from typing import Any
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..storage import utcnow
from .base import Skill, parse_local

_ID = {"type": "integer", "description": "The task id, as shown in the task list."}
_WHEN = {
    "type": "string",
    "description": "Exact local date-time in ISO 8601, e.g. 2026-10-21T09:00:00. Work it out from the current time.",
}


def next_occurrence(at, repeat, after=None):
    if repeat not in ("daily", "weekdays", "weekly", "monthly"):
        raise ValueError(f"unknown repeat '{repeat}'")
    if after is None:
        after = at
    if repeat == "monthly":
        k = 1
        while True:
            m = at.month - 1 + k
            y = at.year + m // 12
            m = m % 12 + 1
            d = min(at.day, calendar.monthrange(y, m)[1])
            nxt = at.replace(year=y, month=m, day=d)
            if nxt > after:
                return nxt
            k += 1
    nxt = at
    while nxt <= after:
        if repeat == "daily":
            nxt = nxt + timedelta(days=1)
        elif repeat == "weekly":
            nxt = nxt + timedelta(days=7)
        else:
            nxt = nxt + timedelta(days=1)
            while nxt.weekday() >= 5:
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

    def __init__(self, db, tz: tzinfo = ZoneInfo("Europe/Madrid")) -> None:
        super().__init__(db)
        self.tz = tz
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
        return f"[{mark}] #{t['id']} {t['text']}{when}"

    def open_tasks(self) -> list[dict[str, Any]]:
        return self.db.query(
            "SELECT * FROM tasks WHERE done = 0 ORDER BY remind_at IS NULL, remind_at, id"
        )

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
            if repeat:
                next_occurrence(datetime.fromisoformat(remind), repeat)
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
                nxt = next_occurrence(datetime.fromisoformat(t["remind_at"]).astimezone(self.tz), t["repeat"], now)
                nxt_utc = nxt.astimezone(timezone.utc).isoformat(timespec="seconds")
                self.db.execute("UPDATE tasks SET remind_at = ?, reminded = 0 WHERE id = ?", (nxt_utc, t["id"]))
                return f"Done for now: #{t['id']} {t['text']} — next {self._local(nxt_utc, now)}"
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
                nxt = next_occurrence(datetime.fromisoformat(r["remind_at"]).astimezone(self.tz), r["repeat"], now)
                nxt_utc = nxt.astimezone(timezone.utc).isoformat(timespec="seconds")
                self.db.execute("UPDATE tasks SET remind_at = ?, reminded = 0 WHERE id = ?", (nxt_utc, r["id"]))
            else:
                self.db.execute("UPDATE tasks SET reminded = 1 WHERE id = ?", (r["id"],))
        return rows

    # ---- web ---------------------------------------------------------
    def router(self) -> APIRouter:
        r = APIRouter(prefix="/api")
        skill = self

        @r.get("/tasks")
        def list_tasks() -> list[dict[str, Any]]:
            return self.db.query("SELECT * FROM tasks ORDER BY done, remind_at IS NULL, remind_at, id")

        @r.patch("/tasks/{task_id}")
        def patch(task_id: int, body: TaskPatch) -> dict[str, bool]:
            if not self.db.query("SELECT id FROM tasks WHERE id = ?", (task_id,)):
                raise HTTPException(404)
            self.db.execute(
                "UPDATE tasks SET done = ?, done_at = ? WHERE id = ?",
                (int(body.done), utcnow() if body.done else None, task_id),
            )
            return {"ok": True}

        @r.delete("/tasks/{task_id}")
        def delete(task_id: int) -> dict[str, bool]:
            self.db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return {"ok": True}

        @r.get("/reminders/due")
        def due() -> list[dict[str, Any]]:
            return skill.due_reminders(datetime.now(timezone.utc))

        return r
