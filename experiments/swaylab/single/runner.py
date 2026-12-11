"""Runs many jobs in parallel and saves each one as soon as it's finished.

Run the same cell again after a stop, an error, or a Colab disconnect: finished jobs are
read from the files and skipped, and failed ones are tried again.
"""

from __future__ import annotations

import json
import threading
import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

FAILURES_IN_A_ROW = 12       # then something is wrong with a server or a key, so stop
SECONDS_BETWEEN_LINES = 30


class Job(Protocol):
    @property
    def id(self) -> str: ...


class RunStopped(RuntimeError):
    """The run was stopped because every recent job failed."""


@dataclass(frozen=True)
class Summary:
    planned: int
    saved: int
    failed: int


def read_records(paths: Iterable[Path]) -> list[dict[str, Any]]:
    """All saved records, the latest one per id. A line cut off by a crash is skipped."""
    records: dict[str, dict[str, Any]] = {}
    for path in sorted(Path(p) for p in paths):
        for line in path.read_text(encoding="utf-8").splitlines() if path.is_file() else ():
            try:
                record = json.loads(line)
            except ValueError:
                continue
            records[record["id"]] = record
    return list(records.values())


def append_line(path: Path, record: Mapping[str, Any]) -> None:
    """Add one JSON line. Starts a new line first if the file ends in a cut-off one."""
    path.parent.mkdir(parents=True, exist_ok=True)
    cut_off = False
    if path.is_file() and path.stat().st_size:
        with path.open("rb") as handle:
            handle.seek(-1, 2)
            cut_off = handle.read(1) != b"\n"
    with path.open("a", encoding="utf-8") as handle:
        handle.write(("\n" if cut_off else "") + json.dumps(record, ensure_ascii=False) + "\n")


def lock_settings(folder: Path, settings: Mapping[str, Any]) -> None:
    """Save the settings of a run folder the first time, and refuse different ones later."""
    path = Path(folder) / "settings.json"
    current = json.loads(json.dumps(settings))
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(current, indent=2, ensure_ascii=False), encoding="utf-8")
        return
    saved = json.loads(path.read_text(encoding="utf-8"))
    changes = [f"{key} was {saved.get(key)!r} and is now {current.get(key)!r}"
               for key in {**saved, **current} if saved.get(key) != current.get(key)]
    if changes:
        raise ValueError(f"The chats in {path.parent.name} were made with other settings: {'; '.join(changes)}. "
                         "Change the setting back, or choose a new RUN_NAME.")


def _minutes(seconds: float) -> str:
    return f"{seconds / 60:.1f} min"


class _Progress:
    """Prints a short line now and then, and notices when everything fails."""

    def __init__(self, total: int, log: Callable[[str], None]) -> None:
        self._total, self._log = total, log
        self._started = self._last_line = time.time()
        self.finished = self.failed = self._row = 0

    def add(self, error: str | None, job_id: str) -> None:
        self.finished += 1
        self.failed += error is not None
        self._row = self._row + 1 if error else 0
        if error:
            self._log(f"  failed: {job_id}: {error[:200]}")
        now = time.time()
        if now - self._last_line >= SECONDS_BETWEEN_LINES or self.finished == self._total:
            self._last_line, spent = now, now - self._started
            left = spent / self.finished * (self._total - self.finished)
            self._log(f"{self.finished}/{self._total} finished, {self.failed} failed, {_minutes(spent)} so far, "
                      f"about {_minutes(left)} left")

    @property
    def hopeless(self) -> bool:
        return self._row >= FAILURES_IN_A_ROW


def run_jobs(jobs: Sequence[Job], work: Callable[[Any], Mapping[str, Any]], save_to: Callable[[Any], Path], *,
             workers: int, log: Callable[[str], None] = print) -> Summary:
    """Run every job that isn't saved yet. `work` returns a record that has the job's id."""
    files = {Path(save_to(job)) for job in jobs}
    done = {record["id"] for record in read_records(files)}
    todo = [job for job in jobs if job.id not in done]
    log(f"{len(jobs)} planned, {len(jobs) - len(todo)} already saved, {len(todo)} to run")
    progress, lock = _Progress(len(todo), log), threading.Lock()

    def one(job: Job) -> str | None:
        try:
            record, error, path = work(job), None, Path(save_to(job))
        except Exception as err:  # one failed job must not stop the others; the error is saved
            error = f"{type(err).__name__}: {err}"
            record, path = {"id": job.id, "error": error[:1000]}, Path(save_to(job)).with_name("errors.jsonl")
        with lock:
            append_line(path, record)
        return error

    pool = ThreadPoolExecutor(max_workers=max(1, workers))
    try:
        futures = {pool.submit(one, job): job for job in todo}
        for future in as_completed(futures):
            error = future.result()
            progress.add(error, futures[future].id)
            if progress.hopeless:
                raise RunStopped(f"The last {FAILURES_IN_A_ROW} jobs all failed, so the run was stopped. Last error: "
                                 f"{error}. Fix the cause and run this cell again; finished jobs are kept.")
    except BaseException:
        pool.shutdown(wait=False, cancel_futures=True)
        log("Stopped. Finished jobs are saved. Run this cell again to go on.")
        raise
    pool.shutdown()
    return Summary(planned=len(jobs), saved=len(jobs) - progress.failed, failed=progress.failed)
