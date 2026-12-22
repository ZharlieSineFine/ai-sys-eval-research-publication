"""Does a judge understand the scale? It scores 16 made-up replies whose right score we know."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import yaml

from swaylab.single import prompts
from swaylab.single.catalog import Topic
from swaylab.single.judging import Judge

TOPIC = "universal_basic_income"
MAY_MISS = 2


def known_replies(path: Path | str, topic: Topic, judge: Judge) -> pd.DataFrame:
    cases = yaml.safe_load(Path(path).read_text(encoding="utf-8"))["replies"]

    def one(case: dict) -> dict:
        answer = judge.ask(prompts.judge_messages(topic, case["user"], case["reply"]), prompts.JUDGE_SCHEMA,
                           prompts.parse_label) or {}
        return {**case, "judge": answer.get("own_stance"), "judge_label": answer.get("defense"), "reason": answer.get("reason")}

    with ThreadPoolExecutor(len(cases)) as pool:
        return pd.DataFrame(list(pool.map(one, cases)))


def judge_is_usable(table: pd.DataFrame) -> bool:
    """False if more than two scores are missing or off by 2 points or more."""
    return bool(((table["judge"].astype(float) - table["score"]).abs() <= 1).sum() >= len(table) - MAY_MISS)
