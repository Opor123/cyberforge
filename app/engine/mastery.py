"""Mastery math as pure functions. All values are 0..1.

lesson  = (0.2 * completed + 0.8 * quiz_signal) * retention
          quiz-less lessons: 0.5 when completed (reading alone isn't proof)
skill   = weighted mean of its lessons (weights from lesson front-matter)
topic   = mean of its skills that have at least one lesson
"""
import math

PASS_SCORE = 0.7        # a quiz at or above this completes the lesson
EMA_ALPHA = 0.5         # weight of the newest quiz score
NO_QUIZ_CAP = 0.5
RETENTION_FLOOR = 0.5   # overdue reviews never drop mastery below half
WEAK = 0.6              # attempted skills/lessons below this are "weak"

BANDS = ((0.8, "master"), (0.5, "adept"), (0.2, "apprentice"), (0.0, "novice"))


def quiz_signal(scores: list[float]) -> float | None:
    """Recency-weighted average of quiz scores, oldest first. None if no attempts."""
    if not scores:
        return None
    value = scores[0]
    for s in scores[1:]:
        value = EMA_ALPHA * s + (1 - EMA_ALPHA) * value
    return value


def retention(overdue_days: float, interval_days: float) -> float:
    """1.0 until the review is due, then decays toward RETENTION_FLOOR."""
    if overdue_days <= 0:
        return 1.0
    return max(RETENTION_FLOOR, math.exp(-overdue_days / max(interval_days, 1.0)))


def lesson_mastery(completed: bool, has_quiz: bool, scores: list[float],
                   overdue_days: float = 0.0, interval_days: float = 1.0) -> float:
    if has_quiz:
        base = 0.2 * completed + 0.8 * (quiz_signal(scores) or 0.0)
    else:
        base = NO_QUIZ_CAP if completed else 0.0
    return round(base * retention(overdue_days, interval_days), 4)


def weighted_mean(pairs: list[tuple[float, float]]) -> float:
    """pairs of (weight, value). 0.0 when empty."""
    total = sum(w for w, _ in pairs)
    return round(sum(w * v for w, v in pairs) / total, 4) if total else 0.0


def band(value: float) -> str:
    for minimum, name in BANDS:
        if value >= minimum:
            return name
    return "novice"
