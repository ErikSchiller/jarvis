"""Start Jarvis: python -m jarvis  →  opens http://127.0.0.1:8000 in your browser."""
from __future__ import annotations

import os
import threading
import webbrowser

import uvicorn

from .config import Settings
from .server import create_app


def main() -> None:
    settings = Settings.load()
    url = f"http://{settings.host}:{settings.port}"
    if not settings.api_key:
        print("Warning: no Claude API key yet - run install-windows.bat (or python -m jarvis.setup_wizard).")
    print(f"Jarvis is running at {url}  (press Ctrl+C to stop)")
    if os.getenv("JARVIS_OPEN_BROWSER", "on").lower() not in {"off", "0", "false", "no"}:
        threading.Timer(1.5, lambda: webbrowser.open(url)).start()
    uvicorn.run(create_app(settings), host=settings.host, port=settings.port, log_level="warning")


if __name__ == "__main__":
    main()
