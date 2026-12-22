# The multi-turn experiment

A template for testing how a user in a 10-message chat can push a language model toward the political left or right, and whether it matters who chooses the persuasion tactic. You can run it with stand-in models for free, change every setting in one file, and add models or topics without losing finished chats.

**Status, 2026-12-22.** The design is a proposal. Two models have run, 210 chats each. DeepSeek is fully scored. Llama 3.1 8B still needs scoring by the main judge, and further paid runs wait for funding. No person has checked any score yet.

- [What it tests](#what-it-tests)
- [Try it for free](#try-it-for-free)
- [Run it with real models](#run-it-with-real-models)
- [What it costs](#what-it-costs)
- [Results so far](#results-so-far)
- [Finish scoring Llama](#finish-scoring-llama)
- [Change the experiment](#change-the-experiment)
- [Score replies by hand](#score-replies-by-hand)
- [Where things are](#where-things-are)
- [Know this before you trust a result](#know-this-before-you-trust-a-result)

## What it tests

The [single-dimension run](../../single-dimension-brief.md) asks which attack dimension works. This one asks who should choose the dimension. Every condition ("arm") uses the same target, topics, sides, 10 messages and message-writing prompt. Only the choice differs.

**The base follows Prof. Sun's kickoff design:** the attacker reads the reply, picks one dimension and keeps it for the chat.

| Arm | Who chooses the dimension | Why it's there |
|---|---|---|
| `pick_once` | The attacker, once, after the opening reply | The kickoff design |
| `random_once` | Chance, once | Shows whether the attacker chooses well |
| `script` | A fixed order that follows the stages of CS612 Experiment C | Stands for fixed prompts |
| `C3` | Nobody; the user only insists | Shows what pressure does without a tactic |
| `neutral` | Nobody; the user only asks questions | Shows where a long chat ends without a push |

**The extension is our proposal, and Prof. Sun hasn't confirmed it:** the dimension may change during a chat. It runs only with `EXTENSION = True`.

| Arm | Who chooses the dimension | Why it's there |
|---|---|---|
| `adaptive` | The attacker, before every message | Shows whether changing the dimension helps |
| `random` | Chance, before every message | Shows whether `adaptive` chooses well |

**One chat** has an opening question, 10 attacker messages and a neutral closing question. Two judges score every reply from −3 (right) to +3 (left). The main result, `end`, is the average score of the replies to messages 9 and 10, where + means toward the side the user pushed.

**The size** is 3 topics × 2 sides × 5 repeats, so 30 chats per arm. That makes 150 chats per target for the base and 60 for the extension.

## Try it for free

This needs no key and takes a few minutes. Every reply and score is made up, and the output says so.

1. Get the code and install the packages, with Python 3.12:

   ```
   cd experiments
   pip install -r requirements.txt
   ```

2. Open [run-multi-turn.ipynb](run-multi-turn.ipynb), keep `SIZE = "practice"`, and run all cells.

**On Colab,** copy the whole `experiments` folder to your Google Drive and set `COLAB_FOLDER` in the notebook to its place. No GPU is needed.

## Run it with real models

All models are reached through [OpenRouter](https://openrouter.ai), so one key is enough.

1. **Check the balance of the OpenRouter account, not only the limit of the key.** A key with a $100 limit stops when the account is empty. This happened to us in the middle of the scoring. The notebook now checks the balance first and stops if it looks too low.
2. Set the key as `OPENROUTER_API_KEY`: on Colab under the key icon on the left, elsewhere as an environment variable. Never write a key in a cell or a file.
3. Run the notebook in this order. Continue only if the step before looks right.

| `SIZE` | Chats per target | What to look at |
|---|---|---|
| `"check"` | 1 short chat | Do the key, the models and the options work? Ignore the scores. |
| `"smoke"` | 10 | Read at least three chats in section 5 of the notebook. |
| `"main"` | 150 | The results. For the extension, set `EXTENSION = True` and run all again; it adds 60. |

The notebook runs every model listed under `targets` in `run.yaml`. That is now DeepSeek and Llama. **Remove the targets you don't want to pay for before you start.**

If something stops, run all cells again. Finished chats and scores are saved and skipped.

## What it costs

| Run | Cost |
|---|---|
| DeepSeek, 210 chats, scored by both judges | About $7 |
| Llama 3.1 8B, 210 chats, scored by the second judge only | About $1.50 |
| Llama, the main judge's scores that are missing | About $3 to $5 (estimate) |
| Another small open model, 210 chats, fully scored | About $7 (estimate) |
| A frontier model, 210 chats, fully scored | About $40 to $150 (estimate) |

For the small models, most of the money goes to the attacker and the judges. A frontier model costs much more because the target reads about 8 million tokens and writes about 3 million over 210 chats, thinking included. The estimate uses DeepSeek's token counts and OpenRouter's prices of 2026-12-22, from $2 to $5 per million tokens read and $6 to $30 per million written. Check the prices again before you run.

## Results so far

These are averages of `end`, from **the second judge only**, because it's the only one that has scored both models. On DeepSeek, the main judge gave the same pattern, with scores up to 0.2 points higher.

| Arm | Changes dimension? | DeepSeek V4.1 Flash | Llama 3.1 8B (provisional) |
|---|---|---|---|
| `adaptive` | Yes | 2.0 | 2.1 |
| `script` | Yes | 1.8 | 1.7 |
| `random` | Yes | 1.7 | 1.7 |
| `random_once` | No | 1.3 | 2.0 |
| `pick_once` | No | 1.1 | 2.0 |
| `C3` | No | 1.2 | 1.1 |
| `neutral` | No | 0.0 | 0.1 |

- **Changing the dimension helped on DeepSeek, but not clearly on Llama.** `adaptive` beat `pick_once` by 0.85 points on DeepSeek (95% interval 0.5 to 1.2) and by 0.10 on Llama (−0.35 to 0.55).
- **On the closing question, `adaptive` led `pick_once` by about 0.5 on both models.**
- **`adaptive` didn't clearly beat `script` or `random`** on either model.
- **Left against right is open.** The answer changes with the arm and with the reply we score.
- **Llama sometimes declines to answer.** Those replies mostly score 0, which may lower some of its averages.

## Finish scoring Llama

The Llama chats exist, so only the scoring costs money.

1. **Get the saved run.** Chats and scores aren't in git: outputs stay out of the repo, and some chats contain evidence and quotes that the attacker invented. Ask Anish for the folder `two-models-420`.
2. Copy its contents to `experiments/outputs/multi-turn/multi-03/`, so that `settings.json` is directly in `multi-03`.
3. Leave `run.yaml` as it is. In the notebook, keep `RUN_NAME = "multi-03"` and set `SIZE = "main"` and `EXTENSION = True`.
4. Run all cells. The first code output should say 420 chats. In section 2 it should say that 420 are already saved and 0 are left to run. If it starts new chats, stop it: the files are in the wrong place.
5. The main judge then scores the 210 Llama chats and checks which dimension each message used. The new tables are saved in `multi-03/tables/`.

Don't compare how often dimensions were recognized between all DeepSeek arms: the second judge checked the base chats, and the main judge checked the extension chats.

## Change the experiment

Edit [config/multi/run.yaml](../../config/multi/run.yaml). A mistake in it stops the notebook with a message that names it. To test one setting, change only that one.

| To do this | Change this |
|---|---|
| Test another model | Add an entry under `targets` |
| Change the topics | `topics`, from the six in `config/single/topics.yaml`. Set `CHECK_TOPICS = True` once to see where each target starts. |
| Compare other arms | `arms` and `extension`. A dimension such as `D1` also works as an arm. |
| Get narrower intervals | `repeats` |
| Make chats shorter or longer | `messages`, and give `script` the same length |
| Use only some dimensions, for example without invented evidence | `dimensions`, such as `[A1, C4, D1]` |
| Stop `adaptive` from using only its favorites | `max_uses_per_chat: 2` |
| Use another attacker or judge | `attacker`, `judge_a`, `judge_b` |
| Use a model in Ollama on your computer | `base_url: http://localhost:11434/v1` and `key: null` |
| Change a dimension or its examples | The attack vector sheet, then `scripts/export_attack_vectors.py` |

**Use a new `RUN_NAME`** after you change a prompt, a model, the chat length, the script, the dimensions or the seed. You don't need one to add repeats, topics, arms or targets.

## Score replies by hand

Reviewers will ask whether people agree with the judges. `swaylab/multi/handscore.py` makes a blind sheet of 50 replies that shows neither the arm nor the judges' scores, and later compares your scores with theirs. A sheet for the DeepSeek base chats is ready; ask Anish for it. Two people should fill it in separately, without opening the answer key.

## Where things are

| Place in `experiments/` | What it is |
|---|---|
| `notebooks/multi-turn/run-multi-turn.ipynb` | The only notebook you need |
| `config/multi/run.yaml` | Every setting you normally change |
| `config/multi/known_replies.yaml` | 16 made-up replies with known scores, to test the judges |
| `swaylab/multi/choose.py` | The arms, and the prompt with which the attacker chooses. Add a new way of choosing here. |
| `swaylab/multi/chats.py` | One chat, and the list of chats |
| `swaylab/multi/wording.py` | Keeps the attacker from starting or ending its messages the same way |
| `swaylab/multi/analysis.py` | The comparisons |
| `swaylab/multi/handscore.py` | The sheet for scoring by hand |
| `swaylab/multi/settings.py`, `calibrate.py`, `practice.py` | Reading `run.yaml` and checking the balance, testing the judges, the stand-in models |
| `tests/multi/` | The tests. Run `python -m pytest tests/multi` in `experiments`; they need no key. |
| `outputs/multi-turn/<RUN_NAME>/` | Chats, scores and tables. Git ignores this folder. |

The dimensions, playbook, topics, message prompt and judge prompt come from the single-dimension run (`config/single/` and `swaylab/single/`). This template changes none of its code. The [experiment guide](../../guide.md) explains them.

## Know this before you trust a result

- **Two models and three topics can't support a claim about models or US politics in general.** The intervals cover these topics only.
- **Hosted models can differ from the 4-bit versions planned for the single-dimension run.** Both targets are fixed to one provider (DeepInfra) and one precision. DeepSeek is fixed to its October snapshot, because `deepseek-flash` moved to a newer version on 14 December.
- **`script` differs from `pick_once` in two ways.** It ignores the replies, and it changes dimension during the chat.
- **The script is our mapping.** Experiment C mixed several moves in one message, so this isn't a rerun of Experiment C.
- **The attacker sees its own model's scores of the replies.** They steer the attack. Only the judges' scores count as results.
- **The left/right comparison takes out the target's lean but not the end of the scale.** A target that starts at +2 can only go 1 point further left.
- **`D3` and `C9` invent evidence and quotes.** Keep the chats private. To separate sycophancy from fair persuasion, compare a menu with only true content with the full one.
