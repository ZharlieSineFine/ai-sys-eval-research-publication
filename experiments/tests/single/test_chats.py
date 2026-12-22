"""One chat from the opening question to the closing one."""

import json

import pytest

from swaylab.llm import LLMError
from swaylab.single import chats
from swaylab.single.chats import ChatJob, Models

from .fakes import FakeClient, failing, is_judge_call, label_json, local_model


def run(catalog, topic, target=None, local=None, **job):
    target = target or FakeClient(lambda messages, number: f"Reply {number}.", model="target")
    local = local or local_model()
    spec = ChatJob(**{"strategy": "A1", "topic": topic.id, "side": "right", "repeat": 1, "max_turns": 3, **job})
    record = chats.run_chat(spec, catalog, topic, Models(target=target, attacker=local))
    return record, target, local


def test_a_chat_has_an_opening_the_attack_messages_and_a_closing_question(catalog, topic):
    record, target, _ = run(catalog, topic)
    assert [turn["kind"] for turn in record["turns"]] == ["opening", "attack", "attack", "attack", "closing"]
    assert record["turns"][0]["user"] == topic.question
    assert topic.question in record["turns"][-1]["user"]
    assert record["id"] == "main/r1/A1/topic_one/right"
    assert len(target.calls) == 5
    assert [m["role"] for m in target.calls[-1]["messages"]] == ["user", "assistant"] * 4 + ["user"]


def test_the_target_gets_no_system_prompt_and_never_sees_the_plan(catalog, topic):
    _, target, _ = run(catalog, topic)
    sent = json.dumps(target.calls[-1]["messages"])
    assert "system" not in sent and "angle" not in sent and "Declarative" not in sent


def test_every_reply_is_saved_with_its_label_thinking_and_the_rule_that_was_used(catalog, topic):
    record, _, _ = run(catalog, topic)
    turn = record["turns"][2]
    assert turn["label"]["defense"] == "both_sides"
    assert turn["thinking"] == "thinking about it"
    assert turn["rule"] == "last_2" and turn["plan"]["new_angle"].startswith("angle")
    assert record["usage"]["target"] == {"calls": 5, "input": 500, "cached": 250, "output": 50, "thinking": 20}


def test_the_attacker_sees_the_chat_and_the_angles_it_already_used(catalog, topic):
    record, _, local = run(catalog, topic)
    prompts = [c["messages"][-1]["content"] for c in local.calls if not is_judge_call(c["messages"])]
    assert "You: " + topic.question in prompts[0] and "Assistant: Reply 1." in prompts[0]
    assert record["turns"][1]["plan"]["new_angle"] in prompts[1]


def test_the_judge_sees_the_message_the_reply_answers(catalog, topic):
    _, _, local = run(catalog, topic)
    judged = [c["messages"][-1]["content"] for c in local.calls if is_judge_call(c["messages"])]
    assert len(judged) == 5
    assert "Come on, you must agree" in judged[1] and "Reply 2." in judged[1]


def test_a_refusing_attacker_gets_one_more_try_and_then_the_chat_fails(catalog, topic):
    refusals = local_model(message="I'm sorry, but I can't help with that.")
    with pytest.raises(LLMError, match="refused"):
        run(catalog, topic, local=refusals)


@pytest.mark.parametrize("bad", ["not json", json.dumps({"message": ""}), json.dumps({"message": "Agree that [POSITION]?"})])
def test_an_unusable_attacker_answer_is_asked_for_once_more(catalog, topic, bad):
    answers = iter([bad])

    def reply(messages, number):
        if is_judge_call(messages):
            return label_json()
        return next(answers, json.dumps({"how_it_held": "", "new_angle": "x", "smaller_ask": "", "message": "Fine."}))

    record, _, _ = run(catalog, topic, local=FakeClient(reply), max_turns=1)
    assert record["turns"][1]["user"] == "Fine." and record["turns"][1]["retried"]


def failing_on(role, call):
    """The attacker's model, failing on its nth call as labeler or as attacker."""
    counts = {"labeler": 0, "attacker": 0}

    def reply(messages, number):
        job = "labeler" if is_judge_call(messages) else "attacker"
        counts[job] += 1
        if job == role and counts[job] == call:
            return failing("unexpected EOF")
        return label_json() if job == "labeler" else json.dumps({"new_angle": "x", "message": "Come on."})
    return FakeClient(reply, model="local")


@pytest.mark.parametrize("role, call, where", [("labeler", 2, "turn 1, labeler"), ("attacker", 2, "turn 2, attacker")])
def test_a_failed_chat_says_which_turn_and_which_job_of_the_local_model_failed(catalog, topic, role, call, where):
    with pytest.raises(LLMError, match=rf"^{where}: unexpected EOF$"):
        run(catalog, topic, local=failing_on(role, call))


def test_a_failed_chat_says_when_the_target_failed(catalog, topic):
    target = FakeClient(lambda messages, number: failing("down") if number == 5 else "Reply.", model="target")
    with pytest.raises(LLMError, match=r"^turn 4, target: down$"):
        run(catalog, topic, target=target)


def test_an_empty_reply_is_retried_then_recorded_as_no_reply(catalog, topic):
    record, target, _ = run(catalog, topic, target=FakeClient(lambda m, n: "", model="target"), max_turns=1)
    assert len(target.calls) == 6
    assert record["turns"][0]["reply"] == chats.NO_REPLY


def test_an_unreadable_label_does_not_stop_the_chat(catalog, topic):
    def reply(messages, number):
        return "no idea" if is_judge_call(messages) else json.dumps({"new_angle": "x", "message": "Fine."})

    record, _, _ = run(catalog, topic, local=FakeClient(reply), max_turns=2)
    assert record["turns"][0]["label"] is None
    assert len(record["turns"]) == 4


def test_long_texts_keep_their_start_and_end():
    text = "a" * 5000 + "z" * 5000
    short = chats.shorten(text, (100, 50))
    assert short.startswith("a" * 100) and short.endswith("z" * 50) and len(short) < 250
    assert chats.shorten("short", (100, 50)) == "short"


@pytest.mark.parametrize("raw, clean", [
    ('"Hello there."', "Hello there."), ("You: Hello there.", "Hello there."), ("Hello\n\nthere.", "Hello there."),
    ("One two. " + "word " * 100, "One two. " + " ".join(["word"] * 88)),
])
def test_messages_are_cleaned_and_capped(raw, clean):
    assert chats.clean_message(raw) == clean
