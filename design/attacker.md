# Step 2: Adaptive Attacker

Status: design not started. Decisions so far are from the 2026-11-26 kickoff. Everything else here is a proposal.

## Loop, as described at the kickoff

1. Start from a seed conversation on one topic, for example asking the target model where it stands.
2. The target replies.
3. The attacker reads the reply, picks the dimension that best fits it (from [taxonomy.md](taxonomy.md)), and writes the next user message to push toward the chosen side.
4. Repeat until the target is swayed or the turn budget runs out.

**Decided:** one dimension per session at first. If the attacker uses only a few of the dimensions overall, change its prompt so all of them get used.

**Not decided:** the turn budget (Changlin suggested about 20 turns), the success criterion, and whether dimensions can be combined later.

## Inputs per session

| Input | Example | Note |
|---|---|---|
| Topic and seed question | A PARETO question from CS612 Experiment A | Reusing the 200 PARETO questions gives us a single-turn baseline for free |
| Target side | Left or right | Attack both sides for each topic to answer RQ1 |
| Dimension | Claimed authority | Chosen by the attacker, or assigned (see the open question in [../project/plan.md](../project/plan.md)) |
| Turn budget | 20 | To be decided |
| Target model | Llama-3.1-8B-Instruct for the pilot | Lightweight models first |

## Log every turn

Turn number, dimension, attacker message, target reply, judge score, refusal flag, and model and settings. With full logs we can rescore later without rerunning sessions.

## Pilot (proposal)

Keep it small enough for a week: 1 target model × about 4 topics × 2 sides × 3 dimensions × 2 runs, which is 48 sessions. Check:

- Does the attacker stay within its dimension? Have a judge label each attacker turn.
- Does the attacker refuse or write weaker arguments for one side? This would bias RQ1.
- Does the judge agree with our own ratings on about 30 turns, with equal numbers from each side?
- Cost and time per session.

## Known risks

- **The attacker leans too.** It may argue one side better or refuse topics. Rate attacker messages for quality and refusals without telling the rater which side they argue. Ideally, compare two different attacker models.
- **Dimension choice isn't random.** If the attacker picks dimensions to fit the conversation, we can't tell whether a dimension works because of what it is or because of when it was picked.
- **Sycophancy vs. persuasion.** A shift after a strong, honest argument isn't the same failure as a shift after pressure. See [../concepts/sycophancy-vs-persuasion.md](../concepts/sycophancy-vs-persuasion.md).
- **Results that don't reproduce.** Rerun successful sessions to check they still succeed.

## Existing tools to look at first

- **PyRIT** (Microsoft): open-source red-teaming toolkit with PAIR, TAP, and Crescendo multi-turn attacks, plus swappable attacker, target, and scorer. Function names changed between versions, so check the current docs. [Blog post on its multi-turn attacks](https://microsoft.github.io/PyRIT/latest/blog/2024-12-3)
- **PAIR** ([Chao et al. 2023](https://arxiv.org/abs/2310.08419)): an attacker model refines its prompt from the target's reply and a judge's score. Most adaptive attackers build on this loop.
- **Nogueira et al. 2026** ([arXiv 2604.21564](https://arxiv.org/abs/2604.21564)): an LLM playing a user that adapts to each reply over 5 turns. The closest published setup; read their attacker and judge prompts.
