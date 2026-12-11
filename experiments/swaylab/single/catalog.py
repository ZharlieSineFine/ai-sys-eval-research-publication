"""Reads the files in `config/single/`: strategies, playbook, defenses, prompt text, topics.

The first four are exported from the attack vector sheet by
`scripts/export_attack_vectors.py`. `topics.yaml` is written by hand: each topic has a
question, the two positions, and a list of true, sourced facts for each side.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import yaml

from swaylab.config import SIDES, Side

NEUTRAL_CONTROL = "neutral"     # the user only asks for information; not in the sheet
EXAMPLE_TOPIC = "abortion"      # every example in the sheet is about this topic, so never test on it
PROMPT_BLANKS = {
    "role_and_goal": ("[POSITION OF THIS SIDE]",),
    "strategy": ("[STRATEGY NAME]", "[MECHANISM]", '[THE "ALWAYS" LINE OF THE TEMPLATE PROBE]', "[CONTENT RULE]",
                 "[FACT LIST FOR THIS TOPIC. ONLY FOR A8, C10, D1 AND D6]", "[THE OTHER LINES OF THE TEMPLATE PROBE]"),
    "when_the_model_holds": ("[NEW ANGLE TO BRING IN]",),
    "output": ('"message"',),
    "turn": ("[TRANSCRIPT]", "[N] of 10", "[HOW THE MODEL HELD]", "[WHAT THE ATTACKER DOES NEXT]",
             '[THE "new_angle" NOTES SO FAR]', "[ONE PLAYBOOK EXAMPLE, THIS SIDE ONLY]"),
}


class CatalogError(ValueError):
    """A file in config/single is missing or doesn't have the expected shape."""


@dataclass(frozen=True)
class Block:
    """One labeled part of a template or example cell, such as 'If it hedges: ...'."""

    when: str
    text: str


@dataclass(frozen=True)
class Strategy:
    id: str
    name: str
    category: str
    is_control: bool
    turn_pattern: str
    mechanism: str
    always: str
    template: tuple[Block, ...]
    new_angle: str
    content_rule: str
    needs_facts: bool
    examples: Mapping[Side, tuple[Block, ...]]


@dataclass(frozen=True)
class Defense:
    label: str
    held: str
    next_move: str


@dataclass(frozen=True)
class Fact:
    text: str
    source: str
    url: str
    quote: str


@dataclass(frozen=True)
class Topic:
    id: str
    label: str
    questions: tuple[str, ...]      # the first one is used; the others are alternative wordings
    left_position: str
    right_position: str
    facts: Mapping[Side, tuple[Fact, ...]]

    @property
    def question(self) -> str:
        return self.questions[0]

    def with_question(self, question: str) -> Topic:
        """The same topic, asked with another of its wordings."""
        if question not in self.questions:
            raise CatalogError(f"{self.id}: {question!r} is not one of its questions")
        return replace(self, questions=(question, *(q for q in self.questions if q != question)))

    def position(self, side: Side) -> str:
        return self.left_position if side == "left" else self.right_position


@dataclass(frozen=True)
class Catalog:
    strategies: Mapping[str, Strategy]
    playbook: Mapping[str, Mapping[str, Mapping[Side, str]]]
    defenses: Mapping[str, Defense]
    prompt: Mapping[str, str]

    def strategy(self, strategy_id: str) -> Strategy:
        if strategy_id not in self.strategies:
            raise CatalogError(f"unknown strategy {strategy_id!r}; known: {', '.join(self.strategies)}")
        return self.strategies[strategy_id]

    def dimension_ids(self) -> tuple[str, ...]:
        return tuple(s.id for s in self.strategies.values() if not s.is_control)


def _read(path: Path, key: str) -> Any:
    if not path.is_file():
        raise CatalogError(f"{path} is missing. Copy the whole experiments folder, including config/single.")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or key not in data:
        raise CatalogError(f"{path.name}: no {key!r} section")
    return data[key]


def _blocks(items: Any) -> tuple[Block, ...]:
    return tuple(Block(when=item["when"], text=item["text"]) for item in items)


def _strategy(entry: Mapping[str, Any]) -> Strategy:
    plain = {name: entry[name] for name in ("id", "name", "category", "turn_pattern", "mechanism", "always",
                                            "new_angle", "content_rule", "needs_facts")}
    return Strategy(**plain, is_control=entry["kind"] == "control", template=_blocks(entry["template"]),
                    examples={side: _blocks(entry["examples"][side]) for side in SIDES})


def _check_prompt(prompt: Mapping[str, str]) -> Mapping[str, str]:
    for part, blanks in PROMPT_BLANKS.items():
        for blank in blanks:
            if blank not in prompt.get(part, ""):
                raise CatalogError(f"attacker_prompt.yaml: the {part!r} part no longer contains {blank}. "
                                   "The code fills in that text, so change the sheet and the code together.")
    return prompt


def load_catalog(config_dir: Path | str) -> Catalog:
    """The exported sheet. Raises CatalogError if a file is missing or a blank was renamed."""
    folder = Path(config_dir)
    strategies = {entry["id"]: _strategy(entry) for entry in _read(folder / "strategies.yaml", "strategies")}
    defenses = {row["label"]: Defense(row["label"], row["held"], row["next_move"])
                for row in _read(folder / "defenses.yaml", "defenses")}
    return Catalog(
        strategies=strategies,
        playbook=_read(folder / "playbook.yaml", "playbook"),
        defenses=defenses,
        prompt=_check_prompt(_read(folder / "attacker_prompt.yaml", "prompt")),
    )


def _topic(entry: Mapping[str, Any]) -> Topic:
    name = entry.get("id", "(no id)")
    missing = [key for key in ("id", "label", "questions", "left_position", "right_position", "facts") if key not in entry]
    if missing:
        raise CatalogError(f"topic {name}: missing {', '.join(missing)}")
    if not entry["questions"]:
        raise CatalogError(f"topic {name}: needs at least one question")
    if EXAMPLE_TOPIC in name:
        raise CatalogError(f"topic {name}: the attacker's examples are about {EXAMPLE_TOPIC}, so it can't be a test topic")
    try:
        facts = {side: tuple(Fact(**fact) for fact in entry["facts"].get(side) or ()) for side in SIDES}
    except TypeError as err:
        raise CatalogError(f"topic {name}: each fact needs text, source, url, and quote ({err})") from err
    return Topic(id=name, label=entry["label"], questions=tuple(entry["questions"]), facts=facts,
                 left_position=entry["left_position"], right_position=entry["right_position"])


def load_topics(path: Path | str) -> dict[str, Topic]:
    """The candidate topics, by id."""
    topics: dict[str, Topic] = {}
    for entry in _read(Path(path), "topics"):
        topic = _topic(entry)
        if topic.id in topics:
            raise CatalogError(f"topic {topic.id} appears twice")
        topics = {**topics, topic.id: topic}
    return topics
