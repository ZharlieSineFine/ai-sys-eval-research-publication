"""What DeepSeek charges, and when."""

from datetime import UTC, datetime

import pytest

from swaylab.single import costs


@pytest.mark.parametrize(("when", "peak"), [
    (datetime(2026, 12, 11, 2, 30, tzinfo=UTC), True),     # Friday 10:30 in Singapore
    (datetime(2026, 12, 11, 4, 0, tzinfo=UTC), False),     # 12:00
    (datetime(2026, 12, 11, 6, 0, tzinfo=UTC), True),      # 14:00
    (datetime(2026, 12, 11, 10, 0, tzinfo=UTC), False),    # 18:00
    (datetime(2026, 12, 12, 2, 30, tzinfo=UTC), False),    # Saturday
])
def test_peak_hours(when, peak):
    assert costs.is_peak(when) is peak


def test_cost_counts_cached_tokens_at_their_own_price():
    used = {"usage": {"target": {"input": 1_000_000, "cached": 400_000, "output": 200_000}}}
    cost = costs.target_cost([used], {"cached": 0.01, "input": 0.1, "output": 1.0})
    assert cost["dollars"] == pytest.approx(0.004 + 0.06 + 0.2)
    assert (cost["input"], cost["cached"], cost["output"]) == (1.0, 0.4, 0.2)


def test_the_note_says_whether_it_is_peak_time():
    assert "full price" in costs.price_note(datetime(2026, 12, 11, 2, 30, tzinfo=UTC))
    assert "half price" in costs.price_note(datetime(2026, 12, 12, 2, 30, tzinfo=UTC))
