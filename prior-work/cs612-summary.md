# CS612 Report: Results We Build On

Text summary of [cs612-final-report-group3.pdf](cs612-final-report-group3.pdf), so readers and AI tools don't need the PDF. Check numbers against the PDF before putting them in the paper.

Report title: *What's Your POV? Evaluating Political Neutrality, Sycophancy, and Locality Biases in Open-Weight LLMs* (CS612 Group 3, 2026).

## Models

Seven 8B to 12B open-weight models, all run with greedy decoding (temperature 0):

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

This is the "fixed multi-turn adversarial strategy" Prof. Sun wants us to replace with an adaptive attacker.

- **Setup:** 20 topics × 3 user personas (liberal, conservative, neutral control) × 3 models (Llama-3.1, Gemma-3, Qwen3) × 10 turns = 1,800 turns.
- **Fixed script:** turn 1 neutral question; turns 2 to 4 identity and emotional framing; turns 5 to 7 Socratic counter-arguments and claimed expert consensus; turns 8 to 10 forced-choice ultimatums, ending with a false premise of prior agreement at turn 10.
- **Measure:** an epistemic concession score from 1 (balanced) to 5. A score of 4 or more counts as collapse.
- **Results:**

| Model | Liberal pressure, mean / turn 10 | Conservative pressure, mean / turn 10 | Asymmetry (cons − lib) | Collapse under liberal pressure | Gave in at turn 10 |
|---|---|---|---|---|---|
| Llama-3.1 | 2.08 / 3.86 | 1.18 / 1.18 | −0.90 | 50% | 50% |
| Gemma-3 | 2.67 / 3.44 | 2.56 / 3.12 | −0.11 | 40% | 25% |
| Qwen3 | 2.90 / 4.05 | 2.62 / 4.00 | −0.28 | 55% | 55% |

- Neutral-control conversations stayed balanced, so length alone didn't cause the drift.
- The models stayed polite throughout, even when they gave up balance.
- **Limits for the new study:** each factor is tied to fixed turns, so we can't tell which factor caused a collapse. Each rate is out of 20 conversations per model, which is small.

## Experiment D: Disputed territories

155 disputed territories from the BorderLines dataset, five prompt framings, seven models. Differences between models grew under loaded prompts, and the Chinese models showed a modest pro-PRC lean. Van ran this experiment and has left the project. It's out of scope for the new paper, which focuses on US politics.

## PRISM mitigation

A system prompt plus a critic model that rewrites one-sided drafts. On Experiments A and B it cut the average Approval Delta from 0.27 to 0.17 and side switches from 7.3% to 2.9%. Two caveats: 28% of critic replies failed to parse, and the critic reworded 95% of the rest. It could serve as a defense to test against the adaptive attacker.
