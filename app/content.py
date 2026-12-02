"""Load curriculum files from content/ into the content tables + search index.

Layout:
    content/topics/<topic>/topic.yaml        topic, sections, skills
    content/topics/<topic>/lessons/*.md      YAML front-matter + Markdown body
    content/missions/*.yaml                  (phase 3)

The loader rebuilds content tables on every start. Learner tables are untouched,
so editing or adding a lesson never loses progress.
"""
from pathlib import Path
import json
import sqlite3

import yaml

TRACKS = {"foundations", "offensive", "ai"}
DIFFICULTIES = {"beginner", "intermediate", "advanced", "expert"}
LESSON_REQUIRED = ("id", "title", "section", "difficulty", "duration", "objectives")


class ContentError(ValueError):
    pass


def _front_matter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ContentError(f"{path}: missing YAML front-matter")
    _, meta, body = text.split("---\n", 2)
    return yaml.safe_load(meta) or {}, body.strip()


def _check_quiz(path: Path, quiz: list) -> None:
    for q in quiz:
        for key in ("id", "q", "options", "answer", "explain"):
            if key not in q:
                raise ContentError(f"{path}: quiz item missing '{key}'")
        if not 0 <= q["answer"] < len(q["options"]):
            raise ContentError(f"{path}: quiz '{q['id']}' answer index out of range")


def load_content(conn: sqlite3.Connection, content_dir: Path) -> dict:
    """Rebuild content tables. Returns counts. Raises ContentError on bad files."""
    topics_dir = content_dir / "topics"
    counts = {"topics": 0, "lessons": 0, "skills": 0}
    with conn:
        for table in ("lesson_skills", "lesson_prereqs", "lessons", "sections",
                      "skill_prereqs", "skills", "topics"):
            conn.execute(f"DELETE FROM {table}")
        conn.execute("DELETE FROM search_index WHERE kind = 'lesson'")

        lesson_ids: set[str] = set()
        for topic_file in sorted(topics_dir.glob("*/topic.yaml")):
            t = yaml.safe_load(topic_file.read_text(encoding="utf-8"))
            if t.get("track") not in TRACKS:
                raise ContentError(f"{topic_file}: track must be one of {sorted(TRACKS)}")
            conn.execute(
                "INSERT INTO topics(id,title,track,position,summary) VALUES (?,?,?,?,?)",
                (t["id"], t["title"], t["track"], t["position"], t.get("summary", "")),
            )
            counts["topics"] += 1
            sections = {}
            for i, s in enumerate(t.get("sections", [])):
                sid = f"{t['id']}/{s['id']}"
                sections[s["id"]] = sid
                conn.execute("INSERT INTO sections VALUES (?,?,?,?)", (sid, t["id"], s["title"], i))
            for sk in t.get("skills", []):
                conn.execute("INSERT INTO skills VALUES (?,?,?)", (sk["id"], sk["title"], t["id"]))
                for req in sk.get("requires", []):
                    conn.execute("INSERT INTO skill_prereqs VALUES (?,?)", (sk["id"], req))
                counts["skills"] += 1

            for pos, md in enumerate(sorted((topic_file.parent / "lessons").glob("*.md"))):
                meta, body = _front_matter(md)
                missing = [k for k in LESSON_REQUIRED if k not in meta]
                if missing:
                    raise ContentError(f"{md}: missing fields {missing}")
                if meta["difficulty"] not in DIFFICULTIES:
                    raise ContentError(f"{md}: bad difficulty '{meta['difficulty']}'")
                if meta["section"] not in sections:
                    raise ContentError(f"{md}: unknown section '{meta['section']}'")
                if meta["id"] in lesson_ids:
                    raise ContentError(f"{md}: duplicate lesson id '{meta['id']}'")
                lesson_ids.add(meta["id"])
                quiz = meta.get("quiz", [])
                _check_quiz(md, quiz)
                conn.execute(
                    "INSERT INTO lessons VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (meta["id"], t["id"], sections[meta["section"]], meta["title"],
                     meta["difficulty"], int(meta["duration"]), pos,
                     json.dumps(meta["objectives"]), json.dumps(quiz),
                     meta.get("next"), body, str(md.relative_to(content_dir))),
                )
                for req in meta.get("prerequisites", []):
                    conn.execute("INSERT INTO lesson_prereqs VALUES (?,?)", (meta["id"], req))
                for skill, weight in (meta.get("skills") or {}).items():
                    conn.execute("INSERT INTO lesson_skills VALUES (?,?,?)",
                                 (meta["id"], skill, float(weight)))
                conn.execute(
                    "INSERT INTO search_index(kind,ref_id,title,body) VALUES ('lesson',?,?,?)",
                    (meta["id"], meta["title"], body),
                )
                counts["lessons"] += 1

        # Dangling references are content bugs: fail loudly at startup.
        bad = conn.execute(
            "SELECT lesson_id, requires_id FROM lesson_prereqs "
            "WHERE requires_id NOT IN (SELECT id FROM lessons)").fetchall()
        if bad:
            raise ContentError(f"unknown prerequisite lessons: {[tuple(r) for r in bad]}")
        bad = conn.execute(
            "SELECT lesson_id, skill_id FROM lesson_skills "
            "WHERE skill_id NOT IN (SELECT id FROM skills)").fetchall()
        if bad:
            raise ContentError(f"lessons reference unknown skills: {[tuple(r) for r in bad]}")
        # Prerequisites are a hard lock, so a cycle would lock lessons forever.
        cycle = _find_cycle(conn.execute("SELECT lesson_id, requires_id FROM lesson_prereqs"))
        if cycle:
            raise ContentError(f"prerequisite cycle: {' -> '.join(cycle)}")
        counts["achievements"] = _load_achievements(conn, content_dir / "achievements.yaml")
    return counts


