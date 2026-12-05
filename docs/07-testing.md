# CS 330 · Brick 7 — Test Plan v1, Code, Unit Tests, Coverage, Black-Box Tables & V(G)

**Team:** Jarvis (solo) · **Product:** Jarvis — a personal assistant you talk to · **Member:** Erik · **Scribe:** Erik

**Run every test with one command** (from the repository root, after `pip install -e ".[dev]"`):

```bash
pytest --cov=jarvis --cov-branch --cov-report=term-missing
```

That runs the 105 pytest tests — one of which, `tests/test_js.py`, runs the 8 JavaScript tests of the voice helpers (if Node.js is installed). GitHub Actions runs the same on Windows, macOS and Linux on every push.

## 0. Tools and techniques

| Tool / technique | Used for | Why this one |
|---|---|---|
| **pytest** | Unit and integration tests | The standard for Python; fixtures give every test its own fresh in-memory database |
| **pytest-cov** (coverage.py) | Statement and branch coverage | Plugs into the same one command; `--cov-branch` gives branch coverage |
| **Fake Claude client** (`tests/conftest.py`) | Testing the brain and tools without the real API | Free, fast and deterministic — the same input always gives the same result |
| **HashEmbedder** (`src/jarvis/rag.py`) | Testing semantic search without downloading the model | Deterministic stand-in with the same interface as the real model |
| **Node.js `node:test`** | Unit tests for the voice helpers in JavaScript | Built into Node, nothing to install |
| **Own tool `tools/vg.py`** | V(G) of every function, from the code's syntax tree | Counts decisions the same way every time; used to pick the function for §5 |
| **Own tool `tools/blackbox.py`** | Runs every row of `docs/07-blackbox.csv` through its linked test, fills *actual* and *status*, writes the tables in §4 | The sheet can't drift from the code: re-running it re-checks every case |
| **Mermaid** | Flow graph in §5 | Plain text in this file, drawn by GitHub |
| **GitHub Issues** | Defects, with `bug`, `severity:` and `priority:` labels | Same board as the rest of the project |
| **GitHub Actions** | Runs the suite on every push (3 OS × 2 Python versions + JS) | Catches platform problems (it caught a Windows timezone issue in October) |

**AI use:** Claude (Anthropic) helped write the code, the tests and this document. I can explain every line and every test; the defects in §6 were found by running the tests, not by the AI tool.

## 1. Test Plan v1

| Part | Plan |
|---|---|
| **Scope — in** | The rules of every skill (tasks, repeating reminders, briefing, notes, memory, documents/RAG), the brain's tool loop, the HTTP API, the voice helpers |
| **Scope — out** | The quality of Claude's own answers (it's an external service — checked in acceptance tests, not unit tests); browser speech recognition itself; the real embedding model in CI (220 MB download) |

| Type of testing | What | Who | When | Tool |
|---|---|---|---|---|
| **Unit** | One function or skill alone: `next_occurrence`, `chunk_text`, `rrf`, `briefing`, each tool | Erik | Written with the code (TDD for repeating reminders); run on every push | pytest, node:test |
| **Integration** | Parts together: HTTP API → brain → fake Claude → skill → SQLite | Erik | Every push | pytest + FastAPI TestClient |
| **System** | The whole app running in a browser against the requirements (upload a PDF, ask, get a cited answer; talk and hear the reply) | Erik | End of every increment, with real Claude and the real embedding model | Checklist in the sprint log + headless Chromium screenshots |
| **User acceptance** | Real users try it for a week and say if it meets their need (D2 Box 2) | 3 classmates (fictional names in the log) | Sprint Review after each increment | Comments in a GitHub issue, summarised in `docs/agile/sprint-log.md` |
| **Performance** | Answer time for a local action (< 1 s, NFR-01); document search over 1,000 chunks (< 300 ms) | Erik | Before the final release | Python `time.perf_counter` script |

