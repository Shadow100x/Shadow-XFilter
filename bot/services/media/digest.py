"""When a Top 10 digest is due, and which files count as duplicates ."""
from __future__ import annotations

from datetime import datetime

from bot.Script import script
from bot.services.search.indexer import release_key

WINDOW_DAYS = {"daily": 1, "weekly": 7, "monthly": 30}
PERIOD_LABEL = {"daily": script.PERIOD_DAILY, "weekly": script.PERIOD_WEEKLY, "monthly": script.PERIOD_MONTHLY}


def due_periods(now: datetime, hour: int, weekday: int, month_day: int) -> list[tuple[str, str]]:
    """Digest kinds due at `now` (local time), each with a unique key for that period."""
    if now.hour < hour:
        return []
    due = [("daily", now.strftime("%Y-%m-%d"))]
    if now.weekday() == weekday:
        year, week, _ = now.isocalendar()
        due.append(("weekly", f"{year}-W{week:02d}"))
    if now.day == month_day:
        due.append(("monthly", now.strftime("%Y-%m")))
    return due


def pick_duplicates(rows: list[dict]) -> list:
    """Ids to delete: same name and exact size; the newest copy stays."""
    seen: set = set()
    victims = []
    for row in sorted(rows, key=lambda r: r["indexed_at"], reverse=True):
        key = (release_key(row.get("file_name", "")), row.get("file_size", 0))
        if key in seen:
            victims.append(row["_id"])
        seen.add(key)
    return victims
