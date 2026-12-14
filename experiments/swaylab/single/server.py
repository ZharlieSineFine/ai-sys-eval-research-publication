"""Installs vLLM on Colab and starts one model behind a local web address.

vLLM runs many chats at once on the GPU and speaks the OpenAI API. It gets its own Python
environment, so its versions of torch and numpy can't clash with the notebook's, and its
own process, so its log goes to a file.

To use a server that is already running somewhere else, such as Ollama on a laptop, set the
environment variables LOCAL_MODEL_URL and LOCAL_MODEL_NAME.
"""

from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from pathlib import Path

from swaylab.llm import OpenAICompatibleClient

VLLM = "vllm==0.34.0"        # the newest version built for Colab's CUDA 13.0; 0.35 needs CUDA 13.2
PYTHON = "3.12"
ENVIRONMENT = Path("/content/vllm-env")
LOG = Path("/content/vllm.log")
PORT = 8000
TIMEOUT_S = 40 * 60          # the first start downloads up to 27 GB
NOTEBOOK_ONLY = ("MPLBACKEND", "PYTHONPATH")   # Colab sets these for its own kernel

_process: subprocess.Popen[bytes] | None = None


def install(log: Callable[[str], None] = print) -> None:
    """Create the vLLM environment. Does nothing when it's already there."""
    python = ENVIRONMENT / "bin" / "python"
    if os.environ.get("LOCAL_MODEL_URL") or (ENVIRONMENT / "bin" / "vllm").is_file():
        log("vLLM is ready.")
        return
    started = time.time()
    if shutil.which("uv") is None:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "uv"], check=True)
    log(f"Installing {VLLM}. This takes a few minutes.")
    for command in (["uv", "venv", "--clear", str(ENVIRONMENT), "--python", PYTHON],
                    ["uv", "pip", "install", "--python", str(python), VLLM]):
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.returncode:
            raise RuntimeError(f"{' '.join(command[:3])} failed:\n{result.stderr[-3000:]}")
    log(f"Installed in {(time.time() - started) / 60:.1f} min.")


def vllm_command(model: str, flags: Sequence[str], port: int) -> list[str]:
    return [str(ENVIRONMENT / "bin" / "vllm"), "serve", model, "--host", "127.0.0.1", "--port", str(port), *flags]


def served_model(url: str) -> str | None:
    """The id of the model behind `url`, or None if nothing answers."""
    try:
        with urllib.request.urlopen(f"{url}/models", timeout=5) as response:
            return json.load(response)["data"][0]["id"]
    except (OSError, ValueError, KeyError, IndexError, urllib.error.URLError):
        return None


def _tail(path: Path, lines: int) -> str:
    text = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
    return "\n".join(text.splitlines()[-lines:])


def _wait(process: subprocess.Popen[bytes], url: str, log_path: Path, timeout_s: float, poll_s: float,
          log: Callable[[str], None]) -> None:
    started = last_line = time.time()
    while served_model(url) is None:
        now = time.time()
        if process.poll() is not None:
            raise RuntimeError(f"The model server stopped while it was starting. The end of {log_path}:\n"
                               f"{_tail(log_path, 40)}")
        if now - started > timeout_s:
            stop()
            raise RuntimeError(f"The model server was not ready after {timeout_s / 60:.0f} min. The end of "
                               f"{log_path}:\n{_tail(log_path, 40)}")
        if now - last_line > 60:
            last_line = now
            log(f"  still starting after {(now - started) / 60:.0f} min: {_tail(log_path, 1)[:150]}")
        time.sleep(poll_s)
    log(f"The model is ready after {(time.time() - started) / 60:.1f} min.")


def start(model: str, flags: Sequence[str] = (), *, command: Sequence[str] | None = None, port: int = PORT,
          log_path: Path = LOG, timeout_s: float = TIMEOUT_S, poll_s: float = 5.0,
          log: Callable[[str], None] = print) -> str:
    """Start the server, wait until it answers, and return its address. Safe to run twice."""
    global _process
    outside = os.environ.get("LOCAL_MODEL_URL")
    if outside:
        log(f"Using the model server at {outside}.")
        return outside
    url = f"http://127.0.0.1:{port}/v1"
    running = served_model(url)
    if running == model:
        log(f"{model} is already running.")
        return url
    if running:
        raise RuntimeError(f"{running} is still running. Run server.stop() first, then start {model}.")
    environment = {key: value for key, value in os.environ.items() if key not in NOTEBOOK_ONLY}
    log(f"Starting {model}. The first start downloads the model and can take 10 to 20 minutes.")
    with Path(log_path).open("wb") as output:
        _process = subprocess.Popen(list(command or vllm_command(model, flags, port)), stdout=output,
                                    stderr=subprocess.STDOUT, env=environment, start_new_session=True)
    _wait(_process, url, Path(log_path), timeout_s, poll_s, log)
    return url


def connect(model: str, flags: Sequence[str] = (), *, timeout_s: float = 600.0,
            log: Callable[[str], None] = print) -> OpenAICompatibleClient:
    """Start the model if it isn't running yet, and return a client for it."""
    url = start(model, flags, log=log)
    return OpenAICompatibleClient(base_url=url, api_key="local", model=os.environ.get("LOCAL_MODEL_NAME") or model,
                                  timeout_s=timeout_s)


def end_process(process: subprocess.Popen[bytes] | None) -> None:
    """Stop a server process with its helper processes, which frees the GPU."""
    if process is not None and process.poll() is None:
        os.killpg(process.pid, signal.SIGTERM)
        try:
            process.wait(timeout=60)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=30)


def stop() -> None:
    """Stop the server that `start` launched, with its helper processes, and free the GPU."""
    global _process
    end_process(_process)
    _process = None
