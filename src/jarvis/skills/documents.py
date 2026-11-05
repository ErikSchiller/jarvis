"""Documents skill (RAG): upload PDFs or notes, then ask Jarvis about them and get answers with sources.

Flow: upload → extract text page by page → cut into overlapping chunks → store in SQLite
(full-text index + local embedding vectors) → on a question, Claude calls `search_documents`,
which runs keyword search and semantic search and fuses them (RRF) → Claude answers citing pages.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any

import numpy as np
from fastapi import APIRouter, File, HTTPException, UploadFile

from .. import rag
from ..storage import Storage, utcnow
from .base import Skill

FTS_SCHEMA = """
CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
    text, content='chunks', content_rowid='id', tokenize='unicode61 remove_diacritics 2'
);
CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
    INSERT INTO chunks_fts(rowid, text) VALUES (new.id, new.text);
END;
CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
    INSERT INTO chunks_fts(chunks_fts, rowid, text) VALUES ('delete', old.id, old.text);
END;
"""

CANDIDATES = 20   # how many hits each search method contributes before fusion
BACKFILL_BATCH = 256


class DocumentSkill(Skill):
    name = "documents"
    schema = """
    CREATE TABLE IF NOT EXISTS documents (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        name       TEXT NOT NULL,
        kind       TEXT NOT NULL,           -- pdf | md | txt
        pages      INTEGER NOT NULL,
        chars      INTEGER NOT NULL,
        created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS chunks (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        doc_id      INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
        ord         INTEGER NOT NULL,       -- position in the document
        page        INTEGER,                -- PDF page (1-based) or NULL
        text        TEXT NOT NULL,
        embedding   BLOB,                   -- float32 vector, NULL until embedded
        embed_model TEXT
    );
    CREATE INDEX IF NOT EXISTS chunks_doc ON chunks(doc_id);
    """
    tools = [
        {
            "name": "search_documents",
            "description": "Search the documents the user uploaded (PDFs, notes, class material) and return the "
            "most relevant passages with their source and page. Use it before answering any question "
            "about the content of their documents. Write the query as keywords or a short question; "
            "search again with other words if the first results don't answer it.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 10, "description": "Passages to return (default 5)."},
                },
                "required": ["query"],
            },
        },
        {
            "name": "list_documents",
            "description": "List the documents the user has uploaded.",
            "input_schema": {"type": "object", "properties": {}},
        },
    ]

    def __init__(self, db: Storage, embedder: rag.Embedder | None = None) -> None:
        super().__init__(db)
        self.embedder = embedder
        try:
            db.apply_schema(FTS_SCHEMA)
            self.fts = True
        except sqlite3.OperationalError:  # SQLite built without FTS5 → plain LIKE search
            self.fts = False
        self._version = 0
        self._matrix: tuple[int, list[int], np.ndarray] | None = None

    # ---------------------------------------------------------------- ingest
    def ingest(self, filename: str, data: bytes) -> dict[str, Any]:
        pages = rag.extract_pages(filename, data)
        kind = filename.rsplit(".", 1)[-1].lower()
        rows: list[tuple[int | None, str]] = []
        for page in pages:
            rows += [(page.number, c) for c in rag.chunk_text(page.text)]
        cur = self.db.execute(
            "INSERT INTO documents (name, kind, pages, chars, created_at) VALUES (?, ?, ?, ?, ?)",
            (filename, kind, len(pages), sum(len(p.text) for p in pages), utcnow()),
        )
        doc_id = cur.lastrowid
        self.db.executemany(
            "INSERT INTO chunks (doc_id, ord, page, text) VALUES (?, ?, ?, ?)",
            [(doc_id, i, page, text) for i, (page, text) in enumerate(rows)],
        )
        self._version += 1
        embedded = self.backfill()
        return {"id": doc_id, "name": filename, "pages": len(pages), "chunks": len(rows), "embedded": embedded}

    def delete(self, doc_id: int) -> bool:
        if not self.db.query("SELECT id FROM documents WHERE id = ?", (doc_id,)):
            return False
        self.db.execute("DELETE FROM chunks WHERE doc_id = ?", (doc_id,))
        self.db.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
        self._version += 1
        return True

    def backfill(self, limit: int = 10_000) -> int:
        """Embed chunks that have no vector yet (or one from another model). Returns how many."""
        if not (self.embedder and self.embedder.ready):
            return 0
        done = 0
        while done < limit:
            rows = self.db.query(
                "SELECT id, text FROM chunks WHERE embedding IS NULL OR embed_model IS NOT ? LIMIT ?",
                (self.embedder.name, BACKFILL_BATCH),
            )
            if not rows:
                break
            vectors = self.embedder.embed([r["text"] for r in rows])
            self.db.executemany(
                "UPDATE chunks SET embedding = ?, embed_model = ? WHERE id = ?",
                [(rag.to_blob(v), self.embedder.name, r["id"]) for r, v in zip(rows, vectors)],
            )
            done += len(rows)
        if done:
            self._version += 1
        return done

    # ---------------------------------------------------------------- search
    def keyword_search(self, query: str, limit: int = CANDIDATES) -> list[int]:
        if self.fts:
            q = rag.fts_query(query)
            if not q:
                return []
            rows = self.db.query(
                "SELECT rowid AS id FROM chunks_fts WHERE chunks_fts MATCH ? ORDER BY bm25(chunks_fts) LIMIT ?",
                (q, limit),
            )
        else:
            words = query.split()[:5] or [""]
            where = " OR ".join("text LIKE ?" for _ in words)
            rows = self.db.query(f"SELECT id FROM chunks WHERE {where} LIMIT ?", (*[f"%{w}%" for w in words], limit))
        return [r["id"] for r in rows]

    def _vectors(self) -> tuple[list[int], np.ndarray]:
        if self._matrix and self._matrix[0] == self._version:
            return self._matrix[1], self._matrix[2]
        rows = self.db.query(
            "SELECT id, embedding FROM chunks WHERE embedding IS NOT NULL AND embed_model = ?",
            (self.embedder.name,),
        )
        ids = [r["id"] for r in rows]
        matrix = np.vstack([rag.from_blob(r["embedding"]) for r in rows]) if rows else np.zeros((0, 1), np.float32)
        self._matrix = (self._version, ids, matrix)
        return ids, matrix

    def semantic_search(self, query: str, limit: int = CANDIDATES) -> list[int]:
        if not (self.embedder and self.embedder.ready):
            return []
        self.backfill()
        ids, matrix = self._vectors()
        if not ids:
            return []
        q = self.embedder.embed([query])[0]
        scores = matrix @ q
        best = np.argsort(-scores)[:limit]
        return [ids[i] for i in best if scores[i] > 0.05]

    def search(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        query = (query or "").strip()
        if not query:
            return []
        ranked = rag.rrf([self.keyword_search(query), self.semantic_search(query)], limit=limit)
        if not ranked:
            return []
        marks = ",".join("?" * len(ranked))
        rows = self.db.query(
            f"SELECT c.id, c.page, c.text, d.name FROM chunks c JOIN documents d ON d.id = c.doc_id WHERE c.id IN ({marks})",
            tuple(ranked),
        )
        by_id = {r["id"]: r for r in rows}
        return [by_id[i] for i in ranked if i in by_id]

    @staticmethod
    def cite(hit: dict[str, Any]) -> str:
        return f"{hit['name']}, p. {hit['page']}" if hit["page"] else hit["name"]

    # ---------------------------------------------------------------- tools
    def run(self, tool: str, args: dict[str, Any], now: datetime) -> str:
        if tool == "search_documents":
            if not self.db.query("SELECT 1 FROM documents LIMIT 1"):
                return "The user hasn't uploaded any documents yet."
            limit = max(1, min(int(args.get("limit") or 5), 10))
            hits = self.search(args.get("query", ""), limit)
            if not hits:
                return "No passage matched. Try other words, or tell the user it isn't in their documents."
            return "\n\n".join(f"[S{i}] ({self.cite(h)})\n{h['text']}" for i, h in enumerate(hits, start=1))

        if tool == "list_documents":
            docs = self.list()
            if not docs:
                return "No documents uploaded."
            return "\n".join(f"#{d['id']} {d['name']} — {d['pages']} page(s), {d['chunks']} chunks" for d in docs)

        raise ValueError(f"unknown tool {tool}")

    def list(self) -> list[dict[str, Any]]:
        return self.db.query(
            "SELECT d.*, COUNT(c.id) AS chunks, COUNT(c.embedding) AS embedded FROM documents d "
            "LEFT JOIN chunks c ON c.doc_id = d.id GROUP BY d.id ORDER BY d.id DESC"
        )

    def context(self, now: datetime) -> str | None:
        docs = self.db.query("SELECT name FROM documents ORDER BY id DESC LIMIT 15")
        if not docs:
            return None
        names = ", ".join(d["name"] for d in docs)
        return (
            f"The user has uploaded these documents: {names}.\n"
            "When a question could be answered from them, call search_documents first. Base the answer only on "
            "the passages returned, and cite each fact with its source in brackets, e.g. (Lab 07.pdf, p. 3). "
            "If the passages don't contain the answer, say so instead of guessing."
        )

    def status(self) -> dict[str, Any]:
        return {
            "keyword": "fts5" if self.fts else "like",
            "semantic": self.embedder.state if self.embedder else "off",
            "model": self.embedder.name if self.embedder else None,
        }

    # ---------------------------------------------------------------- web
    def router(self) -> APIRouter:
        r = APIRouter(prefix="/api/documents")

        @r.get("")
        def list_docs() -> list[dict[str, Any]]:
            return self.list()

        @r.post("")
        def upload(file: UploadFile = File(...)) -> dict[str, Any]:
            name = (file.filename or "document").replace("\\", "/").rsplit("/", 1)[-1]
            data = file.file.read(rag.MAX_FILE_BYTES + 1)
            try:
                return self.ingest(name, data)
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc

        @r.delete("/{doc_id}")
        def delete(doc_id: int) -> dict[str, bool]:
            if not self.delete(doc_id):
                raise HTTPException(404)
            return {"ok": True}

        @r.get("/status")
        def status() -> dict[str, Any]:
            return self.status()

        @r.get("/search")
        def search(q: str, limit: int = 5) -> list[dict[str, Any]]:
            return [{**h, "source": self.cite(h)} for h in self.search(q, max(1, min(limit, 10)))]

        return r
