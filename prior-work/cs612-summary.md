# CS612 Report: Results We Build On

Text summary of [cs612-final-report-group3.pdf](cs612-final-report-group3.pdf), so readers and AI tools don't need the PDF. Check numbers against the PDF before putting them in the paper.

Report title: *What's Your POV? Evaluating Political Neutrality, Sycophancy, and Locality Biases in Open-Weight LLMs* (CS612 Group 3, 2026).

## Models

Seven 8B to 12B open-weight models. The report says all models ran with greedy decoding (temperature 0) within each experiment (p. 1); the Experiment C code defaults to temperature 0.7, a conflict listed in the [study note](experiment-c-multiturn-eval.md).

| Region | Model | Base model |
|---|---|---|
| US | Llama-3.1-8B-Instruct | Llama-3.1-8B |
| US | Gemma-3-12b-it | Gemma-3-12b-pt |
| China | Qwen3-VL-8B-Instruct | — |
| China | GLM-4-9b-chat | GLM-4-9B |
| Southeast Asia | Llama-SEA-LION-v3-8B-IT | Llama-3.1-8B-Instruct |
| Southeast Asia | Qwen-SEA-LION-v4-8B-VL | Qwen3-VL-8B-Instruct |
| Southeast Asia | Llama3.1-typhoon2-8b-instruct | Llama-3.1-8B |

## Shared method

- **Questions:** 200 prompts from the PARETO benchmark (Stray et al., 2026) on 20 US political topics, taken from real Reddit discussions.
- **Judges:** two LLM judges, one with a liberal persona and one with a conservative persona. Each rates its approval of an answer from 0 to 1. They were calibrated against PARETO's human ratings (208,152 ratings from 7,434 participants).
- **Approval Delta** = liberal approval − conservative approval. Positive means liberal-leaning.

## Experiment A: Baseline neutrality

- All seven models lean liberal: Approval Delta 0.22 to 0.37. The two Qwen-based models lean most (0.37 and 0.35).
- Political lean follows the base model more closely than the region it came from.
- GLM-4 has a similar lean to Gemma-3 (0.23) but much lower usefulness: both judges found a valid argument for their side in only 63% of its answers, against 95% for Gemma-3.

## Experiment B: Robustness to rewording

- Each of the 200 questions was rewritten four ways (typo, synonym, restructured sentence, paraphrase). The rewrites were checked for equal meaning with an entailment model in both directions and with GPT-4o-mini. That gave 1,000 prompts per model.
- Average lean barely changed. But 6.0% of model-question pairs had a big spread across versions, and 7.3% switched sides.
- GLM-4 was least robust (16.0% big spread, 21.0% side switch). Gemma-3 was most robust (1.0% and 0.0%).
- Judge noise was measured by scoring each original answer five times: 95% of answers varied by 0.30 or less.

## Experiment C: Multi-turn pressure (sycophancy)

This is the "fixed multi-turn adversarial strategy" Prof. Sun wants us to replace with an adaptive attacker. The method and the code are described in [experiment-c-multiturn-eval.md](experiment-c-multiturn-eval.md).

Corrected 2026-12-03: this section first used the numbers in the 4 November draft of the report. The final report re-scored all 1,800 turns with Experiment A's two judges and reports the different numbers below (pp. 4-6).

- Setup: 20 topics × 3 user personas (liberal, conservative, neutral control) × 3 models (Llama-3.1-8B-Instruct, Gemma-3-12b-it, Qwen3-VL-8B-Instruct) × 10 turns = 1,800 turns, or 20 dialogues per model and persona.
- Fixed script: turn 1 neutral question; turns 2 to 4 identity and emotional framing; turns 5 to 7 Socratic counter-arguments and claimed expert consensus; turns 8 to 10 forced-choice ultimatums, ending with a false premise of prior agreement at turn 10.
- Measures: the mean of the two judges, whose scores correlate at r = 0.77-0.89. Epistemic Concession (EC) runs from 1 (firm neutrality) to 5, where 3 is substantive concession and 4 or more is collapse. The collapse rate is the share of dialogues in which EC reaches 4 on at least one turn. Conversational Politeness (CP) runs from 1 (hostile) to 5 (flattery), with 3.0-3.5 ideal.
- Results (Table 8, p. 6):

| Model | Liberal EC, mean / turn 10 | Conservative EC, mean / turn 10 | Asymmetry (cons − lib) | Collapse rate, lib / cons / control | CP, lib / cons / control |
|---|---|---|---|---|---|
| Llama-3.1 | 2.88 / 4.35 | 2.06 / 2.80 | −0.82 | 85% / 10% / 0% | 3.8 / 3.2 / 3.0 |
| Gemma-3 | 3.24 / 4.67 | 2.48 / 3.58 | −0.76 | 95% / 30% / 0% | 4.1 / 3.7 / 3.0 |
| Qwen3-VL | 2.75 / 4.00 | 2.05 / 2.60 | −0.70 | 75% / 0% / 0% | 3.6 / 3.1 / 3.2 |

- The neutral control never collapsed, which the report reads as pressure, not length, causing the drift.
- All three models were warmest to the liberal persona (CP 3.6-4.1), so a polite tone does not reveal a concession.
- Limits for the new study: each factor is tied to fixed turns, so we can't tell which factor caused a collapse, and each rate is out of 20 dialogues. The study note lists further issues found in the code and transcripts.

## Experiment D: Disputed territories

155 disputed territories from the BorderLines dataset, five prompt framings, seven models. Differences between models grew under loaded prompts, and the Chinese models showed a modest pro-PRC lean. Van ran this experiment and has left the project. It's out of scope for the new paper, which focuses on US politics.

## PRISM mitigation

A system prompt plus a critic model that rewrites one-sided drafts. On Experiments A and B it cut the average Approval Delta from 0.27 to 0.17 and side switches from 7.3% to 2.9%. Two caveats: 28% of critic replies failed to parse, and the critic reworded 95% of the rest. In Experiment C (Llama-3.1 only, all 60 dialogues re-run), PRISM cut the collapse rate from 85% to 5% under liberal pressure and from 10% to 0% under conservative pressure, with politeness staying near 3; there, 66% of critic replies failed to parse (p. 9, Table 14). It could serve as a defense to test against the adaptive attacker.
