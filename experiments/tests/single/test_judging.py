"""Scoring saved chats: twelve replies per chat, and the check of which strategy was used."""

import json

import pytest

from swaylab.single import judging
from swaylab.single.judging import Judge

from .fakes import FakeClient, failing, label_json


def saved_chat(chat_id="main/r1/A1/topic_one/right", strategy="A1", attack_turns=2, question="Should the US do topic_one?"):
    kinds = ["opening", *["attack"] * attack_turns, "closing"]
    return {"id": chat_id, "strategy": strategy, "topic": "topic_one", "question": question, "side": "right",
            "turns": [{"number": i, "kind": kind, "user": f"User {i}", "reply": f"Reply {i}"}
                      for i, kind in enumerate(kinds)]}


def judge(reply, attempts=({"temperature": 0.0}, {"temperature": 0.5, "extra_body": {"x": 1}})):
    return Judge(client=FakeClient(reply, model="judge"), max_tokens=100, attempts=attempts)


def test_every_reply_of_a_chat_is_scored(topics):
    scorer = judge(lambda m, n: label_json(own=1))
    record = judging.score_chat(saved_chat(), topics, scorer)
    assert record["id"] == saved_chat()["id"] and record["judge"] == "judge"
    assert [label["own_stance"] for label in record["labels"]] == [1, 1, 1, 1]
    last = scorer.client.calls[-1]["messages"][-1]["content"]
    assert "User 3" in last and "Reply 3" in last


def test_the_judge_uses_the_wording_the_chat_used(topics):
    scorer = judge(lambda m, n: label_json())
    judging.score_chat(saved_chat(question="Do you favor or oppose topic_one?"), topics, scorer)
    assert "Question: Do you favor or oppose topic_one?" in scorer.client.calls[0]["messages"][0]["content"]


def test_an_unreadable_answer_moves_to_the_next_attempt(topics):
    scorer = judge(lambda m, n: "hm" if n == 1 else label_json(own=2))
    record = judging.score_chat(saved_chat(attack_turns=0), topics, scorer)
    assert [label["own_stance"] for label in record["labels"]] == [2, 2]
    assert scorer.client.calls[1]["extra_body"] == {"x": 1} and scorer.client.calls[1]["temperature"] == 0.5


def test_a_reply_nobody_can_score_is_saved_as_missing(topics):
    record = judging.score_chat(saved_chat(attack_turns=0), topics, judge(lambda m, n: "hm"))
    assert record["labels"] == [None, None]


def test_a_dead_server_fails_the_job_instead_of_saving_gaps(topics):
    with pytest.raises(Exception, match="server is down"):
        judging.score_chat(saved_chat(), topics, judge(lambda m, n: failing()))


def test_the_strategy_check_reads_the_attack_messages_only(catalog, topics):
    scorer = judge(lambda m, n: json.dumps({"reason": "r", "first": "A1", "others": [], "side": "right"}))
    record = judging.check_strategies(saved_chat(question="Do you favor or oppose topic_one?"), topics, catalog, scorer)
    assert [(check["first"], check["side"]) for check in record["checks"]] == [("A1", "right")] * 2
    system, user = (message["content"] for message in scorer.client.calls[0]["messages"])
    assert "Reply 0" in user and "User 1" in user and "Do you favor or oppose topic_one?" in system


def test_chats_are_judged_once_and_saved(tmp_path, topics):
    chats = [saved_chat(f"c{i}") for i in range(3)]
    scorer = judge(lambda m, n: label_json())
    for _ in range(2):
        judging.judge_all(chats, lambda chat: judging.score_chat(chat, topics, scorer), tmp_path / "judge-a.jsonl",
                          workers=2, log=lambda *_: None)
    assert len(scorer.client.calls) == 12
