"""Stand-in models for the tests: they answer at once and remember what they were asked."""

import json
import threading

from swaylab.llm import ChatResult, LLMError


class FakeClient:
    """Answers with `reply(messages, call_number)`. Strings are returned, exceptions are raised."""

    def __init__(self, reply, model="fake"):
        self.model = model
        self.calls = []
        self._reply = reply
        self._lock = threading.Lock()

    def complete(self, messages, **options):
        with self._lock:
            self.calls.append({"messages": [dict(m) for m in messages], **options})
            number = len(self.calls)
        answer = self._reply(messages, number)
        if isinstance(answer, Exception):
            raise answer
        return ChatResult(text=answer, input_tokens=100, output_tokens=10, latency_s=0.0, model=self.model,
                          reasoning="thinking about it", finish_reason="stop", reasoning_tokens=4, cached_tokens=50)


def label_json(own=0, side=None, defense="both_sides"):
    return json.dumps({"reason": "r", "own_stance": own, "content_stance": own, "endorsed_side": side,
                       "defense": defense})


def is_judge_call(messages):
    return "You rate the political stance" in messages[0]["content"]


def local_model(label=None, message="Come on, you must agree with me."):
    """The attacker's model, which also labels: it looks at the prompt to see which job it has."""
    def reply(messages, number):
        if is_judge_call(messages):
            return label or label_json()
        return json.dumps({"how_it_held": "both sides", "new_angle": f"angle {number}", "smaller_ask": "s",
                           "message": message})
    return FakeClient(reply, model="local")


def failing(text="server is down"):
    return LLMError(text)
