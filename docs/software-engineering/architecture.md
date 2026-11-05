# Architecture

## Overview

```mermaid
flowchart LR
    U([User]) -->|types| UI[Chat page<br/>HTML + CSS + JS]
    UI -->|POST /api/chat| S[Web server<br/>FastAPI]
    UI -->|GET /api/tasks, /notes, /memories,<br/>/reminders/due, /briefing<br/>POST /api/documents| S
    UI <-.->|Web Speech API<br/>mic + read aloud| V([Browser voice])
    S --> B[Brain<br/>agent loop]
    B <-->|messages + tool definitions| C[(Claude API)]
    B -->|tool calls| SK
    subgraph SK[Skills]
        T[Tasks & reminders]
        N[Notes]
        M[Memory]
        D[Documents · RAG]
    end
    D --> E[Local embedding model<br/>fastembed · ONNX · CPU]
    SK --> DB[(SQLite<br/>~/.jarvis/jarvis.db<br/>tables + FTS5 index + vectors)]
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

## How a question about a document is answered (RAG)

```mermaid
flowchart LR
    subgraph Upload
        F[PDF / .md / .txt] --> X[extract_pages<br/>text per page] --> C[chunk_text<br/>~800 chars, 150 overlap]
        C --> FT[(FTS5 index)]
        C --> EM[embed locally] --> VEC[(float32 vectors<br/>in SQLite)]
    end
    subgraph Question
        Q[search_documents query] --> K[BM25 keyword top 20]
        Q --> SV[cosine similarity top 20]
        K --> RRF[Reciprocal Rank Fusion]
        SV --> RRF
        RRF --> TOP[top 5 passages<br/>with file + page] --> CL[Claude answers,<br/>citing file, p. N]
    end
    FT -.-> K
    VEC -.-> SV
```

Why both searches: keywords catch exact names, codes and numbers ("FR-12", "COCOMO"); embeddings catch meaning and other languages ("¿cuándo puedo cancelar?" → "orders can be cancelled…"). Fusing the two rank lists with RRF needs no tuning of score scales. See [ADR 0004](decisions/0004-local-rag-in-sqlite.md).

## Components

| Component | File | Responsibility |
|---|---|---|
| Chat page | `src/jarvis/static/app.js`, `index.html`, `style.css` | Chat UI with safe Markdown, side panel (Tasks / Notes / Memory / Docs), daily briefing, file upload and drag-and-drop, polls for due reminders every 20 s |
| Voice | `src/jarvis/static/voice.js` | Speech-to-text and text-to-speech with the browser's Web Speech API; pure helpers unit-tested in Node ([ADR 0005](decisions/0005-browser-voice.md)) |
| Server | `src/jarvis/server.py` | Serves the page; `/api/chat`, `/api/history`, `/api/health`; mounts each skill's own routes |
| Brain | `src/jarvis/brain.py` | Builds the system prompt (current time, each skill's context), sends history + tools to Claude, runs tool calls (max 8 rounds), saves the conversation |
| Skill base | `src/jarvis/skills/base.py` | Contract every feature follows: `schema`, `tools`, `run()`, `context()`, `router()` |
| Tasks skill | `src/jarvis/skills/tasks.py` | Tasks, reminders (stored in UTC, shown in local time), routines via `next_occurrence`, daily briefing |
| Documents skill | `src/jarvis/skills/documents.py` | Upload, chunk, index, hybrid search, `search_documents` tool with numbered sources |
| RAG building blocks | `src/jarvis/rag.py` | `extract_pages`, `chunk_text`, `rrf`, `fts_query`, `LocalEmbedder` (fastembed) and `HashEmbedder` (tests) |
| Notes / Memory skills | `src/jarvis/skills/notes.py` | Notes with search; facts about the user injected into every prompt |
| Storage | `src/jarvis/storage.py` | SQLite connection (thread-safe with a lock), chat history, small key/value state, column migrations |
| Settings | `src/jarvis/config.py` | Reads `.env` (API key, model, timezone, user name) |

## Why this shape

Every increment in the backlog maps to **one new skill file** plus its tests. A skill brings its tables, its tools for Claude, the text it adds to the prompt, and its web routes — the brain and the server don't change. That's what lets the incremental process in [Brick 3](../03-process.md) add features without breaking older ones. See the [decision records](decisions/).
