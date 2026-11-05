"""Settings, read from environment variables (or a .env file in the project root)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from zoneinfo import ZoneInfo


def _load_dotenv(path: Path) -> None:
    """Tiny .env loader so we don't need an extra dependency."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


# Small multilingual model (English + Spanish + 48 more), ~220 MB, runs on CPU.
DEFAULT_EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


@dataclass(frozen=True)
class Settings:
    api_key: str | None
    model: str
    db_path: Path
    timezone: ZoneInfo
    user_name: str
    host: str
    port: int
    embed_model: str | None = DEFAULT_EMBED_MODEL  # None = keyword search only

    @classmethod
    def load(cls) -> "Settings":
        _load_dotenv(Path.cwd() / ".env")
        return cls(
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            model=os.getenv("JARVIS_MODEL", "claude-sonnet-5-5"),
            db_path=Path(os.getenv("JARVIS_DB", Path.home() / ".jarvis" / "jarvis.db")),
            timezone=ZoneInfo(os.getenv("JARVIS_TIMEZONE", "Europe/Madrid")),
            user_name=os.getenv("JARVIS_USER_NAME", "there"),
            host=os.getenv("JARVIS_HOST", "127.0.0.1"),
            port=int(os.getenv("JARVIS_PORT", "8000")),
            embed_model=None
            if os.getenv("JARVIS_EMBEDDINGS", "on").lower() in {"off", "0", "false", "no"}
            else os.getenv("JARVIS_EMBED_MODEL", DEFAULT_EMBED_MODEL),
        )
