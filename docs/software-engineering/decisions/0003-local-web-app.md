# ADR 0003 — Local web app: FastAPI + plain HTML/JS + SQLite

**Status:** Accepted

## Context
The interface must be easy to demo on a laptop and usable on a phone screen; the data is personal; there's one developer.

## Options
1. Terminal app.
2. **Local web app** (Python server, browser UI).
3. React single-page app + hosted backend.
4. Telegram bot.

## Decision
We will run a FastAPI server on the user's machine that serves one HTML page with plain JavaScript (no build step), storing data in a local SQLite file.

## Consequences
- + Works in any browser, phone-width layout, browser notifications for reminders.
- + No build tools, no hosting cost, data stays on the user's machine.
- − Only reachable from the computer running it; reminders need the tab open. Action: online deployment is backlog item PB-10, to be decided in its own ADR.
- − SQLite allows one writer at a time — fine for one user, not for many.
