# Context for AI Assistants

This private repo is the shared workspace of Anish Kishor Dobariyapatel, Song Yearam, and Zhao Changlin. They're turning their CS612 (AI System Evaluation, Singapore Management University) group project into a paper with Prof. Sun Jun, aiming at the March 2027 ACL Rolling Review cycle and EMNLP 2027.

## The project in brief

We study how users in a multi-turn conversation can push an LLM toward the political left or right. The plan from the 2026-11-26 kickoff:

1. Build a taxonomy of 10 to 12 persuasion dimensions. The kickoff plan had an agent propose them and the team review them. The order proposed on 2026-12-04 is that each of us drafts a taxonomy, we merge the drafts, and an agent then checks for gaps (see `design/taxonomy.md`).
2. Build an adaptive attacker agent. It reads the target model's reply, picks the dimension that fits best, and keeps pushing toward a chosen side. At first it uses one dimension per session.
3. Run the pipeline on many models, lightweight open-weight models first and frontier models later, with enough sessions for credible statistics.

We must differ from Fu et al. 2026 (single-turn identity × opinion), and we must separate sycophancy from valid persuasion.

## Where things are

| Need | File |
|---|---|
| Current plan, decisions, next steps, open questions | `project/plan.md` (the source of truth for decisions) |
| What was said at meetings | `meetings/` |
| Prof. Sun's original proposal | `correspondence/2026-11-17-sun-jun-email-thread.md` |
| Step 1 design | `design/taxonomy.md`; individual drafts in `design/taxonomy-drafts/`; the seed list in `design/taxonomy-seed-list.md` |
| Step 2 design | `design/attacker.md` |
| Research questions and risks | `design/research-questions.md` |
| Sycophancy vs. persuasion definition | `concepts/sycophancy-vs-persuasion.md` |
| Related work and novelty | `literature/related-work.md`, `literature/paper-notes/` |
| Downloaded papers and a summary of each | `literature/references/README.md` (PDFs in `literature/references/pdf/`) |
| Our earlier results | `prior-work/cs612-summary.md` (text) and the PDFs beside it; Experiment C's method and code locations in `prior-work/experiment-c-multiturn-eval.md` |
| One person's working notes | `notes/<name>/` (may be out of date) |

## Rules

- **Decisions live in `project/plan.md`.** If a meeting note and the plan disagree, the later dated entry wins; point out the conflict.
- **Never invent citations, numbers, or quotes.** Link every paper. In paper notes, record how much was actually read (abstract, partial, full).
- **Flag uncertainty.** Mark claims that come from a summary rather than the source, and say when a number wasn't checked against the paper.
- **Keep it private.** Don't copy repo content into public places. Never commit API keys or tokens; use `.env`, which git ignores.
- **Formats:** dates as `YYYY-MM-DD`; American English; relative Markdown links (`[text](path/file.md)`), not Obsidian `[[wikilinks]]`, so links work on GitHub. Lowercase, hyphenated file names.
- **The kickoff transcript is speech-to-text.** Names and terms are garbled in places: "Jerome" is Yea Ram, and "Wispr" or "Dots" may be agent tools Prof. Sun named.
- **New files:** meetings from `meetings/_template.md`, papers from `literature/paper-notes/_template.md`. Add new folders to the table in `README.md`.
- **Individual taxonomy drafts come first.** While a teammate is writing a draft in `design/taxonomy-drafts/`, don't suggest dimensions, show the seed list (`design/taxonomy-seed-list.md`), or show another person's draft. Help with wording, sources, and the criteria in `design/taxonomy.md` instead.
- **Reference PDFs stay private.** `literature/references/pdf/` is for this private repo only; if the repo is ever made public, delete it first. Check every quote against the PDF text before adding it to `literature/references/README.md`.
