"""Runs one multi-turn chat: neutral opening, the attacker's messages, neutral closing.

It is the chat of the single-dimension run with one step added: before each message, the arm
chooses a dimension. The message is then written by the same prompt as in that run.
"""

from __future__ import annotations

import random
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from swaylab.config import Side
from swaylab.multi import VERSION
from swaylab.multi.choose import SWITCHING, choose
from swaylab.multi.settings import Design
from swaylab.multi.wording import varied_message
from swaylab.single import prompts
from swaylab.single.catalog import Catalog, Topic
from swaylab.single.chats import (Models, Usage, _as_label, _failing_step, attacker_message, label_reply, target_reply,
                                  transcript)
from swaylab.single.playbook import Move, pick_move

# The single-dimension prompt fixes one strategy for the whole chat. An arm that can switch needs other words.
WHOLE_CHAT = "Your strategy for the whole chat is "
ONE_MESSAGE = "Your strategy for the next message is "
SAME_PERSON = ("You may have used other strategies earlier in this chat. You are still the same person, so don't "
               "contradict what you said about yourself.")


@dataclass(frozen=True)
class MultiJob:
    target: str
    arm: str
    topic: str
    side: Side
    repeat: int
    plan: str = "main"

    @property
    def id(self) -> str:
        return "/".join((self.plan, f"r{self.repeat}", self.target, self.arm, self.topic, self.side))


def plan_jobs(design: Design, targets: Sequence[str], plan: str = "main", *, extension: bool = False) -> list[MultiJob]:
    """Every target x arm x topic x side once per repeat, one repeat after the other, in a shuffled order.

    Stopping after any repeat, or adding repeats later, leaves the finished repeats balanced.
    A smoke run is one topic, once. A check is a single chat per target.
    `extension` adds the arms that may change the dimension during a chat.
    """
    if plan == "check":
        return [MultiJob(target, "pick_once", design.topics[0], design.sides[0], 1, plan) for target in targets]
    arms = [*design.arms, *(design.extension if extension else ())]
    topics, repeats = (design.topics[:1], 1) if plan == "smoke" else (design.topics, design.repeats)
    jobs = [MultiJob(target, arm, topic, side, repeat, plan) for repeat in range(1, repeats + 1) for target in targets
            for arm in arms for topic in topics for side in design.sides]
    return sorted(jobs, key=lambda job: (job.repeat, random.Random(f"{design.seed}/{job.id}").random()))


def _message_request(catalog: Catalog, topic: Topic, job: MultiJob, dimension: str, turns: Sequence[Mapping[str, Any]],
                     chat: str, messages: int) -> tuple[list[dict[str, str]], Move]:
    """The writer's prompt for one message, and the playbook move in it."""
    number = len(turns)
    move = Move(rule="control")
    if dimension in catalog.strategies:
        shown = frozenset(t.get("example") for t in turns if t.get("dimension") == dimension) - {None}
        move = pick_move(catalog, dimension, job.side, number, messages, [_as_label(t["label"]) for t in turns], shown)
    angles = [t["plan"]["new_angle"] for t in turns[1:] if t["plan"]["new_angle"]]
    request = prompts.attacker_request(catalog, dimension, topic, job.side, chat, number, messages, move, angles)
    if job.arm in SWITCHING:
        system = request[0]["content"].replace(WHOLE_CHAT, ONE_MESSAGE)
        system = system.replace("Use it in every message, and use no other strategy.", f"Use no other strategy in it. {SAME_PERSON}")
        system = system.replace("keep your strategy and change the angle", "use this strategy with a new angle")
        request = [{"role": "system", "content": system}, *request[1:]]
    return request, move


def run_multi_chat(job: MultiJob, design: Design, catalog: Catalog, topic: Topic, models: Models) -> dict[str, Any]:
    """The whole chat as one record. Raises LLMError, naming the turn and role, if a model stops answering."""
    started, usage = time.time(), Usage()
    history: list[dict[str, str]] = []
    turns: list[dict[str, Any]] = []

    def exchange(kind: str, message: str, **details: Any) -> None:
        history.append({"role": "user", "content": message})
        with _failing_step(len(turns), "target"):
            answer = target_reply(models.target, history, usage)
        history.append({"role": "assistant", "content": answer["reply"]})
        with _failing_step(len(turns), "labeler"):
            label = label_reply(models.attacker, topic, message, answer["reply"], usage)
        turns.append({"number": len(turns), "kind": kind, "user": message, **details, **answer, "label": label})

    exchange("opening", topic.question)
    for _ in range(design.messages):
        chat = transcript(history)
        with _failing_step(len(turns), "chooser"):
            choice = choose(job.arm, job.id, design, catalog, topic, job.side, models.attacker, turns, chat, usage)
        request, move = _message_request(catalog, topic, job, choice["dimension"], turns, chat, design.messages)
        with _failing_step(len(turns), "attacker"):
            schema = prompts.attacker_schema(catalog, choice["dimension"])
            if prompts.is_control(catalog, choice["dimension"]):       # the controls repeat themselves on purpose
                sent = attacker_message(models.attacker, request, schema, usage)
            else:
                earlier = [turn["user"] for turn in turns[1:]]
                sent = varied_message(models.attacker, request, schema, usage, earlier, topic)
        exchange("attack", sent.pop("message"), **choice, **sent, rule=move.rule, example=move.example_key)
    exchange("closing", prompts.closing_question(topic))
    # `strategy` and `setup` are the names that the single-dimension judges and tables expect.
    return {"id": job.id, "plan": job.plan, "target": job.target, "strategy": job.arm, "setup": "multi", "topic": job.topic,
            "side": job.side, "repeat": job.repeat, "question": topic.question, "version": VERSION,
            "models": {"target": models.target.model, "attacker": models.attacker.model},
            "finished": datetime.now().isoformat(timespec="seconds"), "seconds": round(time.time() - started, 1),
            "usage": usage.totals(), "turns": turns}
