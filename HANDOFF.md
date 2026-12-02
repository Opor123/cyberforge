# HANDOFF — CyberForge Personal Edition

## 1. Goal
Build CyberForge: a self-hosted, single-learner cybersecurity academy (RPG-style) that takes the user
from beginner to expert ethical hacker / red teamer, then into AI security (attack + defense).
Full spec: `docs/BRIEF.md`. Agreed changes to that spec: see `CLAUDE.md` → "Project decisions".

## 2. Current state
**Phases 0–2 done and pushed (`44b5f73`). Concurrency fix applied, 55/55 tests passing (not yet committed). Phase 3 planned, not started.**
- **Fix (uncommitted):** server log showed `IndexError` in `state.py` on `/api/recommendations`. Cause: one shared
  sqlite3 connection (`check_same_thread=False`) used by sync endpoints running in parallel threads → cursors and
  transactions interleave. Fix: `asyncio.Lock` middleware in `app/main.py` serialises `/api` requests.
  Repro test: `tests/test_concurrency.py` (240 parallel GETs). Fails without the fix.
- FastAPI app starts, runs migrations (001–003), loads content + achievements, syncs XP, serves the frontend.
- RPG: derived XP ledger, levels + red-team ranks, data-driven achievements, rest-day streaks,
  Profile page, level/streak strip + recent activity on Today, XP breakdown after each check.
- Content loader validates lesson files, fails loudly on bad references and on prerequisite cycles.
- Deterministic learning engine in `app/engine/` (mastery, SM-2, recommendations with reasons).
- Facility UI: Today (recommendations, reviews, topic mastery), Academy (tracks, search, topic tree with
  filters and lock reasons), lesson reader + knowledge check, Skill matrix (depth levels + history sparkline).
- Starter content: `content/topics/networking` (3 lessons). Short-form; Phase 8 expands to the 25-field format.

Run (Windows dev laptop uses `.venv`): `pip install -r requirements-dev.txt && pytest -q && uvicorn app.main:app --port 8600`
For a throwaway DB while testing, set `CF_DATA_DIR` to a temp folder (keeps `data/` untouched).

### Phase 1 decisions (agreed with user)
- **Completion:** a lesson with a quiz completes when one submission scores ≥ 70%. A quiz-less lesson completes via "Mark complete".
- **Prerequisites are a hard lock:** `GET /lessons/{id}` returns metadata + `missing` but no body/quiz; start/complete/quiz return 423.
- **Mastery (computed on read, never stored as truth):** lesson = (0.2·completed + 0.8·EMA(quiz scores, α=0.5)) × retention.
  Retention = 1 until a review is due, then `max(0.5, exp(-overdue/interval))`. Quiz-less lessons: 0.5 when completed.
  Skill = weighted mean of its lessons (front-matter weights). Topic = mean of its skills that have lessons.
  Bands: <0.2 novice, <0.5 apprentice, <0.8 adept, ≥0.8 master. Weak = attempted and < 0.6.
- **SM-2:** score→quality table aligned to the pass mark (≥0.9→5, ≥0.8→4, ≥0.7→3, ≥0.5→2, >0→1, 0→0); q<3 = lapse (interval 1 day).
  Schedule starts on completion. A due review always updates it; an early retake only counts if it fails.
  Failing a review never un-completes a lesson.
- **Recommendations (in order):** review_due → weak (prerequisites first) → in_progress → next unlocked (active topics first). Locked lessons are never recommended.
- **No XP in Phase 1.** Phase 2 can derive XP from `lesson_progress` / `quiz_submissions` history.
- Time comes from `app.state.now` (UTC, `YYYY-MM-DD HH:MM:SS`), so tests can time-travel.

### Phase 2 decisions (agreed with user)
- **XP is derived, not hand-awarded.** `app/engine/rewards.sync()` inserts every earned-but-unrecorded entry;
  `UNIQUE(reason, ref_id)` makes it idempotent. Runs after each quiz/complete and at startup (= backfill,
  stamped with the original event time). Ledger is append-only; mastery decay never removes XP.
- **Values** (all in `app/engine/xp.py`): lesson complete 50/100/200/400 by difficulty; lesson first reaches
  master (≥0.8) +50% of that; due review passed 20×tier, failed 5; skill reaches master 150; achievements per YAML.
  Early retakes and failed first attempts: 0.
- **Level** = floor(√(xp/50)) + 1. Rank every 5 levels: Recruit, Apprentice Operator, Operator, Specialist,
  Senior Operator, Team Lead, Red Team Lead, Principal, Adversary Architect, Ghost (46+).
- **Reviews:** `quiz_submissions.was_due` marks due reviews (only those earn review XP). Pre-003 rows were
  estimated: passed review submissions, max one per lesson per day.
- **Streaks:** active day = completed lesson or any knowledge-check submission, in server local time
  (`CF_UTC_OFFSET` overrides; tests pin UTC+7). Up to 2 missed days in a row are rest. Total active days never drops.
  "Welcome back" achievement for returning after 7+ days away.
