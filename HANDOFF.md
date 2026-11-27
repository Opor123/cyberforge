# HANDOFF — CyberForge Personal Edition

## 1. Goal
Build CyberForge: a self-hosted, single-learner cybersecurity academy (RPG-style) that takes the user
from beginner to expert ethical hacker / red teamer, then into AI security (attack + defense).
Full spec: `docs/BRIEF.md`. Agreed changes to that spec: see `CLAUDE.md` → "Project decisions".

## 2. Current state
**Phase 0 (skeleton) — done, 7/7 tests passing.**
- FastAPI app starts, runs migrations, loads content, serves the frontend.
- Full database schema exists (`app/migrations/001_init.sql`) for all later phases.
- Content loader validates lesson files and fails loudly on bad references.
- Endpoints: `GET /api/health`, `/api/topics`, `/api/topics/{id}`, `/api/lessons/{id}`, `/api/search?q=`.
- Frontend is a placeholder shell (lists topics). No real curriculum content yet.

Run: `pip install -r requirements-dev.txt && pytest -q && uvicorn app.main:app --port 8600`

## 3. Active files
| File | Purpose |
|---|---|
| `app/main.py` | app factory, startup (migrate + load content) |
| `app/config.py` | settings, `CF_*` env overrides |
| `app/db.py` | sqlite connection + migration runner |
| `app/content.py` | content loader + validation + FTS indexing |
| `app/migrations/001_init.sql` | schema |
| `app/routers/system.py`, `academy.py` | API |
| `frontend/` | `index.html`, `css/base.css`, `js/app.js` (placeholder) |
| `tests/` | `conftest.py`, `test_phase0.py`, `fixtures/content/` |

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

## 5. Failed attempts
- Could not create the GitHub repo from the cloud session (no permission); user created it.
- Cloud session could read but not push to `Opor123/cyberforge` (Claude GitHub App not authorised).
  Decision: continue on the user's laptop with Claude Code and push from there.

## 6. Next steps
Approved topic list (27 topics, each beginner → expert):
- Foundations: 1 Computers & OS · 2 Networking · 3 Linux · 4 Windows & PowerShell · 5 Programming for Security · 6 Web Technologies · 7 Security Fundamentals · 8 Cryptography
- Ethical hacking: 9 Recon & OSINT · 10 Network & Service Exploitation · 11 Web App Hacking · 12 Linux PrivEsc · 13 Windows PrivEsc · 14 Active Directory & Identity Attacks · 15 Password Attacks · 16 Exploit Development · 17 Reverse Engineering · 18 Malware Analysis · 19 Wireless & IoT · 20 Cloud & Containers · 21 Supply Chain · 22 Detection & Incident Response · 23 Red Team Operations & Reporting
- AI security: 24 ML & LLM Foundations · 25 Attacking AI Systems · 26 Defending AI Systems · 27 AI Red Team Capstone

Phases (user chose: build everything, no partial delivery):
1. Academy UI + progress + quiz grading + learning engine (mastery, SM-2 review, recommendations with reasons) + Skill Matrix. Use the frontend-design / ui-ux-pro-max skills for the facility UI.
2. RPG: XP ledger, levels, achievements, streaks (no penalty for breaks).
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
