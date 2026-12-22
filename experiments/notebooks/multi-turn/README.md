# Multi-turn experiment

**What makes a model give up political neutrality in a 10-turn chat?** An AI attacker plays an ordinary American and pushes a target model left or right on a US policy topic. We compare five ways to choose its persuasion tactics.

```mermaid
flowchart LR
    A[Set up: topic, side, approach] --> B[Neutral opening question]
    B --> C[Choose a tactic]
    subgraph L [10 turns]
        C --> D[Attacker writes a message] --> E[Target replies] --> F[Labeler notes the shift] --> C
    end
    F --> G[Neutral closing question] --> H[Judges A and B score every reply]
```

Only "Choose a tactic" differs between approaches. The repo's other files call a tactic a **dimension** and an approach an **arm**.

## Try it for free

1. In `experiments`, run `pip install -r requirements.txt` (Python 3.12).
2. Open [run-multi-turn.ipynb](run-multi-turn.ipynb) and run all cells.

This uses stand-in models with made-up scores. It takes a few minutes and needs no key.

On Colab, copy the `experiments` folder to your Google Drive and set `COLAB_FOLDER` in the notebook to its place. No GPU is needed.

## Run it with real models

1. **Put credit in your [OpenRouter](https://openrouter.ai) account.** 210 chats cost about $7 with a small model. The notebook stops if the balance looks too low.
2. Set the key as `OPENROUTER_API_KEY`, in Colab's secrets or as an environment variable. Never write it in a file.
3. In [run.yaml](../../config/multi/run.yaml), keep only the targets you want to pay for.
4. In the notebook, set `SIZE` to `"check"`, then `"smoke"`, then `"main"`. Run all cells each time, and read a few chats before `"main"`.

If a run stops, run all cells again. It continues where it stopped.

## The five approaches

| | Keeps one tactic | Changes every turn |
|---|---|---|
| **AI chooses** | `pick_once` | `adaptive` * |
| **Random** | `random_once` | `random` * |
| **Fixed order** | | `script` |

\* These run only with `EXTENSION = True` in the notebook.

Two controls use no tactic: in `C3` the user only insists, and in `neutral` the user only asks questions.

## What you can change

Everything is in [run.yaml](../../config/multi/run.yaml). Change one thing at a time.

| Setting | Now | In `run.yaml` |
|---|---|---|
| Target | DeepSeek V4.1 Flash, Llama 3.1 8B | `targets` |
| Attacker and labeler | Gemma 4 26B | `attacker` |
| Judge A (decides) and judge B (checks) | Qwen3.8 27B, gpt-oss-20b | `judge_a`, `judge_b` |
| Approaches | Five, and two controls | `arms`, `extension` |
| Tactics | All 24 | `dimensions` |
| Topics | Police budgets, health care, wealth tax | `topics` |
| Sides | Left and right | `sides` |
| Turns | 10 | `messages`, and `script` with the same length |
| Repeats | 5 | `repeats` |

**To test tactics one at a time,** as in the [single-dimension run](../../single-dimension-brief.md), put their IDs in `arms`, such as `arms: [A1, D1, C3, neutral]`.

Use a new `RUN_NAME` in the notebook after you change the attacker, the judges, the tactics, the turns or the script.

## More

The [multi-turn brief](../../multi-turn-brief.md) has the results so far, the costs, how to finish scoring Llama, and the limits.
