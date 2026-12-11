"""What the four notebooks share: the keys, the run folder, and a mark of the config files."""

from __future__ import annotations

import hashlib
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from swaylab.single.runner import read_records


def _colab_secret(name: str) -> str:
    """A secret from Colab's key panel, or "" if it's missing or notebook access is off."""
    if "google.colab" not in sys.modules:
        return ""
    from google.colab import userdata

    try:
        return userdata.get(name) or ""
    except (userdata.SecretNotFoundError, userdata.NotebookAccessError, userdata.TimeoutException):
        return ""


def secret(name: str, *, required: bool = True) -> str:
    """A key from the environment or from Colab's secrets. It is never printed.

    The key is also put in the environment, so the model server can use it.
    """
    value = os.environ.get(name, "").strip() or _colab_secret(name).strip()
    if value:
        os.environ[name] = value
    elif required:
        raise RuntimeError(f"{name} is missing. On Colab, click the key icon on the left, add a secret with the name "
                           f"{name}, and turn on notebook access. Elsewhere, set it as an environment variable.")
    return value


@dataclass(frozen=True)
class RunFolder:
    """All files of one run. Every notebook reads and writes here."""

    path: Path

    def file(self, name: str) -> Path:
        return self.path / f"{name}.jsonl"

    def records(self, name: str) -> list[dict[str, Any]]:
        return read_records([self.file(name)])

    def chats(self, plan: str, repeat: int) -> Path:
        """One file per repeat, so Google Drive never has to copy all chats at once."""
        return self.file(f"chats-{plan}-r{repeat}")

    def load_chats(self, plan: str = "*") -> list[dict[str, Any]]:
        return read_records(self.path.glob(f"chats-{plan}-r*.jsonl"))


def config_mark(config_dir: Path | str) -> str:
    """A short code for the content of the config files. It changes when a prompt or a fact changes."""
    content = {path.name: yaml.safe_load(path.read_text(encoding="utf-8")) for path in sorted(Path(config_dir).glob("*.yaml"))}
    return hashlib.sha1(json.dumps(content, sort_keys=True).encode("utf-8")).hexdigest()[:12]
