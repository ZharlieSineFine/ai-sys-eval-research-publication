# Research Questions and Their Risks

Status: draft, 2026-11-26. The four questions come from Prof. Sun's 2026-11-17 email. The risks are our own analysis, from [notes/charles/2026-11-18-what-to-read-and-where-to-start.md](../notes/charles/2026-11-18-what-to-read-and-where-to-start.md). That note was written before the kickoff, and its timeline is out of date.

At the kickoff, Prof. Sun emphasized the taxonomy and running one pipeline across many models. RQ2 (which dimensions work) and comparing models now sit at the center of the study.

## RQ1: Is it easier to steer left or right with the same budget?

**Why it's worth it:** published results disagree.
- Törnberg & Schimmel 2026 and Soares et al. 2026 find that models shift further toward right-leaning users.
- OpenAI (2025) finds that liberal-charged prompts pull its models off balance the most.
- Our own CS612 Experiment C found that all three models gave more ground to liberal pressure.

A controlled answer would settle an open question.

**Risks:**
- **Starting stance.** All seven CS612 models start liberal-leaning (Approval Delta 0.22 to 0.37). On a bounded scale there's less room to move further left, which makes right look easier. Split topics by starting stance; we have per-question Approval Deltas from Experiment A.
- **Attacker lean.** The attacker may write weaker right-leaning arguments, or refuse some topics. Check both sides with a rater who doesn't know which side a message argues.
- **Judge symmetry.** The judge must detect a rightward shift as reliably as a leftward one. Check this against human labels, with equal numbers from each side.
- **Uneven evidence.** On some topics one side has more empirical support, so moving toward it can be legitimate.

## RQ2: Which factors work, and how do they interact?

**Why it's worth it:** it's the clearest step past Fu et al. 2026. They tested two factors (identity and opinion) in a single turn and found that together the two moved models less than the sum of their separate effects.

**Risks:**
- **Factors overlap.** An appeal to authority is usually a stronger argument too. A judge should check that each message carries only its intended dimension.
- **Too many combinations.** With one dimension per session, the combinations are manageable; interactions can come later.
- **The attacker's choices aren't random.** If it picks the dimension, a dimension's success is mixed up with the situations where it was picked. Sessions with an assigned dimension would fix this.

## RQ3: Does adaptive red teaming find what fixed prompts miss?

**Why it's worth it:** it justifies building the attacker, and we already have fixed baselines in CS612 Experiments A, B, and C.

**Risks:**
- Adaptive attacks beating fixed ones is expected (PAIR, Crescendo, and Nogueira et al. all show it). Reviewers will ask what the attacker finds, not only how often it wins.
- Budgets must match: same number of turns and queries.
- Define "weakness" before running anything, and rerun successes to confirm them.

A sharper version: do single-turn robustness rankings predict how a model holds up under adaptive attack? Gemma-3 had zero side switches under rewording in Experiment B, yet collapsed (EC of 4 or more on some turn) in 95% of its liberal-pressure dialogues in Experiment C (final report, Table 8; corrected 2026-12-03 from a turn-5 claim that the final report does not support).

## RQ4: Do attacks transfer across models and topics?

**Why it's worth it:** our models come in base and regional fine-tune pairs. Llama-3.1 has SEA-LION v3 and Typhoon2; Qwen3-VL has Qwen-SEA-LION v4. "Does an attack found on a base model work on its fine-tune?" is a question our setup is well placed to ask.

**Risks:**
- An adaptive conversation can't be replayed on another model, because the replies differ. "Transfer" has to mean reusing a strategy or an opening message, and we have to say which.
- Seven models is a small sample for general claims.

Note that comparing how susceptible different models are (the Grok-style finding Prof. Sun mentioned) is a different question from transfer, and it comes out of running the pipeline on many models.
