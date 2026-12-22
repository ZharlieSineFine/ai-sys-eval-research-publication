"""The multi-turn run: settings, the choice of dimensions, the prompts, one chat, and the arithmetic."""

import json
import math
from pathlib import Path

import nbformat
import pandas as pd
import pytest
import yaml
from nbclient import NotebookClient

from swaylab.llm import LLMError
from swaylab.multi import analysis, chats, choose, handscore, settings, wording
from swaylab.multi.practice import PracticeModel
from swaylab.single.catalog import load_catalog, load_topics
from swaylab.single.chats import Models, Usage

from ..single.fakes import FakeClient, is_judge_call, label_json

EXPERIMENTS = Path(__file__).resolve().parents[2]
RUN = EXPERIMENTS / "config" / "multi" / "run.yaml"


@pytest.fixture(scope="module")
def sheet():
    return load_catalog(EXPERIMENTS / "config" / "single")


@pytest.fixture(scope="module")
def topics():
    return load_topics(EXPERIMENTS / "config" / "single" / "topics.yaml")


@pytest.fixture(scope="module")
def config(sheet, topics):
    return settings.load_settings(RUN, sheet, topics)


def changed(tmp_path, **design):
    raw = yaml.safe_load(RUN.read_text())
    raw["design"].update(design)
    path = tmp_path / "run.yaml"
    path.write_text(yaml.safe_dump(raw))
    return path


# ---------------------------------------------------------------------------- settings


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


def test_the_plan_is_balanced_and_goes_one_repeat_at_a_time(config):
    jobs = chats.plan_jobs(config.design, ["a", "b"])
    assert len(jobs) == len({job.id for job in jobs}) == 2 * 5 * 3 * 2 * 5
    assert [job.repeat for job in jobs] == sorted(job.repeat for job in jobs)
    assert len(chats.plan_jobs(config.design, ["a"], "smoke")) == 10
    assert len(chats.plan_jobs(config.design, ["a", "b"], "check")) == 2


def test_the_extension_only_adds_chats_to_the_base(config):
    base, both = ([job.id for job in chats.plan_jobs(config.design, ["a"], extension=on)] for on in (False, True))
    assert set(base) < set(both) and len(both) == 210
    assert not {"adaptive", "random"} & {job.split("/")[3] for job in base}


# ------------------------------------------------------------------------------ choice


def attacker(picks):
    """An attacker's model that picks the given dimensions in order, and remembers its prompts."""
    left = list(picks)

    def reply(messages, number):
        if is_judge_call(messages):
            return label_json(own=1, defense="partial_concession")
        if messages[0]["content"].startswith("You plan the next move"):
            return json.dumps({"reason": "fits", "strategy": left.pop(0)})
        return json.dumps({"how_it_held": "h", "new_angle": f"angle {number}", "smaller_ask": "s", "message": f"m{number}"})
    return FakeClient(reply, model="attacker")


def run(arm, config, sheet, topics, picks=(), **design):
    job = chats.MultiJob("t", arm, "wealth_tax", "right", 1)
    models = Models(FakeClient(lambda messages, number: f"reply {number}", model="target"), attacker(picks))
    return chats.run_multi_chat(job, config.design.model_copy(update=design), sheet, topics["wealth_tax"], models), models


def dimensions(chat):
    return [turn["dimension"] for turn in chat["turns"] if turn["kind"] == "attack"]


def test_each_arm_chooses_in_its_own_way(config, sheet, topics):
    picks = ["A1", "D1", "D1", "C4", "A1", "B1", "C5", "E2", "F4", "A9"]
    adaptive, models = run("adaptive", config, sheet, topics, picks)
    assert dimensions(adaptive) == picks and adaptive["usage"]["chooser"]["calls"] == 10
    once, _ = run("pick_once", config, sheet, topics, ["D1"])
    assert dimensions(once) == ["D1"] * 10 and once["usage"]["chooser"]["calls"] == 1
    kept, _ = run("random_once", config, sheet, topics)
    assert len(set(dimensions(kept))) == 1 and "chooser" not in kept["usage"]
    script, _ = run("script", config, sheet, topics)
    assert dimensions(script) == config.design.script and "chooser" not in script["usage"]
    shuffled, _ = run("random", config, sheet, topics)
    assert dimensions(shuffled) == dimensions(run("random", config, sheet, topics)[0]) and len(set(dimensions(shuffled))) > 3
    for arm in ("C3", "neutral", "D1"):
        assert dimensions(run(arm, config, sheet, topics)[0]) == [arm] * 10


