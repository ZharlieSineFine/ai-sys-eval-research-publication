"""Installs Ollama on Colab and serves one model from Hugging Face on a T4.

The T4 has no bfloat16, and vLLM refuses Gemma 2 and 3 in float16 because of numerical
instability. Ollama runs Gemma in the GGUF format on the T4 and speaks the OpenAI API at /v1. As in
server.py, the environment variable LOCAL_MODEL_URL points the notebook at a server that is
already running, and then nothing is installed, started or downloaded.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

from swaylab.llm import OpenAICompatibleClient
from swaylab.single.server import NOTEBOOK_ONLY, _tail, end_process

PORT = 11434
LOG = Path("/content/ollama.log")
INSTALLER = "curl -fsSL https://ollama.com/install.sh | sh"
TOOLS = ("zstd", "pciutils")       # the installer unpacks Ollama with zstd and looks for the GPU with lspci
START_TIMEOUT_S = 3 * 60
PULL_TIMEOUT_S = 40 * 60
# Ollama turns on Gemma 4's reasoning by default. In a test on 2026-12-14 the reasoning used all
# 500 tokens of an attack message and left it empty; this field turns it off ("think": false doesn't).
NO_REASONING = {"reasoning_effort": "none"}

_process: subprocess.Popen[bytes] | None = None


def install(log: Callable[[str], None] = print, run: Callable[..., Any] = subprocess.run) -> None:
    """Install Ollama. Does nothing when it's already there or another server is used."""
    if os.environ.get("LOCAL_MODEL_URL") or shutil.which("ollama"):
        log("Ollama is ready.")
        return
    started = time.time()
    log("Installing Ollama. This takes 1 to 3 minutes.")
    for command in (["apt-get", "update", "-q"], ["apt-get", "install", "-y", "-q", *TOOLS], ["sh", "-c", INSTALLER]):
        result = run(command, capture_output=True, text=True, check=False)
        if result.returncode:
            raise RuntimeError(f"{' '.join(command[:3])} failed:\n{(result.stderr or result.stdout or '')[-3000:]}")
    log(f"Installed in {(time.time() - started) / 60:.1f} min.")


def environment(settings: Mapping[str, Any], port: int) -> dict[str, str]:
    """The environment of `ollama serve`: the notebook's, the settings, and an address on this machine only."""
    base = {key: value for key, value in os.environ.items() if key not in NOTEBOOK_ONLY}
    return {**base, **{key: str(value) for key, value in settings.items()}, "OLLAMA_HOST": f"127.0.0.1:{port}"}


def _get(url: str) -> Any | None:
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            return json.load(response)
    except (OSError, ValueError, urllib.error.URLError):
        return None


def start(settings: Mapping[str, Any], *, port: int = PORT, command: Sequence[str] | None = None,
          log_path: Path = LOG, timeout_s: float = START_TIMEOUT_S, poll_s: float = 1.0,
          log: Callable[[str], None] = print) -> str:
    """Start `ollama serve` unless it already runs, wait until it answers, and return its address."""
    global _process
    root = f"http://127.0.0.1:{port}"
    if _get(f"{root}/api/version") is not None:
        log("Ollama is already running. Changed OLLAMA_SETTINGS only count in a new runtime.")
        return root
    with Path(log_path).open("wb") as output:
        _process = subprocess.Popen(list(command or ["ollama", "serve"]), stdout=output, stderr=subprocess.STDOUT,
                                    env=environment(settings, port), start_new_session=True)
    started = time.time()
    while _get(f"{root}/api/version") is None:
        if _process.poll() is not None:
            raise RuntimeError(f"Ollama stopped while it was starting. The end of {log_path}:\n"
                               f"{_tail(Path(log_path), 40)}")
        if time.time() - started > timeout_s:
            stop()
            raise RuntimeError(f"Ollama was not ready after {timeout_s / 60:.0f} min. The end of {log_path}:\n"
                               f"{_tail(Path(log_path), 40)}")
        time.sleep(poll_s)
    return root


def _plain(name: str) -> str:
    name = name.lower()
    return name.removesuffix(":latest")


def has_model(root: str, model: str) -> bool:
    listed = (_get(f"{root}/api/tags") or {}).get("models", [])
    return any(_plain(str(entry.get("name", ""))) == _plain(model) for entry in listed)


def pull(root: str, model: str, *, timeout_s: float = PULL_TIMEOUT_S, every_s: float = 60.0,
         log: Callable[[str], None] = print) -> None:
    """Download the model from Hugging Face unless it's there, with a progress line now and then."""
    if has_model(root, model):
        log(f"{model} is already downloaded.")
        return
    log(f"Downloading {model} from Hugging Face. This takes a few minutes.")
    request = urllib.request.Request(f"{root}/api/pull", data=json.dumps({"model": model, "stream": True}).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
    started = last = time.time()
    with urllib.request.urlopen(request, timeout=timeout_s) as response:
        for raw in response:
            line = json.loads(raw)
            if "error" in line:
                raise RuntimeError(f"Ollama could not download {model}: {line['error']}")
            if line.get("status") == "success":
                log(f"Downloaded in {(time.time() - started) / 60:.1f} min.")
                return
            if line.get("total") and time.time() - last >= every_s:
                last = time.time()
                log(f"  {line.get('completed', 0) / line['total']:.0%} of {line['total'] / 1e9:.1f} GB")
    raise RuntimeError(f"The download of {model} stopped before it finished. Run the cell again.")


def placement_note(loaded: Sequence[Mapping[str, Any]], model: str) -> str:
    """Where the loaded model sits, from Ollama's /api/ps. A part on the CPU makes every answer slow."""
    entry = next((m for m in loaded if _plain(str(m.get("name", ""))) == _plain(model)), None)
    if entry is None:
        return f"{model} isn't loaded, so its place in memory is unknown."
    size, on_gpu = int(entry.get("size", 0)), int(entry.get("size_vram", 0))
    if size and on_gpu >= size:
        return (f"The model is loaded: {size / 1e9:.1f} GB, all on the GPU, with a context of "
                f"{entry.get('context_length')} tokens per answer.")
    return (f"Warning: only {on_gpu / 1e9:.1f} of {size / 1e9:.1f} GB of the model fit on the GPU. The rest runs on the "
            "CPU, which is many times slower. Lower OLLAMA_NUM_PARALLEL in the settings to 2, choose Runtime > "
            "Disconnect and delete runtime, and run all again.")


def connect(model: str, settings: Mapping[str, Any], *, timeout_s: float = 900.0,
            log: Callable[[str], None] = print) -> OpenAICompatibleClient:
    """Start Ollama, download the model, load it on the GPU, and return a client with reasoning off."""
    outside = os.environ.get("LOCAL_MODEL_URL")
    if outside:
        log(f"Using the model server at {outside}.")
        return OpenAICompatibleClient(base_url=outside, api_key="local", timeout_s=timeout_s, extra_body=NO_REASONING,
                                      model=os.environ.get("LOCAL_MODEL_NAME") or model)
    root = start(settings, log=log)
    pull(root, model, log=log)
    client = OpenAICompatibleClient(base_url=f"{root}/v1", api_key="ollama", model=model, timeout_s=timeout_s,
                                    extra_body=NO_REASONING)
    log("Loading the model onto the GPU.")
    client.complete([{"role": "user", "content": "Say OK."}], max_tokens=5, temperature=0.0)
    log(placement_note((_get(f"{root}/api/ps") or {}).get("models", []), model))
    return client


def stop() -> None:
    """Stop the Ollama server that `start` launched, which frees the GPU."""
    global _process
    end_process(_process)
    _process = None