**Entry criteria** — testing of an increment starts when its code is committed, it runs with `python -m jarvis`, and every new rule has at least one unit test.
**Exit criteria** — an increment is good enough when all tests pass on all CI platforms, statement coverage ≥ 85 % and branch coverage ≥ 75 %, no open defect has `severity: high`, and the system checklist passes.

**Defect process** — every failure becomes a GitHub issue titled `DEF-nn · …` with steps, expected and actual result, the label `bug`, a `severity:` label (how bad the effect is) and a `priority:` label (how soon to fix). The fix comes with the test that exposed it, so it can never come back unseen. Closed issues stay as the record.

## 2. Unit tests

105 pytest tests (one runs the 8 JavaScript tests); all pass. The twelve below are the core ones for this brick — each named after its behaviour and traced to a functional requirement.

| ID | Test (file::name) | Checks | FR |
|---|---|---|---|
| UT-01 | `test_recurring.py::test_weekdays_friday_skips_weekend_to_monday` | A weekday routine set on Friday comes back on Monday | FR-12 |
| UT-02 | `test_recurring.py::test_monthly_31st_clamps_to_end_of_february` | 31 Jan + 1 month = 28 Feb, not 3 March | FR-12 |
| UT-03 | `test_recurring.py::test_daily_keeps_local_time_across_dst_change` | 09:00 stays 09:00 when the clocks go back | FR-12 |
| UT-04 | `test_recurring.py::test_unknown_repeat_rejected[yearly]` | An unknown rule is refused (invalid class) | FR-12 |
| UT-05 | `test_briefing.py::test_reminder_exactly_now_counts_as_today` | Boundary: a reminder at the current minute is "Today" | FR-11 |
| UT-06 | `test_briefing.py::test_reminder_one_minute_ago_is_overdue` | Boundary: one minute earlier is "Overdue" | FR-11 |
| UT-07 | `test_rag.py::test_chunk_text_one_over_size_splits_in_two` | 801 characters with size 800 → two chunks | FR-14 |
| UT-08 | `test_rag.py::test_chunk_invalid_parameters_rejected[100-100]` | Overlap equal to size is refused | FR-14 |
| UT-09 | `test_rag.py::test_rrf_item_in_both_lists_wins` | A passage found by both searches ranks first | FR-15 |
| UT-10 | `test_rag.py::test_extract_rejects_files_over_20_mb` | 20 MB + 1 byte is refused | FR-13 |
| UT-11 | `test_rag.py::test_keyword_search_matches_word_variants` | "cancel" finds "cancelled" (regression for DEF-01) | FR-15 |
| UT-12 | `test_tasks.py::test_reminder_in_past_rejected` | A reminder in the past is refused | FR-06 |

