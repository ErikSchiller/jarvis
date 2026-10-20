# Jarvis — a personal assistant you talk to

> Joint semester project for **DIG 123 · Agile Methodologies for Innovations** and **CS 330 · Software Engineering**
> Schiller International University · Madrid · Fall 2026 · Prof. Asen Grozdanov

---

## What is this?

Jarvis is a small personal assistant. You type (and later speak) what you need in plain language, and it does it: adds a task, tells you what's due, reminds you of things.

*(Replace this paragraph with your own vision sentence once Box 1 of D2 is final — see [`docs/agile/D2-product-vision-board.md`](docs/agile/D2-product-vision-board.md).)*

## How this repo is organised

The same product is graded by two courses, so the repo has two halves:

| Folder | Course | What lives there |
|---|---|---|
| [`docs/agile/`](docs/agile/) | DIG 123 | The plan: vision, users, increments, sprints, bricks D1–D11, learning logs |
| [`docs/01-…`, `docs/03-…`](docs/) | CS 330 | One file per brick (Lab 01, Lab 03, …), graded by git tag (`block3`, …) |
| [`docs/software-engineering/`](docs/software-engineering/) | CS 330 | Requirements, architecture, design decisions, testing |
| [`tools/`](tools/) | CS 330 | Helper scripts (e.g. the COCOMO calculator for Brick 3) |
| [`src/jarvis/`](src/jarvis/) | CS 330 | The code |
| [`tests/`](tests/) | CS 330 | Automated tests |

Work is tracked on the **[Jarvis board](https://github.com/users/ErikSchiller/projects/1)** (To do / Doing / Done). Every brick and every feature is a card; every card links to the issue and the pull request that closed it.

## Quick start

Needs Python 3.11 or newer.

```bash
git clone https://github.com/ErikSchiller/jarvis.git
cd jarvis
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python -m jarvis                 # start talking to Jarvis
pytest                           # run the tests
```

Try:

```
> help
> add task finish D3 charter
> list tasks
> done 1
> exit
```

## Labs

| Lab | Course | Brick | File | Status |
|---|---|---|---|---|
| Lab 01 | DIG 123 | D2 · Product Vision Board | [`docs/agile/D2-product-vision-board.md`](docs/agile/D2-product-vision-board.md) | ☐ |
| Lab 01 | CS 330 | Brick 1 · Charter & Vision | [`docs/01-charter-vision.md`](docs/01-charter-vision.md) | ☐ |
| Lab 03 | CS 330 | Brick 3 · Process, Life Cycle & Estimate | [`docs/03-process.md`](docs/03-process.md) | ☐ |

Final delivery of the whole project: December 2026.

## Team

| Name | Role (from D3) |
|---|---|
| … | Product Owner |
| … | Scrum Master |
| … | Developer |

## Use of AI tools

Declared per brick, as the course requires. See the footer of each brick in `docs/agile/`.
