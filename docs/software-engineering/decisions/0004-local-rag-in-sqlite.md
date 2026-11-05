# ADR 0004 — Document search: local embeddings + hybrid search inside SQLite

**Status:** Accepted (Increment 5)

## Context
Students want to ask Jarvis about their own PDFs and notes and get answers they can check. Documents can be personal (class material, contracts). Jarvis already uses one SQLite file and has one developer. The user writes in Spanish and English; the material is often in English.

## Options
1. **Send whole documents to Claude** every time. Simple, but expensive, slow, limited by context size, and sends everything out.
2. **Hosted embeddings API + vector database** (e.g. a cloud vector store). Good quality, but a second paid service, another account and key, and documents leave the machine.
3. **Local embeddings + vectors and full-text index in the existing SQLite**, fused with RRF.
4. Keyword search only (SQLite FTS5). Free and tiny, but misses synonyms and cross-language questions.

## Decision
We will use option 3: `fastembed` runs the multilingual `paraphrase-multilingual-MiniLM-L12-v2` model (ONNX, CPU, ~220 MB, downloaded once) to embed ~800-character chunks with 150 characters of overlap. Vectors are stored as float32 BLOBs in a `chunks` table next to an FTS5 index. A question runs BM25 and cosine search (top 20 each), fused with Reciprocal Rank Fusion (k = 60) into the top 5 passages, which Claude must cite as (file, p. N).

## Consequences
- + No extra service, key or cost; works offline after the first download; only the 5 passages needed go to Claude (NFR-08).
- + Spanish questions find English passages; exact codes and names still found by keywords.
- + One database file to back up; deleting a document removes its chunks and index entries.
- − First start downloads 220 MB. Action: the model loads in a background thread; keyword search works meanwhile, vectors are backfilled when it's ready (NFR-09).
- − Brute-force cosine over all vectors is O(n). Fine for a person's documents (thousands of chunks, < 300 ms planned in the performance test); revisit with an ANN index (e.g. sqlite-vec) above ~100k chunks.
- − Scanned PDFs have no text layer. Action: clear error message; OCR is out of scope.
- − Embeddings depend on the model; changing `JARVIS_EMBED_MODEL` re-embeds chunks automatically (vectors store the model name).
