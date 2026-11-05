"""RAG: chunking, fusion, extraction (pure functions) and the documents skill end to end.
Traces to FR-13 … FR-17 in docs/software-engineering/requirements.md."""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from conftest import FakeClient, text, tool
from fastapi.testclient import TestClient

from jarvis import rag
from jarvis.brain import Brain
from jarvis.server import create_app
from jarvis.skills.documents import DocumentSkill

NOW = datetime(2026, 11, 5, 16, 0, tzinfo=ZoneInfo("Europe/Madrid"))
PDF = (Path(__file__).parent / "fixtures" / "queueless.pdf").read_bytes()
NOTES = b"""# Gym plan
Monday and Thursday: legs and back.

# Spanish verbs
The verb 'ser' is used for permanent traits; 'estar' for states and locations.
"""


# ---------------------------------------------------------------- chunk_text (FR-14)
def test_chunk_empty_text_gives_no_chunks():
    assert rag.chunk_text("   ") == []


def test_chunk_short_text_is_one_chunk():
    assert rag.chunk_text("Hello there.", size=800) == ["Hello there."]


def test_chunk_text_exactly_size_is_one_chunk():
    assert rag.chunk_text("a" * 800, size=800, overlap=150) == ["a" * 800]


def test_chunk_text_one_over_size_splits_in_two():
    chunks = rag.chunk_text("a" * 801, size=800, overlap=150)
    assert len(chunks) == 2 and len(chunks[0]) <= 800


def test_chunks_respect_size_and_overlap():
    words = " ".join(f"word{i}" for i in range(600))           # ~4,800 characters
    chunks = rag.chunk_text(words, size=500, overlap=100)
    assert all(len(c) <= 500 for c in chunks)
    assert len(chunks) >= 10
    for a, b in zip(chunks, chunks[1:]):                       # neighbours share text
        assert b.split()[0] in a


def test_chunk_breaks_at_paragraph_when_possible():
    text = ("First paragraph sentence. " * 12).strip() + "\n\n" + ("Second paragraph. " * 20).strip()
    first = rag.chunk_text(text, size=400, overlap=50)[0]
    assert first.endswith("sentence.")


@pytest.mark.parametrize("size,overlap", [(0, 0), (100, 100), (100, -1)])
def test_chunk_invalid_parameters_rejected(size, overlap):
    with pytest.raises(ValueError):
        rag.chunk_text("text", size=size, overlap=overlap)


# ---------------------------------------------------------------- rrf (FR-15)
def test_keyword_search_matches_word_variants(db):
    """Regression test for defect #DEF-01: 'cancel' must find 'cancelled'."""
    plain = DocumentSkill(db, None)
    plain.ingest("QueueLess.pdf", PDF)
    assert plain.search("cancel")[0]["page"] == 2


def test_rrf_item_in_both_lists_wins():
    assert rag.rrf([[1, 2, 3], [3, 4]], limit=1) == [3]


def test_rrf_one_empty_list_keeps_other_order():
    assert rag.rrf([[7, 8, 9], []]) == [7, 8, 9]


def test_rrf_respects_limit_and_ties_by_id():
    assert rag.rrf([[5], [2]], limit=5) == [2, 5]


def test_fts_query_is_safe():
    assert rag.fts_query('cancel "order" OR DROP; --') == '"cancel"* OR "order"* OR "or" OR "drop"*'
    assert rag.fts_query("?!") is None


# ---------------------------------------------------------------- extract_pages (FR-13)
def test_extract_pdf_keeps_page_numbers():
    pages = rag.extract_pages("QueueLess.pdf", PDF)
    assert [p.number for p in pages] == [1, 2]
    assert "10 minutes" in pages[1].text


def test_extract_markdown_has_no_page_number():
    pages = rag.extract_pages("notes.md", NOTES)
    assert pages[0].number is None and "estar" in pages[0].text


@pytest.mark.parametrize(
    "name,data,message",
    [("photo.png", b"x", "unsupported"), ("empty.txt", b"", "empty"), ("broken.pdf", b"%PDF-nope", "could not read")],
)
def test_extract_rejects_bad_files(name, data, message):
    with pytest.raises(ValueError, match=message):
        rag.extract_pages(name, data)


