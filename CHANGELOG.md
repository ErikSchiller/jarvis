# Changelog

## [0.6.0] — Increment 6: day summary and routines
- Daily briefing the first time Jarvis opens each day (today / overdue / rest)
- Repeating reminders: daily, weekdays, weekly, monthly — DST-safe, month-end clamping (built with TDD)
- Fixed DEF-02 (ticking a routine early) and DEF-04 (missed weekly routine shown as today)
- Brick 7 testing: coverage, black-box sheet + runner, V(G) tool, defect issues

## [0.5.0] — Increment 5: documents (RAG)
- Upload PDF / .md / .txt; chunking with overlap; local multilingual embeddings (fastembed)
- Hybrid search (SQLite FTS5 + cosine) fused with RRF; answers cite file and page
- Docs tab, drag-and-drop upload, safe Markdown in replies
- Fixed DEF-01 (keyword search missed word variants)

## [0.4.0] — Increment 4: voice
- Talk to Jarvis (mic button, Ctrl + M) and hear replies; EN/ES; browser Web Speech API

## [0.3.0] — Increment 3: notes and memory
- Notes: save, append, search, read, delete — by chat and in the side panel
- Memory: Jarvis remembers facts about the user in every conversation; view and delete in the panel

## [0.2.0] — Increment 2: tasks and reminders
- Tasks by chat; reminders in natural language, browser notifications
- Side panel with Tasks tab
- Skills can bring their own web routes

## [0.1.0] — Increment 1: web chat
- Web chat with Claude as the brain (FastAPI + plain HTML/JS)
- Skill plugin system, SQLite storage, `.env` settings
- Tests with a fake Claude client; CI on 3 OS × 2 Python versions

## [0.0.1] — Sprint 0
- Repo structure for DIG 123 and CS 330, brick templates, board, CI
