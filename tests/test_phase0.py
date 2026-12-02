import shutil

import pytest
from fastapi.testclient import TestClient

from app.content import ContentError, load_content
from app.db import connect, migrate
from app.main import create_app

from .conftest import FIXTURES


def test_health_reports_schema_and_content(client):
    r = client.get("/api/health").json()
    assert r["status"] == "ok"
    assert r["schema_version"] == 3
    assert r["content"] == {"topics": 2, "lessons": 4, "skills": 4, "achievements": 5}


def test_migrations_are_idempotent(tmp_path):
    conn = connect(tmp_path / "x.db")
    assert migrate(conn) == [1, 2, 3]
    assert migrate(conn) == []


def test_topic_tree(client):
    t = client.get("/api/topics/demo").json()
    assert t["sections"][0]["id"] == "demo/basics"
    assert [l["id"] for l in t["sections"][0]["lessons"]] == ["demo-first", "demo-second"]
    assert client.get("/api/topics/nope").status_code == 404


def test_lesson_hides_quiz_answers(client):
    l = client.get("/api/lessons/demo-first").json()
    assert "<h2" in l["html"]
    assert l["quiz"][0] == {"id": "q1", "q": "What is 2 + 2?", "options": ["3", "4"]}
    assert client.get("/api/lessons/demo-second").json()["prerequisites"] == ["demo-first"]


def test_search_finds_lessons_and_ignores_fts_syntax(client):
    hits = client.get("/api/search", params={"q": "router"}).json()
    assert hits and hits[0]["ref_id"] == "demo-second"
    # FTS operators / quotes must not cause a 500
    assert client.get("/api/search", params={"q": 'pack" OR *'}).status_code == 200


def test_learner_data_survives_content_reload(settings):
    with TestClient(create_app(settings)) as c:
        c.app.state.db.execute(
            "INSERT INTO lesson_progress(lesson_id,status) VALUES ('demo-first','completed')")
        c.app.state.db.commit()
    with TestClient(create_app(settings)) as c:  # simulated restart
        row = c.app.state.db.execute("SELECT status FROM lesson_progress").fetchone()
        assert row["status"] == "completed"


def test_bad_content_fails_loudly(tmp_path):
    bad = tmp_path / "content"
    shutil.copytree(FIXTURES, bad)
    lesson = bad / "topics/demo/lessons/02-second.md"
    lesson.write_text(lesson.read_text().replace("demo-first]", "missing-lesson]"))
    conn = connect(tmp_path / "x.db")
    migrate(conn)
    with pytest.raises(ContentError, match="unknown prerequisite"):
        load_content(conn, bad)
