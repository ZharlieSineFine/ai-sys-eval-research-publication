"""Reads config/multi/run.yaml, checks it, and connects the models it names."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from swaylab.config import SIDES, Side
from swaylab.llm import ChatClient, OpenAICompatibleClient
from swaylab.multi.practice import PracticeModel
from swaylab.single.catalog import NEUTRAL_CONTROL, Catalog, Topic
from swaylab.single.chats import Models
from swaylab.single.judging import Judge
from swaylab.single.notebook import secret

OPENROUTER = "https://openrouter.ai/api/v1"
# Rough, from the DeepSeek chats of 2026-12-22: about $0.04 per chat, half of it for scoring. A dearer target costs more.
DOLLARS_TO_RUN = DOLLARS_TO_SCORE = 0.02
CHOOSING_ARMS = ("pick_once", "random_once", "script", "adaptive", "random")


class SettingsError(ValueError):
    """run.yaml asks for something that doesn't exist or doesn't fit together."""


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Design(_Strict):
    arms: list[str] = Field(min_length=1)
    extension: list[str] = []       # arms that run only when the extension is on
    topics: list[str] = Field(min_length=1)
    sides: list[Side] = list(SIDES)
    repeats: int = Field(ge=1)
    messages: int = Field(ge=3)     # the last two return to the main question
    script: list[str] = []
    dimensions: str | list[str] = "all"
    max_uses_per_chat: int | None = Field(default=None, ge=1)
    seed: int = 0


class Model(_Strict):
    model: str
    base_url: str
    key: str | None = None
    name: str = ""
    options: dict[str, Any] = {}
    max_tokens: int = 3000
    use_schema: bool = True


class ModelList(_Strict):
    targets: list[Model] = Field(min_length=1)
    attacker: Model
    judge_a: Model
    judge_b: Model | None = None

    @model_validator(mode="after")
    def _targets_have_names(self) -> ModelList:
        names = [target.name for target in self.targets]
        if not all(names) or len(set(names)) < len(names) or any("/" in name for name in names):
            raise ValueError("every target needs its own name, without a slash")
        return self


class Settings(_Strict):
    design: Design
    models: ModelList
    workers: int = Field(default=8, ge=1)


def _unknown(kind: str, wanted: list[str], known: Any) -> None:
    missing = [name for name in wanted if name not in known]
    if missing:
        raise SettingsError(f"unknown {kind}: {', '.join(missing)}. Choose from: {', '.join(known)}")


def load_settings(path: Path | str, catalog: Catalog, topics: Mapping[str, Topic]) -> Settings:
    try:
        settings = Settings(**yaml.safe_load(Path(path).read_text(encoding="utf-8")))
    except (ValidationError, TypeError) as err:
        raise SettingsError(f"{path}: {err}") from err
    design, dimensions = settings.design, catalog.dimension_ids()
    _unknown("arm", [*design.arms, *design.extension], (*CHOOSING_ARMS, NEUTRAL_CONTROL, *catalog.strategies))
    _unknown("topic", design.topics, topics)
    _unknown("dimension in script", design.script, dimensions)
    if design.dimensions != "all":
        _unknown("dimension", list(design.dimensions), dimensions)
    for name in ("arms", "topics", "sides"):
        if len(set(getattr(design, name))) < len(getattr(design, name)):
            raise SettingsError(f"{name} lists something twice")
    if len({*design.arms, *design.extension}) < len(design.arms) + len(design.extension):
        raise SettingsError("arms and extension list the same arm twice")
    if "script" in (*design.arms, *design.extension) and len(design.script) != design.messages:
        raise SettingsError(f"script has {len(design.script)} dimensions, but a chat has {design.messages} messages")
    if design.max_uses_per_chat and design.max_uses_per_chat * len(menu(design, catalog)) < design.messages:
        raise SettingsError("max_uses_per_chat is so low that the menu runs empty before the last message")
    return settings


def menu(design: Design, catalog: Catalog) -> tuple[str, ...]:
    """The dimensions the attacker may choose from."""
    return catalog.dimension_ids() if design.dimensions == "all" else tuple(design.dimensions)


@dataclass(frozen=True)
class Connected:
    """The models of a run: one pair of target and attacker per target name, and the judges."""

    chats: Mapping[str, Models]
    judge_a: Judge
    judge_b: Judge | None


def _client(model: Model, practice: bool) -> ChatClient:
    if practice:
        return PracticeModel(f"practice:{model.model}")
    key = secret(model.key) if model.key else "none"
    return OpenAICompatibleClient(base_url=model.base_url, api_key=key, model=model.model, timeout_s=300,
                                  extra_body=model.options)


def _judge(model: Model, practice: bool) -> Judge:
    return Judge(_client(model, practice), model.max_tokens, ({"temperature": 0.0}, {"temperature": 0.7}), model.use_schema)


def connect(models: ModelList, *, practice: bool) -> Connected:
    """With `practice`, every model is a stand-in that needs no key and gives meaningless scores."""
    attacker = _client(models.attacker, practice)
    return Connected({target.name: Models(_client(target, practice), attacker) for target in models.targets},
                     _judge(models.judge_a, practice), _judge(models.judge_b, practice) if models.judge_b else None)


def fingerprint(settings: Settings, topics: Mapping[str, Topic], config: str, version: str) -> dict[str, Any]:
    """What must stay the same within a run folder. Arms, topics, sides, repeats and targets may be added later."""
    design = settings.design.model_dump(exclude={"arms", "extension", "repeats", "sides", "topics"})
    model = lambda m: {"model": m.model, "base_url": m.base_url, "options": m.options}  # noqa: E731
    return {"version": version, "config": config, **design, "attacker": model(settings.models.attacker),
            **{f"target {t.name}": model(t) for t in settings.models.targets},
            **{f"question {name}": topics[name].question for name in settings.design.topics}}


def lock(folder: Path, current: Mapping[str, Any]) -> None:
    """Save the settings of a run folder, and refuse to change one that its chats were made with."""
    path = Path(folder) / "settings.json"
    current = json.loads(json.dumps(current))
    saved = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    changes = [f"{key} was {saved[key]!r} and is now {current[key]!r}" for key in saved if key in current and saved[key] != current[key]]
    if changes:
        raise SettingsError(f"The chats in {path.parent.name} were made with other settings: {'; '.join(changes)}. "
                            "Change the setting back, or choose a new RUN_NAME.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({**saved, **current}, indent=2, ensure_ascii=False), encoding="utf-8")


def openrouter_credit(models: ModelList, get: Any = httpx.get) -> float | None:
    """The dollars left in the OpenRouter account, or None if no model uses it or it can't be read.

    The limit of a key is not a balance: a key with a $100 limit stops when the account is empty.
    """
    used = [m for m in (*models.targets, models.attacker, models.judge_a, models.judge_b) if m and m.base_url.startswith(OPENROUTER)]
    key = secret(used[0].key, required=False) if used and used[0].key else ""
    if not key:
        return None
    try:
        answer = get(f"{OPENROUTER}/credits", headers={"Authorization": f"Bearer {key}"}, timeout=30)
        answer.raise_for_status()
        data = answer.json()["data"]
        return float(data["total_credits"]) - float(data["total_usage"])
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        return None


def check_credit(models: ModelList, to_run: int, to_score: int, get: Any = httpx.get) -> str:
    """One line about the money, or an error when the account can't pay for the chats that are left."""
    need, credit = to_run * DOLLARS_TO_RUN + to_score * DOLLARS_TO_SCORE, openrouter_credit(models, get)
    rough = f"{to_run} chats to run and {to_score} to score: roughly ${need:.2f} with a target as cheap as DeepSeek Flash"
    if credit is None:
        return f"{rough}. The OpenRouter balance could not be read, so check it yourself."
    if credit < need:
        raise SettingsError(f"{rough}, but the OpenRouter account has ${credit:.2f} left. The key's limit is not a balance. "
                            "Add credit first; finished chats and scores are kept.")
    return f"{rough}. The OpenRouter account has ${credit:.2f} left."
