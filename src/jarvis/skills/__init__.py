"""The list of skills Jarvis has. Add a new one here and it's live."""
from __future__ import annotations

from ..storage import Storage
from .base import Skill
from .notes import MemorySkill, NoteSkill
from .tasks import TaskSkill


def build_skills(db: Storage) -> list[Skill]:
    return [TaskSkill(db), NoteSkill(db), MemorySkill(db)]


__all__ = ["Skill", "build_skills"]
