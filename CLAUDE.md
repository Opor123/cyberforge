# CyberForge — rules for Claude Code

Full original brief: `docs/MASTER_PROMPT.md`. Current progress: `Handoff.md`.
Decisions below **override** the brief where they differ.

## Working rules (from the owner)
- Ask before committing. Before a commit, show the file/folder structure and the main changes.
- When editing an existing file, show only the part that changes (find-and-replace friendly), not the whole file. New files: show the whole file.
- Don't rush into coding. Diagnose and plan first when needed.
- Ask questions whenever your confidence drops. Ask questions that help the owner review their own thinking.
- Keep code clean and easy for a human or an agent to edit. No token-wasting boilerplate.
- When the chat starts to lose track or hallucinate, stop and write a fresh `Handoff.md` plus a prompt to start a new session.

## Decisions already made
- Single private learner. No public web domain; runs on localhost / home LAN on the ZenBook (Ubuntu 24.04, 8 GB RAM, Ollama with qwen3.5:4b and llama3.2).
- Curriculum is **Topic → Section → Lesson** (not Domain/Subject/Module). Subtopics are headings inside a lesson.
- Every topic runs **beginner → expert**.
- Direction: foundations → **ethical hacking / red team** (understand, use and build tools; every topic ends with how it breaks, how to test it, how to fix it) → **AI security, attack and defense**, as the final track.
- Practice targets are only local labs, simulations and legal platforms (HTB, TryHackMe, PortSwigger Academy). No ready-to-use malware, credential stealers or AV-evasion kits for real systems.
- Local Lab Mode: browser simulation now; isolated Docker labs are a later optional phase.
- Delivery: the whole curriculum in one build (not batches), continued across sessions via `Handoff.md`.
- Stack: FastAPI + stdlib `sqlite3` (no SQLAlchemy) + numbered SQL migrations + vanilla HTML/CSS/JS (no build step). Search and AI context retrieval use SQLite FTS5 (no vector DB).

## Topic map (27 topics)
Foundations: 1 Computers & OS · 2 Networking · 3 Linux · 4 Windows & PowerShell · 5 Programming for Security · 6 Web Technologies · 7 Security Fundamentals · 8 Cryptography
Ethical hacking: 9 Recon & OSINT · 10 Network & Service Exploitation · 11 Web App Hacking · 12 Linux PrivEsc · 13 Windows PrivEsc · 14 Active Directory & Identity Attacks · 15 Password Attacks · 16 Exploit Development · 17 Reverse Engineering · 18 Malware Analysis · 19 Wireless & IoT · 20 Cloud & Containers · 21 Supply Chain · 22 Detection & Incident Response · 23 Red Team Operations & Reporting
AI security: 24 ML & LLM Foundations · 25 Attacking AI Systems · 26 Defending AI Systems · 27 AI Red Team Capstone

## Commands
- Install: `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt`
- Test: `python -m pytest -q`
- Run: `uvicorn app.main:app --host 127.0.0.1 --port 8600`

## Content format
- `content/topics/<topic>/topic.yaml`: `id, title, track (foundations|offensive|ai), position, summary, sections[{id,title}], skills[{id,title,requires[]}]`
- `content/topics/<topic>/lessons/NN-slug.md`: YAML front-matter `id, title, section, difficulty, duration, prerequisites[], skills{id: weight}, objectives[], next, quiz[{id,q,options[],answer,explain}]`, then a Markdown body following the 25-field lesson structure in the brief (section 7).
- The loader fails loudly on bad or dangling references. Never invent references or citations.
