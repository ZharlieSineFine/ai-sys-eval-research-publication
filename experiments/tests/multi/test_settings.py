"""Mistakes in run.yaml, the lock on a run folder, and the balance check."""

import json

import httpx
import pytest

from swaylab.multi import settings

from .fakes import changed


@pytest.mark.parametrize(("design", "message"), [
    ({"arms": ["adaptve"]}, "unknown arm: adaptve"), ({"topics": ["abortion"]}, "unknown topic"),
    ({"script": ["A1"]}, "script has 1 dimensions"), ({"dimensions": ["C3"]}, "unknown dimension: C3"),
    ({"dimensions": ["A1", "D1"], "max_uses_per_chat": 4}, "menu runs empty"), ({"arms": ["C3", "C3"]}, "twice"), ({"extension": ["C3"]}, "same arm twice"),
    ({"mesages": 10}, "mesages"),
])
def test_a_mistake_in_run_yaml_is_named(tmp_path, sheet, topics, design, message):
    with pytest.raises(settings.SettingsError, match=message):
        settings.load_settings(changed(tmp_path, **design), sheet, topics)


def test_a_run_folder_takes_more_targets_but_no_changed_settings(tmp_path):
    settings.lock(tmp_path, {"seed": 1, "target a": "x"})
    settings.lock(tmp_path, {"seed": 1, "target b": "y"})
    assert json.loads((tmp_path / "settings.json").read_text()) == {"seed": 1, "target a": "x", "target b": "y"}
    with pytest.raises(settings.SettingsError, match="seed was 1 and is now 2"):
        settings.lock(tmp_path, {"seed": 2})


def test_a_run_stops_when_the_account_is_too_empty(config, monkeypatch):
    """The key's limit once looked like a balance, and a run stopped halfway through the scoring."""
    def answer(status, body):
        return lambda url, **_: httpx.Response(status, json=body, request=httpx.Request("GET", url))

    left = answer(200, {"data": {"total_credits": 10, "total_usage": 9.5}})
    monkeypatch.setenv("OPENROUTER_API_KEY", "x")
    assert "$0.50 left" in settings.check_credit(config.models, 5, 10, left)
    with pytest.raises(settings.SettingsError, match="not a balance"):
        settings.check_credit(config.models, 0, 210, left)
    assert "could not be read" in settings.check_credit(config.models, 210, 210, answer(403, {}))
    monkeypatch.delenv("OPENROUTER_API_KEY")
    assert "could not be read" in settings.check_credit(config.models, 210, 210, left)