- **Achievements** live in `content/achievements.yaml`: one rule each (`lessons_completed`, `lessons_mastered`,
  `reviews_passed`, `perfect_quizzes`, `skills_mastered`, `active_days`, `best_streak`, `comebacks`, `level`,
  `topic_completed`). Loader validates rule type, threshold and topic id.
- **Deferred:** daily missions / weekly challenges / boss investigations → Phase 3; facility customisation →
  Phase 7; spendable skill points dropped (would bypass hard locks and "rewards reflect learning").

### Phase 3 plan (agreed so far)
- Existing schema: `missions` content table (001, safe to drop/recreate) and `mission_attempts` learner table.
- Migration 004: recreate `missions` with `kind` (standard|boss), `topic_id`, `summary`, `position`; new learner
  table `mission_hints(mission_id, task_id, hint_index, revealed_at)`; `mission_attempts.answer` (normalised text).
- Mission YAML: `id, title, kind, topic, difficulty, requires: {lessons: [...]}, skills, briefing, scenario,
  background, objectives, evidence: [{title, kind, body}], tasks: [{id, prompt, xp, answers: [sha256...],
  match: normal|exact, hints: [...], explain}]`. Fictional org, `.example` domains, RFC 5737 IPs.
- Answer check: hash = `sha256("<mission>/<task>/" + normalised)`; normal = NFKC, trim, casefold, collapse spaces;
  `hmac.compare_digest`. Explanations only returned for solved tasks; hint text only once revealed.
- **Hints (decided):** staged, in order; cost 10% / 20% / 30% of task XP (cumulative), task pays at least 25%.
  Wrong answers cost nothing. Hints after solving are free.
- **Daily/weekly (decided):** daily = 3 small goals picked from learner state (due review, a mission task,
  a lesson), bonus XP when all 3 are done; weekly = one featured unsolved mission per ISO week with a bonus.
  Missing a day never costs anything.
- **Boss (decided):** one multi-stage capstone per topic, tasks unlock in order, locked until the topic's skills
  reach adept (≥ 0.5). Big XP + achievement.
- XP via `rewards.sync()`: `mission_task` (ref `mission/task`, stamped at first correct attempt, minus hint costs
  revealed before it), `mission_complete` (ref mission id), `daily` (ref `daily:YYYY-MM-DD`), `weekly`
  (ref `weekly:YYYY-Www`). New achievement rules: `missions_completed`, `bosses_defeated`, `hintless_missions`,
  `dailies_completed`, `weeklies_completed`.
- Endpoints: `GET /missions`, `GET /missions/today`, `GET /missions/{id}` (423 if locked),
  `POST /missions/{id}/tasks/{task}/answer`, `POST /missions/{id}/tasks/{task}/hint`.
- New files: `app/engine/missions.py` (pure), `app/routers/missions.py`, `app/tools/hash_answer.py`,
  `frontend/js/views/{missions,mission}.js`, `content/missions/*.yaml`, `tests/test_missions.py`, `tests/test_phase3.py`.
- **Still open:** answer storage — hashes in YAML via helper (recommended; loader rejects plaintext) vs plaintext
  hashed at load.

## 3. Active files
| File | Purpose |
|---|---|
| `app/main.py` | app factory, startup (migrate + load content) |
| `app/config.py` | settings, `CF_*` env overrides |
| `app/db.py` | sqlite connection + migration runner |
| `app/content.py` | content loader + validation + FTS indexing |
| `app/clock.py` | UTC time helpers |
| `app/migrations/001_init.sql`, `002_learning.sql` | schema (002: quiz_submissions, mastery_snapshots, extra columns) |
| `app/engine/sm2.py`, `mastery.py` | pure SM-2 and mastery math |
| `app/engine/state.py` | loads learner state, derives mastery/locks, skill tiers |
| `app/engine/recommend.py` | ordered recommendation rules with reason strings |
| `app/routers/system.py`, `academy.py` | health; topics/lessons (with status, lock, mastery), search |
| `app/routers/progress.py` | `POST /lessons/{id}/start`, `/complete`, `/quiz` (server grading) |
| `app/routers/engine.py` | `GET /progress`, `/recommendations`, `/reviews`, `/skills`, `/skills/{id}/history` |
| `app/migrations/003_rpg.sql` | `quiz_submissions.was_due`, `achievements` table, XP time index |
| `app/engine/xp.py`, `streaks.py` | pure: XP values, level curve, ranks; streak + comeback maths |
| `app/engine/rewards.py` | `sync()` (XP + achievements), `stats()`, ledger labels |
| `app/routers/profile.py` | `GET/PATCH /profile`, `GET /xp`, `/achievements`, `/activity` |
| `content/achievements.yaml` | 16 starter achievements |
| `frontend/` | `index.html`, `css/base.css` (theme tokens), `js/app.js` (hash router), `js/api.js`, `js/ui.js`, `js/views/{home,academy,topic,lesson,skills,profile}.js` |
| `tests/` | `test_phase0.py`, `test_engine.py` (pure), `test_phase1.py` (API), `test_rpg.py` (pure), `test_phase2.py` (API), fixtures: `demo` + `extra` topics + `achievements.yaml` |

