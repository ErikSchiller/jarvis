# CS 330 · Brick 3 — Process Decision Record, Life-Cycle Map & First Estimate

**Team:** Jarvis (solo) · **Product:** Jarvis — a personal assistant you talk to · **Member:** Erik · **Scribe:** Erik

## 0. Tools and techniques

| Tool / technique | Used for | Why this one |
|---|---|---|
| GitHub (repo, Projects board, issues, tags) | All bricks, code, tasks, grading tags | One place for both courses; the board doubles as the Agile board for DIG 123 |
| Mermaid (Gantt) | Life-cycle map in section 3 | Plain text inside this file, drawn by GitHub, versioned with everything else |
| Own script `tools/cocomo.py` | Computing E, D, P and capacity with every intermediate number | The lab suggests building a tool; it is unit-tested against the lab's worked example (7.6 / 5.4 / 1.4) |
| Python one-liner (second tool) | Re-checking E, D, P (Step 8) | Independent from the script's formatting code |
| Line count of the real code (`grep -cv '^\s*$'`) | Grounding the size list | Increments 1–3 already exist, so part of the size is measured, not guessed |

**AI use:** Claude (Anthropic) was used to draft this document and the code it describes. Every fact about the team and its hours comes from me; I can explain every line.

## 1. Model Fair notes

_To complete with my notes from the class debate._

- **Model I defended:** …
- **Three arguments:** 1. … 2. … 3. …
- **Its biggest honest drawback:** …
- **Rebuttal received:** "…" — **My answer:** …
- **Model that won the vote:** …

## 2. Process decision record

**Status:** Accepted (solo project — one member, one vote)

### Context

1. The team is **one person**, who is also the Product Owner, the tester and the first user.
2. The course rhythm gives the project **100 minutes of Studio + 120 minutes of Home Sprint a week = 3 h 40 min/week**, about **51 hours** over 14 weeks.
3. The **core** of the product is stable (tasks, reminders, notes, memory), but **which details matter** — how people phrase reminders, whether they want a day summary or voice — is unknown until people use it.
4. The **biggest technical risk** is that the language model turns phrases like "tomorrow at 9" or "in 20 minutes" into the wrong reminder time; the **biggest human risk** is that students keep using their usual to-do app instead of talking to an assistant.
5. A user can look at the product **every day** (the developer uses it himself) and classmates can try it **once a week after class**.
6. The product depends on a **paid external API** (Claude), so every message has a small cost.
7. Fixed dates: Brick 5 and Brick 7 milestones, the Mid-Term, and the final deadline of 20 December 2026.

### Decision drivers (most important first)

1. Working software in a user's hands early — the riskiest assumption is about behaviour.
2. Tolerance for changing details without rework.
3. Little paperwork — one person cannot run a heavy process.
4. Fits the brick calendar.

### Options considered

| Model | Pros (for Jarvis) | Cons (for Jarvis) | Score vs drivers 1–4 (1–5 each) |
|---|---|---|---|
| **Waterfall** | + Clear phases that map to bricks · + Easy to explain at the Mid-Term | − First real use only at the end, so the behaviour risk is found too late · − Changes in how people phrase things mean redoing the whole design | 1 · 1 · 3 · 4 = **9** |
| **Incremental** | + Each increment is usable on its own (chat → tasks → notes) · + The skill-plugin architecture lets a new increment add files without touching old ones | − Needs a stable core architecture early · − Later increments (voice, deployment) may force changes to the server | 5 · 4 · 4 · 4 = **17** |
| **Prototyping** | + Fast way to learn how people talk to an assistant · + The UI is a big part of the product | − Quick prototype code tends to stay and rot · − Without a plan for increments it never becomes a finished product by December | 4 · 5 · 4 · 2 = **15** |
| **Spiral** | + Explicitly targets the two big risks · + Each loop can include a prototype | − Formal risk analysis per loop is too heavy for one person · − Hard to fit to fixed brick dates | 3 · 4 · 1 · 2 = **10** |

### Decision

**We will use an incremental process with weekly user feedback** (Agile/Scrum-style sprints from DIG 123), **because** the core needs are clear but the details are not, a user can try the product every week, and the skill-plugin architecture makes each increment an independent, testable addition.

### Consequences

- **Gain:** a real user had a working Jarvis (chat, tasks, reminders, notes, memory) after Sprint 1, so the behaviour risk is tested months before December.
- **Gain:** each increment is a separate commit with its own tests, so a broken new feature can't silently break an old one (CI runs 24 tests on every push).
- **Cost / risk:** the early architecture (one local server, SQLite, no login) may not fit later increments like deployment online. → **Action:** keep storage and web layer behind small interfaces (`Storage`, `Skill.router()`), and decide deployment in its own decision record before building it.
- **Cost / risk:** with no full requirements document, scope can keep growing. → **Action:** the product backlog is re-ordered every Monday and only the top items enter a sprint; anything else waits.
- **Cost / risk:** reminder times may be wrong when the model misreads a phrase. → **Action:** times are always sent to the model with the current local date-time, past times are rejected by the code, and Jarvis confirms the exact time in its reply so the user can catch errors.

