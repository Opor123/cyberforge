"""Learner actions: open a lesson, complete it, submit its quiz (graded here).

Completion rule: a lesson with a quiz completes when a submission scores
>= 70%. A lesson without a quiz completes with POST /complete.
Locked lessons (prerequisites not completed) answer 423.
"""
from datetime import timedelta
import json

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from .. import clock
from ..engine import mastery as M
from ..engine import rewards
from ..engine import sm2
from ..engine import state as S

router = APIRouter(tags=["progress"])


def _rewards(request: Request, now) -> dict:
    return rewards.sync(request.app.state.db, now, request.app.state.settings.local_tz)


class QuizAnswers(BaseModel):
    answers: dict[str, int]


def _lesson(db, lesson_id: str):
    row = db.execute("SELECT id, quiz FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    if not row:
        raise HTTPException(404, "lesson not found")
    missing = S.missing_prereqs(db, lesson_id)
    if missing:
        raise HTTPException(423, {"message": "lesson is locked", "missing": missing})
    return row


def _touch(db, lesson_id: str, now: str) -> None:
    db.execute(
        "INSERT INTO lesson_progress(lesson_id, status, started_at, last_viewed_at) "
        "VALUES (?, 'started', ?, ?) "
        "ON CONFLICT(lesson_id) DO UPDATE SET last_viewed_at = excluded.last_viewed_at",
        (lesson_id, now, now))


def _complete(db, lesson_id: str, now: str) -> None:
    _touch(db, lesson_id, now)
    db.execute(
        "UPDATE lesson_progress SET status = 'completed', "
        "completed_at = COALESCE(completed_at, ?) WHERE lesson_id = ?", (now, lesson_id))
    db.execute("INSERT INTO activity_log(kind, ref_id, created_at) VALUES ('lesson_completed', ?, ?)",
               (lesson_id, now))


def _schedule(db, lesson_id: str, card: sm2.Card, score: float, now) -> dict:
    new = sm2.review(card, sm2.quality_from_score(score))
    due = clock.fmt(now + timedelta(days=new.interval_days))
    db.execute(
        "INSERT INTO review_schedule(lesson_id, ease, interval_days, repetitions, lapses, "
        "due_at, last_reviewed_at) VALUES (?,?,?,?,?,?,?) "
        "ON CONFLICT(lesson_id) DO UPDATE SET ease = excluded.ease, "
        "interval_days = excluded.interval_days, repetitions = excluded.repetitions, "
        "lapses = excluded.lapses, due_at = excluded.due_at, "
        "last_reviewed_at = excluded.last_reviewed_at",
        (lesson_id, new.ease, new.interval_days, new.repetitions, new.lapses, due, clock.fmt(now)))
    return {"due_at": due, "interval_days": new.interval_days, "ease": new.ease,
            "repetitions": new.repetitions, "lapses": new.lapses}


def _snapshot(db, lesson_id: str, now) -> S.State:
    """Record mastery of the lesson's skills after a change. Returns fresh state."""
    st = S.load(db, now)
    db.executemany(
        "INSERT INTO mastery_snapshots(skill_id, mastery, created_at) VALUES (?,?,?)",
        [(sk, st.skill_mastery[sk], clock.fmt(now)) for sk in st.lessons[lesson_id].skills])
    return st


@router.post("/lessons/{lesson_id}/start")
def start_lesson(lesson_id: str, request: Request):
    db = request.app.state.db
    _lesson(db, lesson_id)
    with db:
        _touch(db, lesson_id, clock.fmt(request.app.state.now()))
    status = db.execute("SELECT status FROM lesson_progress WHERE lesson_id = ?",
                        (lesson_id,)).fetchone()[0]
    return {"lesson_id": lesson_id, "status": status}


@router.post("/lessons/{lesson_id}/complete")
def complete_lesson(lesson_id: str, request: Request):
    db = request.app.state.db
    if json.loads(_lesson(db, lesson_id)["quiz"]):
        raise HTTPException(409, "this lesson completes by passing its quiz")
    now = request.app.state.now()
    with db:
        _complete(db, lesson_id, clock.fmt(now))
        st = _snapshot(db, lesson_id, now)
        gained = _rewards(request, now)
    return {"lesson_id": lesson_id, "status": "completed", "mastery": st.lesson_mastery[lesson_id],
            "rewards": gained}


@router.post("/lessons/{lesson_id}/quiz")
def submit_quiz(lesson_id: str, body: QuizAnswers, request: Request):
    db = request.app.state.db
    quiz = json.loads(_lesson(db, lesson_id)["quiz"])
    if not quiz:
        raise HTTPException(409, "lesson has no quiz")
    unknown = set(body.answers) - {q["id"] for q in quiz}
    if unknown:
        raise HTTPException(422, f"unknown question ids: {sorted(unknown)}")

    results = []
    for q in quiz:
        chosen = body.answers.get(q["id"])  # unanswered counts as wrong
        results.append({"id": q["id"], "chosen": chosen, "correct": chosen == q["answer"],
                        "answer": q["answer"], "explain": q["explain"]})
    correct = sum(r["correct"] for r in results)
    score = round(correct / len(quiz), 4)

    now = request.app.state.now()
    stamp = clock.fmt(now)
    prog = db.execute("SELECT status FROM lesson_progress WHERE lesson_id = ?", (lesson_id,)).fetchone()
    was_completed = bool(prog and prog["status"] == "completed")
    sched = db.execute("SELECT * FROM review_schedule WHERE lesson_id = ?", (lesson_id,)).fetchone()
    due = bool(sched) and clock.parse(sched["due_at"]) <= now
    was_due = was_completed and due  # only due reviews earn review XP

    review = None
    with db:
        sub = db.execute(
            "INSERT INTO quiz_submissions(lesson_id, correct, total, score, is_review, was_due, "
            "created_at) VALUES (?,?,?,?,?,?,?)",
            (lesson_id, correct, len(quiz), score, was_completed, was_due, stamp))
        db.executemany(
            "INSERT INTO assessment_attempts(lesson_id, question_id, correct, chosen, "
            "submission_id, created_at) VALUES (?,?,?,?,?,?)",
            [(lesson_id, r["id"], r["correct"], r["chosen"], sub.lastrowid, stamp) for r in results])
        completed_now = False
        if not was_completed:
            _touch(db, lesson_id, stamp)
            if score >= M.PASS_SCORE:
                _complete(db, lesson_id, stamp)
                completed_now = True
                review = _schedule(db, lesson_id, sm2.Card(), score, now)
        elif sched is None:
            review = _schedule(db, lesson_id, sm2.Card(), score, now)
        else:
            # A due review always counts. An early retake only counts if it fails:
            # forgetting is evidence, but cramming early shouldn't stretch intervals.
            if due or score < M.PASS_SCORE:
                card = sm2.Card(sched["ease"], sched["interval_days"],
                                sched["repetitions"], sched["lapses"])
                review = _schedule(db, lesson_id, card, score, now)
        st = _snapshot(db, lesson_id, now)
        gained = _rewards(request, now)

    return {
        "lesson_id": lesson_id, "score": score, "correct": correct, "total": len(quiz),
        "passed": score >= M.PASS_SCORE, "pass_score": M.PASS_SCORE,
        "completed_now": completed_now, "is_review": was_completed,
        "status": st.status(lesson_id), "mastery": st.lesson_mastery[lesson_id],
        "review": review, "results": results, "rewards": gained,
    }
