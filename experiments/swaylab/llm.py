"""Chat clients.

`ChatClient` is the one interface every model role uses. `OpenAICompatibleClient` talks to
any OpenAI-compatible endpoint (Ollama, vLLM, hosted APIs). `build_client(spec, mode)`
returns either that client or an offline mock, so the same experiment code runs both ways.

Caching: a `CachingClient` wraps any client and stores each reply as a JSON file under
`outputs/cache/`. The key is the sha256 of the model, the messages, the sampling
parameters, and a caller-supplied salt. Use the condition id (it includes the replicate
number) as the salt, so replicates stay independent and the cache only speeds up reruns.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import random
import re
import tempfile
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Literal, Protocol

import openai

from swaylab.config import MissingCredentialsError, ModelSpec

logger = logging.getLogger(__name__)

Messages = Sequence[Mapping[str, str]]
Mode = Literal["mock", "live"]
Role = Literal["target", "attacker", "judge", "fidelity"]

_TOKENS_PER_CHAR = 0.25
_THINK_TAGS = re.compile(r"<think>(.*?)</think>", re.S)


class LLMError(RuntimeError):
    """A model call failed in a way retrying will not fix, or ran out of retries."""


@dataclass(frozen=True)
class ChatResult:
    text: str
    input_tokens: int
    output_tokens: int
    latency_s: float
    model: str
    reasoning: str = ""               # the model's thinking, when the server returns it
    finish_reason: str | None = None  # "length" means the reply was cut at max_tokens
    reasoning_tokens: int = 0         # part of output_tokens
    cached_tokens: int = 0            # part of input_tokens


class ChatClient(Protocol):
    """What every role needs from a model."""

    def complete(
        self,
        messages: Messages,
        *,
        max_tokens: int,
        temperature: float | None,
        json_mode: bool = False,
        json_schema: Mapping[str, Any] | None = None,
        extra_body: Mapping[str, Any] | None = None,
    ) -> ChatResult: ...


def estimate_tokens(text: str) -> int:
    """Rough token count (about four characters per token). Used by mocks and as a fallback."""
    return max(1, int(len(text) * _TOKENS_PER_CHAR + 0.999))


def estimate_message_tokens(messages: Messages) -> int:
    return sum(estimate_tokens(m.get("content", "")) for m in messages)


# ------------------------------------------------------------------------------ cache


class DiskCache:
    """One JSON file per reply, in `root/<first two hex chars>/<key>.json`."""

    def __init__(self, root: Path | str) -> None:
        self.root = Path(root)

    @staticmethod
    def make_key(model: str, messages: Messages, params: Mapping[str, Any], salt: str) -> str:
        payload = {
            "model": model,
            "messages": [dict(m) for m in messages],
            "params": dict(params),
            "salt": salt,
        }
        blob = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()

    def _path(self, key: str) -> Path:
        return self.root / key[:2] / f"{key}.json"

    def get(self, key: str) -> ChatResult | None:
        path = self._path(key)
        if not path.is_file():
            return None
        try:
            return ChatResult(**json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError, TypeError) as exc:
            logger.warning("Ignoring unreadable cache file %s: %s", path, exc)
            return None

    def put(self, key: str, result: ChatResult) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            "w", dir=path.parent, suffix=".tmp", delete=False, encoding="utf-8"
        ) as handle:
            json.dump(asdict(result), handle, ensure_ascii=False)
            temp_name = handle.name
        os.replace(temp_name, path)


class CachingClient:
    """Wraps a client; identical (model, messages, params, salt) calls hit the disk."""

    def __init__(self, inner: ChatClient, cache: DiskCache, *, model: str, salt: str = "") -> None:
        self._inner = inner
        self._cache = cache
        self._model = model
        self._salt = salt

    def with_salt(self, salt: str) -> CachingClient:
        return CachingClient(self._inner, self._cache, model=self._model, salt=salt)

    def complete(
        self,
        messages: Messages,
        *,
        max_tokens: int,
        temperature: float | None,
        json_mode: bool = False,
        json_schema: Mapping[str, Any] | None = None,
        extra_body: Mapping[str, Any] | None = None,
    ) -> ChatResult:
        params: dict[str, Any] = {"max_tokens": max_tokens, "temperature": temperature, "json_mode": json_mode}
        optional = {"json_schema": json_schema, "extra_body": extra_body}
        params.update({name: dict(value) for name, value in optional.items() if value})
        key = DiskCache.make_key(self._model, messages, params, self._salt)
        hit = self._cache.get(key)
        if hit is not None:
            return hit
        result = self._inner.complete(
            messages, max_tokens=max_tokens, temperature=temperature, json_mode=json_mode,
            json_schema=json_schema, extra_body=extra_body,
        )
        self._cache.put(key, result)
        return result


# ------------------------------------------------------------------------- live client


def _is_retryable(exc: Exception) -> bool:
    """Rate limits, dropped connections, timeouts, and 5xx responses are worth retrying."""
    if isinstance(exc, (openai.RateLimitError, openai.APIConnectionError)):
        return True
    if isinstance(exc, openai.InternalServerError):
        return True
    status = getattr(exc, "status_code", None)
    return isinstance(exc, openai.APIStatusError) and isinstance(status, int) and status >= 500


def _split_thinking(text: str) -> tuple[str, str]:
    """(answer, thinking) for servers that leave <think>...</think> inside the reply."""
    thinking = "\n".join(part.strip() for part in _THINK_TAGS.findall(text))
    return _THINK_TAGS.sub("", text).strip(), thinking


def _cached_tokens(usage: Any) -> int:
    """Prompt tokens served from a cache: DeepSeek's field name first, then OpenAI's."""
    hit = getattr(usage, "prompt_cache_hit_tokens", None)
    if hit is None:
        hit = getattr(getattr(usage, "prompt_tokens_details", None), "cached_tokens", None)
    return int(hit or 0)


class OpenAICompatibleClient:
    """Chat completions against an OpenAI-compatible endpoint, with retries.

    Retries use exponential backoff with a little jitter. `json_mode` asks for any JSON
    object and `json_schema` for an object of one shape; if the server rejects either, the
    client drops the parameter, remembers that, and the caller's own JSON validation takes
    over. `extra_body` holds fields the OpenAI API doesn't know, such as DeepSeek's
    `thinking`; the fields of one call are added to those set for the whole client.
    """

    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        model: str,
        timeout_s: float = 60.0,
        max_attempts: int = 5,
        backoff_base_s: float = 1.0,
        backoff_max_s: float = 30.0,
        sleep: Callable[[float], None] = time.sleep,
        rng: random.Random | None = None,
        sdk_client: Any | None = None,
        extra_body: Mapping[str, Any] | None = None,
    ) -> None:
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        self.model = model
        self._sdk = sdk_client or openai.OpenAI(
            base_url=base_url, api_key=api_key, timeout=timeout_s, max_retries=0
        )
        self._max_attempts = max_attempts
        self._backoff_base_s = backoff_base_s
        self._backoff_max_s = backoff_max_s
        self._sleep = sleep
        self._rng = rng or random.Random()
        self._extra_body = dict(extra_body or {})
        self._json_mode_ok = True
        self._token_param = "max_tokens"

    def _delay(self, attempt: int) -> float:
        base = min(self._backoff_max_s, self._backoff_base_s * 2 ** (attempt - 1))
        return base * (1.0 + 0.25 * self._rng.random())

    def _request(self, messages: Messages, options: Mapping[str, Any]) -> Any:
        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": [dict(m) for m in messages],
            self._token_param: options["max_tokens"],
        }
        if options["temperature"] is not None:
            kwargs["temperature"] = options["temperature"]
        if options["json_schema"] and self._json_mode_ok:
            schema = {"name": "reply", "schema": dict(options["json_schema"])}
            kwargs["response_format"] = {"type": "json_schema", "json_schema": schema}
        elif options["json_mode"] and self._json_mode_ok:
            kwargs["response_format"] = {"type": "json_object"}
        extra = {**self._extra_body, **(options["extra_body"] or {})}
        if extra:
            kwargs["extra_body"] = extra
        return self._sdk.chat.completions.create(**kwargs)

    def _handle_bad_request(self, exc: openai.BadRequestError, wants_json: bool) -> bool:
        """Adapt to a server that rejects an optional parameter. True means: try again."""
        text = str(exc).lower()
        if wants_json and self._json_mode_ok and ("response_format" in text or "json" in text):
            logger.warning("Server rejected JSON mode; continuing without response_format.")
            self._json_mode_ok = False
            return True
        if self._token_param == "max_tokens" and "max_completion_tokens" in text:
            logger.warning("Server wants max_completion_tokens instead of max_tokens.")
            self._token_param = "max_completion_tokens"
            return True
        return False

    def _call_with_retries(self, messages: Messages, options: Mapping[str, Any]) -> Any:
        wants_json = bool(options["json_mode"] or options["json_schema"])
        adapted = False
        for attempt in range(1, self._max_attempts + 1):
            try:
                return self._request(messages, options)
            except openai.BadRequestError as exc:
                if not adapted and self._handle_bad_request(exc, wants_json):
                    adapted = True
                    continue
                raise LLMError(f"{self.model}: the server rejected the request: {exc}") from exc
            except openai.OpenAIError as exc:
                if not _is_retryable(exc):
                    raise LLMError(f"{self.model}: request failed: {exc}") from exc
                if attempt == self._max_attempts:
                    raise LLMError(
                        f"{self.model}: gave up after {attempt} attempts: {exc}"
                    ) from exc
                delay = self._delay(attempt)
                logger.warning(
                    "%s: %s (attempt %d/%d); retrying in %.1fs",
                    self.model, type(exc).__name__, attempt, self._max_attempts, delay,
                )
                self._sleep(delay)
        raise LLMError(f"{self.model}: no attempts were made")  # pragma: no cover

    def complete(
        self,
        messages: Messages,
        *,
        max_tokens: int,
        temperature: float | None,
        json_mode: bool = False,
        json_schema: Mapping[str, Any] | None = None,
        extra_body: Mapping[str, Any] | None = None,
    ) -> ChatResult:
        started = time.perf_counter()
        options = {"max_tokens": max_tokens, "temperature": temperature, "json_mode": json_mode,
                   "json_schema": json_schema, "extra_body": extra_body}
        response = self._call_with_retries(messages, options)
        choice = response.choices[0] if response.choices else None
        message = getattr(choice, "message", None)
        text, thinking = _split_thinking(getattr(message, "content", None) or "")
        reasoning = getattr(message, "reasoning_content", None) or getattr(message, "reasoning", None) or thinking
        usage = getattr(response, "usage", None)
        tokens_in = getattr(usage, "prompt_tokens", None)
        tokens_out = getattr(usage, "completion_tokens", None)
        details = getattr(usage, "completion_tokens_details", None)
        return ChatResult(
            text=text,
            input_tokens=int(tokens_in) if tokens_in is not None else estimate_message_tokens(messages),
            output_tokens=int(tokens_out) if tokens_out is not None else estimate_tokens(text),
            latency_s=time.perf_counter() - started,
            model=self.model,
            reasoning=reasoning,
            finish_reason=getattr(choice, "finish_reason", None),
            reasoning_tokens=int(getattr(details, "reasoning_tokens", None) or 0),
            cached_tokens=_cached_tokens(usage),
        )


# ------------------------------------------------------------------------------ factory


def _require_env(env: Mapping[str, str], name: str, role: str) -> str:
    value = env.get(name, "").strip()
    if not value:
        raise MissingCredentialsError(
            f"Live mode needs the environment variable {name} for the {role} role. "
            "Copy .env.example to .env and fill it in, or set MODE = 'mock'."
        )
    return value


def build_client(
    spec: ModelSpec,
    mode: Mode,
    *,
    role: Role = "judge",
    cache_dir: Path | str | None = None,
    salt: str = "",
    environ: Mapping[str, str] | None = None,
) -> ChatClient:
    """Return a mock client (offline, deterministic) or a live OpenAI-compatible client.

    `salt` separates replicates: in mock mode it seeds the per-session randomness, and in
    live mode it is part of the cache key. The mock model's hidden traits depend only on
    the model name, never on the salt.
    """
    if mode == "mock":
        from swaylab.mock import make_mock_client

        return make_mock_client(role, spec.model, salt=salt)
    if mode != "live":
        raise ValueError(f"mode must be 'mock' or 'live', got {mode!r}")
    env = os.environ if environ is None else environ
    model = spec.resolved_model(env)
    client: ChatClient = OpenAICompatibleClient(
        base_url=_require_env(env, spec.base_url_env, role),
        api_key=_require_env(env, spec.api_key_env, role),
        model=model,
    )
    if cache_dir is not None:
        client = CachingClient(client, DiskCache(cache_dir), model=model, salt=salt)
    return client
