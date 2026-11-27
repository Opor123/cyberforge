"""Load the learner's state from the database and derive mastery and lock state.

One query per table, everything held in memory: a few hundred lessons is tiny,
and computing on read means mastery can never drift out of sync with the data.
"""
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
import sqlite3

from .. import clock
from . import mastery as M


@dataclass
class Lesson:
    id: str
    title: str
    topic_id: str
    topic_title: str
    section_id: str
    section_title: str
    difficulty: str
    has_quiz: bool
    prereqs: list[str] = field(default_factory=list)
    skills: dict[str, float] = field(default_factory=dict)


@dataclass
class Skill:
    id: str
    title: str
    topic_id: str
    requires: list[str] = field(default_factory=list)
    lessons: list[str] = field(default_factory=list)


@dataclass
class State:
    now: datetime
    lessons: dict[str, Lesson]          # curriculum order
    skills: dict[str, Skill]
    progress: dict[str, sqlite3.Row]    # lesson_id -> lesson_progress row
    scores: dict[str, list[float]]      # lesson_id -> quiz scores, oldest first
    schedule: dict[str, sqlite3.Row]    # lesson_id -> review_schedule row
    lesson_mastery: dict[str, float] = field(default_factory=dict)
    skill_mastery: dict[str, float] = field(default_factory=dict)
    topic_mastery: dict[str, float] = field(default_factory=dict)

    def status(self, lid: str) -> str:
        row = self.progress.get(lid)
        return row["status"] if row else "new"

    def completed(self, lid: str) -> bool:
        return self.status(lid) == "completed"

    def missing_prereqs(self, lid: str) -> list[str]:
        return [p for p in self.lessons[lid].prereqs if not self.completed(p)]

    def unlocked(self, lid: str) -> bool:
        return not self.missing_prereqs(lid)

    def overdue_days(self, lid: str) -> float:
        row = self.schedule.get(lid)
        return clock.days_between(clock.parse(row["due_at"]), self.now) if row else 0.0

    def is_due(self, lid: str) -> bool:
        return lid in self.schedule and self.overdue_days(lid) >= 0

    def attempted(self, lid: str) -> bool:
        return lid in self.progress or bool(self.scores.get(lid))


def missing_prereqs(conn: sqlite3.Connection, lesson_id: str) -> list[str]:
    """Prerequisite lessons not yet completed (cheap single-lesson check)."""
    return [r[0] for r in conn.execute(
        "SELECT p.requires_id FROM lesson_prereqs p LEFT JOIN lesson_progress g "
        "ON g.lesson_id = p.requires_id AND g.status = 'completed' "
        "WHERE p.lesson_id = ? AND g.lesson_id IS NULL ORDER BY p.requires_id", (lesson_id,))]


def load(conn: sqlite3.Connection, now: datetime) -> State:
    lessons: dict[str, Lesson] = {}
    for r in conn.execute(
            "SELECT l.id, l.title, l.topic_id, t.title AS topic_title, l.section_id, "
            "s.title AS section_title, l.difficulty, l.quiz != '[]' AS has_quiz "
            "FROM lessons l JOIN topics t ON t.id = l.topic_id "
            "JOIN sections s ON s.id = l.section_id "
            "ORDER BY t.position, s.position, l.position"):
        lessons[r["id"]] = Lesson(**{k: r[k] for k in r.keys()})
    for r in conn.execute("SELECT lesson_id, requires_id FROM lesson_prereqs"):
        lessons[r[0]].prereqs.append(r[1])

    skills = {r["id"]: Skill(r["id"], r["title"], r["topic_id"])
              for r in conn.execute("SELECT * FROM skills ORDER BY rowid")}
    for r in conn.execute("SELECT skill_id, requires_id FROM skill_prereqs"):
        if r[0] in skills:
            skills[r[0]].requires.append(r[1])
    for r in conn.execute("SELECT lesson_id, skill_id, weight FROM lesson_skills"):
        lessons[r[0]].skills[r[1]] = r[2]
        skills[r[1]].lessons.append(r[0])

    scores: dict[str, list[float]] = defaultdict(list)
    for r in conn.execute("SELECT lesson_id, score FROM quiz_submissions ORDER BY created_at, id"):
        scores[r[0]].append(r[1])

    state = State(
        now=now, lessons=lessons, skills=skills,
        progress={r["lesson_id"]: r for r in conn.execute("SELECT * FROM lesson_progress")},
        scores=dict(scores),
        schedule={r["lesson_id"]: r for r in conn.execute("SELECT * FROM review_schedule")},
    )
    _derive_mastery(state)
    return state


def _derive_mastery(s: State) -> None:
    for lid, lesson in s.lessons.items():
        sched = s.schedule.get(lid)
        s.lesson_mastery[lid] = M.lesson_mastery(
            completed=s.completed(lid), has_quiz=lesson.has_quiz,
            scores=s.scores.get(lid, []), overdue_days=s.overdue_days(lid),
            interval_days=sched["interval_days"] if sched else 1.0)
    by_topic: dict[str, list[float]] = defaultdict(list)
    for sid, skill in s.skills.items():
        pairs = [(s.lessons[l].skills[sid], s.lesson_mastery[l]) for l in skill.lessons]
        s.skill_mastery[sid] = M.weighted_mean(pairs)
        if skill.lessons:
            by_topic[skill.topic_id].append(s.skill_mastery[sid])
    s.topic_mastery = {t: round(sum(v) / len(v), 4) for t, v in by_topic.items()}


def skill_tiers(skills: dict[str, Skill]) -> dict[str, int]:
    """Depth in the prerequisite graph: 0 = no requirements. Cycles count as 0."""
    tiers: dict[str, int] = {}

    def depth(sid: str, seen: frozenset) -> int:
        if sid in tiers:
            return tiers[sid]
        reqs = [r for r in skills[sid].requires if r in skills and r not in seen]
        d = 1 + max(depth(r, seen | {sid}) for r in reqs) if reqs else 0
        tiers[sid] = d
        return d

    for sid in skills:
        depth(sid, frozenset())
    return tiers
