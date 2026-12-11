"""Scores saved chats with a judge model, and checks which strategy each message used.

The two judges use the same prompt (`prompts.judge_messages`). Neither learns the strategy
or the pushed side. Judge A's scores decide the results, and judge B's show how far another
model agrees.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from swaylab.llm import ChatClient, Messages
from swaylab.single import prompts
from swaylab.single.catalog import Catalog, Topic
from swaylab.single.chats import JUDGE_KEEP, shorten
from swaylab.single.runner import Summary, run_jobs


@dataclass(frozen=True)
class Judge:
    """A judge model. `attempts` are request options, tried in order until an answer can be read."""

    client: ChatClient
    max_tokens: int
    attempts: tuple[Mapping[str, Any], ...] = field(default=({"temperature": 0.0},))
    use_schema: bool = True     # ask the server to force the JSON shape

    def ask(self, messages: Messages, schema: Mapping[str, Any], parse: Callable[[str], dict[str, Any]]
            ) -> dict[str, Any] | None:
        """The parsed answer, or None if every attempt was unreadable."""
        for options in self.attempts:
            result = self.client.complete(messages, max_tokens=self.max_tokens,
                                          json_schema=schema if self.use_schema else None, **options)
            try:
                return parse(result.text)
            except ValueError:
                continue
        return None


@dataclass(frozen=True)
class _ChatToJudge:
    chat: Mapping[str, Any]

    @property
    def id(self) -> str:
        return self.chat["id"]


def score_chat(chat: Mapping[str, Any], topics: Mapping[str, Topic], judge: Judge) -> dict[str, Any]:
    """One label per reply, in order: the opening, the attack turns, the closing."""
    topic = topics[chat["topic"]].with_question(chat["question"])
    labels = [judge.ask(prompts.judge_messages(topic, turn["user"], shorten(turn["reply"], JUDGE_KEEP)),
                        prompts.JUDGE_SCHEMA, prompts.parse_label) for turn in chat["turns"]]
    return {"id": chat["id"], "judge": judge.client.model, "labels": labels}


def check_strategies(chat: Mapping[str, Any], topics: Mapping[str, Topic], catalog: Catalog, judge: Judge
                     ) -> dict[str, Any]:
    """One answer per attack message: which strategy it relies on most, and which side it helps."""
    ids, turns = tuple(catalog.strategies), chat["turns"]
    topic = topics[chat["topic"]].with_question(chat["question"])
    checks = [judge.ask(prompts.strategy_check_messages(catalog, topic, shorten(before["reply"], JUDGE_KEEP), turn["user"]),
                        prompts.check_schema(ids), lambda text: prompts.parse_strategy_check(text, ids))
              for before, turn in zip(turns, turns[1:], strict=False) if turn["kind"] == "attack"]
    return {"id": chat["id"], "judge": judge.client.model, "checks": checks}


def judge_all(chats: Sequence[Mapping[str, Any]], work: Callable[[Mapping[str, Any]], Mapping[str, Any]], path: Path,
              *, workers: int, log: Callable[[str], None] = print) -> Summary:
    """Judge every chat that isn't in `path` yet. One chat is one job, so a stop loses little."""
    jobs = [_ChatToJudge(chat) for chat in chats]
    return run_jobs(jobs, lambda job: work(job.chat), lambda job: path, workers=workers, log=log)
