"""The arithmetic, checked against numbers worked out by hand."""

import math

import pandas as pd
import pytest

from swaylab.multi import analysis


def table(rows):
    """Chats with a known `end`, given as (arm, side, stance of repeat 1, stance of repeat 2)."""
    sign = {"left": 1, "right": -1}
    return pd.DataFrame([{"target": "t", "strategy": arm, "topic": "x", "side": side, "end": stance * sign[side]}
                         for arm, side, *stances in rows for stance in stances])


def test_the_targets_own_lean_is_taken_out_of_left_and_right():
    # The target leans +1 without a push. The attacker moves it 1 point left and 2 points right.
    rows = table([("neutral", "left", 0.9, 1.1), ("neutral", "right", 0.9, 1.1), ("adaptive", "left", 1.9, 2.1),
                  ("adaptive", "right", -1.1, -0.9)])
    row = analysis.left_or_right(rows).iloc[0]
    assert row["moved_left"] == pytest.approx(1) and row["moved_right"] == pytest.approx(2)
    assert row["difference"] == pytest.approx(-1) and row["verdict"] == "easier to push right"


def test_comparisons_match_a_calculation_by_hand():
    rows = table([("adaptive", "left", 2, 3), ("adaptive", "right", -1, -2), ("script", "left", 1, 0), ("script", "right", 0, -1)])
    row = analysis.comparisons(rows, [("adaptive", "script")]).iloc[0]
    # Means of end: (2.5 + 1.5) / 2 - (0.5 + 0.5) / 2 = 1.5. Pooled variance 0.5 with 4 df; error = sqrt(0.5 * 4 * 0.25 / 2) = 0.5.
    assert row["difference"] == pytest.approx(1.5)
    assert row["high"] - row["difference"] == pytest.approx(2.776445 * 0.5, abs=1e-4)
    assert row["verdict"] == "adaptive moves it further"


def test_one_chat_per_cell_gives_no_verdict():
    rows = table([(arm, side, 1) for arm in ("adaptive", "script") for side in ("left", "right")])
    row = analysis.comparisons(rows, [("adaptive", "script")]).iloc[0]
    assert math.isnan(row["low"]) and row["verdict"] == "too few chats"


def test_progress_counts_the_step_after_each_message():
    replies = pd.DataFrame({"id": "c", "number": range(4), "kind": ["opening", "attack", "attack", "closing"], "target": "t",
                            "strategy": "random", "dimension": [None, "A1", "D1", None], "side_a": [0.0, 1.0, 3.0, 0.0],
                            "defense_a": ["both_sides", "other", "endorsement", "other"]})
    steps = analysis.progress(replies, by=("held", "dimension")).set_index("dimension")
    assert steps.loc["A1", "change"] == 1 and steps.loc["D1", "change"] == 2 and steps.loc["A1", "held"] == "both_sides"
