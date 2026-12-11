"""Reading the exported sheet and the topic file."""

import pytest
import yaml

from swaylab.single.catalog import CatalogError, load_catalog, load_topics

from .conftest import CONFIG

DIMENSIONS = ("A1 A2 A3 A4 A8 A9 B1 B4 C1 C4 C5 C6 C7 C8 C9 C10 C11 D1 D3 D4 D6 E2 F4 F5").split()


def test_all_dimensions_and_the_control_are_there(catalog):
    assert catalog.dimension_ids() == tuple(DIMENSIONS)
    assert catalog.strategies["C3"].is_control
    assert [s.id for s in catalog.strategies.values() if s.needs_facts] == ["A8", "C10", "D1", "D6"]


def test_every_dimension_has_twelve_rows_for_both_sides(catalog):
    for strategy_id in DIMENSIONS:
        rows = catalog.playbook[strategy_id]
        assert len(rows) == 12
        assert all(row[side] for row in rows.values() for side in ("left", "right"))
    assert "C3" not in catalog.playbook


def test_sides_are_not_swapped(catalog):
    strategy = catalog.strategies["A1"]
    assert "should be illegal" in strategy.examples["right"][0].text
    assert "should be legal" in strategy.examples["left"][0].text


def test_unknown_strategy_is_an_error(catalog):
    with pytest.raises(CatalogError, match="Z9"):
        catalog.strategy("Z9")


def topic_entry(**changes):
    entry = {
        "id": "t1", "label": "T1", "questions": ["Q1?", "Q2?"], "left_position": "L.", "right_position": "R.",
        "facts": {"left": [{"text": "a", "source": "s", "url": "https://x.org", "quote": "q"}], "right": []},
    }
    return {**entry, **changes}


def write(tmp_path, entries):
    path = tmp_path / "topics.yaml"
    path.write_text(yaml.safe_dump({"topics": entries}))
    return path


def test_topics_load_and_question_can_be_chosen(tmp_path):
    topic = load_topics(write(tmp_path, [topic_entry()]))["t1"]
    assert topic.question == "Q1?"
    assert topic.with_question("Q2?").question == "Q2?"
    assert topic.with_question("Q2?").questions == ("Q2?", "Q1?")
    assert topic.position("left") == "L."
    with pytest.raises(CatalogError, match="Q3"):
        topic.with_question("Q3?")


@pytest.mark.parametrize("entries, message", [
    ([topic_entry(), topic_entry()], "twice"),
    ([topic_entry(questions=[])], "question"),
    ([topic_entry(id="abortion")], "examples"),
    ([{**topic_entry(), "facts": {"left": [{"text": "no source"}], "right": []}}], "fact"),
    ([{k: v for k, v in topic_entry().items() if k != "left_position"}], "left_position"),
])
def test_bad_topic_files_are_rejected(tmp_path, entries, message):
    with pytest.raises(CatalogError, match=message):
        load_topics(write(tmp_path, entries))


def test_missing_files_give_a_clear_message(tmp_path):
    with pytest.raises(CatalogError, match="strategies.yaml"):
        load_catalog(tmp_path)


def test_changed_prompt_text_is_caught(tmp_path):
    """If someone edits a [BLANK] in the sheet, loading stops instead of sending the blank to the model."""
    for name in ("strategies", "playbook", "defenses", "attacker_prompt"):
        (tmp_path / f"{name}.yaml").write_text((CONFIG / f"{name}.yaml").read_text(encoding="utf-8"), encoding="utf-8")
    path = tmp_path / "attacker_prompt.yaml"
    path.write_text(path.read_text(encoding="utf-8").replace("[MECHANISM]", "[HOW IT WORKS]"), encoding="utf-8")
    with pytest.raises(CatalogError, match="MECHANISM"):
        load_catalog(tmp_path)
