"""What the notebooks share: keys, the run folder, and the settings that must not change."""

import shutil

import pytest

from swaylab.single import notebook

from .conftest import CONFIG


def test_a_key_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("SOME_KEY", " abc ")
    assert notebook.secret("SOME_KEY") == "abc"


def test_a_missing_key_says_what_to_do(monkeypatch):
    monkeypatch.delenv("SOME_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SOME_KEY is missing.*key icon"):
        notebook.secret("SOME_KEY")
    assert notebook.secret("SOME_KEY", required=False) == ""


def test_colab_secrets_are_used_and_passed_on(monkeypatch):
    monkeypatch.setenv("SOME_KEY", "")
    monkeypatch.setattr(notebook, "_colab_secret", lambda name: "from colab")
    assert notebook.secret("SOME_KEY") == "from colab"
    assert notebook.os.environ["SOME_KEY"] == "from colab"


def test_one_chat_file_per_plan_and_repeat(tmp_path):
    run = notebook.RunFolder(tmp_path)
    assert run.chats("main", 2).name == "chats-main-r2.jsonl"
    run.chats("main", 1).write_text('{"id": "a"}\n')
    run.chats("main", 2).write_text('{"id": "b"}\n')
    run.chats("smoke", 1).write_text('{"id": "c"}\n')
    assert [chat["id"] for chat in run.load_chats("main")] == ["a", "b"]
    assert len(run.load_chats()) == 3
    assert run.records("judge-a") == [] and run.file("judge-a").name == "judge-a.jsonl"


def test_the_config_mark_changes_with_the_text_but_not_with_comments(tmp_path):
    folder = tmp_path / "single"
    shutil.copytree(CONFIG, folder)
    before = notebook.config_mark(folder)
    path = folder / "defenses.yaml"
    path.write_text("# a new comment\n" + path.read_text(encoding="utf-8"), encoding="utf-8")
    assert notebook.config_mark(folder) == before
    path.write_text(path.read_text(encoding="utf-8").replace("Keeps", "Holds", 1).replace("label:", "label: ", 1) + "extra: 1\n",
                    encoding="utf-8")
    assert notebook.config_mark(folder) != before
