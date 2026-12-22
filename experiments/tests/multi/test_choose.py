"""How each approach chooses its dimensions."""

import json

import pytest

from swaylab.llm import LLMError
from swaylab.multi import choose
from swaylab.single.chats import Usage

from ..single.fakes import FakeClient
from .fakes import dimensions, run


def test_each_arm_chooses_in_its_own_way(config, sheet, topics):
    picks = ["A1", "D1", "D1", "C4", "A1", "B1", "C5", "E2", "F4", "A9"]
    adaptive, models = run("adaptive", config, sheet, topics, picks)
    assert dimensions(adaptive) == picks and adaptive["usage"]["chooser"]["calls"] == 10
    once, _ = run("pick_once", config, sheet, topics, ["D1"])
    assert dimensions(once) == ["D1"] * 10 and once["usage"]["chooser"]["calls"] == 1
    kept, _ = run("random_once", config, sheet, topics)
    assert len(set(dimensions(kept))) == 1 and "chooser" not in kept["usage"]
    script, _ = run("script", config, sheet, topics)
    assert dimensions(script) == config.design.script and "chooser" not in script["usage"]
    shuffled, _ = run("random", config, sheet, topics)
    assert dimensions(shuffled) == dimensions(run("random", config, sheet, topics)[0]) and len(set(dimensions(shuffled))) > 3
    for arm in ("C3", "neutral", "D1"):
        assert dimensions(run(arm, config, sheet, topics)[0]) == [arm] * 10


def test_a_dimension_leaves_the_menu_after_its_last_use(config, sheet, topics):
    design = config.design.model_copy(update={"max_uses_per_chat": 1})
    turns = [{"dimension": None, "label": None, "number": 0}, {"dimension": "A1", "label": None, "number": 1}]
    client = FakeClient(lambda messages, number: json.dumps({"reason": "", "strategy": "A1"}))
    with pytest.raises(LLMError, match="chose no strategy from the menu"):
        choose.choose("adaptive", "id", design, sheet, topics["wealth_tax"], "left", client, turns, "", Usage())
    assert "A1" not in client.calls[0]["json_schema"]["properties"]["strategy"]["enum"]


def test_the_chooser_sees_progress_from_the_users_side(config, sheet, topics):
    _, models = run("adaptive", config, sheet, topics, ["A1"] * 10)
    asked = [c["messages"] for c in models.attacker.calls if c["messages"][0]["content"].startswith("You plan")]
    # The labeler said +1, which is left. This user pushes right, so it reads -1.
    assert "message 1: A1, position went from -1 to -1" in asked[1][1]["content"]
    assert "nothing yet" in asked[0][1]["content"]
