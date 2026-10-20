# Requirements

Each requirement traces to a user story in the [product backlog](../agile/product-backlog.md). IDs never change once given.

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
| FR-11 | Jarvis shows a summary of the day when opened | PB-08 | 4 | — | ☐ |
| FR-12 | Reminders can repeat (daily, weekly) | PB-09 | 4 | — | ☐ |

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
