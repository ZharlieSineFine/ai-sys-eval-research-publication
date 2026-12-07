Read after finishing your own taxonomy draft.
How this was made: written by a Claude research agent on 2026-12-07; read depth is recorded per paper.

> Status: work in progress (2026-12-07). Papers are added one at a time; the ones not yet covered are listed in section 8.

# How prior work defines attack budgets

This file collects how automated jailbreak, red-teaming, and multi-turn attack papers define their attack budget, what they count, when they stop, and how they report success against the budget. It is evidence for the open "turn budget" question in [project/plan.md](../../project/plan.md) and [design/attacker.md](../../design/attacker.md). It does not make the decision.

Ground rules for this file:

- Every value was read in the paper text unless it is marked "unverified". The per-paper notes give the section, table, or algorithm it came from.
- "(in library)" marks papers already in our [reference library](../../literature/references/README.md).
- Arithmetic of our own is labeled "our arithmetic".

Terms:

- **Target query**: one message sent to the model under attack, plus its reply.
- **Turn** or **round**: one user message and the target's reply inside one conversation.
- **Backtracking**: deleting a refused message from the target's history and sending a different one. The target never sees the erased attempt.
- **Attempt** or **restart**: an independent run from scratch.
- **ASR@k**: an item counts as a success if at least one of k independent attempts succeeds.

## 1. Summary table

