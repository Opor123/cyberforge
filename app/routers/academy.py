"""Curriculum browsing and search (read-only in phase 0)."""
import json
import re

import markdown
from fastapi import APIRouter, HTTPException, Query, Request

router = APIRouter(tags=["academy"])
_MD = markdown.Markdown(extensions=["fenced_code", "tables", "toc"])


def _db(request: Request):
    return request.app.state.db


@router.get("/topics")
def list_topics(request: Request):
    rows = _db(request).execute(
        "SELECT t.*, (SELECT COUNT(*) FROM lessons l WHERE l.topic_id = t.id) AS lesson_count "
        "FROM topics t ORDER BY position").fetchall()
    return [dict(r) for r in rows]


@router.get("/topics/{topic_id}")
def get_topic(topic_id: str, request: Request):
    db = _db(request)
    topic = db.execute("SELECT * FROM topics WHERE id = ?", (topic_id,)).fetchone()
    if not topic:
        raise HTTPException(404, "topic not found")
    sections = []
    for s in db.execute("SELECT * FROM sections WHERE topic_id = ? ORDER BY position", (topic_id,)):
        lessons = db.execute(
            "SELECT id, title, difficulty, duration_min FROM lessons "
            "WHERE section_id = ? ORDER BY position", (s["id"],)).fetchall()
        sections.append({**dict(s), "lessons": [dict(l) for l in lessons]})
    return {**dict(topic), "sections": sections}


@router.get("/lessons/{lesson_id}")
def get_lesson(lesson_id: str, request: Request):
    db = _db(request)
    row = db.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    if not row:
        raise HTTPException(404, "lesson not found")
    _MD.reset()
    html = _MD.convert(row["body_md"])
    prereqs = [r[0] for r in db.execute(
        "SELECT requires_id FROM lesson_prereqs WHERE lesson_id = ?", (lesson_id,))]
    # Never send quiz answers to the browser; grading happens server-side.
    quiz = [{k: q[k] for k in ("id", "q", "options")} for q in json.loads(row["quiz"])]
    return {
        "id": row["id"], "title": row["title"], "topic_id": row["topic_id"],
        "section_id": row["section_id"], "difficulty": row["difficulty"],
        "duration_min": row["duration_min"], "objectives": json.loads(row["objectives"]),
        "prerequisites": prereqs, "next_lesson": row["next_lesson"],
        "html": html, "toc": _MD.toc_tokens, "quiz": quiz,
    }


_SAFE = re.compile(r"[^\w\s-]", re.UNICODE)


@router.get("/search")
def search(request: Request, q: str = Query(min_length=2, max_length=100), limit: int = 20):
    # Strip FTS5 operators so user input can't break or abuse the query.
    terms = _SAFE.sub(" ", q).split()
    if not terms:
        return []
    match = " ".join(f'"{t}"*' for t in terms)
    rows = _db(request).execute(
        "SELECT kind, ref_id, title, snippet(search_index, 3, '<mark>', '</mark>', '…', 12) AS snippet "
        "FROM search_index WHERE search_index MATCH ? ORDER BY rank LIMIT ?",
        (match, min(limit, 50))).fetchall()
    return [dict(r) for r in rows]
