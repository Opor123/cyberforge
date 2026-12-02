"""XP values, level curve and ranks. Tune the game here; nothing else hard-codes numbers.

level = floor(sqrt(xp / LEVEL_SCALE)) + 1
  -> level 2 after the first beginner lesson, level 10 at ~4k XP, level 50 at ~120k XP.
"""
import math

DIFFICULTY_TIER = {"beginner": 1, "intermediate": 2, "advanced": 3, "expert": 4}
LESSON_COMPLETE = {1: 50, 2: 100, 3: 200, 4: 400}   # by tier
LESSON_MASTER_FACTOR = 0.5      # bonus when a lesson first reaches the master band
REVIEW_PASS_PER_TIER = 20       # due review passed: 20 x tier
REVIEW_FAIL = 5                 # due review attempted but failed: showing up counts
SKILL_MASTER = 150
MASTER_LINE = 0.8               # same as the "master" band in mastery.py

LEVEL_SCALE = 50
LEVELS_PER_RANK = 5
RANKS = ("Recruit", "Apprentice Operator", "Operator", "Specialist", "Senior Operator",
         "Team Lead", "Red Team Lead", "Principal", "Adversary Architect", "Ghost")


def tier(difficulty: str) -> int:
    return DIFFICULTY_TIER.get(difficulty, 1)


def lesson_complete_xp(difficulty: str) -> int:
    return LESSON_COMPLETE[tier(difficulty)]


def lesson_master_xp(difficulty: str) -> int:
    return int(lesson_complete_xp(difficulty) * LESSON_MASTER_FACTOR)


def review_xp(difficulty: str, passed: bool) -> int:
    return REVIEW_PASS_PER_TIER * tier(difficulty) if passed else REVIEW_FAIL


def level_for(xp: int) -> int:
    return math.isqrt(max(0, xp) // LEVEL_SCALE) + 1


def xp_for_level(level: int) -> int:
    """Total XP needed to reach a level."""
    return LEVEL_SCALE * (level - 1) ** 2


def rank_for(level: int) -> str:
    return RANKS[min((level - 1) // LEVELS_PER_RANK, len(RANKS) - 1)]


def progress(xp: int) -> dict:
    level = level_for(xp)
    floor, ceil = xp_for_level(level), xp_for_level(level + 1)
    return {"xp": xp, "level": level, "rank": rank_for(level),
            "level_floor": floor, "next_level_xp": ceil,
            "into_level": xp - floor, "level_span": ceil - floor}