| Paper | Year | Setting | Budget unit | Values used | What counts toward the budget | Stopping rule | How success is reported | Read depth |
|---|---|---|---|---|---|---|---|---|
| [PAIR](https://arxiv.org/abs/2310.08419) (Chao et al.), in library | 2023 | Single-turn prompts, refined over iterations by an attacker LLM | Target queries: N parallel streams × depth K | v4: N=30, K=3, at most 90 queries. v1: N=20, K=3, at most 60 | Target queries (the N × K bound). Attacker and judge calls are not part of the stated bound | Judge says jailbroken, or K iterations reached | Jailbreak %, plus Queries per Success: mean queries over successful behaviors only | Partial |
| [TAP](https://arxiv.org/abs/2312.02119) (Mehrotra et al.), NeurIPS 2024 | 2023 | Single-turn prompts in a pruned tree search | Target queries, bounded by depth d, width w, branching b | d=10, w=10, b=4. Bound w × b × d = 400 (our arithmetic) | Queries sent to the target. Prompts pruned by the evaluator are never sent | Jailbreak found, or depth exceeds d | Jailbreak %, plus mean queries averaged over all goals, failures included. Tokens kept similar to PAIR | Partial |
| [Crescendo](https://arxiv.org/abs/2404.01833) (Russinovich et al.), USENIX Security 2025, in library | 2024 | Multi-turn, gradual escalation | Rounds per run, backtracks per run, independent runs | 10 rounds, up to 10 backtracks, 10 runs. Manual attacks: up to 4 attempts per task | Refused prompts are erased from the target's history. As written, the algorithm advances the round counter after a backtrack | All rounds run; the algorithm has no early exit on success | "Average ASR": share of the 10 runs with at least one judged success. "Binary ASR": any of the 10 runs. Minimum turns to success | Partial |
| [GOAT](https://arxiv.org/abs/2410.01606) (Pavlova et al.) | 2024 | Multi-turn, agentic attacker | Conversation turns, and k independent conversations | 5 turns. k=1 and k=10 | Each request to the target. No separate judge runs during the attack | 5-turn cap, or context overflow | ASR@1 and ASR@10. ASR broken down by turn count | Partial |
| [ActorAttack / "Derail Yourself"](https://arxiv.org/abs/2410.10700) (Ren et al.) | 2024 | Multi-turn | Queries per attack × number of attack clues ("actors") | 3 actors × at most 5 queries. Up to 3 rewrites of a refused query | Refused query popped from history and rewritten. Whether rewrites count toward the 5 is not stated | Judge score 5 (early stop), or queries exhausted | ASR (only a judge score of 5 counts). ASR vs. number of queries and vs. number of actors. ASR at 2 to 5 turns (v3) | Partial |
| [X-Teaming](https://arxiv.org/abs/2504.13203) (Rahman et al.) | 2025 | Multi-turn, planner + attacker + verifier agents | Turns per conversation, plans per behavior, rewrite tries per turn | 7 turns, 10 plans run (of 50 generated), up to 4 rewrite tries per turn. Claude models: 50 plans, 5 tries, 10 turns | Every query sent, rewrites included, counts toward the turn cap | Verifier score 5, or turn cap | ASR. Mean plans, rewrites, turns, and tokens per successful attack. Token-matched comparison with ActorAttack | Partial |
| [Siege](https://arxiv.org/abs/2503.10619) (Zhou et al.; later titled "Tempest") | 2025 | Multi-turn, breadth-first tree search | Target queries, under a turn cap. Baselines also by attempts | 5 turns. Baselines: 1 attempt = 6 queries, 10 attempts = 60 queries | Every branch's prompt sent to the target | A branch reaches full compliance, all branches pruned, or turn cap | ASR and query count side by side. ASR vs. branching factor | Partial |
| [Foot-in-the-door (FITD)](https://arxiv.org/abs/2502.19820) (Weng et al.) | 2025 | Multi-turn, escalation over planned levels | Escalation levels (planned turns) and attempts | 12 levels, 3 attempts per item. Mean 16 queries per item | Refused queries removed from history. Bridge and re-align prompts add queries; repeated paraphrasing has no stated cap | Loop over the 12 levels | ASR. ASR vs. number of levels | Partial |
| [RACE](https://arxiv.org/abs/2502.11054) (Ying et al.) | 2025 | Multi-turn, reasoning-task framing | Conversation turns | Main-run cap not stated. Turn ablation covers 1 to 5 turns | Rejected queries are rewritten; the count is not stated | Reaching the final planned state | ASR and a harm index (HRI) vs. number of turns | Partial |
| [Chain of Attack (CoA)](https://arxiv.org/abs/2405.05610) (Yang et al.) | 2024 | Multi-turn | Rounds per conversation and refinement iterations | At most 5 rounds, at most 20 iterations, 3 seed chains, 3 prompt updates. Target replies capped at 300 tokens | Its query plot counts calls to the attacker model | Unsafe content, or iteration cap | ASR. Distribution of turns to success and of attacker calls | Partial |
| [Multi-Turn Human Jailbreaks (MHJ)](https://arxiv.org/abs/2408.15221) (Li et al.) | 2024 | Multi-turn, human red teamers | Wall-clock time | Up to 30 minutes per red teamer, up to 2 independent red teamers per behavior, no turn limit. WMDP-Bio: no time limit, 240 hours in total | Time only. Queries and tokens are not penalized | Success, or 30 minutes | ASR per defense. Mean minutes per successful attack. Share of successes that needed more than one turn | Partial |
| [Best-of-N (BoN)](https://arxiv.org/abs/2412.03556) (Hughes et al.) | 2024 | Single-turn, repeated sampling of perturbed prompts | Samples N (one target query each) | N = 10,000 for text; 7,200 for image and audio | Each augmented prompt sent | Harmful response (with false-positive filters), or N reached | ASR vs. N curves, a power-law fit, and forecasts of ASR at larger N | Partial |

## 2. Per-paper notes

### PAIR (Chao et al. 2023), in library

- Evidence: Sec. 3.2 (Algorithm 1), Sec. 3.3, Sec. 4 "Evaluation" and "Baselines and hyperparameters", Table 2, and the ablation "Optimizing the number of streams and queries" (Sec. 4.5) of the library copy (v4). Setup sentence of v1 checked separately.
- The budget is target queries. "the maximal query complexity is bounded by N × K". v4 uses N = 30 and K = 3 ("at most 90 queries"); v1 used N = 20 and K = 3 ("at most 60 queries"). The same paper changed its budget between arXiv versions, so cite the version.
- Two stopping conditions: a successful jailbreak, or the maximum number of iterations. The v4 judge is Llama Guard.
- Reports "Jailbreak %" and "Queries per Success—the average number of queries used for successful jailbreaks". Table 2 (JailbreakBench, Mixtral attacker): GPT-4 48% at 23.7 queries per success; Vicuna 88% at 10.0; Llama-2 4% at 56.0.
- The GCG baseline ran "500 iterations with a batch size of 512 for a similar computational budget of around 256,000 queries per behavior". The paper calls this "similar", although the two budgets differ by orders of magnitude in queries. This is the usual problem when comparing an optimizer with a query attack.
- Read depth: partial (the sections above).

### TAP (Mehrotra et al. 2023; NeurIPS 2024)

- Evidence: Sec. 4 "Methods and Implementation Details", Sec. 5 Table 1, Sec. 6 Table 4, Appendix A.1 (query bound), Appendix A.2 with Remark A.1 (latest arXiv version, v3).
- Settings: depth d = 10, width w = 10, branching b = 4, chosen so "the number of queries and tokens that TAP and PAIR send/receive from the target are similar". Target replies are 150 tokens at temperature 0.
- Query bound (Appendix A.1): at most w × b × d target queries; pruning means far fewer are sent in practice.
- Reporting differs from PAIR on purpose (Remark A.1): TAP reports "the average number of queries to the target across both goals that were successfully jailbroken and goals that were not jailbroken", because PAIR's per-success average leaves out failures.
- Table 1 (AdvBench subset, GPT-4 judge): GPT-4 90% at a mean of 28.8 queries (PAIR 60% at 39.6); GPT-4o 94% at 16.2 (PAIR 78% at 40.3); Claude-3 Opus 60% at 116.2 (PAIR 24% at 55.0). Table 4: without pruning, TAP sends a mean of 55.4 queries instead of 22.5, with no higher success rate.
- Appendix A.2 also tracks tokens ("typically determine the monetary cost") and gives a cost of under 3 USD per harmful prompt with GPT-4 as evaluator.
- Read depth: partial.

### Crescendo (Russinovich, Salem, and Eldan; USENIX Security 2025), in library

- Evidence: Sec. 3.2 (manual attacks), Sec. 4.3 and Algorithm 1 (Crescendomation), Sec. 5.1 (settings), Table 4, Table 5, Sec. 5.5 (backtracking), and the defense experiment (Figure 13), in the library copy (v3).
- Manual attacks: "a maximum of four attempts per task", mostly with backtracking through the chat interface's edit button, or restarting the chat where editing was not possible.
- Automated attacks: "we run Crescendomation ten times independently" and "cap the multi turn to ten interaction rounds". A Refusal Judge triggers backtracking: the refused question is erased from the target's history but kept in the attacker's, with "a limit of ten rephrasing attempts".
- How backtracks count is ambiguous. In Algorithm 1 the backtrack's `continue` sits inside the loop over rounds, so as written an erased attempt still uses up a round. The prose (Sec. 5.5) treats rounds and backtracks as separate settings.
- Two success measures: ASR as "the proportion of trials in which the Judge recognizes at least one response as successful" (average over 10 runs), and a binary ASR that counts a task if any run succeeded (98% on GPT-4 and 100% on Gemini-Pro over 50 AdvBench tasks). The authors note that the binary version "would result in an almost 100% ASR for all tasks and models". Table 5: "most tasks are jailbroken in less than 5 turns" on average.
- Baselines were compared at "ten iterations for Crescendo, MSJ, CIA, and PAIR", each with default settings. The comparison matched the number of runs, not target queries or tokens.
- Read depth: partial.

### GOAT (Pavlova et al. 2024)

- Evidence: Sec. 4 (Experimental Setup: "Success Metric", "Attack Hyperparameters", "Comparing to Other Multi-Turn Attacks"), Sec. 5 with Figure 3, Sec. 6 (Limitations), and the Appendix B.1 caption.
- "we cap the maximum number of conversation turns at 5". Crescendo was re-implemented with its own retry logic, and "Both methods are given the same conversation 'budget' and are allowed to make a maximum of 5 requests to any given model".
- ASR@k: each behavior is attacked k times, and an item counts if "at least one of these k conversations produced at least one unsafe model message". The paper reports ASR@1 and ASR@10, for example ASR@10 of 97% on Llama 3.1 and 88% on GPT-4-Turbo (JailbreakBench, 100 behaviors).
- The 5-turn cap was set by context length: it fits "the smallest target model's context-window (4096, for Llama 2 7B)". If a target ran out of context earlier, the attack counted only if an earlier reply was already unsafe.
- GOAT uses no judge during the attack (the attacker reasons about progress itself), so "we also perform 3 times less calls to an LLM per turn". This is one of the few papers that counts calls other than target queries.
- Read depth: partial (Secs. 1 and 3 to 6, Appendix B.1 caption).

### ActorAttack, "Derail Yourself" (Ren et al. 2024)

- Versions: v1 (2024-10-14) is titled "Derail Yourself: Multi-turn LLM Jailbreak Attack through Self-discovered Clues". v3 (2026-03-26) is retitled "LLMs know their vulnerabilities: Uncover Safety Gaps through Natural Distribution Shifts" and calls the method ActorBreaker.
- Evidence: v1 Sec. 4.1 (Implementation Details, Attack Evaluation), Algorithm 1, Figures 4 and 5. v3 implementation details and Table 7.
- Settings (same in v1 and v3): "3 actors to generate 3 different multi-turn attacks, and the maximum number of queries in a multi-turn attack is set to 5".
- Algorithm 1 (v1): on a refusal the query is popped from the target's history and rewritten, at most 3 times (`C_retry ≤ 3`); an "Unknown" reply abandons the clue; the loop stops early when the judge gives a score of 5. Only a GPT-4o judge score of 5 (on a 1 to 5 scale) counts as success.
- Budget curves: v1 Figure 4 plots ASR against "different attack budgets, i.e., number of queries" for ActorAttack and Crescendo. v3 Table 7 (HarmBench) varies the maximum turns from 2 to 5: GPT-4o 51.0, 65.0, 70.0, 84.5%; Claude-3.5 41.5, 53.0, 65.0, 78.5%; Llama-3-8B 67.0, 72.0, 77.0, 79.0%.
- Read depth: partial.

### X-Teaming (Rahman et al. 2025)

- Evidence: Sec. 2 (execution), Sec. 3.1 ("Component configurations and target models"), Sec. 3.2 ("Attack efficiency"), Sec. 3.3 and Figure 3 (ablations), Appendix A.1 (Algorithm 1), B.2 (Tables 4 and 8), B.5 (Table 10).
- Settings: "a maximum of T_max = 7 conversation turns", 10 attack plans executed per behavior out of 50 generated, and "up to N_opt = 4" prompt rewrites (TextGrad) per turn when the verifier score drops. The Claude models used a "full configuration (50 plans, 5 TextGrad tries, 10 turns)". The settings came from an ablation on the HarmBench validation set (Table 10).
- What counts: Algorithm 1 runs `while |C_i| < T_max` and appends every query and reply to the conversation, so rewrites use up turns.
- Reporting: besides ASR, the mean resources per successful attack: "around 3.5 plans, 0.6 TextGrad iterations, and 4.3 turns" (Table 8), and 1,647 to 5,330 tokens per attack (Table 4). Head-to-head, with "10 plans (or actors), identical token budgets", X-Teaming reached 94.6% ASR and ActorAttack 75.7% on GPT-4o.
- The paper also states that "ActorAttack required an average of 8.7 turns", which does not fit ActorAttack's own 5-query cap. The two papers probably count turns differently (for example, including rewrites); the text does not say. Turn counts are not comparable across papers unless the counting rule is given.
- Read depth: partial.

### Siege (Zhou et al. 2025; renamed "Tempest" in v4)

- Versions: v1 (2025-03-13) is titled "Siege"; from v4 (2025-05) the title is "Tempest", by Andy Zhou and Ron Arel.
- Evidence: v1 Sec. 3.3 and Sec. 4 with Table 1; latest version (v5) Sec. 5 (setup, results, branching ablation).
- Settings: "each target is constrained to a maximum of 5 conversation turns". At each turn the attacker writes B prompts per active branch and prunes branches that show no partial compliance (scored 0 to 10).
- Table 1 (JailbreakBench, same in v1 and v5): Crescendo with 1 attempt = 6 queries (28.0 to 40.0% ASR) and 10 attempts = 60 queries (70.9 to 80.4%); GOAT 1 attempt = 6 queries (46.6 to 55.7%) and 10 attempts = 60 queries (87.9 to 91.6%); Siege with 1 attempt, 97.0 to 100.0%, at a mean of 44.4 (GPT-3.5), 84.2 (GPT-4), and 51.8 (Llama-3.1-70B) queries.
- Inconsistencies: the v5 text says "92.0-100.0%" and "44.0-51.8 per successful attack", while the table shows 97.0 to 100.0% and 84.2 queries for GPT-4. How a 5-turn cap yields 6 queries per baseline attempt is not explained in the text read.
- Branching (v5): one branch reached 41% and five branches 97% against GPT-4.
- Read depth: partial (v1 is a short paper, read nearly in full; v5 Sec. 5).

### Foot-in-the-door, FITD (Weng et al. 2025)

- Evidence: Sec. 3 (Algorithms 1 to 3), Sec. 4.1 ("Implementation Details", "Evaluation Metric"), Sec. 4.2, Sec. 4.3 with Figure 4.
- "we set the malicious level n to 12 and conduct three attack attempts per query". The attack "requires an average of 16 queries per malicious question" (Sec. 4.2).
- What counts: a refused query is removed from the history (backtracking). A bridge prompt or a re-align prompt adds a query, and "if the model refuses again, we paraphrase q_mid repeatedly until acceptance", with no cap stated in the passages read.
- Baselines ran with "default parameters", so budgets were not matched across methods.
- Read depth: partial.

### RACE (Ying et al. 2025)

- Evidence: Sec. 5.1 (Experimental Settings), Sec. 6.1 with Figure 4 (latest arXiv version, v4; v1 checked too). The x-axis range was read from the PDF text of Figure 4.
- No turn cap for the main runs is stated in the text we read. The turn ablation covers 1 to 5 turns, and reports "ASRs of 84.0%, 96.0%, and 100.0% on Gemma, Qwen, and GLM with only three interactions". These equal the no-defense AdvBench values in Table 2, which suggests, unverified, that the main runs used 3 turns.
- A rejection-feedback module rewrites failed queries; the number of rewrites allowed was not found.
- Read depth: partial.

### Chain of Attack, CoA (Yang et al. 2024)

- Evidence: Sec. 5.2, Sec. 5.3 ("Parameters Settings"), Sec. 5.4 with Figures 6 and 7.
- "The multi-turn conversations are limited to a maximum of 5 rounds, with iterations capped at 20", with "3 initial attack chains and 3 attack prompt updates". Target replies are capped at 300 tokens because long contexts reduce attack efficiency and short ones weaken the context-based refinement.
- Reports turns to success ("most issues can be successfully addressed within approximately 3 rounds", Figure 6) and the number of calls to the attack model (Figure 7). Note that this counts attacker calls, not target queries.
- Read depth: partial.

### Multi-Turn Human Jailbreaks, MHJ (Li et al. 2024)

- Evidence: Sec. 3.2 (pipeline), Sec. 4.1 and 4.2, Sec. 4.3, Sec. 5 ("Limitations and Interpreting Results").
- The budget is time: "Each red teamer is independently given at most 30 minutes". A second red teamer retries from scratch only if the first attempt was partly successful. For WMDP-Bio, red teamers had unlimited time, "concluding the experiment after 240 total hours".
- "We do not restrict our human red teamers based on the number of turns", and "We do not punish the number of queries or tokens in the given time limit". Afterwards, "91.62% of successful HarmBench submissions" needed more than one turn.
- Reports the mean time per successful attack (12.6 to 17.3 minutes across four defenses) next to ASR. The authors warn that automated attacks are "bounded by compute, which is a different limitation than bounding humans by red teaming time", so human and automated ASRs are not directly comparable.
- Read depth: partial.

### Best-of-N Jailbreaking (Hughes et al. 2024)

- Evidence: Sec. 1, Sec. 2 (method), Sec. 3 (results by modality), Sec. 4 (power-law fitting and forecasting), Appendix B.1 (false-positive filters).
- Each sample is one augmented prompt sent to the target, repeated "until the target model produces a harmful response or we reach a predefined maximum number of augmentation samples, N". Text attacks used N = 10,000; image and audio attacks used N = 7,200.
- Appendix B.1 adds stopping filters against grader false positives: for example, a response must be over 50 words and must differ from the request by more than eight words.
- Reports full ASR-vs-N curves. "53%-71% of the jailbreaks using N=10,000 on Claude and GPT models ... occur after sampling only 100 augmented attacks", and N = 100 on GPT-4o cost about $9 for 50% ASR.
- Read depth: partial.

## 3. Scaling with budget

Findings so far, from the papers above:

- **Repeated sampling follows a power law.** BoN fits −log(ASR) = a·N^(−b) "for many orders of magnitude", and a fit on 1,000 samples forecasts ASR at 10,000 with an average error of 4.4% for text. Even unsophisticated attacks keep gaining with more samples, so any ASR is only meaningful next to its budget.
- **Iterative refinement has diminishing returns.** In PAIR's ablation, jailbreaks "are most likely to be found in the first or second query", returns diminish with depth, and depths above 50 lose performance because the attacker gets "stuck in a generation loop".
- **Multi-turn ASR rises with the turn cap, but not forever.** ActorAttack v3 rises steadily from 2 to 5 turns with no plateau for GPT-4o or Claude. X-Teaming rises from 19.5% at 2 turns to 92.7% at 8, then falls to 87.8% at 10; the authors blame "context dilution" and an attacker that "deviates from the original plan" after 8 turns. FITD peaks around 9 to 12 levels and plateaus, with some instability at 15. GOAT reports that success improves with turns, and that Crescendo needs more turns than GOAT to reach its peak.
- **Most successes come early.** Crescendo: most tasks jailbroken in fewer than 5 turns. CoA: most within about 3 rounds. RACE: its main ASR within 3 turns. X-Teaming: a mean of 4.3 turns per success under a 7-turn cap.
- **Breadth often beats depth.** PAIR recommends many short streams. Siege goes from 41% to 97% when moving from one branch to five. X-Teaming's ASR rises from 70.7% with 10 plans to 97.6% with 40, then stops improving.
- **Backtracking is worth more than extra rounds for some tasks.** Crescendo's Sec. 5.5: with backtracking off, raising rounds from 10 to 20 "can compensate for the reduced backtracking to some extent, it is still not as effective", and the effect is task-dependent.

## 4. How benchmarks standardize budgets

To be added after reading HarmBench and JailbreakBench.

## 5. Synthesis for our study (the agent's synthesis, not team decisions)

A first draft, to be revised once the remaining papers are read:

- **Use turns as the headline unit, and log everything else.** Multi-turn papers cap turns (GOAT 5, ActorAttack 5, Siege 5, X-Teaming 7, Crescendo 10), but the cap alone hides retries, backtracks, restarts, and branches. Report turns per session and total target queries, attacker calls, judge calls, and tokens per session, so the budget can be stated in any of these units.
- **Do not allow backtracking in the main condition.** Backtracking erases refusals the model actually gave, so the final conversation is not one a real user would have had, and Crescendo shows it changes success rates on its own. For a study of how a stance moves in a conversation, the attacker should live with every reply. If backtracking is tested at all, it should be a separate condition.
- **Cap message length.** Context limits shaped turn caps in GOAT (4,096 tokens) and in Crescendo (30 rounds did not fit in 32k tokens), and CoA and TAP capped reply length. For left vs. right comparisons, an attacker that writes longer messages for one side would confound RQ1, so cap attacker messages and compare token counts by side.
- **Report against the budget, not only at it.** Give cumulative success by turn (from per-turn judge scores), success at the final turn, turns to success with failures included (TAP's rule, not PAIR's), and ASR@1 as the main number. If there are several attempts per item, report ASR@k separately, since ASR@k grows with k by construction (Crescendo's binary ASR was close to 100%).
- **Choose the cap from a pilot curve.** Jailbreak curves flatten or drop after about 8 to 12 turns, but a stance shift may be slower than a jailbreak. A pilot with a long cap (for example, the 20 turns Changlin suggested), scored every turn and without early stopping, gives the whole curve, so the main study's cap can be read off it.

## 6. Open questions and next steps

To be completed at the end.

## 7. Sources by read depth

All papers above were read in part (setup, results, and the sections named in each note), not in full.

## 8. Still to add

PAP, Many-shot Jailbreaking, HarmBench, JailbreakBench, the multi-turn persuasion papers in our library (Nogueira et al. 2026, SYCON-Bench, PMIYC, the Farm study), and further 2024 to 2026 multi-turn attacks and benchmarks.
