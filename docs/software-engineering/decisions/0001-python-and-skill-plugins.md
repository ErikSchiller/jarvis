# ADR 0001 — Python, and one plugin per skill

**Status:** Accepted (the keyword-matching part is superseded by [ADR 0002](0002-claude-as-the-brain.md))

## Context
The product grows one feature per increment and has to be readable by one developer and by the graders.

## Options
1. One big module with if/else per command.
2. **A `Skill` class per feature, registered in one list.**
3. A full plugin framework (entry points, dynamic loading).

## Decision
We will use Python 3.11+ and one `Skill` subclass per feature, registered in `skills/__init__.py`, because it keeps each increment in its own file without the weight of a framework.

## Consequences
- + New increment = new file + its tests; old skills are untouched.
- + Each skill is testable on its own with an in-memory database.
- − Skills share one database connection; a badly written skill could touch another's tables. Action: each skill only queries its own tables (checked in review).