### UI design tokens (keep consistent in later phases)
Bedrock `#15141b`, slab `#1d1c26`, seam `#2d2b3a`, text `#e8e5f0`, violet `#a78bfa` (actions/mastery),
signal blue `#7cb7ff` (time-based things only: reviews). Headings Bahnschrift/DIN stack, body Segoe UI/Noto
stack, system fonts only. Sentence case, no all-caps labels. Shared 4-segment mastery meter (`ui.meter`).
Skill matrix metaphor: depth levels (Surface, Level −1, …).

### Content format
`content/topics/<topic>/topic.yaml`:
```yaml
id: networking
title: Networking
track: foundations        # foundations | offensive | ai
position: 2
summary: ...
sections: [{id: fundamentals, title: Fundamentals}]
skills: [{id: net.tcp, title: TCP, requires: [net.ip]}]
```
`content/topics/<topic>/lessons/NN-name.md`: YAML front-matter (`id, title, section, difficulty,
duration, objectives, prerequisites, skills: {skill_id: weight}, next, quiz: [{id,q,options,answer,explain}]`)
then the Markdown body. The body must cover the 25 lesson fields in BRIEF §7 (as headings).

## 4. Changes made
- Created project skeleton, schema, loader, API, tests, placeholder frontend.
- Renamed "Domain" → "Topic"; hierarchy is Topic → Section → Lesson.
- Copied original spec to `docs/BRIEF.md`; added `CLAUDE.md` with rules and decisions.
- Phase 1: migration 002, `app/engine/`, progress + engine routers, academy router annotated with
  learner state, cycle check in loader, full facility UI, networking starter topic, 25 new tests.
  `test_phase0.py` updated: schema version 2, fixture counts now 2 topics / 4 lessons / 4 skills.
- Phase 2: migration 003, `xp.py`, `streaks.py`, `rewards.py`, profile router, startup XP sync, achievements
  loader, `CF_UTC_OFFSET` setting, Profile view + Today strip + quiz reward note, 22 new tests.
  `test_phase0.py`: schema version 3, counts include 5 achievements; `conftest.py` pins tz to UTC+7.

## 5. Failed attempts
- Could not create the GitHub repo from the cloud session (no permission); user created it.
- Cloud session could read but not push to `Opor123/cyberforge` (Claude GitHub App not authorised).
  Decision: continue on the user's laptop with Claude Code and push from there.
- Laptop `.venv` was missing packages at the start of Phase 1; `pip install -r requirements-dev.txt` fixed it.
- Headless Edge screenshots: Edge enforces a ~492px minimum viewport, so a 390px screenshot looks clipped.
  Use ≥500px for mobile checks.

## 6. Next steps
Approved topic list (27 topics, each beginner → expert):
- Foundations: 1 Computers & OS · 2 Networking · 3 Linux · 4 Windows & PowerShell · 5 Programming for Security · 6 Web Technologies · 7 Security Fundamentals · 8 Cryptography
- Ethical hacking: 9 Recon & OSINT · 10 Network & Service Exploitation · 11 Web App Hacking · 12 Linux PrivEsc · 13 Windows PrivEsc · 14 Active Directory & Identity Attacks · 15 Password Attacks · 16 Exploit Development · 17 Reverse Engineering · 18 Malware Analysis · 19 Wireless & IoT · 20 Cloud & Containers · 21 Supply Chain · 22 Detection & Incident Response · 23 Red Team Operations & Reporting
- AI security: 24 ML & LLM Foundations · 25 Attacking AI Systems · 26 Defending AI Systems · 27 AI Red Team Capstone

Phases (user chose: build everything, no partial delivery):
1. ~~Academy UI + progress + quiz grading + learning engine + Skill Matrix~~ — done, pushed.
   Not covered yet from BRIEF §8, carry forward: adaptive difficulty, personalised practice, exercise/hint
   tracking (arrives with missions in Phase 3), bookmarks (Phase 6).
2. ~~RPG: XP ledger, levels, achievements, streaks~~ — done, pushed (`44b5f73`).
   Phase 3 should add: daily missions + weekly challenges + boss investigations, mission XP
   (new `reason` values in `rewards.sync`, e.g. `mission_task`), mission rule types for achievements.
3. Mission/CTF engine from `content/missions/*.yaml`, hashed answers, staged hints.
4. Workshop tools (browser-side) + Simulation Lab (fake FS/terminal, no host exec).
5. AI Mentor: 4 modes, FTS context, Ollama proxy, offline fallback.
6. Knowledge Vault: notes + revisions, glossary, bookmarks.
7. Settings, backup/restore, export, LAN login, systemd + nginx, install script.
8. Curriculum writing for all 27 topics (can run alongside phases 1–7), tests, code review, docs, feature completion report.

## 7. Rules
- If you need to change the code, ask before committing.
- When editing code, don't give the whole file — only the part that changes, so it can be used with Find & Replace in VS Code. New files: give the whole file.
- Don't rush into coding; diagnose or plan first if needed.
- Ask questions if your confidence drops.
- When this chat gets long or starts to drift, update this file and give the prompt to start a new chat.