def test_extract_accepts_exactly_20_mb():
    pages = rag.extract_pages("big.txt", b"a " * (rag.MAX_FILE_BYTES // 2))
    assert len(pages) == 1


def test_extract_rejects_files_over_20_mb():
    with pytest.raises(ValueError, match="20 MB"):
        rag.extract_pages("big.txt", b"a" * (rag.MAX_FILE_BYTES + 1))


# ---------------------------------------------------------------- documents skill (FR-13 … FR-17)
@pytest.fixture
def docs(db):
    return DocumentSkill(db, rag.HashEmbedder())


def test_ingest_and_search_finds_right_page(docs):
    info = docs.ingest("QueueLess.pdf", PDF)
    assert info == {"id": 1, "name": "QueueLess.pdf", "pages": 2, "chunks": 2, "embedded": 2}
    hits = docs.search("when can I cancel an order?")
    assert hits[0]["page"] == 2 and docs.cite(hits[0]) == "QueueLess.pdf, p. 2"


def test_semantic_search_alone_finds_passage(docs):
    docs.ingest("notes.md", NOTES)
    assert docs.semantic_search("legs back monday") != []


def test_keyword_search_works_without_embedder(db):
    plain = DocumentSkill(db, None)
    plain.ingest("notes.md", NOTES)
    hits = plain.search("estar")
    assert hits and "estar" in hits[0]["text"]
    assert plain.status()["semantic"] == "off"


def test_backfill_embeds_chunks_added_before_model_was_ready(db):
    DocumentSkill(db, None).ingest("notes.md", NOTES)
    later = DocumentSkill(db, rag.HashEmbedder())
    assert later.backfill() == 1
    assert later.backfill() == 0


def test_tool_output_has_numbered_sources(docs):
    docs.ingest("QueueLess.pdf", PDF)
    out = docs.run("search_documents", {"query": "pick-up counter opens"}, NOW)
    assert out.startswith("[S1] (QueueLess.pdf, p. 1)")


def test_tool_with_no_documents_says_so(docs):
    assert "hasn't uploaded" in docs.run("search_documents", {"query": "x"}, NOW)


def test_delete_removes_from_search(docs):
    docs.ingest("notes.md", NOTES)
    assert docs.delete(1) is True
    assert docs.search("estar") == []
    assert docs.delete(1) is False


def test_context_tells_claude_to_cite(docs):
    assert docs.context(NOW) is None
    docs.ingest("notes.md", NOTES)
    assert "notes.md" in docs.context(NOW) and "cite" in docs.context(NOW)


def test_upload_search_delete_over_http(settings, db):
    c = TestClient(create_app(settings, db, client=FakeClient(), embedder=rag.HashEmbedder()))
    r = c.post("/api/documents", files={"file": ("QueueLess.pdf", PDF, "application/pdf")})
    assert r.status_code == 200 and r.json()["chunks"] == 2
    assert c.get("/api/documents").json()[0]["embedded"] == 2
    assert c.get("/api/documents/search", params={"q": "cancelled"}).json()[0]["source"] == "QueueLess.pdf, p. 2"
    assert c.get("/api/documents/status").json()["semantic"] == "ready"
    bad = c.post("/api/documents", files={"file": ("virus.exe", b"MZ", "application/octet-stream")})
    assert bad.status_code == 400 and "unsupported" in bad.json()["detail"]
    assert c.delete("/api/documents/1").status_code == 200
    assert c.delete("/api/documents/1").status_code == 404


def test_claude_answers_from_documents_end_to_end(settings, db):
    docs = DocumentSkill(db, rag.HashEmbedder())
    docs.ingest("QueueLess.pdf", PDF)
    client = FakeClient(
        tool("search_documents", {"query": "cancel order"}),
        text("Up to 10 minutes before the slot (QueueLess.pdf, p. 2)."),
    )
    out = Brain(settings, db, [docs], client=client).reply("Until when can I cancel?")
    assert "(QueueLess.pdf, p. 2)" in out["reply"]
    assert "[S1] (QueueLess.pdf, p. 2)" in out["actions"][0]["result"]
    assert "QueueLess.pdf" in client.messages.calls[0]["system"]
