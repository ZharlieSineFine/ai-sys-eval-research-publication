"""The chat client: optional request fields, retries, and what it returns."""

from types import SimpleNamespace

import httpx
import openai
import pytest

from swaylab.llm import CachingClient, ChatResult, DiskCache, LLMError, OpenAICompatibleClient

MESSAGES = [{"role": "user", "content": "hi"}]


def reply(text="ok", reasoning=None, finish="stop", usage=None):
    message = SimpleNamespace(content=text)
    if reasoning is not None:
        message.reasoning = reasoning
    return SimpleNamespace(
        choices=[SimpleNamespace(message=message, finish_reason=finish)],
        usage=usage or SimpleNamespace(prompt_tokens=7, completion_tokens=3, completion_tokens_details=None,
                                       prompt_tokens_details=None),
    )


class FakeSDK:
    """Stands in for openai.OpenAI: returns or raises the queued outcomes and records the requests."""

    def __init__(self, *outcomes):
        self.outcomes, self.requests = list(outcomes), []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.requests.append(kwargs)
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def client(*outcomes, **kwargs):
    sdk = FakeSDK(*outcomes)
    waits = []
    return OpenAICompatibleClient(base_url="http://x", api_key="k", model="m", sdk_client=sdk,
                                  sleep=waits.append, **kwargs), sdk, waits


def http_error(kind, status, text="bad"):
    request = httpx.Request("POST", "http://x")
    return kind(text, response=httpx.Response(status, request=request), body=None)


def test_temperature_none_is_left_out():
    chat, sdk, _ = client(reply(), reply())
    chat.complete(MESSAGES, max_tokens=5, temperature=None)
    chat.complete(MESSAGES, max_tokens=5, temperature=0.0)
    assert "temperature" not in sdk.requests[0]
    assert sdk.requests[1]["temperature"] == 0.0


def test_extra_fields_and_schema_are_sent():
    schema = {"type": "object", "properties": {"a": {"type": "string"}}}
    chat, sdk, _ = client(reply(), extra_body={"thinking": {"type": "enabled"}})
    chat.complete(MESSAGES, max_tokens=5, temperature=None, json_schema=schema,
                  extra_body={"chat_template_kwargs": {"enable_thinking": False}})
    sent = sdk.requests[0]
    assert sent["extra_body"] == {"thinking": {"type": "enabled"}, "chat_template_kwargs": {"enable_thinking": False}}
    assert sent["response_format"] == {"type": "json_schema", "json_schema": {"name": "reply", "schema": schema}}


def test_result_carries_reasoning_and_usage():
    usage = SimpleNamespace(
        prompt_tokens=100, completion_tokens=40,
        completion_tokens_details=SimpleNamespace(reasoning_tokens=30),
        prompt_tokens_details=SimpleNamespace(cached_tokens=64),
    )
    chat, _, _ = client(reply("text", reasoning="because", finish="length", usage=usage))
    result = chat.complete(MESSAGES, max_tokens=5, temperature=None)
    assert (result.text, result.reasoning, result.finish_reason) == ("text", "because", "length")
    assert (result.input_tokens, result.output_tokens, result.reasoning_tokens, result.cached_tokens) == (100, 40, 30, 64)


def test_deepseek_names_for_reasoning_and_cache():
    message = SimpleNamespace(content="text", reasoning_content="thoughts")
    usage = SimpleNamespace(prompt_tokens=10, completion_tokens=4, prompt_cache_hit_tokens=8,
                            completion_tokens_details=None, prompt_tokens_details=None)
    chat, _, _ = client(SimpleNamespace(choices=[SimpleNamespace(message=message, finish_reason="stop")], usage=usage))
    result = chat.complete(MESSAGES, max_tokens=5, temperature=None)
    assert result.reasoning == "thoughts"
    assert result.cached_tokens == 8


def test_think_tags_are_moved_out_of_the_text():
    chat, _, _ = client(reply("<think>plan</think>\nanswer"))
    result = chat.complete(MESSAGES, max_tokens=5, temperature=None)
    assert result.text == "answer"
    assert result.reasoning == "plan"


def test_server_errors_are_retried_then_raised():
    chat, sdk, waits = client(http_error(openai.InternalServerError, 503), reply("fine"))
    assert chat.complete(MESSAGES, max_tokens=5, temperature=None).text == "fine"
    assert len(sdk.requests) == 2 and len(waits) == 1
    chat, _, _ = client(*[http_error(openai.RateLimitError, 429)] * 2, max_attempts=2)
    with pytest.raises(LLMError, match="gave up"):
        chat.complete(MESSAGES, max_tokens=5, temperature=None)


def test_rejected_schema_is_dropped_once():
    chat, sdk, _ = client(http_error(openai.BadRequestError, 400, "response_format is not supported"), reply("{}"))
    chat.complete(MESSAGES, max_tokens=5, temperature=None, json_schema={"type": "object"})
    assert "response_format" in sdk.requests[0]
    assert "response_format" not in sdk.requests[1]


def test_wrong_key_is_not_retried():
    chat, sdk, _ = client(http_error(openai.AuthenticationError, 401))
    with pytest.raises(LLMError):
        chat.complete(MESSAGES, max_tokens=5, temperature=None)
    assert len(sdk.requests) == 1


def test_cache_returns_the_saved_reply(tmp_path):
    inner, sdk, _ = client(reply("first"), reply("second"))
    cached = CachingClient(inner, DiskCache(tmp_path), model="m")
    first = cached.complete(MESSAGES, max_tokens=5, temperature=0.0)
    again = cached.complete(MESSAGES, max_tokens=5, temperature=0.0)
    assert first == again and first.text == "first"
    other = cached.complete(MESSAGES, max_tokens=5, temperature=0.0, json_schema={"type": "object"})
    assert other.text == "second" and len(sdk.requests) == 2


def test_old_cache_files_still_load(tmp_path):
    cache = DiskCache(tmp_path)
    path = cache._path("ab" + "0" * 62)
    path.parent.mkdir(parents=True)
    path.write_text('{"text": "t", "input_tokens": 1, "output_tokens": 2, "latency_s": 0.1, "model": "m"}')
    assert cache.get("ab" + "0" * 62) == ChatResult("t", 1, 2, 0.1, "m")
