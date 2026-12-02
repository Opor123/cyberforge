"""Derive XP and achievements from the learning history.

sync() looks at what the learner has actually done and inserts every XP entry
and achievement that is earned but not yet recorded. UNIQUE(reason, ref_id) on
xp_transactions makes it idempotent, so the same function serves live play and
backfilling old progress. The ledger is append-only: XP is never taken away.
"""
from datetime import date, datetime, tzinfo
import sqlite3

from .. import clock
from . import mastery as M
from . import state as S
from . import streaks
from . import xp as X


def total_xp(conn: sqlite3.Connection) -> int:
    return conn.execute("SELECT COALESCE(SUM(amount), 0) FROM xp_transactions").fetchone()[0]


def active_days(conn: sqlite3.Connection, tz: tzinfo) -> set[date]:
    rows = conn.execute(
        "SELECT created_at FROM quiz_submissions UNION ALL "
        "SELECT completed_at FROM lesson_progress WHERE completed_at IS NOT NULL")
    return {clock.parse(r[0]).astimezone(tz).date() for r in rows}


def stats(conn: sqlite3.Connection, st: S.State, tz: tzinfo) -> dict:
    days = active_days(conn, tz)
    streak = streaks.streak(days, st.now.astimezone(tz).date())
    count = lambda sql, *a: conn.execute(sql, a).fetchone()[0]  # noqa: E731
    xp_now = total_xp(conn)
    return {
        "lessons_completed": sum(st.completed(l) for l in st.lessons),
        "lessons_mastered": count("SELECT COUNT(*) FROM xp_transactions WHERE reason = 'lesson_master'"),
        "reviews_passed": count("SELECT COUNT(*) FROM quiz_submissions WHERE was_due = 1 AND score >= ?",
                                M.PASS_SCORE),
        "perfect_quizzes": count("SELECT COUNT(DISTINCT lesson_id) FROM quiz_submissions WHERE score >= 1.0"),
        "skills_mastered": count("SELECT COUNT(*) FROM xp_transactions WHERE reason = 'skill_master'"),
        "active_days": streak["total_active_days"],
        "best_streak": streak["best"],
        "comebacks": streaks.comebacks(days),
        "level": X.level_for(xp_now),
        "xp": xp_now,
        "streak": streak,
    }


def achievement_progress(a: sqlite3.Row, st: S.State, stat: dict) -> tuple[int, int]:
    """(current, target) for one achievement."""
    if a["rule_type"] == "topic_completed":
        ids = [l for l, v in st.lessons.items() if v.topic_id == a["rule_value"]]
        return sum(st.completed(l) for l in ids), max(len(ids), 1)
    return stat[a["rule_type"]], int(a["rule_value"])


def _met(a: sqlite3.Row, st: S.State, stat: dict) -> bool:
    current, target = achievement_progress(a, st, stat)
    return current >= target


def sync(conn: sqlite3.Connection, now: datetime, tz: tzinfo) -> dict:
    """Record newly earned XP and achievements. Call inside a transaction."""
    st = S.load(conn, now)
    stamp = clock.fmt(now)
    xp_before = total_xp(conn)
    entries: list[dict] = []

    def give(reason: str, ref: str, amount: int, at: str) -> None:
        cur = conn.execute(
            "INSERT OR IGNORE INTO xp_transactions(amount, reason, ref_id, created_at) "
            "VALUES (?,?,?,?)", (amount, reason, ref, at))
        if cur.rowcount:
            entries.append({"reason": reason, "ref_id": ref, "amount": amount,
                            "label": label(conn, reason, ref)})

    for lid, lesson in st.lessons.items():
        if st.completed(lid):
            give("lesson_complete", lid, X.lesson_complete_xp(lesson.difficulty),
                 st.progress[lid]["completed_at"] or stamp)
        if st.lesson_mastery[lid] >= X.MASTER_LINE:
            give("lesson_master", lid, X.lesson_master_xp(lesson.difficulty), stamp)
    for r in conn.execute("SELECT id, lesson_id, score, created_at FROM quiz_submissions "
                          "WHERE was_due = 1").fetchall():
        if r["lesson_id"] in st.lessons:
            passed = r["score"] >= M.PASS_SCORE
            give("review", str(r["id"]),
                 X.review_xp(st.lessons[r["lesson_id"]].difficulty, passed), r["created_at"])
    for sid in st.skills:
        if st.skills[sid].lessons and st.skill_mastery[sid] >= X.MASTER_LINE:
            give("skill_master", sid, X.SKILL_MASTER, stamp)

    # Achievement XP can unlock level achievements, so repeat until nothing new.
    earned_now: list[dict] = []
    earned = {r[0] for r in conn.execute("SELECT achievement_id FROM achievements_earned")}
    defs = conn.execute("SELECT * FROM achievements ORDER BY position").fetchall()
    while True:
        stat = stats(conn, st, tz)
        fresh = [a for a in defs if a["id"] not in earned and _met(a, st, stat)]
        if not fresh:
            break
        for a in fresh:
            conn.execute("INSERT INTO achievements_earned(achievement_id, earned_at) VALUES (?,?)",
                         (a["id"], stamp))
            give("achievement", a["id"], a["xp"], stamp)
            earned.add(a["id"])
            earned_now.append({"id": a["id"], "title": a["title"],
                               "description": a["description"], "xp": a["xp"]})

    xp_after = total_xp(conn)
    return {"xp_gained": xp_after - xp_before, "entries": entries, "achievements": earned_now,
            "level_before": X.level_for(xp_before), "level_after": X.level_for(xp_after),
            "rank_after": X.rank_for(X.level_for(xp_after))}


def label(conn: sqlite3.Connection, reason: str, ref: str | None) -> str:
    """Human-readable line for a ledger entry."""
    one = lambda sql: (conn.execute(sql, (ref,)).fetchone() or [ref])[0]  # noqa: E731
    if reason == "lesson_complete":
        return f"Completed {one('SELECT title FROM lessons WHERE id = ?')}"
    if reason == "lesson_master":
        return f"Mastered {one('SELECT title FROM lessons WHERE id = ?')}"
    if reason == "review":
        return f"Review of {one('SELECT l.title FROM quiz_submissions q JOIN lessons l ON l.id = q.lesson_id WHERE q.id = ?')}"
    if reason == "skill_master":
        return f"Skill mastered: {one('SELECT title FROM skills WHERE id = ?')}"
    if reason == "achievement":
        return f"Achievement: {one('SELECT title FROM achievements WHERE id = ?')}"
    return reason
