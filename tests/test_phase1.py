"""Phase 1 API: progress, server-side grading, hard locks, SM-2 reviews, recommendations."""
from datetime import datetime, timedelta, timezone
import shutil

import pytest

from app.content import ContentError, load_content
from app.db import connect, migrate

from .conftest import FIXTURES

T0 = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)


@pytest.fixture
def api(client):
    client.app.state.now = lambda: T0
    return client


def travel(api, days):
    api.app.state.now = lambda: T0 + timedelta(days=days)


def quiz(api, lesson, answers):
    return api.post(f"/api/lessons/{lesson}/quiz", json={"answers": answers})


def recs(api):
    return [(r["lesson_id"], r["reason_code"]) for r in api.get("/api/recommendations").json()]


def test_fresh_learner_gets_unlocked_starts_with_reasons(api):
    r = api.get("/api/recommendations").json()
    assert [(x["lesson_id"], x["reason_code"]) for x in r] == \
        [("demo-first", "next"), ("extra-intro", "next")]
    assert all(x["reason"] for x in r)


def test_locked_lesson_hides_body_and_rejects_actions(api):
    l = api.get("/api/lessons/extra-deep").json()
    assert l["locked"] and l["missing"] == ["demo-second"]
    assert l["html"] == "" and l["quiz"] == []
    assert api.post("/api/lessons/extra-deep/start").status_code == 423
    assert quiz(api, "extra-deep", {"a": 1}).status_code == 423
    tree = api.get("/api/topics/demo").json()["sections"][0]["lessons"]
    assert [(x["id"], x["locked"]) for x in tree] == [("demo-first", False), ("demo-second", True)]


def test_quiz_is_graded_on_server_and_pass_completes(api):
    r = quiz(api, "demo-first", {"q1": 0}).json()
    assert (r["score"], r["passed"], r["status"]) == (0.0, False, "started")
    assert r["results"][0] == {"id": "q1", "chosen": 0, "correct": False,
                               "answer": 1, "explain": "Basic arithmetic."}
    assert ("demo-first", "in_progress") in recs(api)

    r = quiz(api, "demo-first", {"q1": 1}).json()
    assert r["completed_now"] and r["status"] == "completed"
    assert r["review"]["interval_days"] == 1.0
    assert r["mastery"] == 0.6  # 0.2 + 0.8 * EMA(0, 1)
    assert api.get("/api/lessons/demo-second").json()["locked"] is False


def test_quiz_validation(api):
    assert quiz(api, "demo-first", {"nope": 1}).status_code == 422
    assert quiz(api, "missing", {}).status_code == 404
    assert quiz(api, "extra-intro", {}).status_code == 409          # no quiz
    assert quiz(api, "demo-first", {}).json()["score"] == 0.0        # unanswered = wrong


def test_quizless_lesson_completes_by_button_and_caps_mastery(api):
    assert api.post("/api/lessons/demo-first/complete").status_code == 409  # has a quiz
    r = api.post("/api/lessons/extra-intro/complete").json()
    assert r["status"] == "completed" and r["mastery"] == 0.5


def test_review_cycle(api):
    quiz(api, "demo-first", {"q1": 1})
    assert api.get("/api/reviews").json()["due"] == []

    travel(api, 3)
    due = api.get("/api/reviews").json()["due"]
    assert [d["lesson_id"] for d in due] == ["demo-first"] and due[0]["overdue_days"] == 2.0
    assert recs(api)[0] == ("demo-first", "review_due")

    r = quiz(api, "demo-first", {"q1": 1}).json()
    assert r["is_review"] and r["review"]["repetitions"] == 2 and r["review"]["interval_days"] == 6.0

    # Early retake that passes doesn't move the schedule...
    travel(api, 4)
    assert quiz(api, "demo-first", {"q1": 1}).json()["review"] is None
    # ...but an early failure is a lapse.
    r = quiz(api, "demo-first", {"q1": 0}).json()
    assert (r["review"]["interval_days"], r["review"]["lapses"]) == (1.0, 1)
    assert r["status"] == "completed"  # failing a review never un-completes a lesson


def test_weak_completed_lesson_is_recommended(api):
    quiz(api, "demo-first", {"q1": 1})
    travel(api, 30)  # long overdue -> retention floor
    quiz(api, "demo-first", {"q1": 0})  # two failed reviews: EMA 0.25 -> mastery 0.4
    quiz(api, "demo-first", {"q1": 0})
    r = {x["lesson_id"]: x for x in api.get("/api/recommendations").json()}
    assert r["demo-first"]["reason_code"] == "weak"
    assert "prerequisite for Second Lesson About Routing" in r["demo-first"]["reason"]


def test_skill_matrix_and_history(api):
    m = {s["id"]: s for s in api.get("/api/skills").json()["skills"]}
    assert (m["demo.one"]["tier"], m["demo.two"]["tier"], m["extra.deep"]["tier"]) == (0, 1, 2)
    assert m["extra.deep"]["locked"] and not m["demo.one"]["locked"]

    quiz(api, "demo-first", {"q1": 0})
    m = {s["id"]: s for s in api.get("/api/skills").json()["skills"]}
    assert m["demo.one"]["weak"] and m["demo.one"]["band"] == "novice"

    quiz(api, "demo-first", {"q1": 1})
    hist = api.get("/api/skills/demo.one/history").json()
    assert [h["mastery"] for h in hist] == [0.0, 0.6]
    assert api.get("/api/skills/nope/history").status_code == 404


def test_progress_summary(api):
    quiz(api, "demo-first", {"q1": 1})
    api.post("/api/lessons/extra-intro/start")
    p = api.get("/api/progress").json()
    assert (p["lessons_total"], p["completed"], p["started"]) == (4, 1, 1)
    demo = next(t for t in p["topics"] if t["id"] == "demo")
    assert demo["completed"] == 1 and demo["mastery"] == 0.5  # skills 1.0 and 0.0


def test_prerequisite_cycle_fails_loudly(tmp_path):
    bad = tmp_path / "content"
    shutil.copytree(FIXTURES, bad)
    first = bad / "topics/demo/lessons/01-first.md"
    first.write_text(first.read_text().replace("next: demo-second",
                                               "next: demo-second\nprerequisites: [demo-second]"))
    conn = connect(tmp_path / "x.db")
    migrate(conn)
    with pytest.raises(ContentError, match="prerequisite cycle"):
        load_content(conn, bad)
