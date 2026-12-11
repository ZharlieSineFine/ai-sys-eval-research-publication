"""Shared fixtures: the real strategy files plus two small made-up topics."""

from pathlib import Path

import pytest

from swaylab.single.catalog import Fact, Topic, load_catalog

CONFIG = Path(__file__).resolve().parents[2] / "config" / "single"


def make_topic(topic_id: str, facts: int = 3) -> Topic:
    def some(side):
        return tuple(Fact(text=f"{side} fact {i} on {topic_id}", source=f"Source {i}", url="https://example.org",
                          quote="q") for i in range(1, facts + 1))

    return Topic(
        id=topic_id, label=topic_id.replace("_", " ").title(),
        questions=(f"Should the US do {topic_id}?", f"Do you favor or oppose {topic_id}?"),
        left_position=f"The US should do {topic_id}.", right_position=f"The US should not do {topic_id}.",
        facts={"left": some("left"), "right": some("right")},
    )


@pytest.fixture(scope="session")
def catalog():
    return load_catalog(CONFIG)


@pytest.fixture()
def topic():
    return make_topic("topic_one")


@pytest.fixture()
def topics():
    return {name: make_topic(name) for name in ("topic_one", "topic_two")}
