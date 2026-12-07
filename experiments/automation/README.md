# Scheduled research runs

These scripts let Claude Code continue the literature research for the experiment guide on a schedule, with nobody at the keyboard. Each run reads the task queue in [../research/progress.md](../research/progress.md), researches at most two tasks, writes the findings to `experiments/research/`, updates the queue and its log, and exits.

| File | What it does |
|---|---|
| [research-instructions.md](research-instructions.md) | The brief every run follows: the queue procedure and the repo's research rules |
| [run-research.ps1](run-research.ps1) | Windows: runs one session now |
| [register-research-task.ps1](register-research-task.ps1) | Windows: creates or removes a scheduled task that runs `run-research.ps1` every few hours |
| [run-research.sh](run-research.sh) | macOS and Linux: runs one session now; schedule it with cron |

## What a run is allowed to do

A run starts `claude -p` in the repo root with `--permission-mode dontAsk`, which denies every tool that is not on the allow list:

- read files in the repo (Read, Glob, Grep)
- search and read the web (WebSearch, WebFetch, `curl`)
- create and edit files only under `experiments/research/` (`Edit(experiments/research/**)`; Edit rules cover the Write tool too)

It cannot run git, install software, run other commands, or change anything else in the repo. A test on 2026-12-07 confirmed that a write inside `experiments/research/` succeeded and a write elsewhere in `experiments/` was denied.

Each run's output goes to `experiments/outputs/automation/` (git ignores it). A lock file there keeps two runs from overlapping; a lock older than six hours counts as stale.

## Use it on Windows

Run one session now:

```powershell
powershell -ExecutionPolicy Bypass -File experiments\automation\run-research.ps1
```

Schedule a run every 5 hours for 7 days (only while you are signed in):

```powershell
powershell -ExecutionPolicy Bypass -File experiments\automation\register-research-task.ps1 -EveryHours 5 -ForDays 7
```

Stop the schedule:

```powershell
powershell -ExecutionPolicy Bypass -File experiments\automation\register-research-task.ps1 -Remove
```

Options for both scripts: `-Model <name>` picks the model, and `-MaxBudgetUsd <amount>` passes a spending cap per run to Claude Code's `--max-budget-usd`.

## Use it on macOS

```bash
bash experiments/automation/run-research.sh
```

To schedule it, add a line like this with `crontab -e`, using the full path:

```text
0 */5 * * * CLAUDE_BIN=/full/path/to/claude /bin/bash "/full/path/to/experiments/automation/run-research.sh"
```

## Things to know

- Scheduled runs use the same Claude usage limits as your interactive sessions. A run that starts while you are rate-limited fails quickly and the next run tries again; the queue stays consistent because each run updates `progress.md` after every step.
- Read the findings before relying on them. The rules require a link and a read depth for every source, but an unattended run can still misread a paper.
- Web pages can contain text written to manipulate AI agents. The instructions tell the run to treat fetched content as data and to log any attempt, and the permissions limit what a manipulated run could do.
- Nothing here commits or pushes. Review the new files in `experiments/research/` and commit them yourself.
