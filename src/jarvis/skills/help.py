from __future__ import annotations

from ..core import Jarvis, Skill


class HelpSkill(Skill):
    name = "help"
    help_text = "help — show what I can do"

    def __init__(self, jarvis: Jarvis) -> None:
        self.jarvis = jarvis

    def can_handle(self, message: str) -> bool:
        return message.lower() in {"help", "?", "what can you do"}

    def handle(self, message: str) -> str:
        lines = [s.help_text for s in self.jarvis.skills if s.help_text]
        return "Here's what I can do:\n  " + "\n  ".join(lines)
