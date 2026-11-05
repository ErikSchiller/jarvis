"""Shared test helpers: a fake Claude client so tests never call the real API."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from jarvis.config import Settings
from jarvis.storage import Storage


@dataclass
class Block:
    type: str
    text: str = ""
    id: str = ""
    name: str = ""
    input: dict[str, Any] = field(default_factory=dict)

    def model_dump(self) -> dict[str, Any]:
        if self.type == "text":
            return {"type": "text", "text": self.text}
        return {"type": "tool_use", "id": self.id, "name": self.name, "input": self.input}


@dataclass
class Response:
    content: list[Block]
    stop_reason: str


def text(t: str) -> Response:
    return Response([Block("text", text=t)], "end_turn")


def tool(name: str, args: dict[str, Any], say: str = "", call_id: str = "t1") -> Response:
    blocks = [Block("text", text=say)] if say else []
    blocks.append(Block("tool_use", id=call_id, name=name, input=args))
    return Response(blocks, "tool_use")


class FakeMessages:
    def __init__(self, script: list[Response]) -> None:
        self.script = list(script)
        self.calls: list[dict[str, Any]] = []

    def create(self, **kwargs: Any) -> Response:
        self.calls.append(kwargs)
        return self.script.pop(0)


class FakeClient:
    def __init__(self, *script: Response) -> None:
        self.messages = FakeMessages(list(script))


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        api_key="test", model="claude-test", db_path=tmp_path / "j.db",
        timezone=ZoneInfo("Europe/Madrid"), user_name="Erik", host="127.0.0.1", port=8000,
        embed_model=None,  # never download a model in tests
    )


@pytest.fixture
def db():
    storage = Storage(":memory:")
    yield storage
    storage.conn.close()
