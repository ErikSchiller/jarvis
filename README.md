# Jarvis — a personal assistant you talk to

> Semester project for **DIG 123 · Agile Methodologies for Innovations** and **CS 330 · Software Engineering**
> Schiller International University · Madrid · Fall 2026 · Prof. Asen Grozdanov · Solo project by Erik

![Jarvis in the browser](docs/img/jarvis-desktop.png)

## What it is

Jarvis is a personal assistant that lives in your browser. You tell it what you need in plain words, the way you'd text a friend, and it takes care of it:

- **"Remind me to call the bank tomorrow at 9"** → creates the task and pops up a notification at 9:00.
- **"What's on my list?"** → reads you your open tasks.
- **"Save a note: gift ideas for mum — a scarf, that cookbook"** → keeps the note so you can find it later.
- **"Remember that I train on Mondays and Thursdays"** → Jarvis keeps that in mind in every future conversation.
- **"Remind me every weekday at 8 to check my email"** → a routine that comes back by itself.
- **Drop your class PDFs in, then ask "What does Lab 07 say about boundary values?"** → an answer from your own documents, with file and page.
- **Click the mic (or Ctrl + M) and just talk** → Jarvis answers out loud, in English or Spanish.
- **Open it in the morning** → a short plan of your day: what's due, what's overdue.

The brain is **Claude** (Anthropic's AI model). Everything else — your tasks, notes, memories and documents, plus the search model that reads them — stays on your own computer.

## Try it in 3 minutes

You need **Python 3.11+** ([python.org](https://www.python.org/downloads/) — on Windows tick *Add python.exe to PATH*) and a **Claude API key** ([console.anthropic.com](https://console.anthropic.com/settings/keys) → Create Key).

**Windows:** download the repo (green **Code** button → **Download ZIP**, then extract it), and double-click
1. **`install-windows.bat`** — installs everything, asks for your name and API key, and checks the key works;
2. **`start-jarvis.bat`** — starts Jarvis and opens it in your browser.

**macOS / Linux:** `./install.sh`, then `./start.sh`.

Prefer the terminal? `pip install -e ".[dev]"`, `python -m jarvis.setup_wizard`, `python -m jarvis`. Full walkthrough with screenshots: **[User guide](docs/user-guide.md)**.

## How this repo is organised

One product, two courses. Every brick (lab deliverable) lives here, so GitHub is the single source of truth.

| Where | Course | What's there |
|---|---|---|
| [`docs/agile/`](docs/agile/) | DIG 123 | The plan: vision board, product backlog, sprint log, learning logs |
| [`docs/01-…`](docs/01-charter-vision.md), [`03-…`](docs/03-process.md), [`07-…`](docs/07-testing.md) | CS 330 | Bricks, graded by git tag (`block1`, `block3`, `block7`, …) |
| [`docs/software-engineering/`](docs/software-engineering/) | CS 330 | Requirements, architecture, decision records (ADRs), testing |
| [`docs/user-guide.md`](docs/user-guide.md) | both | How to install and use Jarvis |
| [`src/jarvis/`](src/jarvis/) | CS 330 | The code |
| [`tests/`](tests/) | CS 330 | Automated tests (run on every push by GitHub Actions) |
| [`tools/`](tools/) | CS 330 | Own tools: COCOMO calculator (Brick 3), V(G) counter and black-box runner (Brick 7) |

Work is tracked on the **[Jarvis board](https://github.com/users/ErikSchiller/projects/1)** (Todo / In Progress / Done). Each brick and each feature is an issue; each increment is a commit you can find in the history.

## Labs

| Lab | Course | Brick | File | Status |
|---|---|---|---|---|
| Lab 01 | DIG 123 | D2 · Product Vision Board | [`docs/agile/D2-product-vision-board.md`](docs/agile/D2-product-vision-board.md) | Draft |
| Lab 01 | CS 330 | Brick 1 · Charter & Vision | [`docs/01-charter-vision.md`](docs/01-charter-vision.md) | Draft |
| Lab 03 | CS 330 | Brick 3 · Process, Life Cycle & Estimate | [`docs/03-process.md`](docs/03-process.md) | Draft |
| Lab 07 | CS 330 | Brick 7 · Test Plan, Unit Tests, Coverage, Black-Box, V(G) | [`docs/07-testing.md`](docs/07-testing.md) | Draft |

## Increments

| # | Increment | A user can… | Status |
|---|---|---|---|
| 1 | Web chat | talk to Jarvis in the browser and get answers from Claude | ✅ |
| 2 | Tasks & reminders | add, list and tick off tasks, and get notified at the right time | ✅ |
| 3 | Notes & memory | save and find notes; Jarvis remembers facts about them | ✅ |
| 4 | Voice | talk to Jarvis and hear the answer | ✅ |
| 5 | Documents (RAG) | ask questions about their own PDFs and notes and get answers with sources | ✅ |
| 6 | Day summary & routines | see their day when they open Jarvis; set repeating reminders | ✅ |
| 7+ | Next | see the [product backlog](docs/agile/product-backlog.md) | ☐ |

## Run the tests

```bash
pytest --cov=jarvis --cov-branch
```

One command runs all 104 tests (including the JavaScript ones). They use a fake Claude and a fake embedding model, so they're free, fast and work offline without an API key. Current coverage: 88.7 % of statements, 81.1 % of branches — details in [Brick 7](docs/07-testing.md).

## AI use

This project is built with help from Claude (Anthropic) for code and documentation drafting. Every brick declares this in its footer / section 0, as the courses require.
