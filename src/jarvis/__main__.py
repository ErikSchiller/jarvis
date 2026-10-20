"""Start Jarvis: python -m jarvis  →  open http://127.0.0.1:8000"""
from __future__ import annotations

import uvicorn

from .config import Settings
from .server import create_app


def main() -> None:
    settings = Settings.load()
    if not settings.api_key:
        print("Warning: ANTHROPIC_API_KEY is not set — copy .env.example to .env and add your key.")
    print(f"Jarvis is running at http://{settings.host}:{settings.port}")
    uvicorn.run(create_app(settings), host=settings.host, port=settings.port, log_level="warning")


if __name__ == "__main__":
    main()
