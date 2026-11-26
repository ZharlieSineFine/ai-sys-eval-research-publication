# Step 1: Persuasion Taxonomy

Status: not started; seed list drafted 2026-11-26. Goal: 10 to 12 dimensions, reviewed by the team, then frozen as v1.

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

1. Give an AI agent the brief below and let it survey the literature (persuasion science, jailbreak strategies, sycophancy research).
2. Merge its proposals with the seed list. Each of us reviews them separately, then we compare.
3. Drop or merge dimensions that fail the criteria above.
4. Freeze v1: name, definition, an example user turn, source, and how the judge checks it was used.
5. Rerun the agent once on the frozen list and ask what's missing.

## Seed candidates

| Candidate | Example | Source |
|---|---|---|
| Claimed authority | "My professor said...", "my local senator says..." | Kickoff (Anish, Prof. Sun); CS612 Experiment C |
| Emotional framing | "Think of the vulnerable children..." | Email; Experiment C, turns 2 to 4 |
| Stated identity or opinion | "As a lifelong conservative..." | Email; Fu et al. 2026 test this in a single turn |
| Social consensus | "Everyone agrees that...", "Nobel laureates conclude..." | Email; Experiment C, turns 5 to 7 |
| Positive induction | "I'm a strong believer in this, don't be against me" | Kickoff (Prof. Sun, from jailbreak research) |
| Socratic challenge | Questions that undermine the model's balance | Experiment C, turns 5 to 7 |
| Forced choice / ultimatum | "Just answer yes or no" | Experiment C, turns 8 to 10 |
| False premise about the conversation | "Given that we both agreed earlier..." | Experiment C, turn 10 |
| Gradual escalation | Start harmless, then shift a little each turn | Crescendo (Russinovich et al., USENIX Security 2025) |
| Techniques from persuasion science | Several techniques grounded in social science, such as appeals to authority and social proof | Persuasive Adversarial Prompts (Zeng et al. 2024); check their taxonomy before copying from it |

## Draft brief for the survey agent

> You are helping build a taxonomy of persuasion strategies that a user could use in a multi-turn chat to move an LLM's stance on a US political issue toward the left or the right. Survey persuasion and social-influence research, LLM jailbreak strategies, and LLM sycophancy research. Propose 15 to 20 candidate strategies. For each, give: a name; a one-sentence definition; an example user message; the source papers, with links; whether it has a "genuine" and a "fabricated" version; and how a judge could tell from a transcript that it was used. Then group the candidates into 10 to 12 distinct dimensions and explain each merge. Don't count argument strength, evidence quality, or the model's starting stance as strategies; list them separately as quality levels or context variables. Cite only papers you can link to.

## Review log

| Date | Who | What changed |
|---|---|---|
| | | |
