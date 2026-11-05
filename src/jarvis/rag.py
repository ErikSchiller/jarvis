"""Retrieval building blocks: read files, cut them into chunks, embed them, and fuse search results.

Everything runs locally. The embedding model is downloaded once (~220 MB) the first time it's used
and then works offline. If it can't be loaded, Jarvis falls back to keyword search only.
"""
from __future__ import annotations

import io
import re
import threading
from dataclasses import dataclass
from typing import Protocol

import numpy as np

CHUNK_SIZE = 800      # characters per chunk (~150–200 words)
CHUNK_OVERLAP = 150   # characters repeated between neighbours so an idea isn't cut in half
RRF_K = 60            # standard constant for reciprocal rank fusion
MAX_FILE_BYTES = 20 * 1024 * 1024
SUPPORTED = {".pdf", ".md", ".txt"}


# ------------------------------------------------------------------ reading files
@dataclass
class Page:
    number: int | None   # 1-based page for PDFs, None for text files
    text: str


def extract_pages(filename: str, data: bytes) -> list[Page]:
    """Return the text of a PDF (page by page) or a text/Markdown file (one 'page')."""
    ext = ("." + filename.rsplit(".", 1)[-1].lower()) if "." in filename else ""
    if ext not in SUPPORTED:
        raise ValueError(f"unsupported file type '{ext or filename}' — use PDF, .md or .txt")
    if len(data) > MAX_FILE_BYTES:
        raise ValueError("file is larger than 20 MB")
    if not data:
        raise ValueError("file is empty")
    if ext == ".pdf":
        from pypdf import PdfReader

        try:
            reader = PdfReader(io.BytesIO(data))
            pages = [Page(i, (p.extract_text() or "")) for i, p in enumerate(reader.pages, start=1)]
        except Exception as exc:
            raise ValueError(f"could not read the PDF ({exc.__class__.__name__})") from exc
    else:
        pages = [Page(None, data.decode("utf-8", errors="replace"))]
    pages = [Page(p.number, normalise_ws(p.text)) for p in pages]
    if not any(p.text for p in pages):
        raise ValueError("no text found (is it a scanned PDF without a text layer?)")
    return pages


def normalise_ws(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t\f\v]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# ------------------------------------------------------------------ chunking
def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Cut text into pieces of at most `size` characters, preferring to break at paragraph,
    sentence or word boundaries, with `overlap` characters shared between neighbours."""
    if size <= 0:
        raise ValueError("size must be positive")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be between 0 and size - 1")
    text = text.strip()
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + size, n)
        if end < n:
            window = text[start:end]
            # best break point in the second half of the window: paragraph > sentence > word
            for sep in ("\n\n", ". ", "\n", " "):
                cut = window.rfind(sep, size // 2)
                if cut != -1:
                    end = start + cut + len(sep)
                    break
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= n:
            break
        start = max(end - overlap, start + 1)
        # don't start in the middle of a word
        while 0 < start < n and not text[start - 1].isspace() and text[start - 1] not in ".,;:!?":
            start += 1
            if start >= end:
                break
    return chunks


# ------------------------------------------------------------------ ranking
def rrf(rankings: list[list[int]], k: int = RRF_K, limit: int = 5) -> list[int]:
    """Reciprocal Rank Fusion: merge several ranked lists of ids into one.
    An id scores sum(1 / (k + rank)) over the lists it appears in (rank starts at 1)."""
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank)
    ordered = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return [item for item, _ in ordered[:limit]]


def fts_query(text: str) -> str | None:
    """Turn free text into a safe SQLite FTS5 query: words OR-ed together, punctuation removed.
    Words of 4+ letters match as prefixes, so "cancel" also finds "cancelled" and "cancellation"."""
    words = re.findall(r"\w{2,}", text.lower())
    if not words:
        return None
    unique = list(dict.fromkeys(words))[:20]
    return " OR ".join(f'"{w}"*' if len(w) >= 4 else f'"{w}"' for w in unique)


def to_blob(vec: np.ndarray) -> bytes:
    return np.asarray(vec, dtype=np.float32).tobytes()


def from_blob(blob: bytes) -> np.ndarray:
    return np.frombuffer(blob, dtype=np.float32)


# ------------------------------------------------------------------ embeddings
class Embedder(Protocol):
    name: str

    @property
    def ready(self) -> bool: ...

    @property
    def state(self) -> str: ...

    def embed(self, texts: list[str]) -> np.ndarray: ...


def _normalise_rows(m: np.ndarray) -> np.ndarray:
    m = np.asarray(m, dtype=np.float32)
    norms = np.linalg.norm(m, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return m / norms


class LocalEmbedder:
    """Sentence embeddings with fastembed (ONNX, CPU). Loads in a background thread."""

    def __init__(self, model_name: str, cache_dir: str | None = None) -> None:
        self.name = model_name
        self._cache_dir = cache_dir
        self._model = None
        self._state = "loading"
        self._error = ""
        self._lock = threading.Lock()
        threading.Thread(target=self._load, daemon=True, name="embedder-load").start()

    def _load(self) -> None:
        try:
            from fastembed import TextEmbedding

            model = TextEmbedding(model_name=self.name, cache_dir=self._cache_dir)
            list(model.embed(["warm up"]))
            self._model = model
            self._state = "ready"
        except Exception as exc:  # offline, not installed, unsupported platform…
            self._error = f"{exc.__class__.__name__}: {exc}"[:200]
            self._state = "unavailable"

    @property
    def ready(self) -> bool:
        return self._state == "ready"

    @property
    def state(self) -> str:
        return self._state if not self._error else f"{self._state} ({self._error})"

    def embed(self, texts: list[str]) -> np.ndarray:
        if not self.ready:
            raise RuntimeError("embedding model not ready")
        with self._lock:  # the ONNX session is shared; keep calls one at a time
            vectors = np.array(list(self._model.embed(texts, batch_size=32)))
        return _normalise_rows(vectors)


class HashEmbedder:
    """Deterministic bag-of-words embedder. Used in tests; also a usable offline fallback."""

    name = "hash-bow-256"

    def __init__(self, dim: int = 256) -> None:
        self.dim = dim

    @property
    def ready(self) -> bool:
        return True

    @property
    def state(self) -> str:
        return "ready"

    def embed(self, texts: list[str]) -> np.ndarray:
        import zlib

        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            for w in re.findall(r"\w{2,}", t.lower()):
                out[i, zlib.crc32(w.encode()) % self.dim] += 1.0
        return _normalise_rows(out)
