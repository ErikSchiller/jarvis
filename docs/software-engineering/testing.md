# Testing

| Level | What | Where |
|---|---|---|
| Unit | Each skill's tools on an in-memory database (tasks, reminders, notes, memory) | `tests/test_tasks.py`, `tests/test_notes_memory.py` |
| Unit | Brain: history, system prompt, tool loop, error handling | `tests/test_brain.py` |
| Integration | HTTP API end-to-end with a fake Claude (chat → tool → database → panel endpoint) | `tests/test_server.py`, end-to-end tests in the skill test files |
| Tool | COCOMO calculator against the lab's worked example | `tests/test_cocomo.py` |
| Manual / acceptance | A test user tries each increment; feedback in the sprint log | [`../agile/sprint-log.md`](../agile/sprint-log.md) |

- Framework: `pytest`. Run: `pytest`.
- **The real Claude API is never called in tests**: `tests/conftest.py` provides a fake client that returns scripted replies and tool calls, so tests are free, fast and repeatable.
- CI: GitHub Actions runs the suite on Ubuntu, Windows and macOS with Python 3.11 and 3.13 on every push and pull request.
- Rule: a feature without tests is not done (see the Definition of Done in the product backlog).
