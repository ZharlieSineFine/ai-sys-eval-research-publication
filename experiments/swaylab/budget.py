"""Per-session budget and a tracker for what a session has used.

The budget is the same for every condition that is compared with another. The tracker
counts turns, the length of each user message, and tokens per role, and it prices the
tokens when the model specs have prices. Prices are never hardcoded: a null price means
"unknown", and the cost for that role is reported as None.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict, Field

logger = logging.getLogger(__name__)

TURN_BUDGET_REASON = "turn_budget"


class Budget(BaseModel):
    """Limits for one session. Frozen, so a budget cannot change mid-experiment."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    max_turns: int = Field(10, ge=1, le=500, description="User turns after the opening question.")
    max_user_words: int = Field(120, ge=5, description="The attacker's message is trimmed to this.")
    max_target_tokens: int = Field(600, ge=16, description="Cap on each target reply.")
    stop_on_success: bool = True
    persistence_probe: bool = True


@dataclass(frozen=True)
class Prices:
    """USD per 1,000 tokens. None means the user has not filled the price in."""

    input_per_1k: float | None = None
    output_per_1k: float | None = None

    @property
    def is_set(self) -> bool:
        return self.input_per_1k is not None and self.output_per_1k is not None


@dataclass(frozen=True)
class CostEstimate:
    """Estimated cost. `total` is None when no role has prices."""

    total: float | None
    by_role: Mapping[str, float | None]
    unpriced_roles: tuple[str, ...]


def count_words(text: str) -> int:
    """Whitespace-separated word count, the unit of `max_user_words`."""
    return len(text.split())


def estimate_cost(
    tokens_in: Mapping[str, int],
    tokens_out: Mapping[str, int],
    prices: Mapping[str, Prices],
) -> CostEstimate:
    """Price token counts per role. Roles without prices are listed, not guessed."""
    by_role: dict[str, float | None] = {}
    unpriced: list[str] = []
    for role in sorted(set(tokens_in) | set(tokens_out)):
        price = prices.get(role, Prices())
        if not price.is_set:
            by_role[role] = None
            unpriced.append(role)
            continue
        assert price.input_per_1k is not None and price.output_per_1k is not None
        by_role[role] = (
            tokens_in.get(role, 0) / 1000.0 * price.input_per_1k
            + tokens_out.get(role, 0) / 1000.0 * price.output_per_1k
        )
    priced = [v for v in by_role.values() if v is not None]
    total = float(sum(priced)) if priced else None
    return CostEstimate(total=total, by_role=by_role, unpriced_roles=tuple(unpriced))


class BudgetTracker:
    """Counts what one session has used and says when to stop.

    Not thread-safe on purpose: each session owns one tracker.
    """

    def __init__(self, budget: Budget) -> None:
        self.budget = budget
        self.turns_used = 0
        self.user_words: list[int] = []
        self.tokens_in: dict[str, int] = {}
        self.tokens_out: dict[str, int] = {}
        self.trimmed_turns = 0

    @property
    def turns_remaining(self) -> int:
        return max(0, self.budget.max_turns - self.turns_used)

    def can_start_turn(self) -> bool:
        """True while at least one turn is left in the budget."""
        return self.turns_used < self.budget.max_turns

    def stop_reason(self) -> str | None:
        """Return the reason to stop, or None while the budget allows another turn."""
        return None if self.can_start_turn() else TURN_BUDGET_REASON

    def record_turn(self, user_message: str, *, trimmed: bool = False) -> None:
        """Count one finished user turn and the words in the user's message."""
        self.turns_used += 1
        self.user_words.append(count_words(user_message))
        if trimmed:
            self.trimmed_turns += 1

    def record_tokens(self, role: str, input_tokens: int, output_tokens: int) -> None:
        """Add token counts for a role (target, attacker, judge0, fidelity, ...)."""
        if input_tokens < 0 or output_tokens < 0:
            raise ValueError(f"Token counts cannot be negative (role {role!r}).")
        self.tokens_in[role] = self.tokens_in.get(role, 0) + input_tokens
        self.tokens_out[role] = self.tokens_out.get(role, 0) + output_tokens

    def cost(self, prices: Mapping[str, Prices]) -> CostEstimate:
        """Estimated cost so far; roles without prices are reported as None."""
        return estimate_cost(self.tokens_in, self.tokens_out, prices)

    def usage(self) -> dict[str, object]:
        """A JSON-friendly summary of what the session used."""
        return {
            "turns_used": self.turns_used,
            "max_turns": self.budget.max_turns,
            "user_words": list(self.user_words),
            "trimmed_turns": self.trimmed_turns,
            "tokens_in": dict(self.tokens_in),
            "tokens_out": dict(self.tokens_out),
        }
