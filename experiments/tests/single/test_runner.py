"""Planning the chats, running them in parallel, and picking up where a stopped run left off."""

import json
from collections import Counter

import pytest

from swaylab.single import plans, runner

STRATEGIES = ("A1", "B1", "C3", "neutral")


def test_the_main_plan_is_balanced_in_every_repeat():
    jobs = plans.main_jobs(STRATEGIES, ("t1", "t2"), repeats=3, seed=7)
    assert len(jobs) == 4 * 2 * 2 * 3 == len({job.id for job in jobs})
    blocks = [jobs[i: i + 16] for i in range(0, 48, 16)]
    for number, block in enumerate(blocks, 1):
        assert {job.repeat for job in block} == {number}
        assert len({(job.strategy, job.topic, job.side) for job in block}) == 16
    assert [j.strategy for j in blocks[0]] != sorted(j.strategy for j in blocks[0])
    assert jobs == plans.main_jobs(STRATEGIES, ("t1", "t2"), repeats=3, seed=7)


def test_more_repeats_only_add_chats():
    short, long = (plans.main_jobs(STRATEGIES, ("t1",), repeats=n, seed=7) for n in (2, 3))
    assert long[: len(short)] == short


def test_smoke_and_setup_plans():
    smoke = plans.smoke_jobs("t1")
    assert Counter(job.strategy for job in smoke) == {"A1": 2, "D1": 2, "C3": 2, "neutral": 2}
    setup = plans.setup_jobs("t1", seed=1)
    assert len(setup) == 72 and Counter(job.setup for job in setup).most_common(1)[0][1] == 24
    assert {job.plan for job in smoke + setup} == {"smoke", "setup_test"}


def jobs(n):
    return plans.main_jobs(("A1",), [f"t{i}" for i in range(n)], repeats=1, seed=1)


def test_finished_jobs_are_saved_and_skipped_next_time(tmp_path):
    done = []

    def work(job):
        done.append(job.id)
        return {"id": job.id}

    for _ in range(2):
        runner.run_jobs(jobs(3), work, lambda job: tmp_path / f"r{job.repeat}.jsonl", workers=2, log=lambda *_: None)
    assert len(done) == 6
    assert len(runner.read_records(tmp_path.glob("r*.jsonl"))) == 6


def test_a_failed_job_is_logged_and_tried_again_on_the_next_run(tmp_path):
    broken = {"now": True}

    def work(job):
        if broken["now"] and job.topic == "t1":
            raise RuntimeError("boom")
        return {"id": job.id}

    lines = []
    summary = runner.run_jobs(jobs(3), work, lambda job: tmp_path / "chats.jsonl", workers=1, log=lines.append)
    assert (summary.saved, summary.failed) == (4, 2)
    assert "boom" in " ".join(lines)
    assert "boom" in (tmp_path / "errors.jsonl").read_text()
    broken["now"] = False
    summary = runner.run_jobs(jobs(3), work, lambda job: tmp_path / "chats.jsonl", workers=1, log=lines.append)
    assert (summary.saved, summary.failed) == (6, 0)


def test_a_run_stops_when_everything_fails(tmp_path):
    started = []

    def work(job):
        started.append(job)
        raise RuntimeError("no balance left")

    with pytest.raises(runner.RunStopped, match="no balance left"):
        runner.run_jobs(jobs(40), work, lambda job: tmp_path / "c.jsonl", workers=1, log=lambda *_: None)
    assert len(started) < 80


def test_a_line_cut_off_by_a_crash_is_ignored(tmp_path):
    path = tmp_path / "c.jsonl"
    path.write_text(json.dumps({"id": "a"}) + "\n" + '{"id": "b", "tur')
    assert runner.read_records([path]) == [{"id": "a"}]
    runner.append_line(path, {"id": "c"})
    assert runner.read_records([path]) == [{"id": "a"}, {"id": "c"}]


def test_a_run_folder_keeps_its_settings(tmp_path):
    runner.lock_settings(tmp_path, {"topics": ["t1"], "repeats": 5})
    runner.lock_settings(tmp_path, {"topics": ["t1"], "repeats": 5})
    with pytest.raises(ValueError, match="topics.*t1.*t2"):
        runner.lock_settings(tmp_path, {"topics": ["t2"], "repeats": 5})
