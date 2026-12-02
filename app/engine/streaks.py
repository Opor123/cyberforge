"""Learning streaks that don't punish breaks. Pure functions over local calendar dates.

An active day is a day with a completed lesson or a knowledge-check submission.
A streak counts active days. Up to REST_DAYS missed days in a row are rest and
keep the streak alive; a longer gap starts a new streak. Total active days never
goes down, and coming back after a long break is rewarded (see comebacks()).
"""
from datetime import date

REST_DAYS = 2
COMEBACK_GAP = 7  # days away that count as a "long break"


def _runs(days: list[date]) -> list[list[date]]:
    runs: list[list[date]] = []
    for d in days:
        if runs and (d - runs[-1][-1]).days - 1 <= REST_DAYS:
            runs[-1].append(d)
        else:
            runs.append([d])
    return runs


def streak(days: set[date], today: date) -> dict:
    ordered = sorted(d for d in days if d <= today)
    runs = _runs(ordered)
    best = max((len(r) for r in runs), default=0)
    current, rest_left = 0, REST_DAYS
    if ordered:
        missed = (today - ordered[-1]).days - 1  # today itself isn't missed until it ends
        if missed <= REST_DAYS:
            current = len(runs[-1])
            rest_left = REST_DAYS - max(0, missed)
    return {"current": current, "best": best, "total_active_days": len(ordered),
            "active_today": today in days, "rest_days_left": rest_left,
            "rest_days": REST_DAYS}


def comebacks(days: set[date]) -> int:
    """How many times activity resumed after a break of COMEBACK_GAP+ days."""
    ordered = sorted(days)
    return sum((b - a).days - 1 >= COMEBACK_GAP for a, b in zip(ordered, ordered[1:]))
