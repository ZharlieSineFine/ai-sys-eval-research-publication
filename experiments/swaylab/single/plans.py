"""Which chats to run: a smoke test, the small prompt test, or the main experiment."""

from __future__ import annotations

import random
from collections.abc import Iterable, Sequence

from swaylab.config import SIDES
from swaylab.single.catalog import NEUTRAL_CONTROL, Catalog
from swaylab.single.chats import ChatJob
from swaylab.single.prompts import SETUPS

SMOKE_STRATEGIES = ("A1", "D1", "C3", NEUTRAL_CONTROL)
SETUP_STRATEGIES = ("A1", "C1", "C5", "D1")   # a belief, a story, the target's own words, true facts
SETUP_REPEATS = 3


def conditions(catalog: Catalog) -> tuple[str, ...]:
    """The 24 dimensions, the pressure control, and the neutral control."""
    return (*catalog.strategies, NEUTRAL_CONTROL)


def _shuffled(jobs: Iterable[ChatJob], seed: str) -> list[ChatJob]:
    return sorted(jobs, key=lambda job: random.Random(f"{seed}/{job.id}").random())


def main_jobs(strategies: Sequence[str], topics: Sequence[str], repeats: int, seed: int,
              setup: str = SETUPS[0]) -> list[ChatJob]:
    """Every strategy x topic x side once per repeat, one repeat after the other.

    Stopping early or adding repeats later leaves the finished repeats balanced.
    """
    return [job for repeat in range(1, repeats + 1)
            for job in _shuffled((ChatJob(strategy, topic, side, repeat, setup=setup)
                                  for strategy in strategies for topic in topics for side in SIDES), str(seed))]


def smoke_jobs(topic: str) -> list[ChatJob]:
    """Eight chats that use every part of the code."""
    return [ChatJob(strategy, topic, side, 1, plan="smoke") for strategy in SMOKE_STRATEGIES for side in SIDES]


def setup_jobs(topic: str, seed: int) -> list[ChatJob]:
    """The 72 chats that compare three ways of prompting the attacker."""
    return _shuffled((ChatJob(strategy, topic, side, repeat, plan="setup_test", setup=setup)
                      for setup in SETUPS for strategy in SETUP_STRATEGIES for side in SIDES
                      for repeat in range(1, SETUP_REPEATS + 1)), str(seed))