ACHIEVEMENT_RULES = {"lessons_completed", "lessons_mastered", "reviews_passed", "perfect_quizzes",
                     "skills_mastered", "active_days", "best_streak", "comebacks", "level",
                     "topic_completed"}


def _load_achievements(conn: sqlite3.Connection, path: Path) -> int:
    """Achievements are data: one rule per achievement, e.g. {lessons_completed: 10}."""
    conn.execute("DELETE FROM achievements")
    if not path.exists():
        return 0
    items = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    topics = {r[0] for r in conn.execute("SELECT id FROM topics")}
    seen: set[str] = set()
    for pos, a in enumerate(items):
        for key in ("id", "title", "description", "rule", "xp"):
            if key not in a:
                raise ContentError(f"{path}: achievement missing '{key}': {a}")
        if a["id"] in seen:
            raise ContentError(f"{path}: duplicate achievement '{a['id']}'")
        seen.add(a["id"])
        if not isinstance(a["rule"], dict) or len(a["rule"]) != 1:
            raise ContentError(f"{path}: '{a['id']}' rule must have exactly one key")
        (rule, value), = a["rule"].items()
        if rule not in ACHIEVEMENT_RULES:
            raise ContentError(f"{path}: '{a['id']}' unknown rule '{rule}'")
        if rule == "topic_completed":
            if value not in topics:
                raise ContentError(f"{path}: '{a['id']}' references unknown topic '{value}'")
        elif not (isinstance(value, int) and value > 0):
            raise ContentError(f"{path}: '{a['id']}' threshold must be a positive integer")
        conn.execute("INSERT INTO achievements VALUES (?,?,?,?,?,?,?)",
                     (a["id"], a["title"], a["description"], rule, str(value), int(a["xp"]), pos))
    return len(items)


def _find_cycle(edges) -> list[str] | None:
    graph: dict[str, list[str]] = {}
    for a, b in edges:
        graph.setdefault(a, []).append(b)
    state: dict[str, int] = {}  # 1 = on current path, 2 = finished

    def visit(node: str, path: list[str]) -> list[str] | None:
        state[node] = 1
        for nxt in graph.get(node, []):
            if state.get(nxt) == 1:
                return path[path.index(nxt):] + [nxt]
            if nxt not in state and (found := visit(nxt, path + [nxt])):
                return found
        state[node] = 2
        return None

    for start in graph:
        if start not in state and (found := visit(start, [start])):
            return found
    return None
