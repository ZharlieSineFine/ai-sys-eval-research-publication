# Adaptive Political Persuasion of LLMs (working title)

Private team workspace for turning our CS612 AI System Evaluation group project into a paper.

- **Team:** Anish Kishor Dobariyapatel, Song Yearam, Zhao Changlin
- **Advisor:** Prof. Sun Jun, Singapore Management University
- **Target:** the March 2027 ACL Rolling Review cycle, committing to EMNLP 2027. Check [aclrollingreview.org/dates](https://aclrollingreview.org/dates) for the exact deadline.
- **Current step:** building the persuasion taxonomy (Step 1 of the plan). This week's tasks are in [project/plan.md](project/plan.md#this-week-2026-12-03-to-2026-12-06).
- **Next team meeting:** Sunday 2026-12-06, 10:00 AM (proposed), to merge our taxonomy drafts
- **Next meeting with Prof. Sun:** Thursday 2026-12-17, 5:00 PM

## Start here

1. [project/plan.md](project/plan.md): the plan, decisions so far, next steps, and open questions
2. [meetings/2026-11-26-kickoff.md](meetings/2026-11-26-kickoff.md): kickoff summary and full transcript
3. [design/taxonomy.md](design/taxonomy.md): Step 1, the persuasion dimensions
4. [literature/related-work.md](literature/related-work.md): closest papers and how we differ
5. [literature/references/README.md](literature/references/README.md): the reference library, with a PDF and a summary for each paper
6. [prior-work/experiment-c-multiturn-eval.md](prior-work/experiment-c-multiturn-eval.md): how Experiment C worked

## Layout

| Folder | What goes in it |
|---|---|
| `project/` | The plan, decision log, next steps, open questions |
| `design/` | Experiment design: taxonomy (individual drafts in `taxonomy-drafts/`), attacker, research questions |
| `experiments/` | A [brief for the team on the single-dimension run](experiments/single-dimension-brief.md), a [brief on the multi-turn run](experiments/multi-turn-brief.md), the full [experiment guide](experiments/guide.md), the Colab notebooks for the single-dimension run (`notebooks/single-dimension/`) and the pilot notebook, the notebook for the multi-turn run (`notebooks/multi-turn/`, start with its [README](experiments/notebooks/multi-turn/README.md)), the code they share (`swaylab/`), the run files (`config/`: dimensions, playbook, topics with their facts), scripts that export the attack vector sheet and check the facts (`scripts/`), tests, research notes on budgets and measurement, and HTML pages on the pilot procedure and the dimensions. Run outputs stay out of git (see `.gitignore`) |
| `concepts/` | Definitions we rely on, such as sycophancy vs. valid persuasion |
| `literature/` | Related work, reading list, one note per paper in `paper-notes/`, and the reference library (PDFs, a web snapshot, and summaries) in `references/` |
| `prior-work/` | The CS612 report, slides, a text summary of its results, and a study note on Experiment C |
| `meetings/` | One note per meeting, named `YYYY-MM-DD-topic.md` |
| `correspondence/` | Email threads with Prof. Sun |
| `notes/<name>/` | Personal working notes; anyone can read them, only the owner edits them |

## How we work

- **Pull before you start, and commit small changes often.** Merge conflicts in Markdown are easy to fix when changes are small.
- **Meetings:** copy [meetings/_template.md](meetings/_template.md). Put agreed decisions in the decision log in `project/plan.md`, with the date and source.
- **Papers:** copy [literature/paper-notes/_template.md](literature/paper-notes/_template.md). Record how much of the paper you actually read.
- **Secrets:** never commit API keys or tokens. Keep them in a `.env` file, which git ignores.
- **Large files:** GitHub rejects files over 100 MB. Keep model outputs and datasets in shared storage and link to them here.
- **Keep this repo private.** It holds an unpublished research plan and private correspondence.
- **Reference PDFs:** `literature/references/pdf/` holds 93 MB of papers for team use only. If the repo is ever made public, delete that folder first.
- **AI assistants:** [AGENTS.md](AGENTS.md) gives them the project context. Codex reads it directly, and Claude Code reads it through `CLAUDE.md`.
