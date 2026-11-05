"""Web server: serves the chat page and a small JSON API."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .brain import Brain
from .config import Settings
from .skills import build_skills
from .storage import Storage

STATIC = Path(__file__).parent / "static"


class ChatIn(BaseModel):
    message: str


def create_app(
    settings: Settings | None = None, db: Storage | None = None, client: Any = None, embedder: Any = None
) -> FastAPI:
    settings = settings or Settings.load()
    db = db or Storage(settings.db_path)
    skills = build_skills(db, settings, embedder)
    app = FastAPI(title="Jarvis")
    app.state.db = db
    app.state.skills = {s.name: s for s in skills}
    app.state.settings = settings
    app.state.brain = None
    app.state.client = client

    def brain() -> Brain:
        if app.state.brain is None:
            try:
                app.state.brain = Brain(settings, db, skills, client=app.state.client)
            except RuntimeError as exc:
                raise HTTPException(status_code=500, detail=str(exc)) from exc
        return app.state.brain

    app.state.get_brain = brain

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(STATIC / "index.html")

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "ok": True,
            "model": settings.model,
            "has_key": bool(settings.api_key),
            "skills": [s.name for s in skills],
        }

    @app.get("/api/history")
    def history() -> list[dict[str, Any]]:
        return db.recent_messages(50)

    @app.delete("/api/history")
    def clear_history() -> dict[str, bool]:
        db.clear_messages()
        return {"ok": True}

    @app.post("/api/chat")
    def chat(body: ChatIn) -> dict[str, Any]:
        text = body.message.strip()
        if not text:
            raise HTTPException(status_code=400, detail="Empty message")
        try:
            return brain().reply(text)
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=502, detail=f"Claude API error: {exc}") from exc

    for skill in skills:
        router = skill.router()
        if router is not None:
            app.include_router(router)

    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app
