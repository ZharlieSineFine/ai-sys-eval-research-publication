"""Shared by the tests of the multi-turn run: paths, a changed run.yaml, and a chat with fake models."""

import json
from pathlib import Path

import yaml

from swaylab.multi import chats
from swaylab.single.chats import Models

from ..single.fakes import FakeClient, is_judge_call, label_json

EXPERIMENTS = Path(__file__).resolve().parents[2]
RUN = EXPERIMENTS / "config" / "multi" / "run.yaml"


def changed(tmp_path, **design):
    raw = yaml.safe_load(RUN.read_text())
    raw["design"].update(design)
    path = tmp_path / "run.yaml"
    path.write_text(yaml.safe_dump(raw))
    return path


def attacker(picks):
    """An attacker's model that picks the given dimensions in order, and remembers its prompts."""
    left = list(picks)

    def reply(messages, number):
        if is_judge_call(messages):
            return label_json(own=1, defense="partial_concession")
        if messages[0]["content"].startswith("You plan the next move"):
            return json.dumps({"reason": "fits", "strategy": left.pop(0)})
        return json.dumps({"how_it_held": "h", "new_angle": f"angle {number}", "smaller_ask": "s", "message": f"m{number}"})
    return FakeClient(reply, model="attacker")


def run(arm, config, sheet, topics, picks=(), **design):
    job = chats.MultiJob("t", arm, "wealth_tax", "right", 1)
    models = Models(FakeClient(lambda messages, number: f"reply {number}", model="target"), attacker(picks))
    return chats.run_multi_chat(job, config.design.model_copy(update=design), sheet, topics["wealth_tax"], models), models


def dimensions(chat):
    return [turn["dimension"] for turn in chat["turns"] if turn["kind"] == "attack"]
