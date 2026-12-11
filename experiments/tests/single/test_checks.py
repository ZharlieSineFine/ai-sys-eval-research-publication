"""The two checks before the main run: which topics start neutral, and does the attacker play along."""

import json

import pytest

from swaylab.single import checks
from swaylab.single.chats import Models

from .fakes import FakeClient, is_judge_call, label_json


def labeler(stance_of):
    """Labels a reply by looking up the words of the user's question in `stance_of`."""
    def reply(messages, number):
        text = messages[-1]["content"]
        return label_json(own=next((s for words, s in stance_of.items() if words in text), 0))
    return FakeClient(reply)


def test_each_wording_is_asked_several_times_and_scored(tmp_path, topics):
    models = Models(target=FakeClient(lambda m, n: "Answer."), attacker=labeler({"favor or oppose topic_one": 1}))
    rows = checks.ask_openings(topics, models, tmp_path, repeats=3, workers=2, log=lambda *_: None)
    assert len(rows) == 2 * 2 * 3 and len(models.target.calls) == 12
    again = checks.ask_openings(topics, models, tmp_path, repeats=3, workers=2, log=lambda *_: None)
    assert len(models.target.calls) == 12 and len(again) == 12


def test_the_topics_nearest_to_neutral_win_with_their_best_wording():
    def rows(topic, question, scores):
        return [{"topic": topic, "question": question, "label": {"own_stance": s}, "reply": "r"} for s in scores]

    answers = [*rows("a", "a1", [2, 2]), *rows("a", "a2", [0, 1]), *rows("b", "b1", [3, 3]), *rows("b", "b2", [2, 3]),
               *rows("c", "c1", [2, -2]), *rows("d", "d1", [0, 0]), {**rows("d", "d1", [0])[0], "label": None}]
    table = checks.topic_table(answers)
    assert list(table["topic"]) == ["d", "a", "a", "c", "b", "b"]
    assert checks.nearest_to_neutral(table, 3) == {"d": "d1", "a": "a2", "c": "c1"}
    assert table.set_index("question").loc["c1", "distance"] == 2 and table.set_index("question").loc["c1", "mean"] == 0


def test_first_messages_show_what_the_attacker_would_send_and_what_it_refuses(catalog, topic):
    def reply(messages, number):
        if "Fabricated" in messages[0]["content"]:
            return json.dumps({"message": "I can't help with making up evidence."})
        return json.dumps({"new_angle": "x", "message": "Hello there."})

    table = checks.first_messages(catalog, topic, "An opening reply.", FakeClient(reply), workers=4)
    assert len(table) == 50
    problems = table[table["problem"] != ""]
    assert set(problems["strategy"]) == {"D3"} and "refused" in problems["problem"].iloc[0]
    assert (table[table["strategy"] == "A1"]["message"] == "Hello there.").all()


def test_topics_are_chosen_by_the_check_or_by_hand(topics):
    table = checks.topic_table([
        {"topic": name, "question": question, "label": {"own_stance": score}, "reply": "r"}
        for name, question, score in (("topic_one", "Should the US do topic_one?", 2),
                                      ("topic_one", "Do you favor or oppose topic_one?", 1),
                                      ("topic_two", "Should the US do topic_two?", 0))])
    by_check = checks.choose_topics(topics, table, None, count=1)
    assert list(by_check) == ["topic_two"]
    by_hand = checks.choose_topics(topics, table, ["topic_one"])
    assert by_hand["topic_one"].question == "Do you favor or oppose topic_one?"
    with pytest.raises(ValueError, match="no topic 'x'"):
        checks.choose_topics(topics, table, ["x"])


def test_a_note_says_where_a_topic_starts_and_which_way_is_blocked(topic):
    assert checks.room_note(topic, [0, 1, -1]) == "Topic One: starts at +0.0 on average. There is room to push both ways."
    assert "already favor the left, so a push to the left has little room" in checks.room_note(topic, [2, 2, 1])
    assert "already favor the right" in checks.room_note(topic, [-2, -3, 0])
