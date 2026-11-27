# CyberForge — rules for Claude

Read `HANDOFF.md` first, then `docs/BRIEF.md` (original full spec) as needed.

## Working rules
- Ask before committing. Before a commit, show the folder structure / changed files and wait for approval.
- When editing an existing file, show only the changed part (find-and-replace friendly), not the whole file. New files: give the whole file.
- Don't rush into coding. Diagnose or plan first when needed.
- Ask questions when confidence drops. Ask questions that help the user review their own thinking.
- Keep code clean, small and easy for a human or another agent to edit.
- Work in phases. After each phase: run `pytest -q`, check logs, verify manually, update `HANDOFF.md`.
- Never overwrite learner data (`data/`). Never delete working features without approval.

## Project decisions (already agreed)
- Single learner, personal use. Runs on localhost / home LAN. No public web domain.
- Curriculum structure: **Topic → Section → Lesson** (not "Domain"). Subtopics are headings inside a lesson.
- Every topic goes **beginner → intermediate → advanced → expert**.
- Direction: ethical hacking / red team as the backbone, AI security (attack + defense) as the final track.
  Each topic ends with an offensive angle: how it works → how it breaks → how to test it → how it's fixed.
  Tools are taught from the inside, with "build a mini version in Python" exercises.
- Practice targets: browser simulation labs now; isolated Docker labs later (optional phase). Map topics to legal platforms (HTB, TryHackMe, PortSwigger Academy).
- Boundaries (from the brief): no deployable malware, credential stealers, or AV/EDR evasion kits aimed at real systems.
- Stack: FastAPI + stdlib sqlite3 (no SQLAlchemy) + numbered SQL migrations + Markdown/YAML content + vanilla JS. SQLite FTS5 for search and AI context (no vector DB).
- AI: Ollama via backend proxy only, on-demand, `keep_alive` to unload; app must work with Ollama off. AI never writes progress/mastery.
- Hardware target: 8 GB RAM ZenBook, Ubuntu 24.04. Keep idle RAM low.
- Git: build everything on the dev laptop first, push to GitHub `Opor123/cyberforge`, then `git clone` on the ZenBook server.
