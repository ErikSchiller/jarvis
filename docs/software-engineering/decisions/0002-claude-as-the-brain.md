# ADR 0002 — Claude API with tool use as the brain

**Status:** Accepted · supersedes the keyword matching in ADR 0001

## Context
Users phrase the same request many ways ("remind me…", "don't let me forget…", "tomorrow at 9", "in 20 min"). Keyword rules can't keep up, and building language understanding is out of scope for one person in one semester.

## Options
1. Keyword / regex rules.
2. A free local model (Ollama).
3. **Claude API with tool use.**

## Decision
We will use the Claude API with tool use: each skill describes its actions as tools, Claude decides which to call with which arguments, and our code executes them. Default model `claude-sonnet-5-5`, configurable in `.env`.

## Consequences
- + Understands free text in any language, including dates and times relative to "now".
- + Adding a feature = describing new tools; no parsing code.
- − Costs money per message. Action: cheaper model selectable (`claude-haiku-5-5`); history limited to the last 20 messages.
- − Needs internet and an API key. Action: clear error in the UI when the key is missing; the user guide explains how to get one.
- − The model can misread a time. Action: current local time in every prompt, past times rejected in code, exact time confirmed back to the user.
