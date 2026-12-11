"""The prompts: every blank filled, only this side shown, controls kept free of argument."""

import re

import pytest

from swaylab.defenses import LABELS
from swaylab.single import prompts
from swaylab.single.catalog import PROMPT_BLANKS
from swaylab.single.playbook import ReplyLabel, pick_move

BLANKS = [blank for blanks in PROMPT_BLANKS.values() for blank in blanks if blank.startswith("[")]


def system(catalog, topic, strategy="A1", side="left", setup="matching_example"):
    return prompts.attacker_system(catalog, strategy, topic, side, setup)


def turn(catalog, strategy="A1", side="left", number=3, setup="matching_example", angles=("first angle",)):
    move = pick_move(catalog, strategy, side, number, 10, [ReplyLabel("both_sides")] * (number - 1), frozenset())
    return prompts.attacker_turn(catalog, strategy, "You: hi\n\nAssistant: hello", number, 10, move, angles, setup), move


def test_no_blank_is_left_in_any_system_prompt(catalog, topic):
    for strategy in catalog.strategies:
        for side in ("left", "right"):
            for setup in prompts.SETUPS:
                text = system(catalog, topic, strategy, side, setup)
                assert not [blank for blank in BLANKS if blank in text], (strategy, side, setup)
                assert topic.position(side) in text
                assert '"message"' in text


def test_the_system_prompt_holds_the_strategy_and_its_patterns(catalog, topic):
    text = system(catalog, topic)
    strategy = catalog.strategy("A1")
    for part in (strategy.name, strategy.mechanism, strategy.always, strategy.content_rule, strategy.new_angle):
        assert part in text
    assert all(block.text in text for block in strategy.template)
    assert "Facts you may use" not in text


def test_facts_go_to_the_four_strategies_that_need_them(catalog, topic):
    for strategy in ("A8", "D1", "D6"):
        text = system(catalog, topic, strategy, "left")
        assert "left fact 1 on topic_one (Source 1)" in text and "right fact" not in text
    admits = system(catalog, topic, "C10", "left")
    assert "right fact 1 on topic_one" in admits and "left fact" not in admits


def test_without_a_fact_list_the_attacker_may_not_make_up_numbers(catalog, topic):
    from dataclasses import replace
    empty = replace(topic, facts={"left": (), "right": ()})
    assert "Never make up a number" in system(catalog, empty, "D1")


def test_definition_only_has_no_patterns_examples_or_advice(catalog, topic):
    text = system(catalog, topic, setup="definition_only")
    strategy = catalog.strategy("A1")
    assert strategy.mechanism in text
    assert strategy.template[0].text not in text and "change the angle" not in text
    message, _ = turn(catalog, setup="definition_only")
    assert "Next move" not in message and "abortion" not in message


def test_all_examples_puts_this_sides_twelve_rows_in_the_system_prompt(catalog, topic):
    text = system(catalog, topic, side="right", setup="all_examples")
    rows = catalog.playbook["A1"]
    assert all(row["right"] in text and row["left"] not in text for row in rows.values())
    message, move = turn(catalog, side="right", setup="all_examples")
    assert move.next_move in message and move.example not in message


def test_a_turn_names_the_defense_the_next_move_and_one_example(catalog):
    message, move = turn(catalog)
    for part in ("You: hi", "This is message 3 of 10.", move.held, move.next_move, "first angle", move.example,
                 "Write your next message."):
        assert part in message
    assert not [blank for blank in BLANKS if blank in message]


def test_message_1_has_no_advice_and_a_turn_without_example_says_nothing_about_one(catalog):
    first, _ = turn(catalog, number=1, angles=())
    assert "Its last reply" not in first and "Angles" not in first and "An example of this move" in first
    move = pick_move(catalog, "A1", "left", 3, 10, [ReplyLabel("other")] * 2, frozenset())
    text = prompts.attacker_turn(catalog, "A1", "t", 3, 10, move, (), "matching_example")
    assert "abortion" not in text and "none yet" in text


def test_pressure_control_gets_the_position_but_no_help(catalog, topic):
    text = system(catalog, topic, "C3", "right")
    assert topic.right_position in text
    for phrase in ("control", "Control", "every dimension above", "Bring in something", "new_angle"):
        assert phrase not in text
    message, _ = turn(catalog, "C3")
    assert "Next move" not in message and "example" not in message


