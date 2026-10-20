"""Core: routes a user's message to the first skill that can handle it."""
from __future__ import annotations

from abc import ABC, abstractmethod


class Skill(ABC):
    """One ability of Jarvis. Subclass this to add a feature."""

    name: str = "skill"
    help_text: str = ""

    @abstractmethod
    def can_handle(self, message: str) -> bool: ...

    @abstractmethod
    def handle(self, message: str) -> str: ...


class Jarvis:
    def __init__(self, skills: list[Skill] | None = None) -> None:
        self.skills: list[Skill] = list(skills or [])

    def register(self, skill: Skill) -> None:
        self.skills.append(skill)

    def respond(self, message: str) -> str:
        message = message.strip()
        if not message:
            return "Say something and I'll try to help. Type 'help' to see what I can do."
        for skill in self.skills:
            if skill.can_handle(message):
                return skill.handle(message)
        return "I don't know how to do that yet. Type 'help' to see what I can do."
