"""Recommended next lessons, each with a reason the learner can read.

Rules run in priority order; a lesson appears at most once:
  1. review_due     a completed lesson whose SM-2 review is due
  2. weak           a completed lesson below the weak line (prerequisites first)
  3. in_progress    started but not passed yet
  4. next           unlocked and not started; topics already in progress first
Locked lessons are never recommended.
"""
from collections import defaultdict

from . import mastery as M
from .state import State


def _pct(x: float) -> str:
    return f"{round(x * 100)}%"


def _titles(s: State, ids: list[str]) -> str:
    return ", ".join(s.lessons[i].title for i in ids)


def recommend(s: State, limit: int = 5) -> list[dict]:
    out: list[dict] = []
    seen: set[str] = set()
    dependents: dict[str, list[str]] = defaultdict(list)
    for lesson in s.lessons.values():
        for p in lesson.prereqs:
            dependents[p].append(lesson.id)

    def add(lid: str, code: str, reason: str) -> None:
        if lid in seen or len(out) >= limit:
            return
        seen.add(lid)
        l = s.lessons[lid]
        out.append({"lesson_id": lid, "title": l.title, "topic_id": l.topic_id,
                    "topic_title": l.topic_title, "difficulty": l.difficulty,
                    "mastery": s.lesson_mastery[lid], "reason_code": code, "reason": reason})

    # 1. Reviews due, most overdue first.
    for lid in sorted((l for l in s.schedule if s.is_due(l)), key=s.overdue_days, reverse=True):
        days = int(s.overdue_days(lid))
        when = f"{days} day{'s' if days != 1 else ''} overdue" if days >= 1 else "due today"
        last = s.scores.get(lid, [None])[-1]
        last_txt = f" Last score {_pct(last)}." if last is not None else ""
        add(lid, "review_due",
            f"Review {when}.{last_txt} Retaking the quiz now keeps it in long-term memory.")

    # 2. Weak completed lessons; ones that unlock other lessons come first.
    weak = [l for l in s.lessons if s.completed(l) and s.lessons[l].has_quiz
            and s.lesson_mastery[l] < M.WEAK]
    for lid in sorted(weak, key=lambda l: (-len(dependents[l]), s.lesson_mastery[l])):
        why = f"Mastery is {_pct(s.lesson_mastery[lid])}, below the {_pct(M.WEAK)} weak line."
        if dependents[lid]:
            why += f" It is a prerequisite for {_titles(s, dependents[lid])}."
        add(lid, "weak", why)

    # 3. Started but not completed, most recently viewed first.
    started = [l for l in s.lessons if s.status(l) == "started" and s.unlocked(l)]
    started.sort(key=lambda l: s.progress[l]["last_viewed_at"] or "", reverse=True)
    for lid in started:
        scores = s.scores.get(lid)
        if scores:
            why = (f"In progress. Best quiz score so far {_pct(max(scores))}; "
                   f"{_pct(M.PASS_SCORE)} completes the lesson.")
        else:
            why = "In progress. Finish reading and pass the quiz to complete it."
        add(lid, "in_progress", why)

    # 4. Next unlocked lessons. Topics with activity first, then curriculum order.
    active_topics = {s.lessons[l].topic_id for l in s.progress if l in s.lessons}
    order = {lid: i for i, lid in enumerate(s.lessons)}
    fresh = [l for l in s.lessons if s.status(l) == "new" and s.unlocked(l)]
    fresh.sort(key=lambda l: (s.lessons[l].topic_id not in active_topics, order[l]))
    for lid in fresh:
        l = s.lessons[lid]
        why = f"Next in {l.topic_title} › {l.section_title}."
        if l.prereqs:
            why += f" Prerequisites done: {_titles(s, l.prereqs)}."
        elif l.topic_id not in active_topics:
            why += " No prerequisites — a good place to start this topic."
        add(lid, "next", why)
    return out
