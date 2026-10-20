# Architecture

## Overview

```mermaid
flowchart LR
    U([User]) -->|types| UI[Chat page<br/>HTML + CSS + JS]
    UI -->|POST /api/chat| S[Web server<br/>FastAPI]
    UI -->|GET /api/tasks, /notes,<br/>/memories, /reminders/due| S
    S --> B[Brain<br/>agent loop]
    B <-->|messages + tool definitions| C[(Claude API)]
    B -->|tool calls| SK
    subgraph SK[Skills]
        T[Tasks & reminders]
        N[Notes]
        M[Memory]
    end
    SK --> DB[(SQLite<br/>~/.jarvis/jarvis.db)]
    B --> DB
```

## How one message flows

```mermaid
sequenceDiagram
    participant U as User
    participant P as Chat page
    participant S as Server
    participant B as Brain
    participant C as Claude
    participant K as Skill (e.g. Tasks)
    U->>P: "Remind me to call the bank tomorrow at 9"
    P->>S: POST /api/chat
    S->>B: reply(text)
    B->>C: system prompt (time, open tasks, memories) + history + tools
    C-->>B: tool_use add_task(text, remind_at=2026-10-21T09:00)
    B->>K: run("add_task", …)
    K-->>B: "Added task #4 … reminder Wed 21 Oct 09:00"
    B->>C: tool_result
    C-->>B: "Done — I'll remind you tomorrow at 9."
    B-->>S: reply + actions
    S-->>P: JSON
    P-->>U: bubble + ⚙ add task chip, side panel refreshes
```

## Components

| Component | File | Responsibility |
|---|---|---|
| Chat page | `src/jarvis/static/` | Chat UI, side panel (Tasks / Notes / Memory), polls for due reminders every 20 s and shows a browser notification |
| Server | `src/jarvis/server.py` | Serves the page; `/api/chat`, `/api/history`, `/api/health`; mounts each skill's own routes |
| Brain | `src/jarvis/brain.py` | Builds the system prompt (current time, each skill's context), sends history + tools to Claude, runs tool calls (max 8 rounds), saves the conversation |
| Skill base | `src/jarvis/skills/base.py` | Contract every feature follows: `schema`, `tools`, `run()`, `context()`, `router()` |
| Tasks skill | `src/jarvis/skills/tasks.py` | Tasks, reminders (stored in UTC, shown in local time, fire once) |
| Notes / Memory skills | `src/jarvis/skills/notes.py` | Notes with search; facts about the user injected into every prompt |
| Storage | `src/jarvis/storage.py` | SQLite connection, chat history |
| Settings | `src/jarvis/config.py` | Reads `.env` (API key, model, timezone, user name) |

## Why this shape

Every increment in the backlog maps to **one new skill file** plus its tests. A skill brings its tables, its tools for Claude, the text it adds to the prompt, and its web routes — the brain and the server don't change. That's what lets the incremental process in [Brick 3](../03-process.md) add features without breaking older ones. See the [decision records](decisions/).
