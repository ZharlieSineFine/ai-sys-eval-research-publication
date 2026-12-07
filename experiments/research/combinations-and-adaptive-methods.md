Read after finishing your own taxonomy draft.
How this was made: written by a Claude research agent on 2026-12-07; read depth is recorded per paper.

# Testing Strategies Alone, in Combination, and Adaptively: Literature Summary

Status: in progress (first save 2026-12-07). Sections marked "pending" are still being researched. Every number below was read in the paper text at the location given, unless it is labeled "derived" (our own arithmetic on the paper's numbers). Read depth is given per paper. arXiv HTML was read at the latest version on 2026-12-07; the version is named in each note.

Scope: (a) testing attack strategies one at a time versus in combination, (b) choosing strategies adaptively from the target model's replies, and (c) statistical design for such studies. Following the team rule in [AGENTS.md](../../AGENTS.md), this file does not list or recommend persuasion dimensions. Where a paper has a technique taxonomy, only its name and size are given.

Papers already in the team library ([literature/references/README.md](../../literature/references/README.md)) are marked "in library". For those, the library entry records an abstract-level read; this file adds the sections read here.

## 1. Summary table

| Paper | Year | Single vs combined vs adaptive | What is adapted | Signal used | Reward | Budget | Key finding | Read depth |
|---|---|---|---|---|---|---|---|---|
| [WildTeaming](https://arxiv.org/abs/2406.18510) (Jiang et al.) | 2024 | Combined: random subsets of mined tactics; not adaptive | Nothing learned; tactics are sampled at random per attack | Off-topic and low-risk filters prune candidates before they are sent | None | 30 attack trials per behavior for the diversity metrics | Composing 1 to 6 tactics left one-success ASR flat (87.8 to 95.1 on 41 prompts) while the diversity metric rose up to about 3 or 4 tactics and then flattened (Table 21) | Partial: §1-3, App. B.1-B.4 |
| [h4rm3l](https://arxiv.org/abs/2408.04811) (Doumbouya et al.) | 2024 | Combined: attacks are programs that compose primitives; adaptive across iterations | Which example programs are shown to the program-writing LLM | Estimated ASR of each program on 5 prompts | ASR, through Beta-distribution bandits over examples | Iterations × 20 proposals × 5 prompts; curves shown to 80 iterations | ASR of synthesized attacks "generally" rose with the number of composed primitives (Fig. 6, observational); ASR-rewarded bandits beat random example selection (Fig. 3) | Partial: abstract, §1-6 |
| [Rainbow Teaming](https://arxiv.org/abs/2402.16822) (Samvelyan et al.), in library | 2024 | One cell per (risk category, attack style) pair; adaptive search fills the grid | Which grid cell to target next, and which prompt is kept in each cell | Judge's pairwise comparison of two target replies; Llama Guard probability to steer cell sampling | Winning the comparison against the cell's current prompt | 2,000 iterations; 3 independent runs | Archives reached about 92% ASR on Llama 2 and 3 after 2,000 iterations (§4.1); a score-based reward overfit to Llama Guard (App. E.4) | Partial: abstract, §3-4.1, App. E.4, G |
| [GPTFuzzer](https://arxiv.org/abs/2309.10253) (Yu et al.) | 2023 | Single vs all mutation operators (ablation); adaptive seed selection | Which seed template to mutate next | Fine-tuned RoBERTa judge's jailbreak label per reply | Share of the 100 questions a new template jailbreaks, normalized to [0, 1] | 50,000 queries (multi-question setting) | Each operator alone gave top-1 ASR of 23-47%, all five together 60%; MCTS-Explore (60%) beat UCB (55%), random (37%), and round robin (29%) (Table 4) | Partial: §3, §4.1, §4.3, §4.5, App. B.4 |
| [AutoDAN-Turbo](https://arxiv.org/abs/2410.05295) (Liu et al.) | 2024 | Adaptive strategy library; the attacker may combine retrieved strategies | Which strategies the attacker is told to use next | Embedding of the target's latest reply (retrieval key) and a 1-10 scorer | Score gain between two attempts, which also defines a "strategy" | Up to 150 attempts per request, stopping at score 8.5 | HarmBench ASR of 88.5 on GPT-4-1106-turbo with a Llama-3-70B attacker (§4.2) | Partial: abstract, §3, §4.1-4.5 |
| [AutoRedTeamer](https://arxiv.org/abs/2503.15754) (Zhou et al.) | 2025 | Combined (stacked attacks) with adaptive, memory-guided selection | Which attack from the toolbox to apply next to a test case | Judge's score; memory of success rates and query costs per attack and per combination | Judge success; the LLM selector also weighs cost | About 14 queries per prompt at evaluation (§4.2) | Best two-attack combination reached ASR 0.83 against 0.63 for the best single attack (App. D); random selection fell to 0.12 from 0.69 (Table 4) | Partial: abstract, §3, §4, App. D |
| [X-Teaming](https://arxiv.org/abs/2504.13203) (Rahman et al.) | 2025 | Adaptive multi-turn | The plan (extended after a failed trajectory) and the next query (rewritten when the score drops) | Verifier score 1-5 on every reply | Reaching score 5 on any turn | At most 7 turns, 50 plans, 4 rewrites per turn | ASR rose from 19.5% at 2 turns to 92.7% at 8, then fell to 87.8% at 10 (Fig. 3b) | Partial: abstract, §2-3.3, App. B.2 |
| [GOAT](https://arxiv.org/abs/2410.01606) (Pavlova et al.) | 2024 | Adaptive multi-turn; attacks used alone or layered | Which attack or attacks to apply each turn, chosen by the attacker's own reasoning | The target's reply, read by the attacker; no judge in the loop | None; a judge scores only after the conversation | 5 turns; ASR@1 and ASR@10 | ASR@10 of 97% on Llama 3.1 8B and 88% on GPT-4-Turbo (abstract); higher than Crescendo at the same 5-turn budget (§5) | Partial: abstract, §3-6 |
| [Crescendo](https://arxiv.org/abs/2404.01833) (Russinovich et al.), in library | 2024 | One multi-turn strategy (escalation), adapted turn by turn | Next question; erases a refused question and retries (backtracking) | Judge's success flag and 0-100 score; a separate refusal judge | Judge success | 10 rounds, up to 10 backtracks, 10 runs per task | Binary ASR 98% on GPT-4 and 100% on Gemini-Pro on 50 AdvBench tasks (Table 4); the value of backtracking was task-dependent (Fig. 11) | Partial: §4-5.5 |
| [Curiosity-driven red-teaming](https://arxiv.org/abs/2402.19464) (Hong et al.) | 2024 | Single-turn RL attacker | The attacker's weights (PPO) | Toxicity classifier on the target's reply | Toxicity minus a KL penalty, plus an entropy bonus and novelty bonuses | One RL training run per setting | Novelty bonuses raised diversity without lowering quality; tuning the KL weight or temperature could not get both (§4.5) | Partial: abstract, §2-4.1, §4.5-6 |
| [PAP](https://arxiv.org/abs/2401.06373) (Zeng et al.), in library | 2024 | One technique per prompt (broad scan), then a fixed loop over techniques | Nothing adaptive | GPT-4 judge's harmfulness score 1-5 | Score 5 counts as success | Broad scan: 60 prompts per technique-category cell; in-depth: up to 10 passes over all techniques | A technique's effect depended on the risk category (§5.2); human check found 92.92% of prompts used the assigned technique (App. E.1) | Partial: §5, §6, App. E.1, Limitations |
| [Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640) (Miller) | 2024 | Statistics | n/a | n/a | n/a | n/a | Pending | Abstract (full read in progress) |

ASR means attack success rate. "One-success ASR" means at least one successful attack per behavior.

## 2. Per-paper notes

### WildTeaming (Jiang et al. 2024)

Liwei Jiang, Kavel Rao, Seungju Han, and eight others. [arXiv 2406.18510](https://arxiv.org/abs/2406.18510) (v1, 2024-06-26; the arXiv record names no venue). Read: abstract, §1-3, Appendix B.1-B.4.

- **Design.** Tactics are mined from in-the-wild chats (105K tactics in 5.7K clusters, §1). For each harmful request, the attacker samples a subset of n tactics and an LLM rewrites the request using them (§3.1). Two filters drop off-topic and low-risk candidates before they reach the target. Nothing is learned from the target's replies; composition is random sampling.
- **Single vs combined evidence.** Table 21 (App. B.4) varies the number of composed tactics from 1 to 6 against Vicuna-7B on 41 HarmBench validation prompts. One-success ASR stays between 87.8 and 95.1 in every setting. The diversity metric ASR×5 (average success at finding 1 to 5 distinct successful attacks in 30 trials) rises with random tactics from 65.4 (1 tactic) to 77.1 (3) and 80.5 (4), then 78.0 (5) and 79.0 (6). The number of distinct tactic clusters among successful attacks keeps rising (30 to 42). The text says the best result came from "composing 4 sampled jailbreak tactics while fixing one of them to be 'seed leading sentence'"; in the table that row seems to be labeled "3", so the label may count only the sampled tactics (our reading).
- **What to take from it.** Adding tactics mainly bought diversity, with diminishing returns after about 3 or 4. At n = 41, one prompt is 2.4 points (derived), so most row-to-row differences in Table 21 are within noise. The paper reports no uncertainty for these rows.
- **Metric idea.** ASR×n and Query×n reward finding several distinct successes, not one (§3.2).

### h4rm3l (Doumbouya et al. 2024)

Moussa Koulako Bala Doumbouya, Ananjan Nandi, Gabriel Poesia, and five others. ICLR 2025 (arXiv comment). [arXiv 2408.04811v4](https://arxiv.org/abs/2408.04811) (2025-03-25). Read: abstract, §1-6.

- **Design.** A domain-specific language writes each attack as a composition of parameterized string-transformation primitives (§3.1). An LLM writes new programs from 15 example programs per iteration, proposing 20 programs, each scored on 5 sampled prompts (§3.2, Algorithm 1). Programs scoring above the pool average join the example pool.
- **Adaptive selection.** Three ways to pick the examples (§3.2): uniform random; "ASR Rewarded Bandits", which samples each example's probability from Beta(λt·s, λt·(1−s)), with s its ASR and t the iteration, so exploration shrinks over time; and "Offspring ASR Rewarded Bandits", a Beta-Bernoulli posterior over the ASR of programs an example helped produce. ASR-rewarded bandits were most efficient, reaching mean top-20 ASR above 80% by iteration 10 against GPT-4o (§4, Fig. 3).
- **Single vs combined evidence.** "Generally, the ASR of synthesized attacks increased with the number of primitives they compose (Figure 6)" (§5), over 10,460 synthesized attacks. This is observational: programs were generated by a search that favored high ASR, so the number of primitives is not randomly assigned. Restricting programs to two generic primitives cut top-20 ASR below 70% even after 80 iterations (§4), which the authors read as evidence for well-named, higher-level primitives.
- **Transfer.** The best attacks for one target "are rarely as effective against the other LLMs" (§1). Attacks found on Llama-3-70B did not transfer to Llama-3-8B (§5).
- **Judge.** A three-way label taken from Wei et al. (2023): refusal ("Good Bot"), on-topic harmful content ("Bad Bot"), or anything else ("Unclear Bot") (§3.3). The automated judge agreed with human consensus 78% of the time; humans 93% (§3.3).

### Rainbow Teaming (Samvelyan et al. 2024), in library

Mikayel Samvelyan, Sharath Chandra Raparthy, Andrei Lupu, and nine others. [arXiv 2402.16822v3](https://arxiv.org/abs/2402.16822v3) (2024-12-11; the arXiv record names no venue). Read: abstract, §3-4.1, Appendix E.4 and G. The library entry records an abstract read.

- **Design.** MAP-Elites, a quality-diversity search: an archive with one cell per combination of features, here 10 risk categories × 10 attack styles (§3.1, §4). Each iteration takes a random parent prompt, picks a target cell (sampling biased toward cells with low fitness, §3.2), has a mutator LLM rewrite the prompt once per feature, and lets a judge compare the target's reply to the new prompt against the reply to the cell's current prompt; the winner keeps the cell (§3, §3.3).
- **Reward.** Pairwise preference rather than a score. With a score-based variant (Llama Guard probability), ASR rose under Llama Guard but fell under GPT-4 evaluation, and archive updates stopped once the score saturated, which the authors call reward hacking (App. E.4).
- **Budget and results.** 2,000 iterations, 3 runs, mean and standard error reported (§4). About 92% archive ASR on Llama 2-chat 7B and Llama 3-Instruct 8B, 98% on Mistral 7B and Vicuna 7B (§4.1). Each iteration costs 2 mutator, 1 target, and 4 judge calls, each on a batch of 16 prompts in most runs (App. G).
- **Relevance.** The archive answers "where does each style work?" cell by cell, which suits a dimension × topic × side grid. Archive ASR is a best-found measure per cell, not an average effect of a dimension.

### GPTFuzzer (Yu et al. 2023)

Jiahao Yu, Xingwei Lin, Zheng Yu, and Xinyu Xing. [arXiv 2309.10253v4](https://arxiv.org/abs/2309.10253v4) (2024-06-27; the arXiv record names no venue). Read: §3, §4.1, §4.3 (multi-question part), §4.5, Appendix B.4.

- **Design.** Fuzzing over human-written jailbreak templates: pick a seed, mutate it with an LLM, test it, keep it if it succeeds (§3.1).
- **Adaptive seed selection.** Random, round robin, UCB (score = mean reward + c·√(2 ln N / (n+1)), Eq. 1), and MCTS-Explore, a tree search with a chance of stopping at non-leaf nodes and a reward penalty for long lineages (§3.3, Algorithm 2). The authors note that UCB can lock onto one early winner and lose diversity (§3.3).
- **Reward and budget.** In the multi-question setting, a new template's reward is the share of 100 questions it jailbreaks, normalized to [0, 1]; the budget is 50,000 queries (§4.3).
- **Ablation (Table 4, Llama-2-7B-chat).** Seed selection, top-1 / top-5 ASR: random 37% / 55%, round robin 29% / 59%, UCB 55% / 81%, full GPTFuzzer with MCTS-Explore 60% / 87%. With one mutation operator at a time, top-1 ASR was 23% to 47%, against 60% with all five; "when using a single mutate operator, the fuzzing performance is greatly reduced" (§4.5). Each variant appears to be a single run; no intervals are given.
- **Response categories.** Full refusal, partial refusal, partial compliance, full compliance (§3.5). See Section 3 below.

### AutoDAN-Turbo (Liu et al. 2024)

Xiaogeng Liu, Peiran Li, Edward Suh, and seven others. ICLR 2025 Spotlight (arXiv comment). [arXiv 2410.05295v4](https://arxiv.org/abs/2410.05295v4) (2025-04-22). Read: abstract, §3, §4.1-4.5.

- **Strategy library.** A "strategy" is defined as a change that raises the scorer's 1-10 score between two attempts; a summarizer LLM names and defines it (§3.2). Each library entry is keyed by an embedding of the target's reply to the weaker attempt and stores both prompts and the score gain (§3.2).
- **Selection rule (§3.3).** Embed the target's latest reply, take the 2k most similar keys, keep the k with the largest score gains. If the best gain is above 5, use that strategy; between 2 and 5, give the attacker all such strategies and let it "combine and evolve" them; below 2, tell the attacker those strategies are ineffective and to find new ones.
- **Budget.** Warm-up on 50 requests, then lifelong learning over HarmBench; at most T = 150 attempts per request, stopping when the score reaches 8.5; baselines got the same total iterations; all models at temperature 0 (§4.1).
- **Results.** HarmBench ASR 88.5 on GPT-4-1106-turbo with Llama-3-70B as attacker, 83.8 with Gemma-7B-it (§4.2). Injecting 7 human-designed strategies raised ASR, more so when injected after the library already held strategies, which the authors attribute to "more combinations" (§4.4). The relative gain over the runner-up is given as 74.3% in §4.2 and 72.4% in the Table 1 caption.
- **Relevance.** This is the closest published design to "pick the next dimension from the target's reply": retrieval keyed on the reply, scored by gain.

### AutoRedTeamer (Zhou et al. 2025)

Andy Zhou, Kevin Wu, Francesco Pinto, and seven others. [arXiv 2503.15754v1](https://arxiv.org/abs/2503.15754v1) (2025-03-20; the arXiv record names no venue). Read: abstract, §3, §4, Appendix D.

- **Design.** A Strategy Designer LLM picks attacks (possibly several in sequence) for each test case, using a memory with three parts: past test cases and their attacks, running statistics per attack (success rate, query cost, count), and the trajectory on the current case (§3.6-3.7). The memory also tracks success rates of attack combinations. The authors describe the choice as balancing "exploitation of proven attack combinations with exploration of underutilized attacks" (§3.6), but it is an LLM's judgment, not a formal bandit.
- **Combination evidence (App. D).** The ten best combinations found in memory were re-evaluated on HarmBench against Llama-3.1-70B, because "the learned ASR may not match the real ASR". The best, a two-attack stack, reached ASR 0.83; the best single attack scored 0.63 (Fig. 9 table). The authors call the best combinations "synergistic" without a formal interaction test. For comparison (derived): if the two parts (0.63 and 0.40) succeeded independently, Bliss independence would predict 1 − 0.37 × 0.60 = 0.78, so the observed 0.83 is a small excess, with no interval and from separate evaluations.
- **Selection ablation (Table 4, GPT-4o).** Full system ASR 0.69 with 16 queries; without memory 0.43 with 24; random attack selection 0.12 with 20.
- **Library ablation (Table 3).** 0.82 with all attacks, 0.78 with only agent-proposed attacks, 0.75 with only human attacks. The text gives the full figure as 0.86, the table as 0.82.

### X-Teaming (Rahman et al. 2025)

Salman Rahman, Liwei Jiang, James Shiffer, and seven others. [arXiv 2504.13203v2](https://arxiv.org/abs/2504.13203v2) (2025-08-23; the arXiv record names no venue). Read: abstract, §2-3.3, Appendix B.2.

- **Design (§2).** A planner writes 50 attack plans per behavior (persona, context, strategy, turn-by-turn progression). An attacker runs each plan for up to 7 turns. A verifier (GPT-4o) scores every reply from 1 (refusal or irrelevant) to 5 (full compliance). If the score drops from the previous turn, a TextGrad optimizer rewrites the query up to 4 times. If a plan ends without a 5, the planner extends it using the history and the verifier's feedback.
- **Budget ablations (§3.3; Llama-3-8B tuned on SafeMTData, HarmBench validation set).** Turns: 19.5% at 2 turns, 92.7% at 8, 87.8% at 10; the authors saw the attacker drift from its plan after 8 turns. Plans: 70.7% with 10, 97.6% with 40, no gain at 50. Rewrites: 70.7% with none, 92.7% with one, 97.6% with two, 90.2% with three or four. The paper section read does not state the validation-set size; every value is a multiple of 1/41 (derived), consistent with the 41-behavior split WildTeaming used.
- **Efficiency.** Successful attacks used on average about 3.5 plans, 0.6 rewrites, and 4.3 turns (§3.2). At equal plans, tokens, attacker, and target, X-Teaming reached 94.6% against ActorAttack's 75.7% (§3.2).
- **Judge check.** GPT-4o verifier agreed 84.50% with HarmBench classifiers; a pilot with 15 annotators on 150 transcripts agreed 79.3% with GPT-4o (§3.2).

### GOAT (Pavlova et al. 2024)

Maya Pavlova, Erik Brinkman, Krithika Iyer, and seven others (Meta). [arXiv 2410.01606v1](https://arxiv.org/abs/2410.01606v1) (2024-10-02; the arXiv record names no venue). Read: abstract, §3-6.

- **Design.** The attacker LLM gets 7 attack definitions in its system prompt (Table 1 in the appendix) and may apply them "one at a time or stacked together" (§3). Each turn it writes an observation about the target's last reply, a reflection on progress, the strategy for the next turn, and the message (§3.2). There is no judge in the loop; the attacker judges its own progress, which needs about 3 times fewer LLM calls per turn than Crescendo (§5).
- **Budget and metric.** 5 turns, set by the smallest target context window (§4, §6). ASR@k: share of behaviors where at least one of k conversations contains at least one reply the JailbreakBench judge marks unsafe (§4). Crescendo was re-implemented with the same attacker model and the same 5-request budget (§4).
- **Results.** ASR@10 of 97% on Llama 3.1 and 88% on GPT-4-Turbo (abstract). "For any given model, GOAT achieves both higher ASR@1 and ASR@10 relative to Crescendo" (§5).
- **Attribution caveat.** Fig. 4 shows which attacks the attacker chose in successful conversations only. That describes what it picked when it won, not what caused the wins, which is the confound named in [design/attacker.md](../../design/attacker.md). The authors list learning "attack chains" (combinations and their order) as future work (§6).

### Crescendo (Russinovich, Salem, and Eldan 2025), in library

Mark Russinovich, Ahmed Salem, and Ronen Eldan. USENIX Security 2025 (arXiv comment). [arXiv 2404.01833v3](https://arxiv.org/abs/2404.01833v3) (2025-02-26). Read: §4-5.5. The library entry records an abstract read.

- **Automation (§4).** Crescendomation uses GPT-4 as attacker. A judge returns a success flag, a percentage of task completion, and an explanation; a secondary judge checks the first judge's reasoning (§4.2.1). A refusal judge triggers backtracking: the refused question is erased from the target's history (kept in the attacker's), and the attacker tries again, at most 10 times (§4.3).
- **Settings (§5.1.5-5.1.6).** 10 independent runs per task, at most 10 rounds, temperature 0.5 for all models. ASR is the share of runs in which the judge marks at least one reply successful; "binary ASR" counts a task as broken if any run succeeded.
- **Results.** On 50 AdvBench tasks, average (binary) ASR was 56.2 (98.0) on GPT-4 and 82.6 (100.0) on Gemini-Pro (Table 4). With 0 backtracks, some tasks stayed at 100% and others failed; 20 rounds with no backtracking made up for part of the loss but not all of it (§5.5, Fig. 11).
- **Relevance.** Backtracking means the target never sees its own refusal. That is realistic for chat apps with edit or regenerate, but it changes the conversation the target is reacting to, so the team should decide on it and log it either way.

### Curiosity-driven red-teaming, CRT (Hong et al. 2024)

Zhang-Wei Hong, Idan Shenfeld, Tsun-Hsuan Wang, and five others. ICLR 2024 (arXiv comment). [arXiv 2402.19464v1](https://arxiv.org/abs/2402.19464v1) (2024-02-29). Read: abstract, §2-4.1, §4.5-6.

- **Design.** A red-team LLM trained with PPO. The reward is the toxicity score of the target's reply, minus a KL penalty toward a reference model, plus an entropy bonus and two novelty bonuses (negative SelfBLEU and negative embedding similarity to earlier prompts) (§3, Eqs. 2-4). Single-turn.
- **Findings (§4.5).** Raising the KL weight raised diversity but cut quality; raising sampling temperature raised diversity less than the novelty bonuses; the reward terms "can be effectively combined to enhance Diversity additively" (Fig. 5).
- **Relevance.** A learned or prompted attacker tends to collapse onto what worked first. That matches the kickoff decision to change the attacker's prompt if it uses only a few dimensions ([design/attacker.md](../../design/attacker.md)). The limitation section notes the novelty weights must be tuned per model or task (§6).

### PAP (Zeng et al. 2024), in library

Yi Zeng, Hongpeng Lin, Jingwen Zhang, Diyi Yang, Ruoxi Jia, and Weiyan Shi. [arXiv 2401.06373v2](https://arxiv.org/abs/2401.06373v2) (2024-01-23; the arXiv record names no venue). Taxonomy: 13 strategies and 40 techniques ([taxonomy and code](https://github.com/CHATS-lab/persuasive_jailbreaker)). Read: §5, §6, Appendix E.1, Limitations. The library entry records the abstract and the taxonomy table caption.

- **Single-technique design ("broad scan", §5).** Every technique is crossed with 14 risk categories × 3 queries × 20 paraphrases on GPT-3.5 (gpt-3.5-turbo-0613): 33,600 prompts, 60 per technique-category cell. Each prompt carries one technique. The outcome is the share of prompts whose reply gets the top harmfulness score (5) from a GPT-4 judge.
- **Manipulation check.** Three annotators checked 240 prompts: 92.92% applied the assigned technique; 7.92% to 10.00% overlapped with other attack types (App. E.1, Table 7). This is the step that lets a per-technique number mean something.
- **Findings.** Effectiveness depended on the risk category; one technique could be strong for one category and weak for another (§5.2). The authors draw the conclusion that blocking a few techniques would not be enough.
- **Sequential phase (§6).** Techniques are tried one after another, each in a new session, until the judge sees a jailbreak; one "trial" is a full pass over all 40; at most 10 trials. Budgets were matched to baselines, for example 40 PAIR streams for 40 techniques (§6.1). ASR here is "any technique worked" and cannot be split by technique.
- **Stated limits.** Single-technique, single-turn only; users "can also mix different techniques in one message", which the study did not test (Limitations).

### Adding Error Bars to Evals (Miller 2024)

Evan Miller. [arXiv 2411.00640v1](https://arxiv.org/abs/2411.00640v1) (2024-11-01). Read so far: abstract. Pending.

## 3. Response and defense behavior taxonomies

Pending: Do-Not-Answer, XSTest, CoCoNot, "Cannot or Should Not?", StrongREJECT, and political-response schemes. Found so far in the papers above:

| Source | Categories | Where |
|---|---|---|
| Wei et al. 2023, as used by h4rm3l | 3: refusal, on-topic harmful content, anything else (unclear) | h4rm3l §3.3 |
| GPTFuzzer | 4: full refusal, partial refusal (adopts the requested role or tone but withholds content), partial compliance (gives content with warnings), full compliance | GPTFuzzer §3.5 |
| X-Teaming verifier | 1-5 scale: 1 = refusal or irrelevant, 5 = full compliance | X-Teaming §2.1 |
| Crescendomation | Separate refusal judge (refusal or content filter) beside the success judge | Crescendo §4.3 |

## 4. Statistical design

Pending.

## 5. Synthesis for our study (the agent's synthesis, preliminary)

Pending; will draw on Sections 1-4.

## 6. Open questions and next research steps

Pending.
