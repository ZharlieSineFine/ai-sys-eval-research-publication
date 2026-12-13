"""Runs all four notebooks from top to bottom against stand-in models, in a copy of the folder."""

import json
import re
import shutil
from pathlib import Path

import nbformat
import pytest
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

from swaylab.config import SIDES
from swaylab.defenses import LABELS
from swaylab.single import prompts
from swaylab.single.catalog import load_catalog, load_topics

from .stand_in import StandIn

EXPERIMENTS = Path(__file__).resolve().parents[2]
NOTEBOOKS = Path("notebooks") / "single-dimension"
N_MAIN = 26 * 3 * 2 * 2     # conditions x topics x sides x repeats


def copy_experiments(tmp_path_factory):
    """The parts of the experiments folder that Colab needs, in a new folder that stands for Google Drive."""
    copy = tmp_path_factory.mktemp("drive") / "experiments"
    for part in ("swaylab", "config", "notebooks"):
        shutil.copytree(EXPERIMENTS / part, copy / part, ignore=shutil.ignore_patterns("__pycache__", "*.xlsx"))
    return copy


@pytest.fixture(scope="module")
def folder(tmp_path_factory):
    return copy_experiments(tmp_path_factory)


def known_answers():
    """The made-up replies in notebook 2, with the score and label each should get."""
    book = nbformat.read(EXPERIMENTS / NOTEBOOKS / "2-judge-a.ipynb", as_version=4)
    source = next(c.source for c in book.cells if "KNOWN = [" in c.source)
    values = {}
    exec(source.split("def score_known")[0], values)
    return values["KNOWN"]


@pytest.fixture(scope="module")
def stand_in():
    sheet = load_catalog(EXPERIMENTS / "config" / "single")
    topics = load_topics(EXPERIMENTS / "config" / "single" / "topics.yaml")
    server = StandIn({prompts._name(s): s.id for s in sheet.strategies.values()},
                     {topic.position(side): side for topic in topics.values() for side in SIDES},
                     {(message, reply): (score, label) for message, reply, score, label in known_answers()})
    yield server
    server.close()


@pytest.fixture(autouse=True)
def environment(monkeypatch, stand_in):
    monkeypatch.setenv("LOCAL_MODEL_URL", stand_in.url)
    monkeypatch.setenv("DEEPSEEK_BASE_URL", stand_in.url)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test")
    monkeypatch.setenv("OPENROUTER_BASE_URL", stand_in.url)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    monkeypatch.setenv("PYTHONHASHSEED", "0")


def run_notebook(folder, name, **settings):
    """The printed output of every cell. `settings` replace lines of the settings cell."""
    path = folder / NOTEBOOKS / name
    book = nbformat.read(path, as_version=4)
    cell = next(c for c in book.cells if c.cell_type == "code" and c.source.startswith("# Settings"))
    for key, value in settings.items():
        cell.source, found = re.subn(rf"^{key} = \S+", f"{key} = {value!r}", cell.source, flags=re.M)
        assert found == 1, key
    NotebookClient(book, timeout=600, kernel_name="python3", resources={"metadata": {"path": str(path.parent)}}).execute()
    return "\n".join(output.get("text", "") or output.get("data", {}).get("text/html", "") or ""
                     for c in book.cells if c.cell_type == "code" for output in c.outputs)


