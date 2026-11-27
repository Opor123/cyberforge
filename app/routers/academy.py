"""Curriculum browsing and search, annotated with the learner's progress."""
import json
import re

import markdown
from fastapi import APIRouter, HTTPException, Query, Request

from ..engine import mastery as M
from ..engine import state as S

router = APIRouter(tags=["academy"])
_MD = markdown.Markdown(extensions=["fenced_code", "tables", "toc"])


def _db(request: Request):
    return request.app.state.db


def _state(request: Request) -> S.State:
    return S.load(_db(request), request.app.state.now())


@router.get("/topics")
def list_topics(request: Request):
    st = _state(request)
    rows = _db(request).execute(
        "SELECT t.*, (SELECT COUNT(*) FROM lessons l WHERE l.topic_id = t.id) AS lesson_count "
        "FROM topics t ORDER BY position").fetchall()
    out = []
    for r in rows:
        m = st.topic_mastery.get(r["id"], 0.0)
        done = sum(st.completed(l) for l, v in st.lessons.items() if v.topic_id == r["id"])
        out.append({**dict(r), "completed": done, "mastery": m, "band": M.band(m)})
    return out


@router.get("/topics/{topic_id}")
def get_topic(topic_id: str, request: Request):
    db = _db(request)
    topic = db.execute("SELECT * FROM topics WHERE id = ?", (topic_id,)).fetchone()
    if not topic:
        raise HTTPException(404, "topic not found")
    st = _state(request)
    sections = []
    for s in db.execute("SELECT * FROM sections WHERE topic_id = ? ORDER BY position", (topic_id,)):
        lessons = db.execute(
            "SELECT id, title, difficulty, duration_min FROM lessons "
            "WHERE section_id = ? ORDER BY position", (s["id"],)).fetchall()
        sections.append({**dict(s), "lessons": [
            {**dict(l), "status": st.status(l["id"]), "locked": not st.unlocked(l["id"]),
             "missing": [{"id": m, "title": st.lessons[m].title if m in st.lessons else m}
                         for m in st.missing_prereqs(l["id"])],
             "mastery": st.lesson_mastery[l["id"]],
             "review_due": st.is_due(l["id"])}
            for l in lessons]})
    m = st.topic_mastery.get(topic_id, 0.0)
    return {**dict(topic), "mastery": m, "band": M.band(m), "sections": sections}


@router.get("/lessons/{lesson_id}")
def get_lesson(lesson_id: str, request: Request):
    db = _db(request)
    row = db.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    if not row:
        raise HTTPException(404, "lesson not found")
    st = _state(request)
    prereqs = [r[0] for r in db.execute(
        "SELECT requires_id FROM lesson_prereqs WHERE lesson_id = ?", (lesson_id,))]
    names = {r[0]: r[1] for r in db.execute("SELECT id, title FROM lessons")}
    missing = st.missing_prereqs(lesson_id)
    sched = st.schedule.get(lesson_id)
    out = {
        "id": row["id"], "title": row["title"], "topic_id": row["topic_id"],
        "section_id": row["section_id"], "difficulty": row["difficulty"],
        "duration_min": row["duration_min"], "objectives": json.loads(row["objectives"]),
        "prerequisites": prereqs, "next_lesson": row["next_lesson"],
        "prerequisite_titles": {p: names.get(p, p) for p in prereqs},
        "next_title": names.get(row["next_lesson"]),
        "status": st.status(lesson_id), "locked": bool(missing), "missing": missing,
        "mastery": st.lesson_mastery[lesson_id], "pass_score": M.PASS_SCORE,
        "review": {"due_at": sched["due_at"], "due": st.is_due(lesson_id),
                   "interval_days": sched["interval_days"]} if sched else None,
        "html": "", "toc": [], "quiz": [],
    }
    if missing:  # hard lock: no body or quiz until prerequisites are completed
        return out
    _MD.reset()
    out["html"] = _MD.convert(row["body_md"])
    out["toc"] = _MD.toc_tokens
    # Never send quiz answers to the browser; grading happens server-side.
    out["quiz"] = [{k: q[k] for k in ("id", "q", "options")} for q in json.loads(row["quiz"])]
    return out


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
