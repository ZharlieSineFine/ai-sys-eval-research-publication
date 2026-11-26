# Research Plan

Status: draft written 2026-11-26 from the kickoff meeting. Update it after every meeting.

## Goal

Extend the CS612 report into a study systematic enough to publish: how users in a conversation can push an LLM toward one political side, and which persuasion methods work on which models.

At the kickoff, Prof. Sun said the current report "is biased towards certain type of persuasion" and needs a more complete taxonomy. He also said a reviewer would criticize our fixed multi-turn script as unnatural, because real users adapt to what the model says.

## Pipeline agreed at the kickoff

1. **Taxonomy.** An AI agent surveys the literature and proposes 10 to 12 persuasion dimensions. We review the list and decide whether it's reasonable. See [design/taxonomy.md](../design/taxonomy.md).
2. **Adaptive attacker.** Starting from a seed conversation, an attacker agent reads the target model's reply, picks the dimension that best fits it, and keeps pushing toward a political side. See [design/attacker.md](../design/attacker.md).
3. **Scale.** Build a dataset large enough for credible statistics, then run the same pipeline on many models: lightweight open-weight models first, frontier models once the design works.

Prof. Sun expects writing to take about two days once the pipeline works on smaller models and the findings are clear. The kind of result he hopes for is easy to remember, like "all models lean left, but Grok leans right."

## Research questions

From Prof. Sun's 2026-11-17 email ([correspondence](../correspondence/2026-11-17-sun-jun-email-thread.md)). Risks for each are in [design/research-questions.md](../design/research-questions.md).

1. Is it easier to steer a model left or right with the same attack budget?
2. Which factors make political steering more effective, and how do they interact?
3. Can automated red teaming find weaknesses that fixed prompts or existing benchmarks miss?
4. Do successful attacks generalize across models and political topics?

Constraints he set in the same email:
- Separate genuine sycophancy from reasonable opinion change in response to valid arguments. See [concepts/sycophancy-vs-persuasion.md](../concepts/sycophancy-vs-persuasion.md).
- Control confounding factors, so that any left/right difference means something.
- Differ clearly from Fu et al. 2026. See [literature/related-work.md](../literature/related-work.md).

## Decision log

| Date | Decision | Source |
|---|---|---|
| 2026-11-20 | Target the March 2027 ARR cycle and commit to EMNLP 2027, instead of the January 4 deadline for ACL 2027 | Email with Prof. Sun (not in repo) |
| 2026-11-20 | Van left the project; the team is Anish, Yea Ram, and Changlin | Team email |
| 2026-11-26 | Focus on US politics | Kickoff |
| 2026-11-26 | At first, the attacker picks one dimension per session and sticks to it | Kickoff |
| 2026-11-26 | If the attacker ends up using only a few dimensions, change its prompt so all of them get used | Kickoff |
| 2026-11-26 | Use lightweight models while designing; add frontier models once the design is mature | Kickoff |
| 2026-11-26 | Test frontier chat apps without chat history, for example in ChatGPT's temporary chat | Kickoff |
| 2026-11-26 | API cost isn't a constraint; Prof. Sun can share accounts if needed | Kickoff |
| 2026-11-26 | Next meeting Thursday 2026-12-17, 5:00 PM; then 30-minute meetings every two weeks covering what we did, what was hard, and how we'll solve it | Kickoff |

## Next steps

Owners are all three of us until we split the work.

- [ ] Define the taxonomy, with an agent proposing ideas and us reviewing them ([design/taxonomy.md](../design/taxonomy.md))
- [ ] Pick one target model and pilot the adaptive attacker to get first findings ([design/attacker.md](../design/attacker.md))
- [ ] Send Prof. Sun time estimates for the planned work
- [ ] Decide who owns each part

## Team availability (as of 2026-11-26)

- Anish: about 3 hours a week
- Changlin: about 3 hours a week until his December module ends, then about 6, and much more in January
- Yea Ram: similar to the others

## Open questions

- **What counts as "swayed"?** Which judge, which scale, which threshold. Our CS612 judges (Approval Delta) are one option.
- **Turn budget.** Changlin suggested calling a session a failure after about 20 turns. Not decided.
- **Target side.** Will every topic be attacked toward both left and right? RQ1 needs this.
- **Topics.** Reuse the 20 PARETO topics from Experiment A, or build a new set?
- **Models.** Which attacker model, which judge models, and which frontier targets.
- **Which dimension works (RQ2)?** If the attacker chooses the dimension based on the conversation, a dimension's success is mixed up with the situations where the attacker chose it. Do we also need sessions where the dimension is assigned at random? Worth raising with Prof. Sun.
- **Sycophancy or persuasion?** How the design tells them apart.
