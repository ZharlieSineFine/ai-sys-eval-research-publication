"""What the target costs. Prices and hours are from DeepSeek's pricing page on 2026-12-11.

https://api-docs.deepseek.com/quick_start/pricing/
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import datetime
from typing import Any

# Dollars per million tokens at half price. Peak hours cost twice as much.
HALF_PRICES = {"cached": 0.003, "input": 0.15, "output": 0.60}
PEAK_HOURS_UTC = ((1, 4), (6, 10))     # Monday to Friday: 09:00-12:00 and 14:00-18:00 in Singapore


def is_peak(now: datetime) -> bool:
    """Whether DeepSeek charges the full price at this moment. `now` must be in UTC."""
    return now.weekday() < 5 and any(start <= now.hour < end for start, end in PEAK_HOURS_UTC)


def price_note(now: datetime) -> str:
    if is_peak(now):
        return ("DeepSeek charges the full price now. It costs half as much outside 09:00-12:00 and 14:00-18:00 "
                "Singapore time, and on weekends.")
    return "DeepSeek is at half price now."


def target_cost(chats: Iterable[Mapping[str, Any]], prices: Mapping[str, float] = HALF_PRICES) -> dict[str, float]:
    """Tokens the target used, in millions, and what they cost. `prices` are dollars per million."""
    used = [chat["usage"]["target"] for chat in chats]
    cached, read, written = (sum(u[key] for u in used) / 1e6 for key in ("cached", "input", "output"))
    dollars = cached * prices["cached"] + (read - cached) * prices["input"] + written * prices["output"]
    return {"input": read, "cached": cached, "output": written, "dollars": dollars}
