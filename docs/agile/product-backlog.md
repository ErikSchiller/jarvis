# Product backlog

Ordered by value — top is next. Re-ordered every Monday (see the Manifesto map in D2). Each item becomes a GitHub issue when it enters a sprint.

**Product Owner, Scrum Master and Developer:** Erik (solo project).

## Done

| ID | User story | Increment |
|---|---|---|
| PB-01 | As a busy student, I want to type a request in plain words in my browser so that I don't have to learn an app. | 1 · Web chat |
| PB-02 | As a busy student, I want to add a task in one sentence so that I capture it before I forget. | 2 · Tasks & reminders |
| PB-03 | As a busy student, I want Jarvis to remind me at a time I say ("tomorrow at 9") so that I don't need to set alarms. | 2 |
| PB-04 | As a busy student, I want to see and tick off my tasks in a side panel so that I can check my day at a glance. | 2 |
| PB-05 | As a user, I want to save and search notes by talking so that ideas don't get lost in chats with myself. | 3 · Notes & memory |
| PB-06 | As a user, I want Jarvis to remember facts about me so that I don't repeat myself every conversation. | 3 |
| PB-07 | As a user, I want to see and delete what Jarvis remembers so that I stay in control of my data. | 3 |
| PB-11 | As a user, I want to speak to Jarvis instead of typing so that I can use it while walking. | 4 · Voice |
| PB-12 | As a user, I want Jarvis to answer out loud so that I don't have to look at the screen. | 4 |
| PB-16 | As a student, I want to give Jarvis my PDFs and notes and ask questions about them so that I find answers in my own material, with the page to check. | 5 · Documents (RAG) |
| PB-08 | As a user, I want a short "what's my day" summary when I open Jarvis so that I start the day knowing what's due. | 6 · Day summary & routines |
| PB-09 | As a user, I want recurring reminders ("every Monday at 8") so that routines don't need re-entering. | 6 |

## Next (ordered)

| ID | User story | Value | Size | Notes |
|---|---|---|---|---|
| PB-17 | Fix DEF-03: a reminder moved to a time in the past should be refused, not fire at once. | High | XS | Issue #17 |
| PB-10 | As a phone user, I want to open Jarvis from my phone away from my laptop so that I can use it on the go. | High | M | Deploy online + password protection; own ADR first |
| PB-18 | As a student, I want Jarvis to turn my documents into quiz questions so that I can revise for exams. | Medium | M | Builds on PB-16 |
| PB-19 | As a user, I want to say "Hey Jarvis" and keep talking hands-free so that I don't need to click the mic. | Medium | M | Continuous listening |
| PB-13 | As a student, I want tasks grouped by subject or project so that my list stays readable. | Medium | S | Tags on tasks |
| PB-14 | As a user, I want a weekly review on Sunday (done, overdue, next week) so that I can plan. | Medium | M | |
| PB-15 | As a user, I want to export my notes and tasks so that my data isn't locked in. | Low | S | Markdown / CSV download |
| PB-20 | Refactor `TaskSkill.run` and `briefing` (V(G) 22). | Low | S | Tech debt, issue #19 |

## Definition of Done

An item is done when:

1. It works in the running app — a user can do what the story says.
2. It has automated tests and `pytest` passes on GitHub Actions.
3. It's merged into `main` and its issue is closed on the board.
4. The [user guide](../user-guide.md) explains it if it changes how Jarvis is used.
5. Someone other than the developer has tried it, and their feedback is in the [sprint log](sprint-log.md).
