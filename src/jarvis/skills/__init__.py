"""The list of skills Jarvis has. Add a new one here and it's live."""
from __future__ import annotations

from ..storage import Storage
from .base import Skill


def build_skills(db: Storage) -> list[Skill]:
    return []


__all__ = ["Skill", "build_skills"]