**TDD cycle on my own code** — repeating reminders were built test-first, in three commits you can see in the history:
`TDD red: tests for recurring reminders` (tests fail: the function doesn't exist) → `TDD green: recurring reminders pass` (simplest code) → `TDD refactor: … named constants, add_months helper, one reschedule path` (same behaviour, still green).

## 3. Coverage

Measured with `pytest --cov=jarvis --cov-branch` (coverage.py).

| Measure | Covered | Total | % |
|---|---|---|---|
| **Statement coverage** | 848 | 956 | **88.7 %** |
| **Branch coverage** | 231 | 284 | **81.3 %** |

| File | Statements | Branches | Not covered, and why |
|---|---|---|---|
| `skills/tasks.py` | 182 / 186 | 62 / 66 | 142 empty time label; 178 invalid repeat given straight to `add_task` (Claude's tool schema already limits it to four values); 210 unknown tool name; 282 404 on a missing task in PATCH |
| `rag.py` | 120 / 144 | 39 / 44 | 154–187 `LocalEmbedder`: needs the real 220 MB model, so it's tested in the system test, not in CI (out of scope, §1) |
| `skills/documents.py` | 137 / 152 | 29 / 40 | 87–88, 153–155 fallback for a SQLite built without FTS5 (every platform we use has it); 212–218 `list_documents` tool text |
| `skills/notes.py` | 94 / 103 | 29 / 34 | Error branches for missing note/memory ids and two list endpoints |
| `brain.py` | 75 / 79 | 24 / 26 | 122 the "stuck after 8 tool rounds" message; 134–135 creating the real Anthropic client |
| `config.py` | 19 / 29 | 0 / 6 | `.env` loading — reads a real file on disk; checked manually at start-up |
| `__main__.py` | 0 / 18 | 0 / 6 | Starts the web server and opens the browser; covered by the system test |
| `setup_wizard.py` | 70 / 82 | 28 / 36 | The real network call to check a key (faked in tests), Ctrl+C handling, file permissions on macOS/Linux |

Coverage found one real gap: the `delete_task` tool had no test at all. `test_delete_task_by_chat` now covers it.

## 4. Black-box tables

Three use cases whose steps check a value — a time, a date rule, a file. Each input is split into equivalence classes (valid and **invalid**), plus the values on and just outside each edge. Source sheet: [`07-blackbox.csv`](07-blackbox.csv). *Actual* and *status* were filled by running `python tools/blackbox.py`, which runs the test linked to every row.

Reference time for UC-07: **Thursday 5 Nov 2026, 08:30**. Partitions for UC-07: *overdue* (before now) · *today* (now … 23:59) · *later* (00:00 tomorrow onward).

<!-- blackbox:start -->
#### UC-06 Set a repeating reminder (FR-12)

| ID | Input | Partition | Expected | Actual | Status |
|---|---|---|---|---|---|
| BB-01 | daily, from Thu 5 Nov 2026 09:00 | valid: daily | Fri 6 Nov 09:00 | Fri 6 Nov 09:00 | ✅ Pass |
| BB-02 | weekly, from Thu 5 Nov 09:00 | valid: weekly | Thu 12 Nov 09:00 | Thu 12 Nov 09:00 | ✅ Pass |
| BB-03 | weekdays, from Thu 5 Nov | valid: weekdays mid-week | Fri 6 Nov 09:00 | Fri 6 Nov 09:00 | ✅ Pass |
| BB-04 | weekdays, from Fri 6 Nov | boundary: last weekday of the week | Mon 9 Nov 09:00 | Mon 9 Nov 09:00 | ✅ Pass |
| BB-05 | weekdays, from Sat 7 Nov | boundary: just outside weekdays | Mon 9 Nov 09:00 | Mon 9 Nov 09:00 | ✅ Pass |
| BB-06 | monthly, from 5 Nov | valid: monthly | 5 Dec 09:00 | 5 Dec 09:00 | ✅ Pass |
| BB-07 | monthly, from 31 Jan 2027 | boundary: day 31 > days in next month | 28 Feb 2027 09:00 | 28 Feb 2027 09:00 | ✅ Pass |
| BB-08 | monthly, from 31 Jan 2028 | boundary: leap year | 29 Feb 2028 09:00 | 29 Feb 2028 09:00 | ✅ Pass |
| BB-09 | monthly, from 15 Dec 2026 | boundary: year end | 15 Jan 2027 09:00 | 15 Jan 2027 09:00 | ✅ Pass |
| BB-10 | daily, from Sat 24 Oct 2026 09:00 | boundary: clocks go back on 25 Oct | Sun 25 Oct 09:00 local (UTC+1) | Sun 25 Oct 09:00 local (UTC+1) | ✅ Pass |
| BB-11 | daily from 1 Nov, Jarvis off until 5 Nov 09:30 | valid: catch-up after downtime | Fri 6 Nov 09:00 | Fri 6 Nov 09:00 | ✅ Pass |
| BB-12 | "yearly" | invalid: unknown rule | error: unknown repeat | error: unknown repeat | ✅ Pass |
| BB-13 | "" (empty) | invalid: empty rule | error: unknown repeat | error: unknown repeat | ✅ Pass |

#### UC-07 See my day (FR-11)

| ID | Input | Partition | Expected | Actual | Status |
|---|---|---|---|---|---|
| BB-14 | reminder Wed 4 Nov 10:00 (now Thu 5 Nov 08:30) | valid: earlier day → overdue | listed under Overdue | listed under Overdue | ✅ Pass |
| BB-15 | reminder 08:30 (= now) | boundary: exactly now | listed under Today | listed under Today | ✅ Pass |
| BB-16 | reminder 08:29 | boundary: one minute before now | listed under Overdue | listed under Overdue | ✅ Pass |
| BB-17 | reminder 23:59 | boundary: last minute of today | listed under Today | listed under Today | ✅ Pass |
| BB-18 | reminder Fri 6 Nov 00:00 | boundary: first minute of tomorrow | not in Today; counted in 'more tasks' | not in Today; counted in 'more tasks' | ✅ Pass |
| BB-19 | no tasks at all | valid: empty list | "clean slate" message | "clean slate" message | ✅ Pass |

#### UC-08 Add a document (FR-13)

| ID | Input | Partition | Expected | Actual | Status |
|---|---|---|---|---|---|
| BB-20 | QueueLess.pdf (2 pages) | valid: PDF | 2 pages, page numbers 1 and 2 kept | 2 pages, page numbers 1 and 2 kept | ✅ Pass |
| BB-21 | notes.md | valid: Markdown | 1 part, no page number | 1 part, no page number | ✅ Pass |
| BB-22 | photo.png | invalid: unsupported type | error: unsupported file type | error: unsupported file type | ✅ Pass |
| BB-23 | broken.pdf (not a real PDF) | invalid: corrupt file | error: could not read the PDF | error: could not read the PDF | ✅ Pass |
| BB-24 | empty.txt (0 bytes) | boundary: empty file | error: file is empty | error: file is empty | ✅ Pass |
| BB-25 | text file of exactly 20 MB | boundary: on the size limit | accepted | accepted | ✅ Pass |
| BB-26 | text file of 20 MB + 1 byte | boundary: just over the limit | error: larger than 20 MB | error: larger than 20 MB | ✅ Pass |

**26 of 26 black-box cases pass.** Each row is run by the linked test in `docs/07-blackbox.csv`.
<!-- blackbox:end -->

## 5. White-box: flow graph and V(G) of `next_occurrence`

**Which function.** `tools/vg.py` ranks every function by V(G):

| V(G) | Function |
|---|---|
| 22 | `TaskSkill.run` — a flat dispatcher: one `if tool == …` per tool, each branch one call |
| 22 | `TaskSkill.briefing` — mostly formatting (`if` per section, conditional plurals) |
| 14 | `rag.chunk_text` |
| 12 | `Brain.reply`, `NoteSkill.run` |
| **9** | **`next_occurrence`** (`src/jarvis/skills/tasks.py`) |

The two at the top are dispatch and formatting code; their size is a refactoring signal, recorded as tech-debt issue #19, not a hard rule to analyse. I analysed `next_occurrence`, the business rule with the most decisions — every repeating reminder depends on it.

```python
def next_occurrence(at, repeat, after=None):
    if repeat not in REPEATS:                                   # D1
        raise ValueError(...)
    after = at if after is None else after                      # D2
    nxt, step = at, 0
    while nxt <= after and step < MAX_STEPS:                    # D3a, D3b
        step += 1
        if repeat == "monthly":                                 # D4
            nxt = add_months(at, step)
        elif repeat == "weekly":                                # D5
            nxt = nxt + timedelta(weeks=1)
        else:
            nxt = nxt + timedelta(days=1)
            while repeat == "weekdays" and nxt.weekday() >= SATURDAY:   # D6a, D6b
                nxt = nxt + timedelta(days=1)
    return nxt
```

Compound conditions are split into one node per simple condition (D3a/D3b, D6a/D6b).

```mermaid
flowchart TD
    N1{"N1 · repeat in REPEATS?"}
    N2["N2 · raise ValueError"]
    N3{"N3 · after is None?"}
    N4["N4 · after = at"]
    N5["N5 · keep after"]
    N6["N6 · nxt = at, step = 0"]
    N7{"N7 · nxt ≤ after?"}
    N8{"N8 · step < MAX_STEPS?"}
    N9{"N9 · step += 1 · monthly?"}
    N10["N10 · nxt = add_months(at, step)"]
    N11{"N11 · weekly?"}
    N12["N12 · nxt += 1 week"]
    N13["N13 · nxt += 1 day"]
    N14{"N14 · weekdays?"}
    N15{"N15 · weekday ≥ Saturday?"}
    N16["N16 · nxt += 1 day"]
    N17["N17 · return nxt"]
    N18(("N18 · exit"))
    N1 -- no --> N2 --> N18
    N1 -- yes --> N3
    N3 -- yes --> N4 --> N6
    N3 -- no --> N5 --> N6
    N6 --> N7
    N7 -- yes --> N8
    N7 -- no --> N17
    N8 -- yes --> N9
    N8 -- no --> N17
    N9 -- yes --> N10 --> N7
    N9 -- no --> N11
    N11 -- yes --> N12 --> N7
    N11 -- no --> N13 --> N14
    N14 -- yes --> N15
    N14 -- no --> N7
    N15 -- yes --> N16 --> N14
    N15 -- no --> N7
    N17 --> N18
```

**V(G) three ways — they agree:**

| Method | Working | V(G) |
|---|---|---|
| Edges − nodes + 2 | E = 25, N = 18 → 25 − 18 + 2 | **9** |
| Decisions + 1 | Predicate nodes N1, N3, N7, N8, N9, N11, N14, N15 = 8 → 8 + 1 | **9** |
| Regions of the graph | 8 closed regions (one per decision: the raise, the `after` diamond, the two loop exits, the month/week/day loop-backs, the weekend loop) + 1 outside region | **9** |
| `tools/vg.py` (cross-check) | AST count of `if`/`elif`/`while`/`and`/conditional expression | **9** |

**Basis paths and the test that covers each** — a baseline path, then each decision flipped once:

| Path | Nodes | Covered by |
|---|---|---|
| P1 baseline (daily, no `after`) | 1-3-4-6-7-8-9-11-13-14-7-17-18 | `test_daily_moves_one_day` |
| P2 invalid rule (flip D1) | 1-2-18 | `test_unknown_repeat_rejected` |
| P3 `after` given (flip D2) | 1-3-5-6-7-8-9-11-13-14-7-…-17-18 | `test_catches_up_after_jarvis_was_off` |
| P4 already after (flip D3a at once) | 1-3-5-6-7-17-18 | `test_returns_start_when_it_is_already_after_the_given_time` |
| P5 safety stop (flip D3b) | …-7-8-17-18 | `test_catch_up_loop_stops_at_safety_limit` |
| P6 monthly (flip D4) | …-8-9-10-7-17-18 | `test_monthly_same_day_next_month` |
| P7 weekly (flip D5) | …-9-11-12-7-17-18 | `test_weekly_moves_seven_days` |
| P8 weekdays, lands on a weekday (flip D6a) | …-13-14-15-7-17-18 | `test_weekdays_thursday_goes_to_friday` |
| P9 weekdays over a weekend (flip D6b) | …-13-14-15-16-14-15-16-14-15-7-17-18 | `test_weekdays_friday_skips_weekend_to_monday` |

P4 and P5 had no test when I drew the graph; both tests were written then.

## 6. Defects

| ID | Issue | Title | Severity | Priority | Found by | Status |
|---|---|---|---|---|---|---|
| DEF-01 | #15 | Keyword search misses word variants (cancel vs cancelled) | medium | high | unit test | Fixed + regression test |
| DEF-02 | #16 | Completing a routine before its time doesn't skip today's reminder | medium | high | unit test | Fixed + regression test |
| DEF-03 | #17 | `set_reminder` accepts a time in the past | low | medium | code review | **Open** — next sprint |
| DEF-04 | #18 | Briefing shows a missed weekly routine under Today | low | high | code review → test | Fixed + regression test |
| DEF-05 | #24 | Tool calls rejected by the real Claude API (extra fields sent back) | **high** | high | code review before first real-key run | Fixed + regression test with real SDK types |
| DEF-06 | #25 | A weekday routine created at the weekend fires that weekend | low | high | system test (demo data) | Fixed + regression test |

DEF-05 is the most instructive: every test passed because the fake Claude returned simpler objects than the real SDK — a test double that doesn't match the real thing hides defects. The regression test now uses the SDK's own classes.

Severity is how bad the effect is; priority is how soon it's fixed. DEF-04 is low severity (nothing is lost) but high priority, because the briefing is the first thing a user sees every day.

**Defect density** = defects ÷ KLOC = 6 ÷ 1.901 = **3.2 defects per thousand lines**
(1,901 non-blank lines of product code: 1,343 Python + 558 HTML/CSS/JS, counted with `grep -cv '^\s*$'`; tests and tools not counted).

## 7. Traceability

Every implemented functional requirement has at least one test. The full matrix, with the *test* column now filled, is in [`software-engineering/requirements.md`](software-engineering/requirements.md) (it plays the role of the Brick 5 matrix; it moves to `05-srs.md` with Brick 5).

| FR | Requirement (short) | Unit / integration | Black-box | Other testing |
|---|---|---|---|---|
| FR-01 – FR-02 | Chat + history | `test_server.py`, `test_brain.py` | — | System test |
| FR-03 | Add a task by chat | `test_claude_adds_task_end_to_end` | — | **Acceptance**: does real Claude understand "tomorrow at 9"? |
| FR-04 – FR-07 | Reminders, once, not in past, panel | `test_tasks.py` (UT-12) | — | System test (browser notification) |
| FR-08 | Notes | `test_notes_crud_and_search` | — | — |
| FR-09 – FR-10 | Memory | `test_notes_memory.py` | — | — |
| FR-11 | Daily briefing | `test_briefing.py` (UT-05, UT-06) | BB-14 … BB-19 | — |
| FR-12 | Repeating reminders | `test_recurring.py` (UT-01 … UT-04) | BB-01 … BB-13 | — |
| FR-13 | Add documents | `test_rag.py` (UT-10) | BB-20 … BB-26 | — |
| FR-14 – FR-15 | Chunking, hybrid search | `test_rag.py` (UT-07 … UT-09, UT-11) | — | **Performance**: search over 1,000 chunks |
| FR-16 – FR-17 | Cited answers, manage documents | `test_rag.py` end-to-end + HTTP | — | Acceptance with real PDFs |
| FR-18 – FR-19 | Voice in / out | `tests/js/voice.test.cjs` (8 tests) | — | **System** test in Chrome/Edge (speech can't run in CI) |

**Bricks 3, 5 and 7 side by side.** Brick 3 froze the scope at "Increments 1–4" and postponed voice. After Sprint 1 the Product Owner re-ordered the backlog: voice (Inc 4) and document search (Inc 5) moved ahead of the day summary (now Inc 6). I updated Brick 3's life-cycle map and scoping decision with a dated revision note, so all three bricks describe the same product.

## 8. The numbers

| Number | Value |
|---|---|
| Tests passing / total | **105 / 105** pytest (incl. the JS runner) · **8 / 8** JavaScript |
| Black-box cases passing / total | **26 / 26** (3 use cases) |
| Statement coverage | **88.7 %** (848 / 956) |
| Branch coverage | **81.3 %** (231 / 284) |
| V(G) of `next_occurrence` | **9** (three ways + tool) |
| Defects recorded | **6** (5 fixed with regression tests, 1 open) |
| Product code size | **1,901** non-blank lines (1.901 KLOC) |
| Defect density | **3.2 defects / KLOC** |
