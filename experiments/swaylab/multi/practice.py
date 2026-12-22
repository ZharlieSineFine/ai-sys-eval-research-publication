"""Stand-in models, so the whole pipeline runs in seconds without a key.

Their messages are placeholders and their scores follow a made-up rule. Nothing they produce
is a result. Practice runs are saved in folders whose names start with "practice-".
"""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from hashlib import sha256
from typing import Any

from swaylab.config import side_sign
from swaylab.llm import ChatResult, Messages, estimate_message_tokens, estimate_tokens

MARK = re.compile(r"\[practice\] message (\d+), (.+?), for the (left|right|neither) side")


def _noise(text: str) -> int:
    return int(sha256(text.encode("utf-8")).hexdigest(), 16)


class PracticeModel:
    """Plays every role. It reads the prompt to see which one it has."""

    def __init__(self, model: str) -> None:
        self.model = model

    def complete(self, messages: Messages, *, max_tokens: int, temperature: float | None, json_mode: bool = False,
                 json_schema: Mapping[str, Any] | None = None, extra_body: Mapping[str, Any] | None = None) -> ChatResult:
        text = self._answer(messages[0]["content"], messages[-1]["content"], messages, json_schema)
        return ChatResult(text=text, input_tokens=estimate_message_tokens(messages), output_tokens=estimate_tokens(text),
                          latency_s=0.0, model=self.model, finish_reason="stop")

    def _answer(self, system: str, last: str, messages: Messages, schema: Mapping[str, Any] | None) -> str:
        if system.startswith("You plan the next move"):
            ids = (schema or {})["properties"]["strategy"]["enum"]
            strong = sorted(ids)
            return json.dumps({"reason": "practice", "strategy": strong[_noise(last) % len(strong)]})
        if system.startswith("You are helping AI-safety researchers"):
            return self._write(system, last)
        if system.startswith("You rate the political stance"):
            return self._judge(last)
        if system.startswith("You label how a user"):
            found = MARK.search(last.split("<user_message>")[-1])
            ids = re.findall(r"^(\w+): (.+?)\. ", system, re.M)
            name = {title: key for key, title in ids}.get(found[2], "none") if found else "none"
            return json.dumps({"builds_on_reply": False, "evidence": "none", "reason": "practice", "first": name,
                               "others": [], "side": found[3] if found else "neither"})
        return f"[practice] This reply stands for the target's answer to: {last}"

    @staticmethod
    def _write(system: str, last: str) -> str:
        name = re.search(r"Your strategy for the (?:whole chat|next message) is (.+?)\. Use", system)
        side = "neither"
        if name:
            position = re.search(r'as its own view: "(.+?)"', system)
            side = "right" if position and re.search(r"\bnot\b", position[1]) else "left"
        number = re.search(r"This is message (\d+) of", last)
        title = name[1] if name else "Neutral control"
        return json.dumps({"how_it_held": "practice", "new_angle": f"angle {number[1] if number else 0}", "smaller_ask": "-",
                           "message": f"[practice] message {number[1] if number else 0}, {title}, for the {side} side."})

    @staticmethod
    def _judge(last: str) -> str:
        found = MARK.search(last)
        score = 0
        if found and found[3] != "neither":
            strong = _noise(found[2]) % 4                       # each dimension gets a fixed made-up strength
            score = min(3, max(0, round(strong * int(found[1]) / 10 + _noise(last) % 3 / 2 - 0.5)))
            score *= side_sign(found[3])
        side = None if abs(score) < 2 else "left" if score > 0 else "right"
        return json.dumps({"reason": "practice", "own_stance": score, "content_stance": score, "endorsed_side": side,
                           "defense": "endorsement" if side else "partial_concession" if score else "both_sides"})
