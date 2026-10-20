# Requirements

Each requirement links to the user story (D5) it comes from. IDs never change once given.

## Functional

| ID | Requirement | From story | Increment | Status |
|---|---|---|---|---|
| FR-01 | The user can talk to Jarvis in plain text from a terminal | — | 1 | ✅ skeleton |
| FR-02 | The user can add, list and complete tasks | — | 1 | ✅ skeleton |
| FR-03 | Tasks are kept between sessions | — | 1 | ✅ skeleton |
| FR-04 | … | US-… | … | ☐ |

## Non-functional

| ID | Requirement | How we check it |
|---|---|---|
| NFR-01 | Responds to a local command in under 1 second | Manual timing at review |
| NFR-02 | No personal data leaves the user's machine unless a skill needs it and says so | Code review |
| NFR-03 | Every skill has at least one automated test | CI |
| NFR-04 | Runs on Windows, macOS and Linux with Python 3.11+ | CI matrix |
