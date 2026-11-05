# Sprint log

One entry per sprint, written at the Sprint Review + Retrospective.

---

## Sprint 0 — Team, vision, set-up

**Goal:** Decide the product, set up the way of working.

**Done**
- Product chosen: Jarvis, a personal assistant you talk to in the browser.
- Solo project: Erik is Product Owner, Scrum Master and Developer.
- GitHub repo, project board (Todo / In Progress / Done), issue templates, CI with tests on every push.
- Brick templates for DIG 123 and CS 330.

**Retro**
- Start: writing everything in the repo, not in loose files.
- Stop: —
- Continue: one board for both courses.

---

## Sprint 1 — First usable Jarvis (Increments 1–3)

**Goal:** A Jarvis a real person can use every day for tasks, reminders, notes and memory.

**Done**
- Increment 1 — Web chat with Claude as the brain (commit `Increment 1: web chat…`).
- Increment 2 — Tasks & reminders, side panel, browser notifications.
- Increment 3 — Notes & memory, Notes and Memory tabs.
- 24 automated tests; CI green on Windows, macOS, Linux.
- User guide with screenshots.

**Not done, and why**
- Feedback from real users other than the developer: pending — next step (see below).

**Review feedback (real users)**
- _To fill after classmates try it: who (type, not name), what they did, their three comments._

**Retro**
- Start: …
- Stop: …
- Continue: …

---

## Sprint 2 — Voice, documents and routines (Increments 4–6)

**Goal:** Make Jarvis something you can talk to, that knows your own documents, and that runs your routines.

**Backlog re-ordered at Sprint Planning:** voice (PB-11, PB-12) and document search (PB-16) moved above online access (PB-10), because they add the most value for students and don't need hosting. Brick 3 was updated with a revision note.

**Done**
- Increment 4 — Voice: mic button (Ctrl + M), replies read aloud, EN/ES. Browser speech only, no cost.
- Increment 5 — Documents (RAG): upload PDFs/notes, local embeddings, hybrid search, answers with (file, p. N).
- Increment 6 — Day summary once a day + repeating reminders (daily, weekdays, weekly, monthly), built with TDD (red → green → refactor commits).
- CS 330 Brick 7: test plan, 95 tests, coverage 89.6 % / 82.4 %, 26 black-box cases, V(G), 4 defects recorded (3 fixed).

**Not done, and why**
- DEF-03 (past time accepted by `set_reminder`) — low severity, moved to Sprint 3 as PB-17.
- User feedback round — still pending (issue #14).

**Review feedback (real users)**
- _To fill after classmates try voice and documents: who (type, not name), what they did, three comments each._

**Retro**
- Start: writing the failing test first for every rule, not only for repeating reminders — it found DEF-02 in minutes.
- Stop: changing the plan without writing it down — the Brick 3 revision note should have been written at Sprint Planning.
- Continue: one commit per increment, so each one can be shown and rolled back on its own.

---

## Sprint 3 — Feedback, fixes and online access

**Goal:** _Decide at Sprint Planning; candidates PB-17 (DEF-03), PB-10 (open Jarvis from the phone), PB-18 (quiz from documents)._

**Planned:** …
**Done:** …
**Review feedback:** …
**Retro — start / stop / continue:** … / … / …
