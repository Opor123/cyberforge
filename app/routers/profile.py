"""Operator profile: level, rank, XP ledger, achievements, streak, recent activity."""
from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field

from ..engine import mastery as M
from ..engine import rewards
from ..engine import state as S
from ..engine import xp as X

router = APIRouter(tags=["profile"])


class ProfilePatch(BaseModel):
    callsign: str = Field(min_length=1, max_length=32)


def _ctx(request: Request):
    db = request.app.state.db
    st = S.load(db, request.app.state.now())
    return db, st, rewards.stats(db, st, request.app.state.settings.local_tz)


@router.get("/profile")
def profile(request: Request):
    db, st, stat = _ctx(request)
    streak = stat.pop("streak")
    earned = db.execute("SELECT COUNT(*) FROM achievements_earned e "
                        "JOIN achievements a ON a.id = e.achievement_id").fetchone()[0]
    total = db.execute("SELECT COUNT(*) FROM achievements").fetchone()[0]
    return {
        "callsign": db.execute("SELECT callsign FROM profile WHERE id = 1").fetchone()[0],
        **X.progress(stat.pop("xp")), "streak": streak, "stats": stat,
        "achievements": {"earned": earned, "total": total},
    }


@router.patch("/profile")
def update_profile(body: ProfilePatch, request: Request):
    db = request.app.state.db
    callsign = body.callsign.strip()
    if not callsign:
        raise HTTPException(422, "callsign can't be blank")
    with db:
        db.execute("UPDATE profile SET callsign = ? WHERE id = 1", (callsign,))
    return {"callsign": callsign}


@router.get("/xp")
def xp_ledger(request: Request, limit: int = Query(50, ge=1, le=500)):
    db = request.app.state.db
    rows = db.execute("SELECT amount, reason, ref_id, created_at FROM xp_transactions "
                      "ORDER BY created_at DESC, id DESC LIMIT ?", (limit,)).fetchall()
    return [{**dict(r), "label": rewards.label(db, r["reason"], r["ref_id"])} for r in rows]


@router.get("/achievements")
def achievements(request: Request):
    db, st, stat = _ctx(request)
    earned = {r[0]: r[1] for r in db.execute("SELECT achievement_id, earned_at FROM achievements_earned")}
    out = []
    for a in db.execute("SELECT * FROM achievements ORDER BY position"):
        current, target = rewards.achievement_progress(a, st, stat)
        out.append({"id": a["id"], "title": a["title"], "description": a["description"],
                    "xp": a["xp"], "earned_at": earned.get(a["id"]),
                    "current": min(current, target), "target": target})
    return out


@router.get("/activity")
def activity(request: Request, limit: int = Query(10, ge=1, le=100)):
    """Recent things the learner did, newest first."""
    rows = request.app.state.db.execute(
        "SELECT * FROM ("
        " SELECT q.created_at AS at, CASE WHEN q.is_review THEN 'review' ELSE 'quiz' END AS kind,"
        "   q.lesson_id AS ref_id, l.title AS title, q.score AS score, q.id AS seq"
        " FROM quiz_submissions q JOIN lessons l ON l.id = q.lesson_id"
        " UNION ALL"
        " SELECT p.completed_at, 'completed', p.lesson_id, l.title, NULL, p.rowid"
        " FROM lesson_progress p JOIN lessons l ON l.id = p.lesson_id"
        " WHERE p.completed_at IS NOT NULL AND l.quiz = '[]'"
        " UNION ALL"
        " SELECT e.earned_at, 'achievement', e.achievement_id, a.title, NULL, e.rowid"
        " FROM achievements_earned e JOIN achievements a ON a.id = e.achievement_id"
        ") ORDER BY at DESC, seq DESC LIMIT ?", (limit,)).fetchall()
    return [{"at": r["at"], "kind": r["kind"], "ref_id": r["ref_id"], "title": r["title"],
             "score": r["score"],
             "passed": None if r["score"] is None else r["score"] >= M.PASS_SCORE} for r in rows]
