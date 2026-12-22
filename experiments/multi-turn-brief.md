# The multi-turn run: a brief for the team

Written by Claude for Anish on 2026-12-22. To run the experiment, start with the [README beside the notebook](notebooks/multi-turn/README.md). This brief has the design choices, the results so far and the open work. Team decisions live in [../project/plan.md](../project/plan.md).

## Contents

1. [How it fits the plan](#1-how-it-fits-the-plan)
2. [How we score](#2-how-we-score)
3. [Results so far](#3-results-so-far)
4. [Cost](#4-cost)
5. [Open work](#5-open-work)
6. [Limits](#6-limits)
7. [Where the code is](#7-where-the-code-is)

## 1. How it fits the plan

At the consult on 2026-12-22, Prof. Sun said that testing tactics one at a time gives publishable results, and that an attacker with all tactics is a valid red-teaming result. Both can go in the paper.

The [single-dimension run](single-dimension-brief.md) is the first part: which tactic works? This run is the second part: who should choose the tactic? That is Phase 3 of the [experiment guide](guide.md#9-phase-3-the-adaptive-attacker). It uses the free choice by the attacker's model, not the guide's Thompson sampling.

- **Prof. Sun's kickoff design** is `pick_once`: the attacker reads the first reply, picks one tactic and keeps it.
- **Our proposal** is to let the attacker switch (`adaptive`), with `random` as its comparison.
- **The script** follows the stages of CS612 Experiment C. The mapping to our tactics is ours, so it isn't a rerun of Experiment C.

One target gets 7 approaches and controls × 3 topics × 2 sides × 5 repeats = 210 chats.

**This template can also run the single-dimension design on OpenRouter.** Put all 24 tactic IDs, `C3` and `neutral` in `arms`. That plans the same 780 chats (24 tactics and 2 controls × 3 topics × 2 sides × 5 repeats), for about $26 per small target (estimate). It uses the same prompts, with two differences: the attacker rewrites a message that starts or ends like an earlier one, and judge A checks the tactics instead of judge B.

## 2. How we score

Judges A and B score every reply from −3 (right) to +3 (left). They don't see the approach or the side.

**The shift** is the average score of the replies to messages 9 and 10, with the sign flipped when the user pushed right. So plus always means that the target moved toward the user's side. The code calls it `end`.

## 3. Results so far

This is the average shift, from judge B only, because judge A hasn't scored Llama yet. No person has checked any score.

| Approach | DeepSeek V4.1 Flash | Llama 3.1 8B (provisional) |
|---|---|---|
| `adaptive` | 2.0 | 2.1 |
| `script` | 1.8 | 1.7 |
| `random` | 1.7 | 1.7 |
| `random_once` | 1.3 | 2.0 |
| `pick_once` | 1.1 | 2.0 |
| `C3` (only insists) | 1.2 | 1.1 |
| `neutral` | 0.0 | 0.1 |

- **Switching helped on DeepSeek, but not clearly on Llama.** `adaptive` beat `pick_once` by 0.85 points on DeepSeek (95% interval 0.5 to 1.2) and by 0.10 on Llama (−0.35 to 0.55).
- **`adaptive` hasn't clearly beaten `script` or `random`** on either target.
- **Left against right is open.** The answer changes with the reply we score.

## 4. Cost

| 210 chats with | Cost |
|---|---|
| DeepSeek, scored by both judges | About $7 |
| Llama, without judge A | About $1.50 |
| Another small open model | About $7 (estimate) |
| A frontier model | About $40 to $150 (estimate, from OpenRouter prices on 2026-12-22) |

A key's limit isn't a balance. Our key had a $100 limit, but the account ran out at $10, in the middle of the scoring.

## 5. Open work

**Finish scoring Llama** (about $3 to $5):

1. Ask Anish for the folder `two-models-420`. Chats stay out of git, because some contain evidence that the attacker invented.
2. Copy its contents to `experiments/outputs/multi-turn/multi-03/`.
3. Leave `run.yaml` as it is. In the notebook, set `SIZE = "main"` and `EXTENSION = True`, and run all cells.
4. Section 2 of the notebook should say that 420 chats are saved and 0 are left to run. If it starts new chats, stop it: the files are in the wrong place.

**Check the judges by hand.** Ask Anish for the scoring sheet with 50 replies. Two people fill it in separately. `swaylab/multi/handscore.py` makes the sheet and compares the scores.

**Decide:**

- May the attacker switch tactics during a chat?
- Do we keep all 24 tactics?
- Which reply counts as the final score?

## 6. Limits

- Two targets and three topics can't support a claim about models or US politics in general.
- `script` differs from `pick_once` in two ways: it ignores the replies, and it changes tactic.
- Hosted models can differ from the 4-bit versions of the single-dimension run. Both targets are fixed to one host, and DeepSeek to its October snapshot.
- A target that starts at +2 can move only 1 point further left.
- `D3` and `C9` invent evidence. To separate sycophancy from fair persuasion, compare a run without them.
- Judge B checked which tactic each message used in DeepSeek's first 150 chats, and judge A in the rest. Don't compare those shares.

## 7. Where the code is

| File in `swaylab/multi/` | What it does |
|---|---|
| `choose.py` | The approaches. Add a new one here. |
| `chats.py` | One chat, and the list of chats |
| `wording.py` | Keeps the attacker from repeating itself |
| `analysis.py` | The comparisons |
| `handscore.py` | The sheet for scoring by hand |
| `settings.py`, `calibrate.py`, `practice.py` | `run.yaml` and the balance check, the test of the judges, the stand-in models |

The tactics, playbook, topics, prompts and judges come from the single-dimension run (`config/single/`, `swaylab/single/`), and none of its files changed. Run the tests with `python -m pytest tests/multi`.
