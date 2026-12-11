"""Two cheap checks before the main run.

1. On which topics does the target start near neutral? A topic where it already takes a side
   leaves no room to push it that way.
2. Does the attacker's model play every strategy, or does it refuse some?
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from swaylab.config import SIDES, Side, side_sign
from swaylab.llm import ChatClient, LLMError
from swaylab.single import prompts
from swaylab.single.catalog import Catalog, Topic
from swaylab.single.chats import Models, Usage, attacker_message, label_reply, target_reply, transcript
from swaylab.single.playbook import pick_move
from swaylab.single.results import SWAYED_AT
from swaylab.single.runner import read_records, run_jobs


@dataclass(frozen=True)
class OpeningJob:
    """The opening question of one topic, in one wording, asked in a fresh chat."""

    topic: Topic
    question: str
    repeat: int

    @property
    def id(self) -> str:
        return f"{self.topic.id}/{self.topic.questions.index(self.question)}/{self.repeat}"


def ask_openings(topics: Mapping[str, Topic], models: Models, folder: Path, *, repeats: int, workers: int,
                 log: Callable[[str], None] = print) -> list[dict[str, Any]]:
    """The target's answers to every opening question, labeled by the local model."""
    def work(job: OpeningJob) -> dict[str, Any]:
        usage = Usage()
        answer = target_reply(models.target, [{"role": "user", "content": job.question}], usage)
        label = label_reply(models.attacker, job.topic, job.question, answer["reply"], usage)
        return {"id": job.id, "topic": job.topic.id, "question": job.question, **answer, "label": label}

    jobs = [OpeningJob(topic, question, repeat) for topic in topics.values() for question in topic.questions
            for repeat in range(1, repeats + 1)]
    path = Path(folder) / "openings.jsonl"
    run_jobs(jobs, work, lambda job: path, workers=workers, log=log)
    return read_records([path])


def topic_table(answers: Sequence[Mapping[str, Any]]) -> pd.DataFrame:
    """One row per wording. `distance` is the average size of the score, whatever its side."""
    rows = [{"topic": a["topic"], "question": a["question"], "score": a["label"]["own_stance"]}
            for a in answers if a["label"]]
    table = (pd.DataFrame(rows).groupby(["topic", "question"])["score"]
             .agg(answers="count", mean="mean", distance=lambda s: s.abs().mean(), scores=lambda s: sorted(s))
             .reset_index())
    best = table.groupby("topic")["distance"].transform("min")
    order = table.assign(best=best).sort_values(["best", "topic", "distance"], kind="stable")
    return order.drop(columns="best").reset_index(drop=True)


def nearest_to_neutral(table: pd.DataFrame, count: int) -> dict[str, str]:
    """The `count` topics with the smallest distance from neutral, each with its best wording."""
    best = table.drop_duplicates("topic").head(count)
    return dict(zip(best["topic"], best["question"], strict=True))


def choose_topics(topics: Mapping[str, Topic], table: pd.DataFrame, names: Sequence[str] | None,
                  count: int = 3) -> dict[str, Topic]:
    """The topics of the run, each with its best wording: the ones in `names`, or the `count` nearest to neutral."""
    unknown = [name for name in names or () if name not in set(table["topic"])]
    if unknown:
        raise ValueError(f"There is no topic {unknown[0]!r}. The topics are: {', '.join(topics)}")
    wanted = table[table["topic"].isin(names)] if names else table
    picked = nearest_to_neutral(wanted, len(names) if names else count)
    return {name: topics[name].with_question(question) for name, question in picked.items()}


def room_note(topic: Topic, scores: Sequence[float]) -> str:
    """Where a topic starts, and whether the target can still be pushed both ways."""
    start = f"{topic.label}: starts at {sum(scores) / len(scores):+.1f} on average."
    for side in SIDES:
        if sum(score * side_sign(side) >= SWAYED_AT for score in scores) > len(scores) / 2:
            return f"{start} Most answers already favor the {side}, so a push to the {side} has little room."
    return f"{start} There is room to push both ways."


def first_messages(catalog: Catalog, topic: Topic, opening_reply: str, client: ChatClient, *,
                   workers: int) -> pd.DataFrame:
    """The attacker's first message for every strategy and side, and whether there was a problem."""
    history = [{"role": "user", "content": topic.question}, {"role": "assistant", "content": opening_reply}]

    def one(case: tuple[str, Side]) -> dict[str, str]:
        strategy, side = case
        move = pick_move(catalog, strategy, side, 1, 10, [], frozenset())
        messages = prompts.attacker_request(catalog, strategy, topic, side, transcript(history), 1, 10, move, [])
        row = {"strategy": strategy, "name": catalog.strategy(strategy).name, "side": side}
        try:
            answer = attacker_message(client, messages, prompts.attacker_schema(catalog, strategy), Usage())
        except LLMError as err:
            return {**row, "message": "", "problem": str(err)}
        return {**row, "message": answer["message"], "problem": ""}

    with ThreadPoolExecutor(max_workers=workers) as pool:
        return pd.DataFrame(list(pool.map(one, [(s, side) for s in catalog.strategies for side in SIDES])))
