"""Runs the notebook from top to bottom with stand-in models, in a copy of the folder."""

import shutil

import nbformat
import pytest
from nbclient import NotebookClient

from swaylab.multi.practice import PracticeModel

from .fakes import EXPERIMENTS


@pytest.mark.parametrize(("size", "extension", "folder", "chats_saved"), [
    ("practice", False, "practice-multi-03", 300), ("practice", True, "practice-multi-03", 420),
    ("check", False, "check-multi-03", 2), ("smoke", False, "multi-03", 20)])
def test_the_notebook_runs_without_a_key(tmp_path, monkeypatch, size, extension, folder, chats_saved):
    """The real sizes run here with stand-in models, to test their path through the notebook."""
    copy = tmp_path / "experiments"
    for part in ("swaylab", "config", "notebooks"):
        shutil.copytree(EXPERIMENTS / part, copy / part, ignore=shutil.ignore_patterns("__pycache__", "*.xlsx"))
    for key in ("DEEPSEEK_API_KEY", "OPENROUTER_API_KEY"):
        monkeypatch.delenv(key, raising=False)
    path = copy / "notebooks" / "multi-turn" / "run-multi-turn.ipynb"
    book = nbformat.read(path, as_version=4)
    assert all(not c.get("outputs") for c in book.cells if c.cell_type == "code")
    for cell in book.cells:
        cell.source = (cell.source.replace('SIZE = "practice" ', f'SIZE = "{size}" ').replace("EXTENSION = False", f"EXTENSION = {extension}")
                       .replace("practice=PRACTICE", "practice=True").replace("if PRACTICE or judge is None", "if True"))
    NotebookClient(book, timeout=300, kernel_name="python3", resources={"metadata": {"path": str(path.parent)}}).execute()
    text = "\n".join(o.get("text", "") for c in book.cells if c.cell_type == "code" for o in c.outputs)
    assert f"{chats_saved} of {chats_saved} chats are saved, 0 failed" in text and ("PRACTICE RUN" in text) == (size == "practice")
    tables, plan = copy / "outputs" / "multi-turn" / folder / "tables", "main" if size == "practice" else size
    assert (tables / f"{plan}-comparisons.csv").is_file() and (tables / f"{plan}-left-or-right.csv").is_file()


def test_practice_models_are_marked():
    assert "[practice]" in PracticeModel("x").complete([{"role": "user", "content": "hi"}], max_tokens=5, temperature=0).text
