"""Phase 2 API: XP ledger, levels, achievements, streaks, backfill."""
from datetime import datetime, timedelta, timezone
import shutil

import pytest
from fastapi.testclient import TestClient

from app.content import ContentError, load_content
from app.db import connect, migrate
from app.main import create_app

from .conftest import FIXTURES

T0 = datetime(2026, 1, 1, 6, 0, tzinfo=timezone.utc)  # 13:00 local (UTC+7)


@pytest.fixture
def api(client):
    client.app.state.now = lambda: T0
    return client


def at(api, **delta):
    api.app.state.now = lambda: T0 + timedelta(**delta)


def quiz(api, lesson, answers):
    return api.post(f"/api/lessons/{lesson}/quiz", json={"answers": answers}).json()


def xp(api):
    return api.get("/api/profile").json()["xp"]


def test_first_pass_pays_out_and_levels_up(api):
    r = quiz(api, "demo-first", {"q1": 1})["rewards"]
    reasons = {(e["reason"], e["ref_id"]): e["amount"] for e in r["entries"]}
    assert reasons == {("lesson_complete", "demo-first"): 50, ("lesson_master", "demo-first"): 25,
                       ("skill_master", "demo.one"): 150, ("achievement", "first-steps"): 25,
                       ("achievement", "level-three"): 10}  # 250 XP -> level 3 -> +10
    assert (r["xp_gained"], r["level_before"], r["level_after"]) == (260, 1, 3)
    assert any(e["label"] == "Completed First Lesson About Packets" for e in r["entries"])


def test_nothing_pays_twice(api, settings):
    quiz(api, "demo-first", {"q1": 1})
    assert quiz(api, "demo-first", {"q1": 1})["rewards"]["xp_gained"] == 0  # early retake
    with TestClient(create_app(settings)) as c:  # restart re-runs sync
        assert c.get("/api/profile").json()["xp"] == 260


def test_failed_first_attempts_earn_nothing(api):
    assert quiz(api, "demo-first", {"q1": 0})["rewards"]["xp_gained"] == 0


def test_only_due_reviews_earn_review_xp(api):
    quiz(api, "demo-first", {"q1": 1})
    at(api, hours=6)
    early = quiz(api, "demo-first", {"q1": 0})["rewards"]  # early fail: lapse, no XP
    assert early["xp_gained"] == 0
    at(api, days=2)
    r = quiz(api, "demo-first", {"q1": 1})["rewards"]
    assert [(e["reason"], e["amount"]) for e in r["entries"]] == [("review", 20)]
    at(api, days=2, hours=1)  # after the lapse the next review is 1 day out, so this is early
    entries = quiz(api, "demo-first", {"q1": 1})["rewards"]["entries"]
    assert "review" not in {e["reason"] for e in entries}


def test_failed_due_review_still_earns_a_little(api):
    quiz(api, "demo-first", {"q1": 1})
    at(api, days=2)
    r = quiz(api, "demo-first", {"q1": 0})["rewards"]
    assert ("review", 5) in [(e["reason"], e["amount"]) for e in r["entries"]]


def test_topic_achievement_and_quizless_completion(api):
    quiz(api, "demo-first", {"q1": 1})
    r = api.post("/api/lessons/demo-second/complete").json()["rewards"]
    got = {e["ref_id"] for e in r["entries"]}
    assert {"demo-second", "demo-done"} <= got
    assert ("lesson_master", "demo-second") not in {(e["reason"], e["ref_id"]) for e in r["entries"]}


def test_streak_uses_local_days_and_rest(api):
    quiz(api, "demo-first", {"q1": 0})          # Jan 1, 13:00 local
    at(api, hours=12)                            # Jan 1 18:00 UTC = Jan 2 01:00 local
    quiz(api, "demo-first", {"q1": 0})
    at(api, days=3, hours=12)                    # Jan 5 local: missed Jan 3 and 4 (rest)
    quiz(api, "demo-first", {"q1": 1})
    p = api.get("/api/profile").json()
    assert (p["streak"]["current"], p["streak"]["best"], p["streak"]["total_active_days"]) == (3, 3, 3)
    earned = {a["id"] for a in api.get("/api/achievements").json() if a["earned_at"]}
    assert "streak-three" in earned


def test_comeback_after_a_long_break_is_rewarded(api):
    quiz(api, "demo-first", {"q1": 0})
    at(api, days=10)
    r = quiz(api, "demo-first", {"q1": 0})["rewards"]
    assert [a["id"] for a in r["achievements"]] == ["comeback"]


def test_achievement_progress_and_activity_feed(api):
    quiz(api, "demo-first", {"q1": 0})
    a = {x["id"]: x for x in api.get("/api/achievements").json()}
    assert (a["first-steps"]["current"], a["first-steps"]["target"]) == (0, 1)
    assert (a["demo-done"]["current"], a["demo-done"]["target"]) == (0, 2)
    at(api, minutes=5)
    quiz(api, "demo-first", {"q1": 1})
    feed = api.get("/api/activity").json()
    assert feed[0]["kind"] in {"achievement", "quiz"}
    assert [f["passed"] for f in feed if f["kind"] == "quiz"] == [True, False]
    assert api.get("/api/xp").json()[0]["label"]


def test_callsign(api):
    assert api.patch("/api/profile", json={"callsign": "  Nyx "}).json() == {"callsign": "Nyx"}
    assert api.get("/api/profile").json()["callsign"] == "Nyx"
    assert api.patch("/api/profile", json={"callsign": "   "}).status_code == 422
    assert api.patch("/api/profile", json={"callsign": "x" * 33}).status_code == 422


def test_startup_backfills_phase1_progress(settings):
    with TestClient(create_app(settings)) as c:   # learner data written without any XP
        db = c.app.state.db
        with db:
            db.execute("INSERT INTO lesson_progress(lesson_id, status, started_at, completed_at) "
                       "VALUES ('demo-first', 'completed', '2026-01-01 05:00:00', '2026-01-01 05:00:00')")
            db.execute("INSERT INTO quiz_submissions(lesson_id, correct, total, score, is_review, "
                       "created_at) VALUES ('demo-first', 1, 1, 1.0, 0, '2026-01-01 05:00:00')")
            db.execute("DELETE FROM xp_transactions")
            db.execute("DELETE FROM achievements_earned")
    with TestClient(create_app(settings)) as c:
        ledger = c.get("/api/xp").json()
        done = next(e for e in ledger if e["reason"] == "lesson_complete")
        assert done["created_at"] == "2026-01-01 05:00:00"   # stamped with the original event
        assert c.get("/api/profile").json()["xp"] == 260


@pytest.mark.parametrize("bad,match", [
    ("- {id: x, title: X, description: d, rule: {nope: 1}, xp: 5}", "unknown rule"),
    ("- {id: x, title: X, description: d, rule: {topic_completed: ghost}, xp: 5}", "unknown topic"),
    ("- {id: x, title: X, description: d, rule: {level: 0}, xp: 5}", "positive integer"),
    ("- {id: x, title: X, rule: {level: 2}, xp: 5}", "missing 'description'"),
])
def test_bad_achievements_fail_loudly(tmp_path, bad, match):
    content = tmp_path / "content"
    shutil.copytree(FIXTURES, content)
    (content / "achievements.yaml").write_text(bad)
    conn = connect(tmp_path / "x.db")
    migrate(conn)
    with pytest.raises(ContentError, match=match):
        load_content(conn, content)
