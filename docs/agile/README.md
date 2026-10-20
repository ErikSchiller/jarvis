# DIG 123 — Agile side of the project

This folder is the plan: what Jarvis is for, who uses it, how it's built in small usable pieces, and how the work is organised.

Solo project — **Erik** is Product Owner, Scrum Master and Developer.

## Files

| File | What it is |
|---|---|
| [`D2-product-vision-board.md`](D2-product-vision-board.md) | Lab 01 · Product Vision Board: vision sentence, users, needs, increments, Manifesto map, Waterfall vs Agile, Denning |
| [`product-backlog.md`](product-backlog.md) | Every user story, ordered by value, plus the Definition of Done |
| [`sprint-log.md`](sprint-log.md) | One entry per sprint: goal, done, user feedback, retrospective |
| [`learning-logs/`](learning-logs/) | Five-line Learning Log per brick (copy `TEMPLATE.md`) |

The PDF for Blackboard is exported from the file here, so GitHub is always the source of truth.
PDF naming: `DIG123_D<n>_Jarvis_<YYYY-MM-DD>.pdf`

## How the work flows

```mermaid
flowchart LR
    B[Product backlog] -->|Monday re-order| S[Sprint: pick top items]
    S --> I[Issue on the board → In Progress]
    I --> C[Code + tests → commit]
    C --> R[Increment a user can try]
    R -->|3 comments per user| F[Feedback in an issue]
    F --> B
```

## How we work (from D2 Box 4)

| Manifesto value | Practice |
|---|---|
| Individuals and interactions | Tuesday after class: 10-minute in-person chat with one test user |
| Working product | Each increment runnable from the README in under 5 minutes |
| Customer collaboration | 3 comments per user per increment in a GitHub issue, read Monday 18:00 |
| Responding to change | Monday 18:00, 20 min: re-order the backlog before coding |
