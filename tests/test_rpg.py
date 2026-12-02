"""Pure RPG functions: level curve, ranks, XP values, streaks."""
from datetime import date, timedelta

from app.engine import streaks
from app.engine import xp as X

D0 = date(2026, 1, 1)


def days(*offsets):
    return {D0 + timedelta(days=o) for o in offsets}


def test_level_curve():
    assert [X.level_for(v) for v in (0, 49, 50, 199, 200, 4049, 4050)] == [1, 1, 2, 2, 3, 9, 10]
    assert X.xp_for_level(50) == 120050
    p = X.progress(260)
    assert (p["level"], p["into_level"], p["level_span"]) == (3, 60, 250)


def test_ranks_change_every_five_levels_and_cap():
    assert [X.rank_for(l) for l in (1, 5, 6, 46, 99)] == \
        ["Recruit", "Recruit", "Apprentice Operator", "Ghost", "Ghost"]


def test_xp_values():
    assert X.lesson_complete_xp("expert") == 400 and X.lesson_master_xp("advanced") == 100
    assert X.review_xp("intermediate", True) == 40 and X.review_xp("expert", False) == 5


def test_rest_days_keep_the_streak():
    s = streaks.streak(days(0, 1, 4, 7), D0 + timedelta(days=7))  # gaps of 2 missed days
    assert (s["current"], s["best"], s["total_active_days"]) == (4, 4, 4)


def test_long_gap_starts_new_streak_but_total_never_drops():
    s = streaks.streak(days(0, 1, 2, 6), D0 + timedelta(days=6))  # 3 missed days
    assert (s["current"], s["best"], s["total_active_days"]) == (1, 3, 4)


def test_current_streak_survives_until_rest_runs_out():
    active = days(0, 1)
    alive = streaks.streak(active, D0 + timedelta(days=4))   # missed days 2 and 3
    assert alive["current"] == 2 and alive["rest_days_left"] == 0 and not alive["active_today"]
    gone = streaks.streak(active, D0 + timedelta(days=5))
    assert gone["current"] == 0 and gone["best"] == 2
    assert streaks.streak(set(), D0)["current"] == 0


def test_comebacks():
    assert streaks.comebacks(days(0, 5, 13, 14)) == 1   # 7 missed days between 5 and 13
    assert streaks.comebacks(days(0, 7)) == 0           # only 6 missed
