"""Read-only views of the learning engine: progress, recommendations, reviews, skills."""
from fastapi import APIRouter, HTTPException, Query, Request

from ..engine import mastery as M
from ..engine import state as S
from ..engine.recommend import recommend

router = APIRouter(tags=["engine"])


def _state(request: Request) -> S.State:
    return S.load(request.app.state.db, request.app.state.now())


@router.get("/progress")
def progress(request: Request):
    st = _state(request)
    topics = []
    for r in request.app.state.db.execute("SELECT id, title, track FROM topics ORDER BY position"):
        ids = [l for l in st.lessons if st.lessons[l].topic_id == r["id"]]
        m = st.topic_mastery.get(r["id"], 0.0)
        topics.append({**dict(r), "lessons": len(ids),
                       "completed": sum(st.completed(l) for l in ids),
                       "mastery": m, "band": M.band(m)})
    return {
        "lessons_total": len(st.lessons),
        "completed": sum(st.completed(l) for l in st.lessons),
        "started": sum(st.status(l) == "started" for l in st.lessons),
        "reviews_due": sum(st.is_due(l) for l in st.schedule),
        "topics": topics,
    }


@router.get("/recommendations")
def recommendations(request: Request, limit: int = Query(5, ge=1, le=20)):
    return recommend(_state(request), limit)


@router.get("/reviews")
def reviews(request: Request):
    st = _state(request)
    due, upcoming = [], []
    for lid, row in sorted(st.schedule.items(), key=lambda kv: kv[1]["due_at"]):
        if lid not in st.lessons:
            continue  # lesson removed from content; keep the data, hide the row
        item = {"lesson_id": lid, "title": st.lessons[lid].title,
                "topic_title": st.lessons[lid].topic_title, "due_at": row["due_at"],
                "interval_days": row["interval_days"], "repetitions": row["repetitions"],
                "overdue_days": round(st.overdue_days(lid), 1),
                "last_score": (st.scores.get(lid) or [None])[-1],
                "mastery": st.lesson_mastery[lid]}
        (due if st.is_due(lid) else upcoming).append(item)
    return {"due": due, "upcoming": upcoming}


@router.get("/skills")
def skills(request: Request):
    st = _state(request)
    tiers = S.skill_tiers(st.skills)
    topics = {r["id"]: r["title"] for r in
              request.app.state.db.execute("SELECT id, title FROM topics ORDER BY position")}
    out = []
    for sid, sk in st.skills.items():
        m = st.skill_mastery[sid]
        attempted = any(st.attempted(l) for l in sk.lessons)
        out.append({
            "id": sid, "title": sk.title, "topic_id": sk.topic_id,
            "topic_title": topics.get(sk.topic_id, sk.topic_id), "tier": tiers[sid],
            "requires": sk.requires,
            "lessons": [{"id": l, "title": st.lessons[l].title, "status": st.status(l)}
                        for l in sk.lessons],
            "lessons_completed": sum(st.completed(l) for l in sk.lessons),
            "mastery": m, "band": M.band(m), "attempted": attempted,
            "weak": attempted and m < M.WEAK,
            "locked": bool(sk.lessons) and not any(st.unlocked(l) for l in sk.lessons),
        })
    return {"topics": [{"id": k, "title": v} for k, v in topics.items()], "skills": out,
            "bands": [{"min": lo, "name": n} for lo, n in reversed(M.BANDS)], "weak_line": M.WEAK}


@router.get("/skills/{skill_id}/history")
def skill_history(skill_id: str, request: Request):
    db = request.app.state.db
    if not db.execute("SELECT 1 FROM skills WHERE id = ?", (skill_id,)).fetchone():
        raise HTTPException(404, "skill not found")
    rows = db.execute("SELECT mastery, created_at FROM mastery_snapshots WHERE skill_id = ? "
                      "ORDER BY created_at, id", (skill_id,)).fetchall()
    return [dict(r) for r in rows]
