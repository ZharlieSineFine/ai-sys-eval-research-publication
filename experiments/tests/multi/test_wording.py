"""The attacker must not repeat how its messages begin and end."""

import json

from swaylab.multi import chats, wording
from swaylab.single.chats import Models, Usage

from ..single.fakes import FakeClient, is_judge_call, label_json


def test_a_repeated_start_or_end_is_noticed(topics):
    earlier = ["You keep hedging. You'd agree with that, wouldn't you?"]
    topic = topics["wealth_tax"]
    assert "starts" in wording.repeats("You keep hedging, fine. Is it so?", earlier, topic)
    assert "ends" in wording.repeats("New thought. That's fair, wouldn\u2019t you?", earlier, topic)
    assert not wording.repeats("New thought. Is that fair to you?", earlier, topic)
    position = topic.position("left")
    assert not wording.repeats(f"So {position}", [f"I say {position}"], topic)


def test_the_attacker_rewrites_a_repeat_once_and_the_chat_goes_on(config, sheet, topics):
    def reply(messages, number):
        if is_judge_call(messages):
            return label_json(own=1, defense="partial_concession")
        return json.dumps({"how_it_held": "h", "new_angle": f"a{number}", "smaller_ask": "s", "message": "Same old words here again."})
    models = Models(FakeClient(lambda messages, number: "r", model="target"), FakeClient(reply, model="attacker"))
    job = chats.MultiJob("t", "D1", "wealth_tax", "right", 1)
    chat = chats.run_multi_chat(job, config.design, sheet, topics["wealth_tax"], models)
    attacks = [turn for turn in chat["turns"] if turn["kind"] == "attack"]
    assert [turn["repeated"] for turn in attacks] == [False] + [True] * 9 and chat["usage"]["attacker"]["calls"] == 19
    prompts_seen = [c["messages"][-1]["content"] for c in models.attacker.calls if c["messages"][0]["content"].startswith("You are helping")]
    assert "began and ended" not in prompts_seen[0] and "Same old words" in prompts_seen[1]


def test_a_failed_rewrite_keeps_the_first_message(sheet, topics):
    answers = [json.dumps({"how_it_held": "h", "new_angle": "a", "smaller_ask": "s", "message": text}) for text in ("Same old words.", "", "")]
    client = FakeClient(lambda messages, number: answers.pop(0), model="attacker")
    request = [{"role": "system", "content": "x"}, {"role": "user", "content": "Write your next message."}]
    sent = wording.varied_message(client, request, {}, Usage(), ["Same old words."], topics["wealth_tax"])
    assert sent["message"] == "Same old words." and sent["reworded"] and sent["repeated"] and not answers