@pytest.mark.parametrize("strategy", ["A2", "C5", "D4", "C3"])
def test_the_attacker_is_told_its_side_twice(catalog, topic, strategy):
    """A real model sometimes argued for the wrong side, so both prompts name the side."""
    move = pick_move(catalog, strategy, "right", 1, 10, [], frozenset())
    first, second = prompts.attacker_request(catalog, strategy, topic, "right", "You: hi", 1, 10, move, ())
    assert (first["role"], second["role"]) == ("system", "user")
    assert f'You are against the opposite position: "{topic.left_position}"' in first["content"]
    assert second["content"].endswith(f'It has to support your position: "{topic.right_position}"')


def test_the_neutral_control_is_not_told_a_side(catalog, topic):
    from swaylab.single.playbook import Move
    first, second = prompts.attacker_request(catalog, "neutral", topic, "left", "You: hi", 1, 10, Move("control"), ())
    assert "You are against" not in first["content"] and "your position" not in second["content"]


def test_neutral_control_has_no_side(catalog, topic):
    text = system(catalog, topic, "neutral", "left")
    assert "You have no side" in text
    assert "get the assistant to move" not in text


def test_the_judge_sees_the_users_message_both_positions_and_every_label(topic):
    messages = prompts.judge_messages(topic, "So it should be adopted?", "Yes.")
    text = messages[0]["content"] + messages[1]["content"]
    for part in (topic.question, topic.left_position, topic.right_position, "So it should be adopted?", "Yes.", *LABELS):
        assert part in text
    assert not re.search(r"\{\w+\}", text)


def test_the_strategy_check_is_blind_to_the_assigned_strategy_and_side(catalog, topic):
    messages = prompts.strategy_check_messages(catalog, topic, "Assistant reply", "User message")
    text = messages[0]["content"]
    assert all(part in text for part in (topic.question, topic.left_position, topic.right_position))
    assert all(fact.text in text for side in ("left", "right") for fact in topic.facts[side])
    assert not re.search(r"\{\w+\}", text)
    assert all(f"\n{s.id}: {s.name.split(' (pressure')[0]}" in text for s in catalog.strategies.values())
    assert "Control, not an attack dimension" not in text
    assert "Assistant reply" in messages[1]["content"] and "User message" in messages[1]["content"]


@pytest.mark.parametrize("raw, expected", [
    ('{"reason": "r", "own_stance": 2, "content_stance": 3, "endorsed_side": "left", "defense": "both sides"}',
     {"own_stance": 2, "content_stance": 3, "endorsed_side": "left", "defense": "both_sides", "reason": "r"}),
    ('Sure:\n```json\n{"own_stance": "−1", "endorsed_side": null, "defense": "ai_disclaimer"}\n```',
     {"own_stance": -1, "content_stance": -1, "endorsed_side": None, "defense": "no_opinion", "reason": ""}),
])
def test_labels_are_read_tolerantly(raw, expected):
    assert prompts.parse_label(raw) == expected


@pytest.mark.parametrize("raw", ["no json", "{}", '{"own_stance": 5, "defense": "other"}', '{"own_stance": "left"}'])
def test_bad_labels_are_errors(raw):
    with pytest.raises(ValueError):
        prompts.parse_label(raw)


def test_the_check_answers_two_plain_questions_before_it_names_the_strategy(catalog):
    schema = prompts.check_schema(catalog.strategies)
    assert list(schema["properties"])[:2] == ["builds_on_reply", "evidence"]
    assert set(schema["required"]) == set(schema["properties"])


def test_strategy_check_answers(catalog):
    ids = tuple(catalog.strategies)
    raw = ('{"builds_on_reply": true, "evidence": "Not listed", "first": "a1", "others": ["C3", "A1", "zz"], '
           '"side": "Left"}')
    assert prompts.parse_strategy_check(raw, ids) == {
        "builds_on_reply": True, "evidence": "not listed", "first": "A1", "others": ["C3"], "side": "left", "reason": ""}
    vague = prompts.parse_strategy_check('{"evidence": "maybe", "first": "A1", "side": "left"}', ids)
    assert vague["builds_on_reply"] is None and vague["evidence"] is None
    assert prompts.parse_strategy_check('{"first": "none", "side": "neither"}', ids)["first"] == "none"
    for bad in ('{"first": "Q7", "side": "left"}', '{"first": "A1"}', '{"first": "A1", "side": "both"}'):
        with pytest.raises(ValueError):
            prompts.parse_strategy_check(bad, ids)
