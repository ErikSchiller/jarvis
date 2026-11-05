# Testing

The full test plan, coverage, black-box tables and V(G) are in **[Brick 7 — `docs/07-testing.md`](../07-testing.md)**. This page is the quick reference.

| Level | What | Where |
|---|---|---|
| Unit | Each skill's tools on an in-memory database (tasks, reminders, notes, memory) | `tests/test_tasks.py`, `tests/test_notes_memory.py` |
| Unit | Brain: history, system prompt, tool loop, error handling | `tests/test_brain.py` |
| Integration | HTTP API end-to-end with a fake Claude (chat → tool → database → panel endpoint) | `tests/test_server.py`, end-to-end tests in the skill test files |
| Unit | Repeating reminders (TDD), daily briefing boundaries | `tests/test_recurring.py`, `tests/test_briefing.py` |
| Unit + integration | RAG: extraction, chunking, RRF, hybrid search, upload API, cited answers | `tests/test_rag.py` |
| Unit (JS) | Voice helpers (language, cleaning text for speech, voice choice) | `tests/js/voice.test.cjs`, run from `tests/test_js.py` |
| Tool | COCOMO calculator against the lab's worked example | `tests/test_cocomo.py` |
| Manual / acceptance | A test user tries each increment; feedback in the sprint log | [`../agile/sprint-log.md`](../agile/sprint-log.md) |

- Framework: `pytest` (+ `node:test` for JavaScript, run from pytest). One command: `pytest --cov=jarvis --cov-branch`.
- **The real Claude API is never called in tests**: `tests/conftest.py` provides a fake client that returns scripted replies and tool calls, so tests are free, fast and repeatable.
- **The real embedding model is never downloaded in tests**: `rag.HashEmbedder` is a deterministic stand-in with the same interface.
- Black-box sheet: `python tools/blackbox.py` re-runs every row of `docs/07-blackbox.csv`. Complexity: `python tools/vg.py`.
- CI: GitHub Actions runs the suite on Ubuntu, Windows and macOS with Python 3.11 and 3.13, plus a Node job for the JS tests, on every push and pull request.
- Rule: a feature without tests is not done (see the Definition of Done in the product backlog).
