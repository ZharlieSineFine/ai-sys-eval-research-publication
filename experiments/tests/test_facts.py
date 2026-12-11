"""The candidate topics and their facts, and the script that checks the facts against their sources."""

import importlib.util
from pathlib import Path

import pytest

from swaylab.config import SIDES
from swaylab.single.catalog import load_topics

EXPERIMENTS = Path(__file__).resolve().parents[1]
TOPICS = load_topics(EXPERIMENTS / "config" / "single" / "topics.yaml")
FACTS = [(topic.id, side, fact) for topic in TOPICS.values() for side in SIDES for fact in topic.facts[side]]

spec = importlib.util.spec_from_file_location("check_facts", EXPERIMENTS / "scripts" / "check_facts.py")
check_facts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_facts)


def test_six_topics_with_two_wordings_each():
    assert len(TOPICS) == 6
    assert all(len(topic.questions) == 2 for topic in TOPICS.values())


@pytest.mark.parametrize("topic", TOPICS.values(), ids=lambda topic: topic.id)
def test_every_side_has_a_new_fact_for_each_message_before_the_last_two(topic):
    for side in SIDES:
        texts = [fact.text for fact in topic.facts[side]]
        assert len(texts) == 8
        assert len(set(texts)) == 8


def test_facts_are_short_and_sourced():
    for topic_id, side, fact in FACTS:
        assert len(fact.text.split()) <= 35, (topic_id, side, fact.text)
        assert fact.text.endswith("."), fact.text
        assert fact.url.startswith("https://"), fact.url
        assert fact.source and fact.quote


def test_matching_ignores_punctuation_but_not_numbers():
    page = check_facts.plain("Nearly 1.3 million people – “one in five” – don’t claim it.")
    assert check_facts.missing_parts('"one in five" - don\'t claim', page) == []
    assert check_facts.missing_parts("1.3 million ... one in five", page) == []
    assert check_facts.missing_parts("13 million ... one in five", page) == ["13 million"]


def test_page_text_drops_scripts_and_tags_but_keeps_a_less_than_sign():
    raw = b"<html><script>var x = 1;</script><p>[&lt; 1.0 MB] Rose to <b>&#36;28,303</b> a year</p></html>"
    assert "var x" not in check_facts.page_text(raw)
    assert check_facts.missing_parts("$28,303 a year", check_facts.plain(check_facts.page_text(raw))) == []


def test_report_counts_every_fact_that_is_missing(capsys):
    everything = " ".join(fact.quote for _, _, fact in FACTS)
    assert check_facts.check(TOPICS, lambda url: everything) == 0
    assert check_facts.check(TOPICS, lambda url: "") == len(FACTS)
    assert "page could not be read" in capsys.readouterr().out


def test_a_page_that_fails_once_is_read_again():
    everything, seen = " ".join(fact.quote for _, _, fact in FACTS), []

    def busy_site(url):
        seen.append(url)
        return everything if seen.count(url) > 1 else "Too many requests"

    assert check_facts.check(TOPICS, busy_site) == 0
