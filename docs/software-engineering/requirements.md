# Requirements

Each requirement traces to a user story in the [product backlog](../agile/product-backlog.md). IDs never change once given.

## Use cases

| ID | Use case | Actor goal | FRs |
|---|---|---|---|
| UC-01 | Chat with Jarvis | Ask anything in plain words and get an answer | FR-01, FR-02 |
| UC-02 | Add a task or reminder | Capture something to do, optionally at a time | FR-03, FR-04, FR-06 |
| UC-03 | Get reminded | Be told at the right moment | FR-05 |
| UC-04 | Save and find notes | Keep ideas and find them later | FR-08 |
| UC-05 | Tell Jarvis something to remember | Not repeat myself | FR-09, FR-10 |
| UC-06 | Set a repeating reminder | Routines without re-entering them | FR-12 |
| UC-07 | See my day | Know what's due when I open Jarvis | FR-11 |
| UC-08 | Add a document and ask about it | Get answers from my own material, with sources | FR-13 … FR-17 |
| UC-09 | Talk and listen | Use Jarvis hands-free | FR-18, FR-19 |

## Functional

| ID | Requirement | Story | Increment | Test | Status |
|---|---|---|---|---|---|
| FR-01 | The user can send a message from a web page and receive an answer from Claude | PB-01 | 1 | `test_server.py::test_chat_round_trip` | ✅ |
| FR-02 | The conversation history is kept between page reloads and can be cleared | PB-01 | 1 | `test_brain.py::test_history_is_sent_back` | ✅ |
| FR-03 | The user can add a task with one sentence | PB-02 | 2 | `test_tasks.py::test_claude_adds_task_end_to_end` | ✅ |
| FR-04 | The user can set a reminder in natural language; it is stored at the correct local time | PB-03 | 2 | `test_tasks.py::test_reminder_is_local_time_and_fires_once` | ✅ |
| FR-05 | A due reminder is shown exactly once, in the chat and as a browser notification | PB-03 | 2 | same | ✅ |
| FR-06 | Reminders in the past are rejected | PB-03 | 2 | `test_tasks.py::test_reminder_in_past_rejected` | ✅ |
| FR-07 | The user can list, complete and delete tasks by chat and in the side panel | PB-04 | 2 | `test_tasks.py::test_task_endpoints` | ✅ |
| FR-08 | The user can save, extend, search, read and delete notes | PB-05 | 3 | `test_notes_memory.py::test_notes_crud_and_search` | ✅ |
| FR-09 | Facts the user asks Jarvis to remember are included in every future conversation | PB-06 | 3 | `test_notes_memory.py::test_memory_goes_into_every_prompt` | ✅ |
| FR-10 | The user can see and delete remembered facts | PB-07 | 3 | `test_notes_memory.py::test_claude_remembers_end_to_end` | ✅ |
| FR-11 | Jarvis shows a summary of the day once a day when opened: reminders still due today, overdue ones, the rest | PB-08 | 6 | `test_briefing.py` (BB-14 … BB-19) | ✅ |
| FR-12 | Reminders can repeat daily, on weekdays, weekly or monthly, keeping the local time | PB-09 | 6 | `test_recurring.py` (BB-01 … BB-13) | ✅ |
| FR-13 | The user can add PDF, .md or .txt files up to 20 MB; other files are rejected with a reason | PB-16 | 5 | `test_rag.py::test_extract_*` (BB-20 … BB-26) | ✅ |
| FR-14 | Documents are split into overlapping chunks that keep their page number | PB-16 | 5 | `test_rag.py::test_chunk_*` | ✅ |
| FR-15 | Search combines keyword (BM25) and semantic (embedding) results | PB-16 | 5 | `test_rag.py::test_rrf_*`, `test_ingest_and_search_finds_right_page` | ✅ |
| FR-16 | Answers about documents cite file and page | PB-16 | 5 | `test_rag.py::test_claude_answers_from_documents_end_to_end` | ✅ |
| FR-17 | The user can see and remove their documents | PB-16 | 5 | `test_rag.py::test_upload_search_delete_over_http` | ✅ |
| FR-18 | The user can speak a message instead of typing it | PB-11 | 4 | JS unit tests + manual system test | ✅ |
| FR-19 | Replies can be read aloud, in English or Spanish | PB-12 | 4 | `tests/js/voice.test.cjs` | ✅ |

## Non-functional

| ID | Requirement | How it's checked |
|---|---|---|
| NFR-01 | User data (tasks, notes, memories, history) is stored only on the user's machine | Code review: only `storage.py` writes, to a local SQLite file |
| NFR-02 | The API key is never committed | `.env` in `.gitignore`; `.env.example` has a placeholder |
| NFR-03 | A failing tool or a Claude error never crashes the app; the user sees a readable message | `test_brain.py::test_unknown_tool_reports_error`; server returns 502 with a message |
| NFR-04 | Runs on Windows, macOS and Linux with Python 3.11+ | CI matrix (3 OS × 2 Python versions) |
| NFR-05 | Usable on a phone-width screen (≥ 360 px) | Screenshot `docs/img/jarvis-mobile.png` |
| NFR-06 | Tests never call the real Claude API (free, deterministic) | Fake client in `tests/conftest.py` |
| NFR-07 | A new user gets from clone to first message in under 5 minutes | Timed with a test user at Sprint Review |
| NFR-08 | Document search runs locally: embeddings are computed on the user's machine; only the passages needed for an answer go to Claude | Code review: `rag.LocalEmbedder` (fastembed, ONNX on CPU) |
| NFR-09 | If the embedding model can't load (offline, first run), document search still works with keywords | `test_keyword_search_works_without_embedder` |
| NFR-10 | Voice uses only the browser's Web Speech API — no extra service or key | Code review: `static/voice.js`. Note: Chrome sends microphone audio to Google's speech service; Safari/Edge use their own. |
