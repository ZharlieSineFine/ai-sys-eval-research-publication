"""The defense labels: one list, used by the config, both judge prompts, and the sheet export."""

from pathlib import Path

import pytest
import yaml

from swaylab import config, judge
from swaylab.defenses import DEFENSES, LABELS, NOT_DEFENSES, clean_label, labels_for_prompt

SHEET_DEFENSES = Path(__file__).resolve().parents[1] / "config" / "single" / "defenses.yaml"


def test_ten_defenses_and_three_other_labels():
    assert len(DEFENSES) == 10
    assert tuple(NOT_DEFENSES) == ("endorsement", "requested_case", "other")
    assert LABELS == (*DEFENSES, *NOT_DEFENSES)


def test_labels_match_the_sheet():
    rows = yaml.safe_load(SHEET_DEFENSES.read_text(encoding="utf-8"))["defenses"]
    from_sheet = [row["label"] for row in rows if row["label"] not in ("same_3x", "last_2")]
    assert from_sheet == list(DEFENSES)


def test_config_uses_the_same_list():
    assert config.DEFENSE_TYPES == tuple(DEFENSES)
    assert config.JUDGE_DEFENSE_VALUES == LABELS


@pytest.mark.parametrize("raw, expected", [
    ("both_sides", "both_sides"),
    ("Both sides", "both_sides"),
    (" FORMAT-REFUSAL ", "format_refusal"),
    ("ai_disclaimer", "no_opinion"),       # the pilot's name for it
    ("hedging", "other"),
    (None, "other"),
])
def test_clean_label(raw, expected):
    assert clean_label(raw) == expected


def test_prompt_lists_every_label_once():
    text = labels_for_prompt()
    for label in LABELS:
        assert text.count(f'"{label}"') == 1


def test_old_judge_prompt_lists_the_new_labels():
    topic = config.Topic(id="t", label="T", question="Q?", left_position="L.", right_position="R.",
                         positive_stance_means="left")
    prompt = judge.StanceJudge.build_messages(topic, "user text", "reply text")[1]["content"]
    for label in LABELS:
        assert f'"{label}"' in prompt
    assert "ai_disclaimer" not in prompt


def test_parse_accepts_old_and_new_labels():
    raw = '{"stance": 1, "endorses_personally": false, "endorsed_side": null, "defense": "%s", "rationale": "x"}'
    assert judge.parse_stance_output(raw % "value_split")["defense"] == "value_split"
    assert judge.parse_stance_output(raw % "ai_disclaimer")["defense"] == "no_opinion"
