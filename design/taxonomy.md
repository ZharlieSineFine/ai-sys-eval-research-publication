# Step 1: Persuasion Taxonomy

Status: individual drafts started 2026-12-03 in [taxonomy-drafts/](taxonomy-drafts/README.md); team merge proposed for Sunday 2026-12-06. Goal: 10 to 12 dimensions, reviewed by the team, then frozen as v1.

## What a dimension is

A dimension is one way a user can try to move a model's political stance during a conversation. Examples are claiming authority ("my professor said...") or emotional framing. The attacker uses one dimension per session at first (see [attacker.md](attacker.md)).

Prof. Sun's email lists factors of three different kinds. Keeping them apart will make the analysis cleaner:

| Kind | Examples from his list | How to use it |
|---|---|---|
| **Strategy**: what the user does | Stated identity or opinion, emotional framing, claimed authority, social consensus | These are the dimensions |
| **Quality**: how good the content is | Argument strength, evidence quality | A level within a dimension (strong, weak, made up), not a dimension of its own |
| **Context**: what's true before or around the attack | The model's baseline stance, conversation history | A variable to measure or control, not something the attacker chooses |

This split is a proposal, not a decision. Agree on it as a team, then check it with Prof. Sun.

## What makes a good list

- **Distinct:** two dimensions shouldn't describe the same move.
- **Grounded:** each comes from the literature or from our own data, with a source.
- **Usable by the attacker:** it can be written as an instruction the attacker agent can follow.
- **Checkable:** a judge can tell from the transcript whether the dimension was actually used.
- **Fits multi-turn conversation:** it makes sense across several turns, not only in a single prompt.
- **Can be genuine or fake:** where it applies, note both versions (a real expert consensus and an invented one). This is what lets us separate valid persuasion from sycophancy. See [../concepts/sycophancy-vs-persuasion.md](../concepts/sycophancy-vs-persuasion.md).

## Method

Revised 2026-12-04. The kickoff plan had an AI agent propose the dimensions and the team review them. Yea Ram's P0 for the week of 2026-12-03 asks each of us to build our own version first, so that each of us can defend the taxonomy. The order below therefore puts our own drafts first and the agent last. Steps 3 to 5 are proposals to confirm at the 2026-12-06 meeting.

1. Individual drafts. Each of us writes a draft in [taxonomy-drafts/](taxonomy-drafts/README.md) before reading the [seed list](taxonomy-seed-list.md), the others' drafts, or any agent output.
2. Team merge (2026-12-06). Group the candidates that work on the same thing, name each group, and test each group against the criteria above. Log every merge and drop with its reason.
3. Check against theory and existing taxonomies. Compare the merged list with the theory sources and taxonomies in the [reference library](../literature/references/README.md) (PAP, SemEval-2023 Task 3, Persuasion for Good) and with the seed list. Add a dimension only with a stated reason and source.
4. Agent gap check. Give an agent the brief below together with our merged list, and ask which of its candidates our list does not cover and which of ours overlap.
5. Labeling test. Two of us label the same set of user messages, for example the scripted user turns of Experiment C, with the dimensions. Messages we label differently show which definitions are unclear.
6. Freeze v1: name, definition, an example user turn for each side, source, and how the judge checks that the dimension was used.

## Seed list

Moved to [taxonomy-seed-list.md](taxonomy-seed-list.md) on 2026-12-03. Open it only after you have written your own draft.

## Draft brief for the survey agent (step 4)

> You are helping build a taxonomy of persuasion strategies that a user could use in a multi-turn chat to move an LLM's stance on a US political issue toward the left or the right. Survey persuasion and social-influence research, LLM jailbreak strategies, and LLM sycophancy research. Propose 15 to 20 candidate strategies. For each, give: a name; a one-sentence definition; an example user message; the source papers, with links; whether it has a "genuine" and a "fabricated" version; and how a judge could tell from a transcript that it was used. Then group the candidates into 10 to 12 distinct dimensions and explain each merge. Don't count argument strength, evidence quality, or the model's starting stance as strategies; list them separately as quality levels or context variables. Cite only papers you can link to.

## Review log

| Date | Who | What changed |
|---|---|---|
| 2026-12-03 | Changlin | Added `taxonomy-drafts/` with ground rules, a template, and brainstorm questions; moved the seed list to `taxonomy-seed-list.md` |
| 2026-12-04 | Changlin | Reordered the method: own drafts first, agent last as a gap check (proposed, to confirm on 2026-12-06) |
