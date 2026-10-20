# CS 330 — Software Engineering side of the project

How Jarvis is specified, designed, built and tested.

| File | What it is |
|---|---|
| [`requirements.md`](requirements.md) | Functional and non-functional requirements, traced to user stories |
| [`architecture.md`](architecture.md) | How the system is put together, with diagram |
| [`decisions/`](decisions/) | Architecture Decision Records (ADRs): one short file per important choice |
| [`testing.md`](testing.md) | Test strategy and how to run the tests |

## Workflow

1. Every piece of work starts as an **issue** (user story or bug template).
2. Work happens on a **branch** named `feature/<issue-number>-short-name`.
3. A **pull request** closes the issue (`Closes #12`). Tests must pass (GitHub Actions) before merge.
4. `main` always runs.

## Bricks (graded)

CS 330 bricks live directly in `docs/` with the name the lab gives them, and are graded by git tag:

| Lab | File | Tag |
|---|---|---|
| Lab 01 | [`../01-charter-vision.md`](../01-charter-vision.md) | `block1` |
| Lab 03 | [`../03-process.md`](../03-process.md) | `block3` (optional `block3-draft` first) |

To tag a brick when it's final:

```bash
git tag block3
git push origin block3
```
