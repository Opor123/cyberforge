"""SM-2 spaced repetition as pure functions.

A "review" is retaking a completed lesson's quiz. The quiz score is mapped to an
SM-2 quality 0..5 so that the pass mark (70%) is exactly where SM-2 counts a
success (quality >= 3). Below that is a lapse: the interval restarts at 1 day.
"""
from dataclasses import dataclass

MIN_EASE = 1.3

# (minimum score, quality) checked top-down.
QUALITY_TABLE = ((0.9, 5), (0.8, 4), (0.7, 3), (0.5, 2), (0.0001, 1))


@dataclass(frozen=True)
class Card:
    ease: float = 2.5
    interval_days: float = 0.0
    repetitions: int = 0
    lapses: int = 0


def quality_from_score(score: float) -> int:
    for minimum, quality in QUALITY_TABLE:
        if score >= minimum:
            return quality
    return 0


def review(card: Card, quality: int) -> Card:
    """Return the card after one review of the given quality."""
    ease = card.ease + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
    ease = round(max(MIN_EASE, ease), 3)
    if quality < 3:
        return Card(ease, 1.0, 0, card.lapses + 1)
    reps = card.repetitions + 1
    if reps == 1:
        interval = 1.0
    elif reps == 2:
        interval = 6.0
    else:
        interval = round(card.interval_days * ease, 1)
    return Card(ease, interval, reps, card.lapses)
