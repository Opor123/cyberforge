"""Pure learning-engine functions: SM-2, mastery math, skill tiers."""
import pytest

from app.engine import mastery as M
from app.engine import sm2
from app.engine.state import Skill, skill_tiers


@pytest.mark.parametrize("score,quality", [
    (1.0, 5), (0.9, 5), (0.85, 4), (0.7, 3), (0.69, 2), (0.5, 2), (0.2, 1), (0.0, 0)])
def test_quality_matches_pass_mark(score, quality):
    assert sm2.quality_from_score(score) == quality


def test_sm2_intervals_grow_then_reset_on_lapse():
    c = sm2.review(sm2.Card(), 5)
    assert (c.interval_days, c.repetitions) == (1.0, 1)
    c = sm2.review(c, 5)
    assert (c.interval_days, c.repetitions) == (6.0, 2)
    c = sm2.review(c, 5)
    assert c.interval_days == round(6.0 * c.ease, 1) and c.repetitions == 3
    lapsed = sm2.review(c, 1)
    assert (lapsed.interval_days, lapsed.repetitions, lapsed.lapses) == (1.0, 0, 1)
    assert lapsed.ease < c.ease


def test_sm2_ease_never_below_floor():
    c = sm2.Card()
    for _ in range(20):
        c = sm2.review(c, 0)
    assert c.ease == sm2.MIN_EASE


def test_quiz_signal_weights_recent_scores():
    assert M.quiz_signal([]) is None
    assert M.quiz_signal([0.0, 1.0]) == 0.5
    assert M.quiz_signal([0.0, 1.0, 1.0]) == 0.75


def test_lesson_mastery_rules():
    assert M.lesson_mastery(False, True, []) == 0.0
    assert M.lesson_mastery(True, True, [1.0]) == 1.0
    assert M.lesson_mastery(False, True, [0.5]) == 0.4
    assert M.lesson_mastery(True, False, []) == M.NO_QUIZ_CAP   # reading alone caps at 0.5
    assert M.lesson_mastery(False, False, []) == 0.0


def test_retention_decays_to_floor_when_overdue():
    assert M.retention(0, 6) == 1.0
    assert 0.5 < M.retention(2, 6) < 1.0
    assert M.retention(100, 1) == M.RETENTION_FLOOR
    assert M.lesson_mastery(True, True, [1.0], overdue_days=100) == 0.5


def test_bands_and_weighted_mean():
    assert [M.band(x) for x in (0.0, 0.2, 0.5, 0.8, 1.0)] == \
        ["novice", "apprentice", "adept", "master", "master"]
    assert M.weighted_mean([]) == 0.0
    assert M.weighted_mean([(1.0, 1.0), (0.5, 0.4)]) == 0.8


def test_skill_tiers_follow_prereqs_and_survive_cycles():
    skills = {"a": Skill("a", "A", "t"), "b": Skill("b", "B", "t", ["a"]),
              "c": Skill("c", "C", "t", ["b", "a"]), "x": Skill("x", "X", "t", ["y"]),
              "y": Skill("y", "Y", "t", ["x"]), "z": Skill("z", "Z", "t", ["missing"])}
    tiers = skill_tiers(skills)
    assert (tiers["a"], tiers["b"], tiers["c"], tiers["z"]) == (0, 1, 2, 0)
    assert {tiers["x"], tiers["y"]} <= {0, 1}
