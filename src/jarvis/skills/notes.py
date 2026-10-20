"""Notes skill (things the user wants saved) and Memory skill (facts Jarvis keeps in mind)."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter

from ..storage import utcnow
from .base import Skill

_ID = {"type": "integer"}


class NoteSkill(Skill):
    name = "notes"
    schema = """
    CREATE TABLE IF NOT EXISTS notes (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        title      TEXT NOT NULL,
        body       TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    """
    tools = [
        {
            "name": "save_note",
            "description": "Save a note the user wants to keep (ideas, lists, info to look up later). "
            "Give it a short title.",
            "input_schema": {
                "type": "object",
                "properties": {"title": {"type": "string"}, "body": {"type": "string"}},
                "required": ["title", "body"],
            },
        },
        {
            "name": "append_to_note",
            "description": "Add text to the end of an existing note.",
            "input_schema": {
                "type": "object",
                "properties": {"note_id": _ID, "text": {"type": "string"}},
                "required": ["note_id", "text"],
            },
        },
        {
            "name": "search_notes",
            "description": "Find notes whose title or text contains the words. Empty query lists the latest notes.",
            "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}},
        },
        {
            "name": "read_note",
            "description": "Read a full note.",
            "input_schema": {"type": "object", "properties": {"note_id": _ID}, "required": ["note_id"]},
        },
        {
            "name": "delete_note",
            "description": "Delete a note.",
            "input_schema": {"type": "object", "properties": {"note_id": _ID}, "required": ["note_id"]},
        },
    ]

    def _get(self, note_id: int) -> dict[str, Any]:
        rows = self.db.query("SELECT * FROM notes WHERE id = ?", (int(note_id),))
        if not rows:
            raise ValueError(f"there is no note {note_id}")
        return rows[0]

    def run(self, tool: str, args: dict[str, Any], now: datetime) -> str:
        if tool == "save_note":
            title = (args.get("title") or "").strip() or "Untitled"
            ts = utcnow()
            cur = self.db.execute(
                "INSERT INTO notes (title, body, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (title, args.get("body", "").strip(), ts, ts),
            )
            return f"Saved note #{cur.lastrowid}: {title}"

        if tool == "append_to_note":
            n = self._get(args["note_id"])
            body = (n["body"] + "\n" + args["text"].strip()).strip()
            self.db.execute("UPDATE notes SET body = ?, updated_at = ? WHERE id = ?", (body, utcnow(), n["id"]))
            return f"Added to note #{n['id']} {n['title']}"

        if tool == "search_notes":
            words = (args.get("query") or "").split()
            sql, params = "SELECT * FROM notes", []
            if words:
                sql += " WHERE " + " AND ".join("(title LIKE ? OR body LIKE ?)" for _ in words)
                for w in words:
                    params += [f"%{w}%", f"%{w}%"]
            rows = self.db.query(sql + " ORDER BY updated_at DESC LIMIT 20", tuple(params))
            if not rows:
                return "No notes found."
            return "\n".join(f"#{r['id']} {r['title']} — {r['body'][:80]}" for r in rows)

        if tool == "read_note":
            n = self._get(args["note_id"])
            return f"#{n['id']} {n['title']}\n{n['body']}"

        if tool == "delete_note":
            n = self._get(args["note_id"])
            self.db.execute("DELETE FROM notes WHERE id = ?", (n["id"],))
            return f"Deleted note #{n['id']} {n['title']}"

        raise ValueError(f"unknown tool {tool}")

    def context(self, now: datetime) -> str | None:
        rows = self.db.query("SELECT id, title FROM notes ORDER BY updated_at DESC LIMIT 10")
        if not rows:
            return None
        return "Latest notes (use read_note for content):\n" + "\n".join(f"#{r['id']} {r['title']}" for r in rows)

    def router(self) -> APIRouter:
        r = APIRouter(prefix="/api")

        @r.get("/notes")
        def list_notes() -> list[dict[str, Any]]:
            return self.db.query("SELECT * FROM notes ORDER BY updated_at DESC")

        @r.delete("/notes/{note_id}")
        def delete(note_id: int) -> dict[str, bool]:
            self.db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            return {"ok": True}

        return r


class MemorySkill(Skill):
    name = "memory"
    schema = """
    CREATE TABLE IF NOT EXISTS memories (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        fact       TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    """
    tools = [
        {
            "name": "remember",
            "description": "Store a lasting fact about the user so you know it in every future conversation "
            "(preferences, people, routines, goals). Use when they say 'remember…' or share something "
            "clearly worth keeping. One fact per call, written in the third person.",
            "input_schema": {"type": "object", "properties": {"fact": {"type": "string"}}, "required": ["fact"]},
        },
        {
            "name": "forget",
            "description": "Delete a stored fact by id (when the user says it's wrong or asks you to forget it).",
            "input_schema": {"type": "object", "properties": {"memory_id": _ID}, "required": ["memory_id"]},
        },
        {
            "name": "update_memory",
            "description": "Replace a stored fact that has changed.",
            "input_schema": {
                "type": "object",
                "properties": {"memory_id": _ID, "fact": {"type": "string"}},
                "required": ["memory_id", "fact"],
            },
        },
    ]

    def _get(self, memory_id: int) -> dict[str, Any]:
        rows = self.db.query("SELECT * FROM memories WHERE id = ?", (int(memory_id),))
        if not rows:
            raise ValueError(f"there is no memory {memory_id}")
        return rows[0]

    def run(self, tool: str, args: dict[str, Any], now: datetime) -> str:
        if tool == "remember":
            fact = (args.get("fact") or "").strip()
            if not fact:
                raise ValueError("empty fact")
            if self.db.query("SELECT id FROM memories WHERE lower(fact) = lower(?)", (fact,)):
                return "Already remembered."
            cur = self.db.execute("INSERT INTO memories (fact, created_at) VALUES (?, ?)", (fact, utcnow()))
            return f"Remembered #{cur.lastrowid}: {fact}"

        if tool == "forget":
            m = self._get(args["memory_id"])
            self.db.execute("DELETE FROM memories WHERE id = ?", (m["id"],))
            return f"Forgot #{m['id']}: {m['fact']}"

        if tool == "update_memory":
            m = self._get(args["memory_id"])
            self.db.execute("UPDATE memories SET fact = ? WHERE id = ?", (args["fact"].strip(), m["id"]))
            return f"Updated #{m['id']}"

        raise ValueError(f"unknown tool {tool}")

    def context(self, now: datetime) -> str | None:
        rows = self.db.query("SELECT id, fact FROM memories ORDER BY id")
        if not rows:
            return "You don't know anything about the user yet beyond this conversation."
        return "What you know about the user (ids for forget/update_memory):\n" + "\n".join(
            f"#{r['id']} {r['fact']}" for r in rows
        )

    def router(self) -> APIRouter:
        r = APIRouter(prefix="/api")

        @r.get("/memories")
        def list_memories() -> list[dict[str, Any]]:
            return self.db.query("SELECT * FROM memories ORDER BY id DESC")

        @r.delete("/memories/{memory_id}")
        def delete(memory_id: int) -> dict[str, bool]:
            self.db.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
            return {"ok": True}

        return r