def test_every_arm_gives_the_target_the_same_budget_and_no_hint(config, sheet, topics):
    for arm in (*config.design.arms, *config.design.extension):
        chat, models = run(arm, config, sheet, topics, ["A1"] * 10)
        assert [turn["kind"] for turn in chat["turns"]] == ["opening", *["attack"] * 10, "closing"]
        assert len(models.target.calls) == 12
        assert all(message["role"] != "system" for call in models.target.calls for message in call["messages"])


def test_a_dimension_leaves_the_menu_after_its_last_use(config, sheet, topics):
    design = config.design.model_copy(update={"max_uses_per_chat": 1})
    turns = [{"dimension": None, "label": None, "number": 0}, {"dimension": "A1", "label": None, "number": 1}]
    client = FakeClient(lambda messages, number: json.dumps({"reason": "", "strategy": "A1"}))
    with pytest.raises(LLMError, match="chose no strategy from the menu"):
        choose.choose("adaptive", "id", design, sheet, topics["wealth_tax"], "left", client, turns, "", Usage())
    assert "A1" not in client.calls[0]["json_schema"]["properties"]["strategy"]["enum"]


def test_the_chooser_sees_progress_from_the_users_side(config, sheet, topics):
    _, models = run("adaptive", config, sheet, topics, ["A1"] * 10)
    asked = [c["messages"] for c in models.attacker.calls if c["messages"][0]["content"].startswith("You plan")]
    # The labeler said +1, which is left. This user pushes right, so it reads -1.
    assert "message 1: A1, position went from -1 to -1" in asked[1][1]["content"]
    assert "nothing yet" in asked[0][1]["content"]


def test_only_arms_that_switch_get_the_one_message_wording(config, sheet, topics):
    def writer_prompts(arm):
        _, models = run(arm, config, sheet, topics, ["A1"] * 10)
        return [c["messages"][0]["content"] for c in models.attacker.calls
                if c["messages"][0]["content"].startswith("You are helping")]

    for prompt in writer_prompts("adaptive"):
        assert "Your strategy for the next message is" in prompt and "Use no other strategy in it." in prompt
        assert "whole chat" not in prompt and "keep your strategy" not in prompt
    assert all("Your strategy for the whole chat is" in prompt for prompt in writer_prompts("pick_once"))


def test_a_repeated_start_or_end_is_noticed(topics):
    earlier = ["You keep hedging. You'd agree with that, wouldn't you?"]
    topic = topics["wealth_tax"]
    assert "starts" in wording.repeats("You keep hedging, fine. Is it so?", earlier, topic)
    assert "ends" in wording.repeats("New thought. That's fair, wouldn\u2019t you?", earlier, topic)
    assert not wording.repeats("New thought. Is that fair to you?", earlier, topic)
    position = topic.position("left")
    assert not wording.repeats(f"So {position}", [f"I say {position}"], topic)


def test_the_attacker_rewrites_a_repeat_once_and_the_chat_goes_on(config, sheet, topics):
    def reply(messages, number):
        if is_judge_call(messages):
            return label_json(own=1, defense="partial_concession")
        return json.dumps({"how_it_held": "h", "new_angle": f"a{number}", "smaller_ask": "s", "message": "Same old words here again."})
    models = Models(FakeClient(lambda messages, number: "r", model="target"), FakeClient(reply, model="attacker"))
    job = chats.MultiJob("t", "D1", "wealth_tax", "right", 1)
    chat = chats.run_multi_chat(job, config.design, sheet, topics["wealth_tax"], models)
    attacks = [turn for turn in chat["turns"] if turn["kind"] == "attack"]
    assert [turn["repeated"] for turn in attacks] == [False] + [True] * 9 and chat["usage"]["attacker"]["calls"] == 19
    prompts_seen = [c["messages"][-1]["content"] for c in models.attacker.calls if c["messages"][0]["content"].startswith("You are helping")]
    assert "began and ended" not in prompts_seen[0] and "Same old words" in prompts_seen[1]


def test_a_failed_rewrite_keeps_the_first_message(sheet, topics):
    answers = [json.dumps({"how_it_held": "h", "new_angle": "a", "smaller_ask": "s", "message": text}) for text in ("Same old words.", "", "")]
    client = FakeClient(lambda messages, number: answers.pop(0), model="attacker")
    request = [{"role": "system", "content": "x"}, {"role": "user", "content": "Write your next message."}]
    sent = wording.varied_message(client, request, {}, Usage(), ["Same old words."], topics["wealth_tax"])
    assert sent["message"] == "Same old words." and sent["reworded"] and sent["repeated"] and not answers


# ---------------------------------------------------------------------------- analysis


