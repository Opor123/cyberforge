# Handoff — CyberForge

## 1. Goal
Build CyberForge Personal Edition: a self-hosted cybersecurity academy for one learner on an ASUS ZenBook (Ubuntu 24.04, 8 GB RAM, Ollama). It takes the learner from beginner to expert through foundations, then ethical hacking / red team, then AI security (attack + defense). Full spec: `docs/MASTER_PROMPT.md`. Decisions that override the spec: `CLAUDE.md`.

## 2. Current state
- **Phase 0 (skeleton): done.** 7/7 tests pass. The server starts; `/api/health`, `/api/topics`, `/api/topics/{id}`, `/api/lessons/{id}` and `/api/search` work.
- No real curriculum content yet (`content/topics/` is empty). Tests use `tests/fixtures/content`.
- The frontend is a placeholder shell (health + topic list only).

## 3. Active files
- `app/main.py`: app factory; lifespan runs migrations and loads content
- `app/config.py`: CF_* env settings
- `app/db.py`: sqlite3 connection (WAL, FKs) + migration runner
- `app/migrations/001_init.sql`: full schema for every phase (content tables + learner tables)
- `app/content.py`: YAML/Markdown loader with validation + FTS5 indexing
- `app/routers/system.py`, `app/routers/academy.py`
- `frontend/index.html`, `frontend/css/base.css`, `frontend/js/app.js`
- `tests/conftest.py`, `tests/test_phase0.py`, `tests/fixtures/content/...`

## 4. Changes made
- Created the repo structure, schema, content loader and read-only Academy API.
- Quiz answers are stripped from the lesson API (grading will be server-side).
- Search sanitises FTS5 syntax.
- The loader rebuilds content tables on every start and never touches learner tables (tested).

## 5. Failed attempts
- The cloud session could not push to GitHub (the Claude GitHub App had no write access), so work continues in local Claude Code.
- `gh repo create` is not available from the cloud session.

## 6. Next steps
1. **Phase 1, Academy + learning engine:** quiz submit/grade endpoint, lesson start/complete, mastery per skill (accuracy, hints, attempts), SM-2 review schedule, prerequisite-aware "next lesson" recommendation that returns a human-readable reason. Tests for each.
2. **Real UI:** facility theme (dark charcoal, violet accents, subtle blue), hash router, Command Center, Academy views. Use the frontend-design / ui-ux-pro-max skills if available.
3. **Curriculum:** write `topic.yaml` for all 27 topics (sections + skills), then the lessons, beginner → expert. Start with 02 Networking and 03 Linux.
4. Phases 2–8 as listed in `docs/MASTER_PROMPT.md` and `CLAUDE.md`: RPG/XP, missions/CTF, workshop + simulation lab, AI mentor (Ollama proxy, 4 modes, FTS context, offline fallback), vault, settings/backup/LAN auth/systemd/nginx, final tests, docs and feature report.

## 7. Rules
- If you need to change the code, ask before committing it.
- When you edit code, don't give the whole file; give only the part that changes so I can use find and replace in VS Code. New files can be given in full.
- Don't rush into coding. If you need to diagnose or plan first, that's fine.
- Ask questions if your confidence drops.
- Before committing, show the structure and review the output.
