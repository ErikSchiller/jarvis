"""The list of skills Jarvis has. Add a new one here and it's live."""
from __future__ import annotations

from ..config import Settings
from ..storage import Storage
from .base import Skill
from .documents import DocumentSkill
from .notes import MemorySkill, NoteSkill
from .tasks import TaskSkill


def make_embedder(settings: Settings | None):
    """The local embedding model for document search, or None for keyword-only search."""
    if settings is None or not settings.embed_model:
        return None
    from ..rag import LocalEmbedder

    return LocalEmbedder(settings.embed_model, cache_dir=str(settings.db_path.parent / "models"))


def build_skills(db: Storage, settings: Settings | None = None, embedder=None) -> list[Skill]:
    return [
        TaskSkill(db, settings.timezone, settings.user_name) if settings else TaskSkill(db),
        NoteSkill(db),
        MemorySkill(db),
        DocumentSkill(db, embedder if embedder is not None else make_embedder(settings)),
    ]


__all__ = ["Skill", "build_skills"]
