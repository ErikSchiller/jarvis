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

The brain is **Claude** (Anthropic's AI model). Everything else — your tasks, notes and memories — stays in a small database on your own computer.

## Try it in 3 minutes

You need **Python 3.11+** and a **Claude API key** (create one at [console.anthropic.com](https://console.anthropic.com) → API Keys).

```bash
git clone https://github.com/ErikSchiller/jarvis.git
cd jarvis
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env               # Windows: copy .env.example .env
# open .env and paste your key after ANTHROPIC_API_KEY=
python -m jarvis
```

Open **http://127.0.0.1:8000** and start talking. Full walkthrough with screenshots: **[User guide](docs/user-guide.md)**.

## How this repo is organised

One product, two courses. Every brick (lab deliverable) lives here, so GitHub is the single source of truth.

| Where | Course | What's there |
|---|---|---|
| [`docs/agile/`](docs/agile/) | DIG 123 | The plan: vision board, product backlog, sprint log, learning logs |
| [`docs/01-charter-vision.md`](docs/01-charter-vision.md), [`docs/03-process.md`](docs/03-process.md) | CS 330 | Bricks, graded by git tag (`block1`, `block3`, …) |
| [`docs/software-engineering/`](docs/software-engineering/) | CS 330 | Requirements, architecture, decision records (ADRs), testing |
| [`docs/user-guide.md`](docs/user-guide.md) | both | How to install and use Jarvis |
| [`src/jarvis/`](src/jarvis/) | CS 330 | The code |
| [`tests/`](tests/) | CS 330 | Automated tests (run on every push by GitHub Actions) |
| [`tools/`](tools/) | CS 330 | Helper scripts (COCOMO calculator for Brick 3) |

Work is tracked on the **[Jarvis board](https://github.com/users/ErikSchiller/projects/1)** (Todo / In Progress / Done). Each brick and each feature is an issue; each increment is a commit you can find in the history.

## Labs

| Lab | Course | Brick | File | Status |
|---|---|---|---|---|
| Lab 01 | DIG 123 | D2 · Product Vision Board | [`docs/agile/D2-product-vision-board.md`](docs/agile/D2-product-vision-board.md) | Draft |
| Lab 01 | CS 330 | Brick 1 · Charter & Vision | [`docs/01-charter-vision.md`](docs/01-charter-vision.md) | Draft |
| Lab 03 | CS 330 | Brick 3 · Process, Life Cycle & Estimate | [`docs/03-process.md`](docs/03-process.md) | Draft |

## Increments

| # | Increment | A user can… | Status |
|---|---|---|---|
| 1 | Web chat | talk to Jarvis in the browser and get answers from Claude | ✅ |
| 2 | Tasks & reminders | add, list and tick off tasks, and get notified at the right time | ✅ |
| 3 | Notes & memory | save and find notes; Jarvis remembers facts about them | ✅ |
| 4+ | Next | see the [product backlog](docs/agile/product-backlog.md) | ☐ |

## Run the tests

```bash
pytest
```

The tests use a fake Claude, so they're free, fast and work without an API key.

## AI use

This project is built with help from Claude (Anthropic) for code and documentation drafting. Every brick declares this in its footer / section 0, as the courses require.
