"""The brain: sends the conversation to Claude, runs the tools Claude asks for, returns the answer."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Protocol

from .config import Settings
from .skills.base import Skill
from .storage import Storage

MAX_TOOL_ROUNDS = 8
HISTORY_TURNS = 20

SYSTEM_PROMPT = """You are Jarvis, a personal assistant for {user_name}.
You are helpful, brief and direct, like a capable assistant who knows the user well.
Answer in the language the user writes in.

Current local date and time: {now} ({tz}).

Use your tools whenever the user asks you to do something they cover — never pretend
you did something without calling the tool. When a tool needs a date or time, convert
what the user said ("tomorrow at 9", "in 20 minutes") into an exact ISO 8601 local
datetime based on the current time above. After using a tool, confirm in one short sentence.
"""


def normalise(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The API wants the conversation to start with the user and alternate roles.
    Merge back-to-back messages from the same side (e.g. after a failed request)."""
    out: list[dict[str, Any]] = []
    for m in messages:
        if not out and m["role"] != "user":
            continue
        if out and out[-1]["role"] == m["role"]:
            out[-1] = {"role": m["role"], "content": out[-1]["content"] + "\n\n" + m["content"]}
        else:
            out.append(dict(m))
    return out


def to_param(block: Any) -> dict[str, Any] | None:
    """Turn a response block back into the exact shape the API accepts as input.
    The SDK's model_dump() adds extra fields (e.g. caller=None) that the API rejects (DEF-05)."""
    if block.type == "text":
        return {"type": "text", "text": block.text}
    if block.type == "tool_use":
        return {"type": "tool_use", "id": block.id, "name": block.name, "input": block.input or {}}
    return None


class LLMClient(Protocol):
    """The part of anthropic.Anthropic we use — lets tests plug in a fake."""

    @property
    def messages(self) -> Any: ...


class Brain:
    def __init__(self, settings: Settings, db: Storage, skills: list[Skill], client: LLMClient | None = None) -> None:
        self.settings = settings
        self.db = db
        self.skills = skills
        self._tool_owner = {t["name"]: s for s in skills for t in s.tools}
        if client is None:
            import anthropic

            if not settings.api_key:
                raise RuntimeError(
                    "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key."
                )
            client = anthropic.Anthropic(api_key=settings.api_key)
        self.client = client

    # ------------------------------------------------------------------
    def now(self) -> datetime:
        return datetime.now(self.settings.timezone)

    def system_prompt(self, now: datetime) -> str:
        parts = [
            SYSTEM_PROMPT.format(
                user_name=self.settings.user_name,
                now=now.strftime("%A %d %B %Y, %H:%M"),
                tz=self.settings.timezone.key,
            )
        ]
        for skill in self.skills:
            extra = skill.context(now)
            if extra:
                parts.append(extra)
        return "\n\n".join(parts)

    def tools(self) -> list[dict[str, Any]]:
        return [t for s in self.skills for t in s.tools]

    # ------------------------------------------------------------------
    def reply(self, user_text: str) -> dict[str, Any]:
        """Handle one user message. Returns the answer and the tools that were used."""
        now = self.now()
        history = [{"role": m["role"], "content": m["text"]} for m in self.db.recent_messages(HISTORY_TURNS)]
        messages = normalise(history + [{"role": "user", "content": user_text}])
        self.db.add_message("user", user_text)

        actions: list[dict[str, Any]] = []
        answer = ""
        for _ in range(MAX_TOOL_ROUNDS):
            kwargs: dict[str, Any] = dict(
                model=self.settings.model,
                max_tokens=1024,
                system=self.system_prompt(now),
                messages=messages,
            )
            if self.tools():
                kwargs["tools"] = self.tools()
            response = self.client.messages.create(**kwargs)

            text_parts = [b.text for b in response.content if b.type == "text"]
            tool_calls = [b for b in response.content if b.type == "tool_use"]
            if text_parts:
                answer = "\n".join(text_parts).strip()

            if response.stop_reason != "tool_use" or not tool_calls:
                break

            messages.append({"role": "assistant", "content": [to_param(b) for b in response.content if to_param(b)]})
            results = []
            for call in tool_calls:
                output = self.run_tool(call.name, call.input or {}, now)
                actions.append({"tool": call.name, "input": call.input, "result": output})
                results.append({"type": "tool_result", "tool_use_id": call.id, "content": output})
            messages.append({"role": "user", "content": results})
        else:
            answer = answer or "I got stuck doing that — could you rephrase it?"

        answer = answer or "Done."
        self.db.add_message("assistant", answer)
        return {"reply": answer, "actions": actions}

    def run_tool(self, name: str, args: dict[str, Any], now: datetime) -> str:
        skill = self._tool_owner.get(name)
        if skill is None:
            return f"Error: unknown tool {name}"
        try:
            return skill.run(name, args, now)
        except Exception as exc:  # report the error to Claude instead of crashing the chat
            return f"Error: {exc}"
