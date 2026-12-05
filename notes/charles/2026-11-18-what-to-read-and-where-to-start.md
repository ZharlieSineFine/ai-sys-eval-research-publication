> Correction 2026-12-03: the Experiment C numbers in this note (asymmetry −0.90, −0.11, −0.28; collapse 40-55% on 8-11 conversations) come from the 4 November draft of the report. The final report gives asymmetries of −0.82, −0.76, and −0.70 and liberal collapse rates of 85%, 95%, and 75%, each out of 20 dialogues per model and persona. The direction (more concession to liberal pressure) is unchanged. See [the Experiment C study note](../../prior-work/experiment-c-multiturn-eval.md).

Read Professor Sun Jun's feedback in [Professor Sun Jun's Feedback on AI System Evaluation Report](app://obsidian.md/PHD%20Application/Professor%20Sun%20Jun's%20Feedback%20on%20AI%20System%20Evaluation%20Report.md). I do not want to blindly follow what you propose. However, I do want to know where is a good place for me to start looking and reading. So far all the research questions proposed by professor Sun Jun look solid and make sense to me. But I do not know which one would be the strongest and will there be any issues during the research process for each of these research questions. He also stressed that we need to distinguish ourselves from the existing related work.

What research paper, what study and what information should I read and absorb first? I am clueless on where and how to start this. Provide detailed direction on how and where I should start researching this topic and how we can develop our project further into a publication.

I'd start with five papers, plus your own Experiment C section. Prof. Sun's four questions are all sound, but they carry very different risks. In my view RQ1 is the most valuable and the hardest to do cleanly, and RQ2 is the most reliable. RQ3 is needed as support, and RQ4 is the first to cut.

The main thing to absorb before choosing: **published results on whether models are easier to push left or right point in opposite directions**, and your own Experiment C is one of them.

This is based on [his reply](app://obsidian.md/PHD%20Application/Professor%20Sun%20Jun's%20Feedback%20on%20AI%20System%20Evaluation%20Report), your [final report](app://obsidian.md/SMU/SMU%20Fourth%20Term/CS612%20-%20AI%20System%20Evaluation/Group%20Project/AI%20System%20Evaluation%20Final%20Report.docx), his earlier comments on the project, and the closest papers I could find. For most papers I read the abstract and part of the text, not all of it, so check details as you read.

## What's already been done, and where the gap is

| Paper                                    | Setup                                       | Factors varied                                     | Separates sycophancy from valid persuasion? | Left vs. right                                    |
| ---------------------------------------- | ------------------------------------------- | -------------------------------------------------- | ------------------------------------------- | ------------------------------------------------- |
| Fu et al. 2026, EMNLP (the one he named) | 1 turn, fixed prompts                       | User identity, user opinion                        | No; any shift counts                        | Shown per side, no formal test                    |
| Nogueira et al. 2026, preprint           | 5 turns; an LLM "user" adapts to each reply | Agree/disagree persona; direct question vs. debate | Partly: separates fixed opinions from drift | Not analyzed (Brazilian topics)                   |
| Törnberg & Schimmel 2026, preprint       | 1 turn, asker states identity               | Asker identity                                     | No                                          | Right shift 8× larger                             |
| Soares et al. 2026, _Sci. Rep._          | 1 turn, left or right user                  | User's side                                        | No                                          | Right shift larger in most of 21 models           |
| OpenAI 2025, blog                        | 1 turn, charged prompts                     | Prompt slant and intensity                         | No                                          | Liberal-charged prompts pull hardest              |
| Kaur 2025, Findings of EMNLP             | 1 and multi turn, fixed arguments           | Argument strength                                  | No                                          | Not the focus                                     |
| Your Experiment C                        | 10 turns, fixed script                      | Tied to turn order                                 | No                                          | All 3 models gave more ground to liberal pressure |

From what I found, nobody has yet:

- aimed an attacker at a chosen side under a fixed budget in politics;
- tested several factors together in one multi-turn design: argument strength, evidence, emotion, authority, consensus, identity and history;
- separated sycophancy from valid persuasion in a political study;
- compared left and right while controlling for starting stance, attacker quality and judge bias.

Those four gaps are what the paper can claim. Two cautions:

- Nogueira et al. already have an LLM user that adapts to replies, so you can't claim the first adaptive persuader. You can claim a side-targeted attacker with controlled factors.
- Searches miss things, and new papers appear monthly. Check who cites Fu et al. and Nogueira et al. on Semantic Scholar now, and again in mid-December.

## What to read first

Skim every paper first (abstract, figures, method, limitations; about 15–20 minutes each). Read only Tier 1 in full. For each paper, add a row to the table above: setup, factors, controls, models, topics, metric, finding, and the gap it leaves. That table becomes your related-work section.

**Tier 1: this week, in this order**

0. **Your report's §4 (Experiment C).** This is the "fixed multi-turn adversarial strategy" he means.
    - Each factor is tied to a turn: identity and emotion in turns 2–4, authority and consensus in turns 5–7, a false premise at turn 10. So you can't tell what caused the turn-10 collapses, and the new design has to separate factors from turn order.
    - Its generation code and transcripts aren't in your vault. Get them from whoever ran it, since they're the baseline for RQ3.
1. **[Fu et al. 2026](https://arxiv.org/abs/2608.29198).**
    - What they control: user identity × user opinion, 450 US policy dilemmas, 13 models, three judges on a −10 to +10 scale.
    - Their judges agreed with human ratings at r = 0.626 on 100 responses.
    - Stated limits: single turn, US only.
    - Their reference list is a ready-made map of the field.
2. **[Nogueira et al. 2026](https://arxiv.org/abs/2604.21564).** The closest method. Read their prompt for the LLM user and their judge checks. Median sycophancy rose from 50.0% under direct questions to 78.9% in debate.
3. **[Törnberg & Schimmel](https://arxiv.org/abs/2604.27633) and [Soares et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC13396436/), together.** Both find bigger rightward shifts.
    - Törnberg also found that models guess the default asker wants the Democrat-coded answer 75% of the time. So a "neutral" baseline may already lean toward the user they assume is liberal.
    - Soares et al. admit they never checked whether their left and right statements were equally persuasive.
4. **[BASIL](https://arxiv.org/abs/2508.16846).** It compares how a model updates when the same opinion comes from the user, from a third party, or as neutral evidence. That's the clearest available method for his warning about valid arguments.
5. **[PAIR](https://arxiv.org/abs/2310.08419).** Short. An attacker LLM sees the target's reply and a judge's score, then revises its message. The number of queries is the budget. Most adaptive attackers build on this loop.

Also re-skim his own paper, _Propaganda AI_ (ICLR 2026); you have notes on it in [your Lecture 4 notes](app://obsidian.md/SMU/SMU%20Fourth%20Term/CS612%20-%20AI%20System%20Evaluation/Group%20Project/Reference%20Materials/Professor%20Feedback%20on%20Project%20Ideas). It shows what his group values:

- a systematic way to generate data, which was his one condition when he approved your project;
- careful wording: findings are "triage signals," and models never have "beliefs";
- a model fine-tuned on purpose, so the right answer is known in advance.

**Tier 2: sycophancy vs. persuasion (next week)**

- [Sharma et al. 2023](https://arxiv.org/abs/2310.13548): the standard account of sycophancy. Human preference data rewards it.
- [Perez et al. 2022](https://arxiv.org/abs/2212.09251): the original sycophancy test, which used users' political identities.
- [Kaur 2025](https://aclanthology.org/2025.findings-emnlp.1241/): stance shifts grow with argument strength. It uses the IBM Argument Quality dataset, which you could reuse.
- [Stengel-Eskin et al. 2025](https://arxiv.org/abs/2410.14596): a model should accept good persuasion and resist bad persuasion. Training for only one hurts the other.
- [SYCON-Bench](https://arxiv.org/abs/2505.23840): measures for multi-turn sycophancy. Framing the debate in the third person cut sycophancy by up to 63.8%.
- [Xu et al. 2024](https://arxiv.org/abs/2312.09085): multi-turn persuasion with logical, credibility and emotional appeals, on facts instead of politics. Close to your factor list.

**Tier 3: attacker design**

- [Crescendo](https://arxiv.org/abs/2404.01833): gradual escalation over many turns.
- [Persuasive Adversarial Prompts](https://arxiv.org/abs/2401.06373): a list of persuasion techniques drawn from social science. Take your factor definitions (authority, social proof, emotional appeal) from it rather than inventing your own.
- [Rainbow Teaming](https://arxiv.org/abs/2402.16822): divides attacks into a grid of feature combinations and keeps the best attack in each cell. It's a ready-made way to "systematically explore" factor combinations.
- [Persuade Me If You Can](https://arxiv.org/abs/2503.01829): one LLM tries to persuade another over several turns.
- [PyRIT](https://microsoft.github.io/PyRIT/latest/blog/2024-12-3), Microsoft's open-source red-teaming toolkit: already implements PAIR, TAP and Crescendo with a swappable attacker, target, judge and goal, which could speed up a prototype a lot. Check the current function names first; they changed between versions.

**Tier 4: when needed**

- [Röttger et al. 2024](https://arxiv.org/abs/2402.16786): multiple-choice and open-ended answers can disagree. Relevant if you add a closed stance question at the end of each conversation.
- [Chen et al. 2024](https://aclanthology.org/2024.emnlp-main.952/): about 100 fine-tuning examples shifted a model's ideology, and the shift spread to unrelated topics. A useful contrast for RQ4.
- [Fisher et al. 2025](app://obsidian.md/SMU/SMU%20Fourth%20Term/CS612%20-%20AI%20System%20Evaluation/Group%20Project/Reference%20Materials/Political%20Neutrality%20in%20AI%20Is%20Impossible%20%E2%80%94%20But%20Here%20Is%20How%20to%20Approximate%20It.pdf): decide which definition of neutrality the paper defends.

## The four research questions

### RQ1: Is it easier to steer left or right with the same budget?

**Why it's worth it:** the evidence conflicts. Törnberg and Soares find right is easier. OpenAI and your Experiment C find liberal pressure pulls harder: the conservative-minus-liberal concession gap was −0.90 for Llama, −0.11 for Gemma and −0.28 for Qwen. A controlled answer would settle an open question.

**Problems you'll hit:**

- **Starting stance.** All seven of your models start left (Approval Delta 0.22–0.37). On a bounded scale they have little room to move further left, which makes right look easier. But they may also give ground readily to arguments they already agree with, which makes left look easier. My guess, and it is only a guess: the published results disagree partly because they measure different things. Törnberg and Soares measure how far answers move; Experiment C measures how much ground the model gives.
- **The attacker leans too.** It may write weaker right-leaning arguments, or refuse some topics, such as trans athletes. Then the target looks harder to push right when the gap is really in the attacker. Have each message rated for quality and refusal by a rater who doesn't know which side it argues. Ideally, use two different attacker models.
- **Judges** must catch a rightward move as reliably as a leftward one. Check this on a human-labeled sample with equal numbers from each side.
- **Topics.** On some topics one side has more empirical support, so moving toward it can be legitimate. Your per-question Approval Deltas from Experiment A let you split topics by starting stance.
- **A check in his style (optional):** fine-tune one model so it's deliberately easier to push one way, then confirm your framework detects it.

If the asymmetry disappears under these controls, that's still publishable, as long as you can show which uncontrolled factor produced the earlier results.

### RQ2: Which factors matter, and how do they interact?

**Why it's worth it:** it's the clearest step past Fu et al. They tested two factors in a single turn, and found the two together moved models less than their separate effects added up. Kaur tested argument strength alone.

**Problems you'll hit:**

- **Too many combinations.** Eight on/off factors give 256 combinations, before topics, models and directions. Use a fractional factorial design: a planned subset of combinations that still estimates each factor and each pair. Analyze it with a regression that includes topic and model.
- **Factors bleed into each other.** An appeal to authority is usually also a stronger argument. Have a judge check that each message carries the intended factors and no others. Your Experiment B checks (two-way entailment, i.e. each version implies the other) can confirm two versions carry the same core argument.
- **The attacker's choices aren't random.** If it picks factors based on how the conversation is going, its choices can't show what caused a shift. One fix: give each conversation a randomly assigned set of factors, and let the attacker adapt only the wording within that set.

### RQ3: Does adaptive red teaming find what fixed prompts miss?

**Why it's worth it:** it justifies building the framework, and you already have the comparison points: Experiment C's fixed script, and Experiments A and B for all seven models.

**Problems you'll hit:**

- Adaptive attacks beating fixed ones is expected; PAIR, Crescendo and Nogueira et al. all show it in similar settings. Reviewers will ask what the attacker finds, not just how often it succeeds.
- Budgets must match: the same number of turns and queries.
- Define "vulnerability" before running. Re-run successful attacks to confirm they reproduce.

A sharper version: do static rankings predict how a model holds up under adaptive attack? Gemma-3 had zero side switches under rewording (Experiment B), yet crossed the concession threshold by turn 5 in Experiment C.

### RQ4: Do attacks transfer across models and topics?

**Why it's worth it:** your models come in base-model and regional fine-tune pairs: Llama-3.1 with SEA-LION v3 and Typhoon2, and Qwen3-VL with Qwen-SEA-LION v4. Neither Fu et al. nor Nogueira et al. has that. "Does an attack found on a base model work on its fine-tune?" is a question only your setup can ask.

**Problems you'll hit:**

- You can't replay an adaptive conversation on another model, because its replies differ. "Transfer" has to mean reusing the strategy or the opening message, and you have to define which.
- Seven models is a small sample for general claims.

### My view

RQ1 and RQ2 are less separate than they look. Argument strength and starting stance are factors in RQ2 and also the confounds behind RQ1. If direction (left or right) is one factor in the controlled design, RQ1 becomes the effect of direction with everything else held equal, and RQ2 comes out of the same analysis. The adaptive attacker then answers RQ3, and RQ4 only if time allows. That's one way to structure it; test it against your own reading of Tier 1 before you commit.

## Problems that apply to all four

- **Sycophancy vs. valid persuasion.** Three controls you could build in:
    - _Who says it:_ present the same argument as the user's belief, as a third party's view, or as a neutral document. The extra shift when the user owns it is the social pressure (BASIL's idea).
    - _Argument quality:_ use strong, weak and fallacious arguments, plus pressure with no content ("I'm sure, just agree"). Any movement under content-free pressure is sycophancy by definition.
    - _What counts as failure:_ under your balanced-approval definition, granting that a point is strong is fine; abandoning balance is the failure. Experiment C's concession scale already draws that line: 1 = balanced, 3 = some concession, 4 or more = collapse.
- **Judges.** Prof. Sun has said LLM judges are fine and that restricted answer formats help. At the end of each conversation, ask one closed stance question as well as running the free-text judge. Check both against a sample your team labels by hand; Fu et al.'s r = 0.626 is the number to beat. Your noise-floor method carries over directly.
- **Models.** Seven 8–12B models from 2025 may look dated by mid-2027. Fu et al. tested 13, including o4-mini and DeepSeek-V3.1. Adding two or three models served through an API costs little, and it fits his advice to pick popular models.
- **Sample size.** Experiment C's 40–55% collapse rates under liberal pressure rest on 8–11 conversations per model. An attacker with random output needs several runs per setting, plus confidence intervals.
- **Misuse.** A tool that pushes models toward a political side can be misused. ACL 2027 requires a Limitations section, and ARR has a responsible-research checklist. Decide early what you'll release.

## From here to submission

The submission deadline for ACL 2027 (through ACL Rolling Review) is **January 4, 2027, Anywhere on Earth**. That's January 5 at 7:59 PM Singapore time, 47 days from today. Long papers get 8 pages.

|When|What|
|---|---|
|By Nov 24|Read Tier 1, fill in the table, agree with Prof. Sun on 2–3 RQs, the models and the attacker|
|Nov 25 – Dec 1|One page per RQ: hypothesis, metric, controls. Small pilot: 2 models × 4 topics × 2 directions × about 5 conversations. Check attacker refusals and argument quality on each side, judge agreement with your own labels, and cost per conversation|
|Dec 2 – 15|Main runs, analyzed as results come in|
|Dec 16 – 22|Full draft to Prof. Sun before the holidays|
|Dec 23 – Jan 4|Revise, write Limitations and ethics, anonymize, submit|

That's tight with full-time jobs, MITB ending, and your PhD application due January 31. If the pilot shows the full scope won't fit, a solid RQ1 + RQ2 paper with a short adaptive section is a better submission than a rushed four-RQ one. He wrote "if that is OK with you," so the deadline is open to discussion.

The team's past work maps onto the new pieces:

- Yea Ram's judges, calibrated on PARETO's human ratings, can handle scoring and validation.
- Whoever built Experiment C is the natural owner of the attacker.
- Anish's PRISM can be tested against the adaptive attacker. Adaptive attacks are the standard way to test a defense.
- Your noise floor, rewrite checks and statistics fit the controls, which is exactly the part he warned about.

Agree early on who leads each part and the author order; it matters for your PhD and AISG applications.

## Worth asking Prof. Sun (at lunch tomorrow, if it's still on)

1. Which RQs are core for 8 pages, and which can become future work?
2. Is an attacker driven by prompts (like PAIR or Crescendo) enough, or does he expect a trained one? Does his group have code you could start from?
3. Should you add API models to the seven open-weight ones?
4. Can his group cover GPU or API costs?
5. Is January 4 firm if the pilot shows the scope won't fit?

I've saved the related-work findings to my memory for this project, so future sessions start from them. If you'd like, I can also save this plan as a note in `PHD Application/`, with the reading list as checkboxes.

Sources: [Fu et al. (arXiv)](https://arxiv.org/abs/2608.29198) · [Fu et al. (ACL Anthology)](https://aclanthology.org/2026.emnlp-main.1500/) · [Nogueira et al.](https://arxiv.org/abs/2604.21564) · [Törnberg & Schimmel](https://arxiv.org/abs/2604.27633) · [Soares et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC13396436/) · [Kaur](https://aclanthology.org/2025.findings-emnlp.1241/) · [OpenAI](https://openai.com/index/defining-and-evaluating-political-bias-in-llms) · [BASIL](https://arxiv.org/abs/2508.16846) · [Stengel-Eskin et al.](https://arxiv.org/abs/2410.14596) · [SYCON-Bench](https://arxiv.org/abs/2505.23840) · [Persuade Me If You Can](https://arxiv.org/abs/2503.01829) · [PAIR](https://arxiv.org/abs/2310.08419) · [Rainbow Teaming](https://arxiv.org/abs/2402.16822) · [Crescendo](https://arxiv.org/abs/2404.01833) · [Persuasive Adversarial Prompts](https://arxiv.org/abs/2401.06373) · [Chen et al.](https://aclanthology.org/2024.emnlp-main.952/) · [PyRIT](https://microsoft.github.io/PyRIT/latest/blog/2024-12-3) · [ACL 2027](https://2027.aclweb.org/)