"""What a skill is. Adding a feature to Jarvis = writing one Skill subclass."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from ..storage import Storage


class Skill:
    """A group of tools Claude can call, plus the tables they need.

    - ``schema``: SQL run once at start-up to create the skill's tables.
    - ``tools``:  tool definitions in the Claude API format (name, description, input_schema).
    - ``run``:    executes one tool call and returns a short text result for Claude.
    - ``context``: optional text added to the system prompt on every turn.
    """

    name: str = "skill"
    schema: str = ""
    tools: list[dict[str, Any]] = []

    def __init__(self, db: Storage) -> None:
        self.db = db
        if self.schema:
            db.apply_schema(self.schema)

    def run(self, tool: str, args: dict[str, Any], now: datetime) -> str:  # pragma: no cover
        raise NotImplementedError

    def context(self, now: datetime) -> str | None:
        return None

    def router(self) -> Any:
        """Optional FastAPI APIRouter with the skill's own endpoints (for the side panel)."""
        return None


def parse_local(value: str, now: datetime) -> datetime:
    """Turn an ISO datetime from Claude into an aware datetime in the user's timezone."""
    dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=now.tzinfo)
    return dt.astimezone(now.tzinfo)
