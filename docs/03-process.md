# CS 330 · Brick 3 — Process Decision Record, Life-Cycle Map & First Estimate

**Team:** ______ · **Product:** Jarvis · **Date:** ______ · **Members present:** ______ · **Scribe:** ______

<!--
  Definition of Done (Lab 03 §5) — tick before tagging block3:
  [ ] Header filled
  [ ] §0 tools + one reason each; AI use declared (tool + what for) or "none"
  [ ] §1 model, 3 arguments, drawback, rebuttal + answer, winning model
  [ ] §2 status; ≥5 checkable facts; 3–5 drivers; ≥3 options × 2 pros + 2 cons; "We will…"; ≥2 gains; ≥2 costs each with action; revisit trigger
  [ ] §3 map Sep 22 → end, phases, Bricks 1/3/5/7, Mid-Term, Dec workshops, deadline; 5 IEEE 1074 groups each with a real activity + date
  [ ] §4 size list; E, D, P with working; capacity in person-months; gap sentence; one scoping decision
  [ ] Fictional people and data only
  [ ] Tag block3 pushed; link + tag posted on Blackboard
  The facts in §2 and the hours in §4 must come from the team.
-->

## 0. Tools and techniques

| Tool / technique | Used for | Why this one |
|---|---|---|
| GitHub | Repository, tags, board | … |
| Mermaid | Life-cycle map inside this file | … |
| `tools/cocomo.py` | Computing E, D, P (and re-checking with a 2nd tool, Step 8) | … |
| … | … | … |

**AI use:** … (tool, and what for — or "none")

## 1. Model Fair notes

- **Model we defended:** …
- **Our three arguments:**
  1. …
  2. …
  3. …
- **Its biggest honest drawback:** …
- **Rebuttal we received:** "…" — **Our answer:** …
- **Model that won the vote:** …

## 2. Process decision record

**Status:** Proposed / Accepted

### Context (≥ 5 checkable facts)

1. …
2. …
3. …
4. …
5. …

### Decision drivers (most important first)

1. …
2. …
3. …

### Options considered

| Model | Pros (for Jarvis) | Cons (for Jarvis) | Score vs drivers (optional) |
|---|---|---|---|
| … | + … <br> + … | − … <br> − … | |
| … | + … <br> + … | − … <br> − … | |
| … | + … <br> + … | − … <br> − … | |

### Decision

We will use … because …

### Consequences

- **Gain:** …
- **Gain:** …
- **Cost / risk:** … → **Action:** …
- **Cost / risk:** … → **Action:** …

We will revisit this decision if …

## 3. Life-cycle map

```mermaid
gantt
    title Jarvis — life cycle
    dateFormat  YYYY-MM-DD
    axisFormat  %d %b

    section Phases (our model)
    Phase / increment 1        :p1, 2026-09-22, 2026-10-19
    Phase / increment 2        :p2, after p1, 28d

    section Course
    Brick 1                    :milestone, b1, 2026-09-29, 0d
    Brick 3                    :milestone, b3, 2026-10-06, 0d
    Brick 5                    :milestone, b5, 2026-10-20, 0d
    Brick 7                    :milestone, b7, 2026-11-03, 0d
    Mid-Term                   :milestone, mt, 2026-11-17, 0d
    Finishing workshops        :w, 2026-12-01, 2026-12-15
    Final deadline             :milestone, dl, 2026-12-20, 0d
```

<!-- Replace the two phase bars with the phases of the model you chose. Check the chart draws on GitHub. -->

### IEEE Std 1074 — the five activity groups in our project

| Group | A real activity of our project | Date |
|---|---|---|
| Project management | … | … |
| Pre-development | … | … |
| Development | … | … |
| Post-development | … | … |
| Integral (whole project) | … | first day → last day |

## 4. First estimate and the gap

### Size list

| Piece | Est. lines of code |
|---|---|
| … | … |
| … | … |
| **Total** | … → **S = … KLOC** |

### Basic COCOMO, organic mode

- E = 2.4 × S^1.05 = 2.4 × … = **… person-months**
- D = 2.5 × E^0.38 = 2.5 × … = **… months**
- P = E ÷ D = … ÷ … = **… people**

Re-checked with: … (Step 8)

### Capacity

… members × … h/week × … weeks = … h ÷ 152 = **… person-months**

### Gap sentence

…

### Scoping decision (first input of Brick 5)

…
