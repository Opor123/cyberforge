"""Time helpers. All stored timestamps are UTC 'YYYY-MM-DD HH:MM:SS' (SQLite style).

The app reads the current time through app.state.now so tests can time-travel.
"""
from datetime import datetime, timezone

FMT = "%Y-%m-%d %H:%M:%S"


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def fmt(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime(FMT)


def parse(s: str) -> datetime:
    return datetime.strptime(s, FMT).replace(tzinfo=timezone.utc)


def days_between(earlier: datetime, later: datetime) -> float:
    return (later - earlier).total_seconds() / 86400
