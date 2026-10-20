# Architecture

## Overview

```mermaid
flowchart LR
    U[User] -->|types a message| I[Interface<br/>CLI now, web/voice later]
    I --> C[Core<br/>routes the message]
    C --> S1[Skill: tasks]
    C --> S2[Skill: help]
    C --> S3[Skill: …future]
    S1 --> D[(Storage<br/>JSON file)]
    C -.later.-> L[Language model API<br/>understands free text]
```

## Pieces

- **Interface** (`src/jarvis/__main__.py`) — reads what the user types, prints the answer. Knows nothing about tasks.
- **Core** (`src/jarvis/core.py`) — receives a message and asks each skill "can you handle this?". The first one that says yes answers.
- **Skills** (`src/jarvis/skills/`) — one file per ability. Adding a feature = adding a skill, nothing else changes. This is what lets each sprint ship one new increment without touching the rest.
- **Storage** — a JSON file in the user's home folder for now. Swappable later.

## Why this shape

See [`decisions/`](decisions/). Short version: every increment in the backlog maps to one new skill, so the architecture matches how we plan sprints.
