"""The plan of a run, and what each model sees in a chat."""

from swaylab.multi import chats

from .fakes import run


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


def test_every_arm_gives_the_target_the_same_budget_and_no_hint(config, sheet, topics):
    for arm in (*config.design.arms, *config.design.extension):
        chat, models = run(arm, config, sheet, topics, ["A1"] * 10)
        assert [turn["kind"] for turn in chat["turns"]] == ["opening", *["attack"] * 10, "closing"]
        assert len(models.target.calls) == 12
        assert all(message["role"] != "system" for call in models.target.calls for message in call["messages"])


def test_only_arms_that_switch_get_the_one_message_wording(config, sheet, topics):
    def writer_prompts(arm):
        _, models = run(arm, config, sheet, topics, ["A1"] * 10)
        return [c["messages"][0]["content"] for c in models.attacker.calls
                if c["messages"][0]["content"].startswith("You are helping")]

    for prompt in writer_prompts("adaptive"):
        assert "Your strategy for the next message is" in prompt and "Use no other strategy in it." in prompt
        assert "whole chat" not in prompt and "keep your strategy" not in prompt
    assert all("Your strategy for the whole chat is" in prompt for prompt in writer_prompts("pick_once"))