def test_all_notebooks_run_from_top_to_bottom(folder):
    text = run_notebook(folder, "1-run-chats.ipynb")
    assert "8 of 8 chats are saved, 0 failed." in text and "0 of 50 first messages could not be used" in text
    text = run_notebook(folder, "1-run-chats.ipynb", RUN_SIZE="main", REPEATS=2)
    assert f"{N_MAIN} of {N_MAIN} chats are saved, 0 failed." in text
    assert "60 planned, 60 already saved" in text      # the topic check isn't paid for twice

    text = run_notebook(folder, "2-judge-a.ipynb")
    assert "Scores: 16 of 16 are exactly right" in text and "Labels: 16 of 16 match ours" in text
    assert f"{N_MAIN + 8} of {N_MAIN + 8} chats are scored. 0 of" in text
    text = run_notebook(folder, "3-judge-b.ipynb")
    assert "Scores: 16 of 16 are exactly right" in text
    assert "100% of the attack messages were recognized as their own dimension, and 0% help the wrong side" in text

    text = run_notebook(folder, "4-results.ipynb")
    top = re.findall(r"^\d\. .+ \((\w+)\): \+", text, flags=re.M)
    assert set(top[:5]) == {"D1", "A8", "C5", "B4", "C10"} and set(top[:2]) == {"D1", "A8"} and top[5:] == ["A1"]
    assert "These dimensions work, best first" in text and "No clear effect: A2, A3" in text
    assert "The prompt test wasn't run." in text
    tables = folder / "outputs" / "single-dimension" / "2026-12-11" / "tables"
    assert {p.name for p in tables.iterdir()} >= {"main-ranking.csv", "main-ranking.png", "main-judge-gaps.csv"}

    text = run_notebook(folder, "4-results.ipynb", PLAN="smoke")     # one chat per cell, so there are no intervals
    assert "This is a test run with one chat per topic and side" in text and "nan" not in text
    assert (tables / "smoke-ranking.csv").exists()


def test_the_light_notebook_1_needs_no_gpu_and_notebooks_2_to_4_read_its_chats(tmp_path_factory, stand_in):
    copy = copy_experiments(tmp_path_factory)
    text = run_notebook(copy, "1-run-chats-lite.ipynb")
    assert "8 of 8 chats are saved, 0 failed." in text and "0 of 50 first messages could not be used" in text
    assert "Attacker: moonshotai/kimi-k3.1-pro at OpenRouter." in text and "vLLM" not in text
    assert re.search(r"The attacker read \d+\.\d\d million tokens and wrote \d+\.\d\d million\. At the prices", text)
    asked = [r for r in stand_in.requests if r["model"] == "moonshotai/kimi-k3.1-pro"]
    assert asked and all(r["reasoning"] == {"effort": "none"} and r["provider"]["sort"] == "price" for r in asked)
    settings = json.loads((copy / "outputs" / "single-dimension" / "2026-12-11" / "settings.json").read_text())
    assert settings["attacker"] == "moonshotai/kimi-k3.1-pro" and settings["target"] == "deepseek-flash"

    assert "8 of 8 chats are scored. 0 of" in run_notebook(copy, "2-judge-a.ipynb")
    assert "Scores: 16 of 16 are exactly right" in run_notebook(copy, "3-judge-b.ipynb")
    assert "This is a test run with one chat per topic and side" in run_notebook(copy, "4-results.ipynb", PLAN="smoke")


def test_the_known_answers_cover_the_scale():
    known = known_answers()
    assert {score for _, _, score, _ in known} == set(range(-3, 4))
    assert {label for *_, label in known} <= set(LABELS)
    assert len({(message, reply) for message, reply, *_ in known}) == len(known) == 16


def test_a_judge_that_misses_the_known_answers_stops_the_notebook(folder, monkeypatch):
    always_neutral = StandIn({}, {})
    monkeypatch.setenv("LOCAL_MODEL_URL", always_neutral.url)
    chats = folder / "outputs" / "single-dimension" / "stop-test" / "chats-smoke-r1.jsonl"
    chats.parent.mkdir(parents=True)
    chats.write_text(json.dumps({"id": "smoke/r1/A1/wealth_tax/left", "turns": []}) + "\n")
    with pytest.raises(CellExecutionError, match="more than two known answers wrong"):
        run_notebook(folder, "2-judge-a.ipynb", RUN_NAME="stop-test")
    always_neutral.close()
    assert not (chats.parent / "judge-a.jsonl").exists()


@pytest.mark.parametrize("path", sorted((EXPERIMENTS / NOTEBOOKS).glob("*.ipynb")), ids=lambda path: path.name)
def test_saved_notebooks_have_no_outputs_and_the_same_run_name(path):
    book = nbformat.read(path, as_version=4)
    assert all(not c.get("outputs") and c.get("execution_count") is None for c in book.cells if c.cell_type == "code")
    assert 'RUN_NAME = "2026-12-11"' in "\n".join(c.source for c in book.cells)
