# CS 330 — Software Engineering side of the project

How Jarvis is specified, designed, built and tested.

| File | What it is |
|---|---|
| [`requirements.md`](requirements.md) | Functional and non-functional requirements, traced to user stories and tests |
| [`architecture.md`](architecture.md) | Components, data flow, sequence of one message |
| [`decisions/`](decisions/) | Architecture Decision Records — one file per important choice |
| [`testing.md`](testing.md) | Test strategy and how to run the tests |

## Bricks (graded)

CS 330 bricks live directly in `docs/` with the name the lab gives them, and are graded by git tag:

| Lab | File | Tag |
|---|---|---|
| Lab 01 | [`../01-charter-vision.md`](../01-charter-vision.md) | `block1` |
| Lab 03 | [`../03-process.md`](../03-process.md) | `block3` (optional `block3-draft` first) |

Tag a brick when it's final:

```bash
git tag block3
git push origin block3
```

## Workflow

1. Every piece of work starts as an issue (User story or Bug template).
2. Work is committed with a message that says which increment or brick it belongs to.
3. Tests must pass on GitHub Actions; `main` always runs.
