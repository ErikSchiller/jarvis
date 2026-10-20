# DIG 123 · D2 — Product Vision Board

**Team:** Jarvis (solo — Erik) · **Lab:** 01
**Today's goal:** Product Vision v1 and an Agile fit check for Jarvis, on one page.

## Box 1 · Vision sentence

For **university students on our campus who combine classes with a job or a side project** who **lose track of small commitments during the day because they come up mid-class, mid-shift or on the metro**, **Jarvis** is a **web-based personal assistant you talk to** that **captures a task, reminder or note from one plain sentence in under ten seconds**.
Unlike **to-do apps that need menus, date pickers and folders, or a WhatsApp chat with yourself that nobody reminds you about**, our product **understands plain language, reminds you on its own and remembers what matters about you**.

Cold-read test passed with: _—_ · What they could not repeat: _—_

## Box 2 · Target users (3) and top-3 needs

Invented composites, not real people.

| User | Role | Situation | The moment the problem hits |
|---|---|---|---|
| **Working Lucía** | 2nd-year business student, works afternoons in a shop | Goes from class straight to a 4-hour shift; her phone stays in a locker | 21:30, leaving work, when she remembers the assignment she promised to send at 18:00 |
| **Founder Marco** | Computer science student running a small online side project | Ideas and to-dos arrive all day, from customers, classes and friends | Mid-lecture, when a customer message lands and he has nowhere quick to park it |
| **Erasmus Ana** | Exchange student, first semester in Madrid | New city, new university system, lots of one-off admin (residence card, bank, gym) | At the bank counter, when she can't remember which documents she was told to bring |

**Needs** (situations, not features):

1. Get a commitment out of my head in the few seconds I have before the next thing starts.
2. Be told at the right moment, without having to remember to check a list.
3. Find again something I was told or thought of days ago, without remembering where I put it.

## Box 3 · First three increments

| # | Week | Name | A user can… | Feedback from (who, how many, how) |
|---|---|---|---|---|
| 1 | 5 | Web chat | **ask** Jarvis anything in the browser and get an answer | 3 classmates, 10 minutes each after class, watching them use it |
| 2 | 6 | Tasks & reminders | **add** a task in one sentence and **get notified** at the time they said | Same 3 classmates use it for one week; 3 comments each in a GitHub issue |
| 3 | 7 | Notes & memory | **save** and **find** notes, and **tell** Jarvis facts it keeps for next time | 2 working students try it for a week; short interview on the Monday after |

## Box 4 · Manifesto map

| Value | Our practice (day · time · channel/place · length) |
|---|---|
| Individuals and interactions over processes and tools | Every **Tuesday after class**, a **10-minute in-person chat** with one of the test users about how they used Jarvis that week. |
| Working product over comprehensive documentation | Every increment ends with a **version anyone can run from the README in under 5 minutes**; a document alone is never "done". |
| Customer collaboration over contract negotiation | Test users write **3 comments per increment in a GitHub issue**; on **Monday at 18:00** I read them and turn each one into a backlog item or a reply. |
| Responding to change over following a plan | **Monday 18:00, 20 minutes**: I re-order the product backlog on the GitHub board from the latest comments before writing any code that week. |

## Box 5 · Two plans, one product (12 weeks)

| | Waterfall | Agile |
|---|---|---|
| Phases / increments | Requirements wk 1–2 · Design wk 3–5 · Build wk 6–9 · Test wk 10–11 · Release wk 12 | Inc. 1 wk 5 · Inc. 2 wk 6 · Inc. 3 wk 7 · Inc. 4 wk 9 · Inc. 5 wk 11 |
| First real-user contact | week 12 | week 5 |
| Feedback moments in 12 wk | 1 | 5 |
| Riskiest assumption | "Students will type their tasks to an assistant in plain words instead of using the to-do app they already have." | (same) |
| Caught in week | 12 | 6 |
| If it is wrong | The whole product is built around a chat nobody wants to use, with one week left to react. | Found in week 6 from the first week of real use; weeks 7–12 go to whatever users actually reach for (e.g. voice input or a quick-add button). |

## The Denning paragraph

The law Jarvis needs most is the **Law of the Customer**. Denning's claim is that every decision should be judged by the value it creates for the person using the product, not by what the team finds interesting to build. Two facts make that decisive for Jarvis. First, an assistant only works if people trust it with their day: one missed reminder or one wrongly understood "tomorrow at 9" and the user goes back to their old app, so reliability for the user has to come before any new feature. Second, our riskiest assumption is about behaviour — whether students will actually talk to an assistant instead of tapping through a to-do app — and only real users can confirm that. The Law of the Small Team matters less right now because the team is already as small as it gets: one person who owns the backlog, builds and tests. The Law of the Network matters least at this stage, because there is no wider organisation to coordinate with yet; it would matter if Jarvis grew into a campus-wide service with IT and student services involved.

---

**Footer**
Roles: Erik plays every role (Facilitator, Timekeeper, Scribe, Presenter; later Product Owner, Scrum Master, Developer) · Tools used: GitHub (repo, Projects board, issues), Markdown
Sprint Review — question asked: _—_ · Vote: _—_
Retro — start: … · stop: … · continue: …
Changed since D1? Team changed from a group to a solo project.
AI tools used for: drafting the text of this board with Claude (Anthropic), reviewed and edited by me.
