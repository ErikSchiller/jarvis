"""Task skill: add, list and complete tasks, saved to a JSON file."""
from __future__ import annotations

import json
import re
from pathlib import Path

from ..core import Skill

DEFAULT_PATH = Path.home() / ".jarvis" / "tasks.json"


class TaskSkill(Skill):
    name = "tasks"
    help_text = (
        "add task <text> — save a task\n"
        "  list tasks — see open tasks\n"
        "  done <number> — mark a task as done"
    )

    _ADD = re.compile(r"^(?:add|new)\s+task\s+(.+)$", re.I)
    _LIST = re.compile(r"^(?:list|show)\s+tasks?$", re.I)
    _DONE = re.compile(r"^(?:done|complete)\s+(\d+)$", re.I)

    def __init__(self, path: Path = DEFAULT_PATH) -> None:
        self.path = Path(path)

    # storage
    def _load(self) -> list[dict]:
        if not self.path.exists():
            return []
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _save(self, tasks: list[dict]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(tasks, indent=2), encoding="utf-8")

    # skill
    def can_handle(self, message: str) -> bool:
        return any(p.match(message) for p in (self._ADD, self._LIST, self._DONE))

    def handle(self, message: str) -> str:
        tasks = self._load()

        if m := self._ADD.match(message):
            tasks.append({"text": m.group(1).strip(), "done": False})
            self._save(tasks)
            return f"Added task {len(tasks)}: {m.group(1).strip()}"

        if self._LIST.match(message):
            open_tasks = [(i, t) for i, t in enumerate(tasks, 1) if not t["done"]]
            if not open_tasks:
                return "No open tasks. Nice."
            return "\n".join(f"{i}. {t['text']}" for i, t in open_tasks)

        if m := self._DONE.match(message):
            n = int(m.group(1))
            if not 1 <= n <= len(tasks):
                return f"There's no task {n}."
            tasks[n - 1]["done"] = True
            self._save(tasks)
            return f"Done: {tasks[n - 1]['text']}"

        return "Something went wrong with that task command."