**We will revisit this decision if** two sprints in a row end without a user other than the developer trying the new increment.

## 3. Life-cycle map

Life cycle (stages): concept → requirements → design → construction → testing → deployment → use and maintenance. Process model (order): those stages repeated once per increment.

```mermaid
gantt
    title Jarvis — incremental life cycle (Sep 22 → Dec 20, 2026)
    dateFormat  YYYY-MM-DD
    axisFormat  %d %b

    section Concept
    Vision, users, needs (D2, Brick 1)     :c1, 2026-09-22, 2026-10-19

    section Increments
    Inc 1–3 chat, tasks, notes, memory     :i1, 2026-10-20, 1d
    Feedback round 1 (classmates)          :f1, 2026-10-21, 2026-11-02
    Inc 4–6 voice, documents (RAG), day summary + recurring :i4, 2026-11-03, 2026-11-16
    Inc 7 from backlog (online access?)    :i7, 2026-11-17, 2026-11-30
    Feedback round 2                       :f2, 2026-11-24, 2026-12-07

    section Course
    Brick 1                                :milestone, b1, 2026-09-29, 0d
    Brick 3                                :milestone, b3, 2026-10-06, 0d
    Brick 5                                :milestone, b5, 2026-10-20, 0d
    Brick 7                                :milestone, b7, 2026-11-03, 0d
    Mid-Term                               :milestone, mt, 2026-11-17, 0d
    Finishing workshops                    :w, 2026-12-01, 2026-12-15
    Final deadline                         :milestone, dl, 2026-12-20, 0d
```

### IEEE Std 1074 — the five activity groups in this project

| Group | A real activity of this project | Date |
|---|---|---|
| Project management | Set up the GitHub board, product backlog and issue per brick; weekly backlog re-ordering | From Oct 20, every Monday |
| Pre-development | Explore the concept and users (D2 Vision Board); decide to reuse Claude instead of building language understanding | Sep 22 – Oct 19 |
| Development | Requirements, architecture and code of Increments 1–6 (chat, tasks & reminders, notes & memory, voice, documents, day summary) | Oct 20 (Inc 1–3), Nov 3–16 (Inc 4–6), Nov 17 (Inc 7) |
| Post-development | Installation and use: user guide, `.env` set-up, running on a user's laptop; final release | Oct 20 (guide), Dec 20 (release) |
| Integral (whole project) | Automated tests on every push (GitHub Actions), decision records, documentation, configuration management in Git | First day → last day |

## 4. First estimate and the gap

### Size list

| Piece | Lines of code | Measured / estimated |
|---|---|---|
| Chat page (HTML, CSS, JS) | 300 | measured (303) |
| Web server and API | 70 | measured (68) |
| Brain — Claude agent loop | 110 | measured (111) |
| Storage + settings | 90 | measured (87) |
| Tasks & reminders skill | 165 | measured (165) |
| Notes & memory skills | 180 | measured (180) |
| Day summary + recurring reminders (Inc 4) | 200 | estimated |
| Online deployment + password (PB-10) | 120 | estimated |
| Voice in / out (PB-11, PB-12) | 120 | estimated |
| Tests | 400 | 217 measured + 183 estimated |
| **Total** | **1,755** | **S = 1.755 KLOC** |

### Basic COCOMO, organic mode

- E = 2.4 × S^1.05 = 2.4 × 1.755^1.05 = 2.4 × 1.81 = **4.3 person-months**
- D = 2.5 × E^0.38 = 2.5 × 4.3^0.38 = 2.5 × 1.75 = **4.4 months**
- P = E ÷ D = 4.3 ÷ 4.4 = **1.0 people**

Re-checked with a second tool (Python one-liner): E = 4.33 person-months.

### Capacity

1 member × 3.67 h/week × 14 weeks = 51 h ÷ 152 h/person-month = **0.34 person-months** — which the same formula turns into about **0.16 thousand lines**.

### Gap sentence

Basic COCOMO asks **4.3 person-months** for a 1,755-line Jarvis and I have **0.34** — the model assumes code written by hand by full-time professionals, while about 1,200 of those lines (Increments 1–3 with their tests) already exist because they were built with AI assistance, which COCOMO 81 doesn't account for. So the real constraint is not writing code but testing it with users and understanding every line.

### Scoping decision (first input of Brick 5)

**Scope is frozen to Increments 1–4** (chat, tasks & reminders, notes & memory, then day summary + recurring reminders). **Voice and online deployment are postponed**: they enter a sprint only if Sprint 2 shows, from my measured pace, that there is time left before the finishing workshops.

### Revision after Sprint 1 (Product Owner decision)

The scoping decision above froze scope to Increments 1–4 and postponed voice. Sprint 1 went faster than the estimate (the gap sentence explains why: much of the code was AI-assisted), so the backlog was re-ordered: **voice (Inc 4), document search with sources (Inc 5) and the day summary + repeating reminders (Inc 6)** were built in Sprint 2. **Online deployment stays postponed.** The life-cycle map above shows the new order. This is the incremental model working as chosen in section 2: the plan changed at a sprint boundary, not in the middle of one.
