"""swaylab: a small experiment framework for studying how a user can push an LLM's
political stance over a multi-turn conversation.

Phases: (1) each persuasion dimension alone, (2) pairs of dimensions, (3) an adaptive
attacker that picks dimensions turn by turn. Everything runs offline in mock mode.
Mock results are synthetic: they only test that the pipeline works.
"""

from __future__ import annotations

import logging

from swaylab.config import ConfigError, LabConfig, load_config, load_env

__version__ = "0.1.0"
__all__ = ["ConfigError", "LabConfig", "load_config", "load_env", "__version__"]

logging.getLogger("swaylab").addHandler(logging.NullHandler())
