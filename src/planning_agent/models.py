"""Shared constants and small deterministic helpers."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

PRIORITY_ORDER = {"critical": 4, "high": 3, "medium": 2, "low": 1}
VALID_HORIZONS = {"long_term", "annual", "quarterly", "monthly", "weekly", "daily"}


def as_list(value: Any) -> list:
    return value if isinstance(value, list) else []


def parse_date(value: Any) -> date | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def parse_datetime(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed
    except ValueError:
        return None


def stable_id(item: dict, fallback: str) -> str:
    value = item.get("id")
    return str(value).strip() if value is not None and str(value).strip() else fallback
