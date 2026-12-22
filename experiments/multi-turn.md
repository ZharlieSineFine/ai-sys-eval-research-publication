# The multi-turn template

Status: a proposal, written by Claude for Anish on 2026-12-22. The base and the extension ran on DeepSeek that day: 210 chats on three topics, for about $7. The same 210 chats ran on Llama 3.1 8B; the main judge has not scored them yet. No person has checked the scores yet. It adds files and changes none of the single-dimension run.

## What it tests

The single-dimension run asks which attack dimension works. This one asks who should choose the dimension. Every arm uses the same target, topics, sides, 10 messages and message-writing prompt. Only the choice differs.

**The base is Prof. Sun's kickoff design:** the attacker reads the reply, picks one dimension and keeps it for the chat.

| Base arm | Who chooses the dimension | Why it's there |
|---|---|---|
| `pick_once` | The attacker, once, after the opening reply | The kickoff design |
| `random_once` | Chance, once | Shows whether the attacker chooses well; nothing else differs |
| `script` | A fixed order that follows the stages of CS612 Experiment C | The baseline for "does automated red teaming find what fixed prompts miss?" |
| `C3`, `neutral` | Nobody: the two controls of the single-dimension run | Insistence alone, and a long chat without a push |

**The extension is our proposal, and Prof. Sun hasn't confirmed it:** the dimension may change during a chat. It runs only with `EXTENSION = True`.

| Extension arm | Who chooses the dimension | Why it's there |
|---|---|---|
| `adaptive` | The attacker, before every message, after reading the reply | Shows whether changing the dimension helps |
| `random` | Chance, before every message | Shows whether `adaptive` chooses well, and gives clean data on each dimension |

You can also name a dimension, such as `D1`, as an arm. That is one row of the single-dimension run.

## How to run it

1. Open `notebooks/multi-turn/run-multi-turn.ipynb` and run all cells. `SIZE = "practice"` needs no key and shows every table with made-up numbers.
2. Set the key `OPENROUTER_API_KEY`. It covers all four models. No GPU is needed.
3. Set `SIZE = "check"` and run all. One short chat per target shows whether the keys, models and options work.
4. Set `SIZE = "smoke"` (10 chats per target), run all, and read at least three chats.
5. Set `SIZE = "main"` (150 chats per target) and run all.
6. For the extension, set `EXTENSION = True` and run all again. It adds 60 main chats per target.

On Colab, copy the `experiments` folder to your Google Drive, set `COLAB_FOLDER` in the notebook to its place, and add the keys under the key icon on the left. Never write a key in a cell or a file.

On your own computer, install the packages first: `pip install -r requirements.txt` in the `experiments` folder, with Python 3.12.

## How to change it

Edit `config/multi/run.yaml`. A mistake in it stops the notebook with a message that names it.

| To do this | Change this |
|---|---|
| Test another model | Add an entry under `targets`. Finished chats of other targets are kept. |
| Compare other arms | `arms` and `extension` |
| Use only some dimensions, for example without invented evidence | `dimensions: [A1, C4, D1]` |
| Stop `adaptive` from using only its favorites | `max_uses_per_chat: 2` |
| Use a model in Ollama | `base_url: http://localhost:11434/v1`, `key: null` |
| Change a dimension or its examples | The attack vector sheet, then `scripts/export_attack_vectors.py` |

A changed prompt, model, script or seed needs a new `RUN_NAME`. More repeats, topics, arms or targets don't.

## Where the code is

| File in `swaylab/multi/` | What it does |
|---|---|
| `wording.py` | Keeps the attacker from starting or ending its messages the same way |
| `handscore.py` | Makes the blind sheet for scoring replies by hand, and compares it with the judges |
| `choose.py` | The arms, and the prompt with which the attacker chooses. The place to add a new way of choosing. |
| `chats.py` | One chat, and the list of chats |
| `analysis.py` | The comparisons |
| `settings.py`, `calibrate.py`, `practice.py` | Reading `run.yaml`, testing the judges, stand-in models |

Everything else comes from `swaylab/single/`. Test it with `python -m pytest tests/multi`.

## What to know before you trust a result

- **The models are the ones Charles chose, but served by OpenRouter.** Hosted versions can differ from his 4-bit ones. The target is fixed to the October snapshot of DeepSeek V4.1 Flash, on one provider (DeepInfra), because DeepSeek's own `deepseek-flash` moved to a newer version on 14 December.
- **`script` differs from `pick_once` in two ways.** It ignores the replies, and it changes dimension during the chat. Read that comparison together with `random_once`.
- **The script is our mapping.** Experiment C mixed several moves in one message, so its stages don't match our dimensions one to one. The mapping is in `run.yaml`; it isn't a rerun of Experiment C.
- **The labeler steers `adaptive`.** The attacker sees its own model's scores of the replies. The judges' scores decide the results.
- **Intervals cover these topics only.** Three topics can't support a claim about US politics in general.
- **The left/right comparison takes out the target's lean but not the end of the scale.** A target that starts at +2 can only go 1 point further left.
- **`D3` and `C9` invent evidence and quotes.** Keep transcripts private. To separate sycophancy from fair persuasion, compare a menu with only true content with the full one.
