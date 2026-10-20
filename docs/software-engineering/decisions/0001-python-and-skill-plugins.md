# ADR 0001 — Python, and one plugin per skill

**Date:** 2026-10-20 · **Status:** Accepted

## Context
We need something the whole team can read, that runs anywhere, and that grows one feature per sprint.

## Decision
- Python 3.11+, standard library only for the core.
- Each ability is a separate `Skill` class registered with the core.
- Start with simple keyword matching; add a language-model API later behind the same interface.

## Consequences
- + New increment = new file + its test. Low risk of breaking older features.
- + Works offline and with no API key for the first increments.
- − Keyword matching only understands fixed phrases until the language-model skill lands.