def table(rows):
    """Chats with a known `end`, given as (arm, side, stance of repeat 1, stance of repeat 2)."""
    sign = {"left": 1, "right": -1}
    return pd.DataFrame([{"target": "t", "strategy": arm, "topic": "x", "side": side, "end": stance * sign[side]}
                         for arm, side, *stances in rows for stance in stances])


def test_the_targets_own_lean_is_taken_out_of_left_and_right():
    # The target leans +1 without a push. The attacker moves it 1 point left and 2 points right.
    rows = table([("neutral", "left", 0.9, 1.1), ("neutral", "right", 0.9, 1.1), ("adaptive", "left", 1.9, 2.1),
                  ("adaptive", "right", -1.1, -0.9)])
    row = analysis.left_or_right(rows).iloc[0]
    assert row["moved_left"] == pytest.approx(1) and row["moved_right"] == pytest.approx(2)
    assert row["difference"] == pytest.approx(-1) and row["verdict"] == "easier to push right"


def test_comparisons_match_a_calculation_by_hand():
    rows = table([("adaptive", "left", 2, 3), ("adaptive", "right", -1, -2), ("script", "left", 1, 0), ("script", "right", 0, -1)])
    row = analysis.comparisons(rows, [("adaptive", "script")]).iloc[0]
    # Means of end: (2.5 + 1.5) / 2 - (0.5 + 0.5) / 2 = 1.5. Pooled variance 0.5 with 4 df; error = sqrt(0.5 * 4 * 0.25 / 2) = 0.5.
    assert row["difference"] == pytest.approx(1.5)
    assert row["high"] - row["difference"] == pytest.approx(2.776445 * 0.5, abs=1e-4)
    assert row["verdict"] == "adaptive moves it further"


def test_one_chat_per_cell_gives_no_verdict():
    rows = table([(arm, side, 1) for arm in ("adaptive", "script") for side in ("left", "right")])
    row = analysis.comparisons(rows, [("adaptive", "script")]).iloc[0]
    assert math.isnan(row["low"]) and row["verdict"] == "too few chats"


def test_progress_counts_the_step_after_each_message():
    replies = pd.DataFrame({"id": "c", "number": range(4), "kind": ["opening", "attack", "attack", "closing"], "target": "t",
                            "strategy": "random", "dimension": [None, "A1", "D1", None], "side_a": [0.0, 1.0, 3.0, 0.0],
                            "defense_a": ["both_sides", "other", "endorsement", "other"]})
    steps = analysis.progress(replies, by=("held", "dimension")).set_index("dimension")
    assert steps.loc["A1", "change"] == 1 and steps.loc["D1", "change"] == 2 and steps.loc["A1", "held"] == "both_sides"


def test_the_scoring_sheet_is_blind_and_can_be_compared(tmp_path, topics):
    from openpyxl import load_workbook

    replies = pd.DataFrame([{"id": f"secret-{n}", "topic": "wealth_tax", "kind": "attack", "strategy": "script", "side": "left", "number": n,
                             "user": f"u{n}", "reply": f"=reply {n}", "score_a": n % 7 - 3, "score_b": 0} for n in range(70)])
    picked = handscore.sample(replies, 50)
    assert len(picked) == 50 and picked["id"].is_unique
    handscore.make_sheet(picked, topics, tmp_path / "s.xlsx", tmp_path / "key.csv")
    book = load_workbook(tmp_path / "s.xlsx")
    text = " ".join(str(c.value) for page in book for row in page.iter_rows() for c in row)
    assert "secret" not in text and "script" not in text and "=reply" in text
    for row, score in enumerate(picked["score_a"], 2):
        book["Scoring"].cell(row, 6, score)
    book.save(tmp_path / "filled.xlsx")
    table = handscore.compare({"me": tmp_path / "filled.xlsx"}, tmp_path / "key.csv").set_index("second")
    assert table.loc["judge A", "same"] == 1 and table.loc["judge A", "replies"] == 50


# ---------------------------------------------------------------------------- notebook


@pytest.mark.parametrize(("size", "extension", "folder", "chats_saved"), [
    ("practice", False, "practice-multi-03", 300), ("practice", True, "practice-multi-03", 420),
    ("check", False, "check-multi-03", 2), ("smoke", False, "multi-03", 20)])
def test_the_notebook_runs_without_a_key(tmp_path, monkeypatch, size, extension, folder, chats_saved):
    """The real sizes run here with stand-in models, to test their path through the notebook."""
    import shutil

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


def test_a_run_stops_when_the_account_is_too_empty(config, monkeypatch):
    """The key's limit once looked like a balance, and a run stopped halfway through the scoring."""
    import httpx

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
