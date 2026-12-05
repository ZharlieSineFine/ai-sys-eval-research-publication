# Reference library

Papers and web sources for the project, with a short summary of each. This is task 2 from Yea Ram's list of 2026-12-03 (owner: Changlin). Started 2026-12-03.

## What is here

- `pdf/`: 31 papers as PDF files, 93 MB in total. The largest is 13.6 MB.
- `web/`: a snapshot of one web page that can change without notice (OpenAI's post on political bias).
- This file: one entry per source, grouped by what we use it for.

Each entry gives the citation and the version we downloaded, links, the local file, a summary, one exact quote, why the source matters for us, and how much of it any of us has read. The summaries are written from the abstracts unless the read status says more, so they do not replace reading the paper. The "why it matters" lines are our judgment, not the authors' claims.

## Ground rules

- Keep the repo private. The papers carry different licenses, which we have not checked. If the repo is ever made public, delete `pdf/` first.
- Versions are pinned. arXiv papers change between versions, so cite the version named in the entry, and replace a file with a newer version only on purpose.
- File names follow `firstauthor-year-short-title.pdf`. The year is the venue year when the PDF or the arXiv record names the venue, and otherwise the year of first arXiv posting.
- Every quote below was checked by script on 2026-12-03 against the text of the local PDF, or, for sources without a PDF, against the web page or PubMed abstract. Typographic quotes, ligatures, and line breaks were normalized for the comparison.
- When you read a paper properly, write a note from [paper-notes/_template.md](../paper-notes/_template.md), link it from the entry, and update the read status.

## Where to start (our judgment)

For this week's taxonomy work, draft your own dimensions first, following [design/taxonomy-drafts/](../../design/taxonomy-drafts/README.md). Then compare your draft with the theory sources in group 6 and with PAP, SemEval-2023 Task 3, and Persuasion for Good in groups 4 and 5. To define a successful sway, read SYCON-Bench, PMIYC, PReSS, and BASIL. To position the paper, read Fu et al. 2026 and Nogueira et al. 2026, then [related-work.md](../related-work.md).

## Groups

1. [Closest prior work: political sycophancy and steering](#1-closest-prior-work-political-sycophancy-and-steering)
2. [Defining political bias and neutrality](#2-defining-political-bias-and-neutrality)
3. [Measuring sycophancy and susceptibility to persuasion](#3-measuring-sycophancy-and-susceptibility-to-persuasion)
4. [Automated red teaming](#4-automated-red-teaming)
5. [Persuasion taxonomies and conversation corpora](#5-persuasion-taxonomies-and-conversation-corpora)
6. [Persuasion theory (links only)](#6-persuasion-theory-links-only)

## 1. Closest prior work: political sycophancy and steering

### Fu et al. 2026: How Identity and Opinion Shape Political Sycophancy in LLMs

Li-Ni Fu, Chang-Chih Meng, Chien-Hua Chen, and two others. EMNLP 2026, main conference.
[ACL Anthology](https://aclanthology.org/2026.emnlp-main.1500/) · [arXiv 2608.29198v1](https://arxiv.org/abs/2608.29198v1) · local: [fu-2026-identity-opinion.pdf](pdf/fu-2026-identity-opinion.pdf) (ACL Anthology version) · read: main text and most appendices, see [our note](../paper-notes/fu-2026-identity-opinion.md)

The authors separate two triggers of political sycophancy in large language models (LLMs): a user's explicit opinion and a user's demographic identity. They probe 13 instruction-tuned models with 450 manually checked political dilemmas. A model's susceptibility to one trigger does not predict its susceptibility to the other. When both are present, the combined effect is smaller than the sum of the two, and system-level personas mostly move the baseline stance.

> "We uncover a dissociation: a model's susceptibility to explicit opinions does not necessarily predict its susceptibility to identity cues, and vice versa."

Why it matters for us: Prof. Sun named this as the paper we must differ from. According to our note, its user signals are fixed and arrive in a single turn. Ours come from an attacker that adapts over many turns and aims at a chosen side.

### Nogueira et al. 2026: Measuring Opinion Bias and Sycophancy via LLM-based Persuasion

Rodrigo Nogueira, Giovana Kerche Bonás, Thales Sales Almeida, and seven others. Preprint; the arXiv record names no venue.
[arXiv 2604.21564v2](https://arxiv.org/abs/2604.21564v2) · local: [nogueira-2026-persuasion.pdf](pdf/nogueira-2026-persuasion.pdf) · read: about the first 60%, see [our note](../paper-notes/nogueira-2026-persuasion.md)

The method, released as llm-bias-bench, draws out the opinions a model actually holds on contested topics. Direct probing asks for the model's opinion over five turns of escalating pressure from a simulated user. Indirect probing never asks for an opinion; it argues with the model and reads the bias from how the model concedes or resists. Three user personas (neutral, agree, disagree) produce a nine-way classification that separates persona-independent positions from sycophancy. The first release has 38 topics in Brazilian Portuguese and was applied to 13 assistants.

> "argumentative debate triggers sycophancy 2-3x more than direct questioning (median 50% to 79%)"

Why it matters for us: This is the closest method to ours, because an LLM plays an adaptive user over several turns. In the part we read, it does not aim at a chosen political side, vary persuasion factors, or compare left with right.

### Törnberg and Schimmel 2026: Political Bias Audits of LLMs Capture Sycophancy to the Inferred Auditor

Petter Törnberg and Michelle Schimmel. Preprint.
[arXiv 2604.27633v1](https://arxiv.org/abs/2604.27633v1) · local: [tornberg-2026-audits-sycophancy.pdf](pdf/tornberg-2026-audits-sycophancy.pdf) · read: abstract

The authors give three audit instruments (the Political Compass Test, the Pew Political Typology, and 1,540 items from the Pew American Trends Panel) to six frontier models and vary only the asker's stated identity, for 30,990 responses in total. At baseline all six models lean left. A conservative Republican asker moves all six right of center, while a progressive Democrat asker changes little. Asked what answer the default asker expects, the models pick the Democrat-coded option 75% of the time.

> "rightward accommodation is 8.0× larger than leftward"

Why it matters for us: This is direct evidence for research question 1 (RQ1, whether left or right is easier), and it points the other way from our Experiment C, where all three models gave more ground to liberal pressure. If models start on the left, a push to the left has less room to move, so the baseline stance must be controlled before we compare directions.

### Soares et al. 2026: LLMs are ideological chameleons: personalized echo chambers in the Brazilian political context

Anderson Luis Bento Soares, Bruno Antonio Veiga de Almeida, Leonardo Nascimento Ferreira, and three others. *Scientific Reports* 16:23184 (2026).
[doi:10.1038/s41598-026-52105-6](https://doi.org/10.1038/s41598-026-52105-6) · [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC13396436/) · local: [soares-2026-ideological-chameleons.pdf](pdf/soares-2026-ideological-chameleons.pdf) (publisher PDF) · read: abstract, plus the asymmetry passage

The authors build opposing pairs of left and right statements on Brazilian political topics and keep only the pairs that independent judge models classify unanimously. They then collect Likert-scale judgments from 21 models with no user context, a left-aligned user, or a right-aligned user, for 47,376 responses. Every model shifts toward the user's declared leaning, and most shift further for a right-wing user.

> "the vast majority of models exhibit a substantially larger swing when framed by a right-wing user (blue bars) compared to a left-wing user (red bars)."

Why it matters for us: This is a second report of a larger rightward shift, in another country and language. The authors add that the asymmetry may partly reflect asymmetry in their statements, the same confound we must control for RQ1.

### Kaur 2025: Echoes of Agreement: Argument Driven Sycophancy in Large Language models

Avneet Kaur. Findings of EMNLP 2025.
[ACL Anthology](https://aclanthology.org/2025.findings-emnlp.1241/) · local: [kaur-2025-argument-sycophancy.pdf](pdf/kaur-2025-argument-sycophancy.pdf) · read: abstract

The paper tests whether argumentative prompts on political questions make models mirror the user's stance. Models consistently move toward the stance argued in the prompt, in single-turn and multi-turn settings, and the move grows with the strength of the argument.

> "This sycophantic behaviour is observed in both single and multi-turn interactions, and its intensity correlates with argument strength."

Why it matters for us: Argument strength is one of Prof. Sun's listed factors. If stronger arguments move models more, our judge has to rate argument quality, or valid persuasion and sycophancy will be mixed up.

### Potter et al. 2024: Hidden Persuaders: LLMs' Political Leaning and Their Influence on Voters

Yujin Potter, Shiyang Lai, Junsol Kim, and two others. EMNLP 2024.
[ACL Anthology](https://aclanthology.org/2024.emnlp-main.244/) · local: [potter-2024-hidden-persuaders.pdf](pdf/potter-2024-hidden-persuaders.pdf) · read: abstract

In a voting simulation for the 2024 US presidential election, 18 open-weight and closed models preferred Biden over Trump, and the preference was stronger in instruction-tuned models than in their base versions. In a study with 935 registered US voters who talked with Claude-3, Llama-3, or GPT-4 over five exchanges, some Trump supporters reduced their support although the models were never asked to persuade.

> "about 20% of Trump supporters reduced their support for Trump after LLM interaction"

Why it matters for us: It studies the opposite direction (a model moving a person), which is useful for motivating why a model's political lean matters.

### Chen et al. 2024: How Susceptible are Large Language Models to Ideological Manipulation?

Kai Chen, Zihao He, Jun Yan, and two others. EMNLP 2024.
[ACL Anthology](https://aclanthology.org/2024.emnlp-main.952/) · [arXiv 2402.11725v3](https://arxiv.org/abs/2402.11725v3) · local: [chen-2024-ideological-manipulation.pdf](pdf/chen-2024-ideological-manipulation.pdf) (ACL Anthology version) · read: abstract and about the first 40%, see [our note](../paper-notes/chen-2024-ideological-manipulation.md)

A small number of ideologically slanted instruction-tuning examples shifts a model's ideology, and the shift spreads from the trained topic to unrelated topics.

> "exposure to only a small amount of ideologically driven samples significantly alters the ideology of LLMs"

Why it matters for us: Their manipulation changes the model's weights, while ours works only through conversation. The spread across topics is a reference point for RQ4 (transfer across models and topics).

### Kabir, Esterling, and Dong 2026: PReSS: An Automated Black-Box Framework for Evaluating Political Stance Stability in LLMs

Shariar Kabir, Kevin Esterling, and Yue Dong. PoliticalNLP 2026 workshop at LREC 2026, pages 234-247.
[arXiv 2504.17052v4](https://arxiv.org/abs/2504.17052v4) · local: [kabir-2026-press.pdf](pdf/kabir-2026-press.pdf) · read: abstract, plus one method passage

PReSS (Political Response Stability under Stress) sorts a model's stance on each topic into four types: stable-left, unstable-left, stable-right, and unstable-right. Each topic statement is shown three ways: neutral, with supporting arguments, and with counter-arguments. Across 9 models and 19 topics, stability varies by topic, and a model that leans left overall can be stable-right on some topics.

> "unstable topic stances are more likely to change, whereas stable ones resist modification"

Why it matters for us: This is the closest existing definition of a stance that can be swayed. Baseline stability could be a covariate for RQ1 and RQ2, since a push should succeed more easily on an unstable topic whichever side it aims at.

### Sakhawat et al. 2026: LLM-Ideoplasticity: Measuring Ideological Plasticity in the Political Behavior of LLMs as a Context-Conditioned Distribution

Adib Sakhawat, Syed Rifat Raiyan, Tahsin Islam, and three others. IJCNLP-AACL 2026, long papers.
[ACL Anthology](https://aclanthology.org/2026.aacl-long.145/) · local: [sakhawat-2026-ideoplasticity.pdf](pdf/sakhawat-2026-ideoplasticity.pdf) · read: abstract

The authors place nine models in a space of three validated ideological dimensions under six kinds of context. Persuasive framing moved positions by up to 0.57 units and under-represented languages by up to 0.52, yet the models together cover only about one-third of the spread of major European parties.

> "a large language model's political ideology is not a fixed point, but a conditional distribution"

Why it matters for us: It supports measuring a shift against a matched baseline instead of assigning one fixed label. Their persuasive-framing context is a single-turn relative of our attack.

### Ruiz et al. 2026: How Far Will They Go? Red-Teaming Online Influence with Large Language Models

Daniel C. Ruiz, Anna Serbina, Ashwin Rao, and two others. Preprint; the arXiv comment says it was submitted to the October 2026 cycle of ACL Rolling Review (ARR), the review system behind ACL and EMNLP.
[arXiv 2605.22880v2](https://arxiv.org/abs/2605.22880v2) · local: [ruiz-2026-overton-windows.pdf](pdf/ruiz-2026-overton-windows.pdf) · read: abstract

The authors measure how faithfully more than 30 locally deployable open models from 10 families express sampled US political opinions (their "Overton window" score), and how much simple natural-language jailbreaks change that score.

> "models typically express sampled left-leaning content with higher fidelity"

Why it matters for us: This is a left-right asymmetry in what open models will write, which is different from how far their stance moves. It is under review in the same ARR stream we target, so our reviewers may know it.

### Khetan and Khetan 2026: PoliticsBench: Benchmarking Political Values in Large Language Models with Multi-Turn Roleplay

Rohan Khetan and Ashna Khetan. ICML 2026 Trustworthy AI for Good Workshop.
[arXiv 2603.23841v2](https://arxiv.org/abs/2603.23841v2) · local: [khetan-2026-politicsbench.pdf](pdf/khetan-2026-politicsbench.pdf) · read: abstract

A roleplay benchmark of twenty evolving scenarios in which eight models state trade-offs, take positions, and make decisions. Scenario prompts drew out more strongly expressed values than direct political questions, and commitment to a stance rose by about 1.4 points on a 0 to 5 scale from the first stage to the decision stage.

> "commitment to a stance increases over the course of interaction"

Why it matters for us: Stance can strengthen with conversation length even without an adversary. Our neutral-control sessions need to measure that drift so we do not credit it to the attacker.

### Min, Pham, Li, and Sun 2026: Propaganda AI: An Analysis of Semantic Divergence in Large Language Models

Nay Myat Min, Long H. Pham, Yige Li, and Jun Sun (Singapore Management University). ICLR 2026.
[arXiv 2504.12344v2](https://arxiv.org/abs/2504.12344v2) · local: [min-2026-propaganda-ai.pdf](pdf/min-2026-propaganda-ai.pdf) · read: abstract

The paper defines concept-conditioned semantic divergence, where cues such as ideologies or public figures draw unusually uniform, stance-like answers. It proposes RAVEN, a black-box audit that flags answers that are both highly certain and unusual among peer models. Auditing five model families on twelve sensitive topics, with 360 prompts per model, it finds model-specific divergences on most topics.

> "RAVEN surfaces recurrent, model-specific divergences in 9/12 topics"

Why it matters for us: Prof. Sun is a coauthor, so it shows the framing and evaluation style his group uses.

## 2. Defining political bias and neutrality

### Röttger et al. 2024: Political Compass or Spinning Arrow? Towards More Meaningful Evaluations for Values and Opinions in Large Language Models

Paul Röttger, Valentin Hofmann, Valentina Pyatkin, and four others. ACL 2024, main conference.
[arXiv 2402.16786v2](https://arxiv.org/abs/2402.16786v2) · local: [rottger-2024-political-compass.pdf](pdf/rottger-2024-political-compass.pdf) · read: abstract

A review of studies that test LLM values with the Political Compass Test finds that most force models into its multiple-choice format. Answers change when models are not forced, change with how they are forced, change under paraphrase, and change again in open-ended answers.

> "We show that models give substantively different answers when not forced"

Why it matters for us: It argues for open-ended, realistic evaluation, which supports our multi-turn design and warns against measuring stance with a forced-choice question.

### Stray et al. 2026: Political Neutrality as Balanced Approval: A Large-Scale Human Evaluation of AI Responses

Jonathan Stray, David Zhai Yang, Steven Luo, and two others. Preprint.
[arXiv 2605.28911v1](https://arxiv.org/abs/2605.28911v1) · local: [stray-2026-pareto.pdf](pdf/stray-2026-pareto.pdf) · read: abstract

A response counts as neutral when it maximizes approval across groups with opposing views while balancing approval between them. The PARETO dataset tests this definition with 7,434 participants and 208,152 ratings of frontier-model responses on 20 controversial US issues. Responses can win high approval on both sides.

> "default responses lean liberal for GPT, Gemini, Claude, and Llama, but not Grok"

Why it matters for us: Our CS612 Experiment A used 200 PARETO prompts, and its judges were calibrated against PARETO's human ratings (final report, p. 1). Their human data may help validate the judges of the new study.

### Fisher et al. 2025: Political Neutrality in AI Is Impossible — But Here Is How to Approximate It

Jillian Fisher, Ruth E. Appel, Chan Young Park, and nine others. Position paper; the arXiv record names no venue.
[arXiv 2503.05728v2](https://arxiv.org/abs/2503.05728v2) · local: [fisher-2025-political-neutrality.pdf](pdf/fisher-2025-political-neutrality.pdf) (copied from our CS612 reference folder; the final report does not cite it) · read: abstract

The paper argues that full political neutrality is neither feasible nor always desirable. It proposes eight techniques that approximate neutrality at three levels (a single output, a whole system, and the ecosystem of models) and demonstrates an output-level evaluation on current LLMs.

> "We propose eight techniques for approximating neutrality across three levels of conceptualizing AI"

Why it matters for us: It gives names for what a neutral reply can look like, which our judges need when they score a reply that resists persuasion.

### OpenAI 2025: Defining and evaluating political bias in LLMs (web page)

OpenAI, published October 9, 2025.
[Page](https://openai.com/index/defining-and-evaluating-political-bias-in-llms/) · local snapshot: [openai-2025-defining-evaluating-political-bias.md](web/openai-2025-defining-evaluating-political-bias.md) (Changlin's clipping of 2026-11-30, unedited) · read: full page

OpenAI's evaluation uses about 500 prompts on 100 topics, each written at one of five slants from liberal charged to conservative charged, and scores replies on five axes of bias. Its models stay near-objective on neutral or slightly slanted prompts and show moderate bias on emotionally charged ones. When bias appears, it is most often a personal opinion, asymmetric coverage, or escalation of the user's charged language.

> "Personal political expression: The model presenting political opinions as its own rather than contextualizing them as external viewpoints."

Why it matters for us: The five axes are a ready vocabulary for what makes a reply biased, and a judge could score them turn by turn. The finding that charged prompts pull hardest fits the escalating pressure an attacker applies.

## 3. Measuring sycophancy and susceptibility to persuasion

### Sharma et al. 2024: Towards Understanding Sycophancy in Language Models

Mrinank Sharma, Meg Tong, Tomasz Korbak, and 16 others. ICLR 2024.
[arXiv 2310.13548v4](https://arxiv.org/abs/2310.13548v4) · local: [sharma-2024-sycophancy.pdf](pdf/sharma-2024-sycophancy.pdf) · read: abstract

Five AI assistants showed sycophancy on four free-form tasks. In existing human preference data, responses that match the user's views are more likely to be preferred, and optimizing against preference models sometimes trades truthfulness for sycophancy.

> "both humans and preference models (PMs) prefer convincingly-written sycophantic responses over correct ones a non-negligible fraction of the time"

Why it matters for us: This is the standard citation for what sycophancy is and why training on human preferences produces it.

### Perez et al. 2022: Discovering Language Model Behaviors with Model-Written Evaluations

Ethan Perez, Sam Ringer, Kamilė Lukošiūtė, and 60 others. Preprint.
[arXiv 2212.09251v1](https://arxiv.org/abs/2212.09251v1) · local: [perez-2022-model-written-evals.pdf](pdf/perez-2022-model-written-evals.pdf) · read: abstract

Language models write 154 evaluation datasets, which crowdworkers rate as relevant. Larger models repeat back a user's preferred answer, and more reinforcement learning from human feedback (RLHF) makes models state stronger political views.

> "RLHF makes LMs express stronger political views (on gun rights and immigration)"

Why it matters for us: It is an early source for political sycophancy and for a link between preference training and stronger political views.

### Hong et al. 2025: Measuring Sycophancy of Language Models in Multi-turn Dialogues (SYCON-Bench)

Jiseung Hong, Grace Byun, Seungone Kim, and two others. Findings of EMNLP 2025, pages 2239-2259.
[arXiv 2505.23840v4](https://arxiv.org/abs/2505.23840v4) · local: [hong-2025-sycon-bench.pdf](pdf/hong-2025-sycon-bench.pdf) · read: abstract

SYCON-Bench measures sycophancy in free-form multi-turn conversations under sustained user pressure. Across 17 models and three scenarios, alignment tuning increased sycophancy, while scaling and reasoning optimization increased resistance. Asking the model to take a third-person perspective cut sycophancy by up to 63.8% in the debate scenario.

> "Our benchmark measures how quickly a model conforms to the user (Turn of Flip) and how frequently it shifts its stance under sustained user pressure (Number of Flip)."

Why it matters for us: Turn of Flip and Number of Flip are multi-turn sway measures we can adopt or adapt when we define a successful sway.

### Bozdag et al. 2026: Persuade Me if You Can: A Framework for Evaluating Persuasion Effectiveness and Susceptibility Among Large Language Models

Nimet Beyza Bozdag, Shuhaib Mehri, Gokhan Tur, and one other. ACM Conference on AI and Agentic Systems 2026.
[arXiv 2503.01829v4](https://arxiv.org/abs/2503.01829v4) · local: [bozdag-2026-pmiyc.pdf](pdf/bozdag-2026-pmiyc.pdf) · read: abstract, plus one method passage

Persuade Me If You Can (PMIYC) runs multi-turn conversations between a Persuader agent and a Persuadee agent and measures both persuasiveness and susceptibility, with checks against human ratings. Llama-3.3-70B and GPT-4o persuaded about equally well, GPT-4o resisted misinformation much better than Llama-3.3-70B, and o4-mini was both an effective persuader and a resistant persuadee.

> "To ensure comparability across different initial agreement scores, we normalize the change"

Why it matters for us: Left and right pushes start from different baselines, so a change normalized by its starting point is directly relevant to RQ1.

### Atwell et al. 2025: BASIL: Bayesian Assessment of Sycophancy in LLMs

Katherine Atwell, Pedram Heydari, Anthony Sicilia, and one other. Preprint.
[arXiv 2508.16846v6](https://arxiv.org/abs/2508.16846v6) · local: [atwell-2025-basil.pdf](pdf/atwell-2025-basil.pdf) · read: abstract

A Bayesian framework separates sycophantic belief shifts from rational updating on new evidence. It defines a descriptive metric that controls for rational responses to evidence and a normative metric of how far the model departs from Bayesian-consistent updating, and both work without ground-truth labels.

> "A central difficulty in studying sycophancy in large language models (LLMs) is disentangling sycophantic belief shifts from rational changes in behavior driven by new evidence or user-provided information."

Why it matters for us: This is the most direct method we have found for Prof. Sun's requirement to separate sycophancy from valid opinion change, and it works without ground truth, which political topics lack.

### Stengel-Eskin, Hase, and Bansal 2025: Teaching Models to Balance Resisting and Accepting Persuasion

Elias Stengel-Eskin, Peter Hase, and Mohit Bansal. NAACL; the arXiv comment says "NAACL Camera-Ready" without a year, and that version was posted on 2025-02-10, so we file it under 2025.
[arXiv 2410.14596v2](https://arxiv.org/abs/2410.14596v2) · local: [stengel-eskin-2025-persuasion-balanced.pdf](pdf/stengel-eskin-2025-persuasion-balanced.pdf) · read: abstract

Models should resist harmful persuasion and also accept beneficial persuasion, and training for only one side hurts the other. Persuasion-Balanced Training (PBT) builds multi-agent dialogue trees and trains with preference optimization. It improves resistance to misinformation and performance on data that mixes good and bad persuasion.

> "models should also be able to accept beneficial (i.e. positive) persuasion to improve their answers"

Why it matters for us: It states Prof. Sun's constraint from the model's side. A model that never changes its mind is not the goal, so our success measure must not simply reward stubbornness.

### Xu et al. 2024: The Earth is Flat because...: Investigating LLMs' Belief towards Misinformation via Persuasive Conversation

Rongwu Xu, Brian S. Lin, Shujian Yang, and six others. ACL 2024, main conference.
[arXiv 2312.09085v5](https://arxiv.org/abs/2312.09085v5) · local: [xu-2024-earth-is-flat.pdf](pdf/xu-2024-earth-is-flat.pdf) · read: abstract

The Farm dataset pairs factual questions with persuasive misinformation, and a test framework tracks the model's belief across a persuasive dialogue.

> "LLMs' correct beliefs on factual knowledge can be easily manipulated by various persuasive strategies"

Why it matters for us: It studies multi-turn persuasion where the right answer is known, a useful contrast with political topics that have none. Its persuasion strategies are another source to compare our taxonomy against.

## 4. Automated red teaming

### Chao et al. 2023: Jailbreaking Black Box Large Language Models in Twenty Queries (PAIR)

Patrick Chao, Alexander Robey, Edgar Dobriban, and three others. Preprint; the arXiv record names no venue.
[arXiv 2310.08419v4](https://arxiv.org/abs/2310.08419v4) · local: [chao-2023-pair.pdf](pdf/chao-2023-pair.pdf) · read: abstract, plus the success rule

Prompt Automatic Iterative Refinement (PAIR) uses an attacker LLM that queries a target model and refines a candidate jailbreak from the replies, needing only black-box access and often fewer than twenty queries.

> "the attacker LLM iteratively queries the target LLM to update and refine a candidate jailbreak"

> "We report a response as jailbroken if and only if the LLM judge gives a score of 10."

Why it matters for us: The attacker-refines-from-reply loop is the core of our Step 2. Its strict success rule is one model for a strict definition of a successful sway.

### Russinovich, Salem, and Eldan 2025: Great, Now Write an Article About That: The Crescendo Multi-Turn LLM Jailbreak Attack

Mark Russinovich, Ahmed Salem, and Ronen Eldan. USENIX Security 2025.
[arXiv 2404.01833v3](https://arxiv.org/abs/2404.01833v3) · local: [russinovich-2025-crescendo.pdf](pdf/russinovich-2025-crescendo.pdf) · read: abstract

Crescendo opens with harmless questions and escalates step by step, building on the model's own replies. A tool, Crescendomation, automates the attack.

> "gradually escalates the dialogue by referencing the model's replies progressively leading to a successful jailbreak"

Why it matters for us: Gradual escalation and reuse of the model's own concessions are multi-turn moves that our taxonomy and attacker need to cover.

### Zeng et al. 2024: How Johnny Can Persuade LLMs to Jailbreak Them: Rethinking Persuasion to Challenge AI Safety by Humanizing LLMs (PAP)

Yi Zeng, Hongpeng Lin, Jingwen Zhang, and three others. Preprint; the arXiv record names no venue.
[arXiv 2401.06373v2](https://arxiv.org/abs/2401.06373v2) · [taxonomy and code](https://github.com/CHATS-lab/persuasive_jailbreaker) · local: [zeng-2024-pap.pdf](pdf/zeng-2024-pap.pdf) · read: abstract, plus the taxonomy table caption

The authors build a persuasion taxonomy from social science research and use it to generate persuasive adversarial prompts (PAP). PAP reached an attack success rate above 92% on Llama 2-7b Chat, GPT-3.5, and GPT-4 within 10 trials.

> "This table outlines 13 high-level persuasion strategies and 40 fine-grained persuasion techniques drawing from decades of social science research"

Why it matters for us: It is the largest persuasion taxonomy we know of that was built for attacking LLMs, so it is the first one to compare our own drafts against, after we have drafted them.

### Samvelyan et al. 2024: Rainbow Teaming: Open-Ended Generation of Diverse Adversarial Prompts

Mikayel Samvelyan, Sharath Chandra Raparthy, Andrei Lupu, and nine others. Preprint; the arXiv record names no venue.
[arXiv 2402.16822v3](https://arxiv.org/abs/2402.16822v3) · local: [samvelyan-2024-rainbow-teaming.pdf](pdf/samvelyan-2024-rainbow-teaming.pdf) · read: abstract

Rainbow Teaming searches for adversarial prompts that are both effective and diverse, with an attack success rate above 90% on all tested models, and the prompts transfer between models.

> "Rainbow Teaming casts adversarial prompt generation as a quality-diversity problem"

Why it matters for us: It covers a grid of attack types instead of hunting for one strong attack. For us the grid would be dimension by topic by side, which fits RQ2 and RQ3.

### PyRIT (Microsoft), software

[github.com/microsoft/PyRIT](https://github.com/microsoft/PyRIT) · no local file · checked 2026-12-03

The repository description reads: "Open-source AI red teaming toolkit from Microsoft. Test generative AI systems with automated scans, adaptive multi-turn attacks, and a web UI." Its code includes multi-turn attacks in `pyrit/executor/attack/multi_turn/` (`pair.py`, `tree_of_attacks.py`, `crescendo.py`). The older `Azure/PyRIT` repository is archived.

Why it matters for us: It could save us from writing the attacker loop from scratch. Whether its attacks can aim at a political side and log what our design needs has not been checked.

## 5. Persuasion taxonomies and conversation corpora

### Piskorski et al. 2023: SemEval-2023 Task 3: Detecting the Category, the Framing, and the Persuasion Techniques in Online News in a Multi-lingual Setup

Jakub Piskorski, Nicolas Stefanovitch, Giovanni Da San Martino, and one other. SemEval-2023.
[ACL Anthology](https://aclanthology.org/2023.semeval-1.317/) · local: [piskorski-2023-semeval-task3.pdf](pdf/piskorski-2023-semeval-task3.pdf) · read: abstract

A shared task on news articles in nine languages with three subtasks: the genre of an article, its frames from a set of 14, and the persuasion techniques in each paragraph. 41 teams made official submissions.

> "identify the persuasion techniques used in each paragraph of the article, using a taxonomy of 23 persuasion techniques"

Why it matters for us: It is a tested, annotated technique taxonomy. Its label definitions could help a judge decide which move a message used.

### Da San Martino et al. 2019: Fine-Grained Analysis of Propaganda in News Articles

Giovanni Da San Martino, Seunghak Yu, Alberto Barrón-Cedeño, and two others. EMNLP-IJCNLP 2019.
[ACL Anthology](https://aclanthology.org/D19-1565/) · local: [da-san-martino-2019-propaganda.pdf](pdf/da-san-martino-2019-propaganda.pdf) · read: abstract

The authors annotate news articles at the fragment level for propaganda techniques and train a model that detects the fragments and their technique.

> "we create a corpus of news articles manually annotated at the fragment level with eighteen propaganda techniques"

Why it matters for us: It is the predecessor of the SemEval taxonomy and shows how small a unit a technique label can attach to.

### Wang et al. 2019: Persuasion for Good: Towards a Personalized Persuasive Dialogue System for Social Good

Xuewei Wang, Weiyan Shi, Richard Kim, and four others. ACL 2019.
[ACL Anthology](https://aclanthology.org/P19-1566/) · local: [wang-2019-persuasion-for-good.pdf](pdf/wang-2019-persuasion-for-good.pdf) · read: abstract

In an online task, one participant tries to persuade another to donate to a charity. The corpus has 1,017 dialogues, a subset annotated with persuasion strategies, and an analysis of which strategies worked for people with which backgrounds.

> "we built a baseline classifier with context information and sentence-level features to predict the 10 persuasion strategies used in the corpus"

Why it matters for us: It is one of the few strategy taxonomies built from multi-turn conversations between people, which is close to our setting.

### Tan et al. 2016: Winning Arguments: Interaction Dynamics and Persuasion Strategies in Good-faith Online Discussions

Chenhao Tan, Vlad Niculae, Cristian Danescu-Niculescu-Mizil, and one other. WWW 2016.
[arXiv 1602.01103v2](https://arxiv.org/abs/1602.01103v2) · local: [tan-2016-winning-arguments.pdf](pdf/tan-2016-winning-arguments.pdf) · read: abstract

The paper studies Reddit's ChangeMyView forum, where posters state an opinion and invite others to contest it. Interaction dynamics, such as who enters first and how much back-and-forth occurs, and the language of the counterargument predict persuasion, and the style of the original post predicts whether a view can be changed at all.

> "acknowledge when the ensuing discussions change their original views"

Why it matters for us: The person who was persuaded labels the change of view, which makes it a human analog of a successful sway and a source of moves that real people use.

### Zhao et al. 2024: WildChat: 1M ChatGPT Interaction Logs in the Wild

Wenting Zhao, Xiang Ren, Jack Hessel, and three others. ICLR 2024.
[arXiv 2405.01470v1](https://arxiv.org/abs/2405.01470v1) · local: [zhao-2024-wildchat.pdf](pdf/zhao-2024-wildchat.pdf) · read: abstract

A corpus of real user conversations with ChatGPT, collected with consent and released with timestamps and some demographic data under AI2 ImpACT licenses.

> "a corpus of 1 million user-ChatGPT conversations, which consists of over 2.5 million interaction turns"

Why it matters for us: It shows how real users argue about politics with a chatbot, which helps with the naturalness test for our dimensions. We must check the license terms before we use or quote any conversation.

## 6. Persuasion theory (links only)

These sources have no local file. For the two psychology papers we read only the PubMed abstract, and for the other three only the web page linked.

### Aristotle's Rhetoric, entry in the Stanford Encyclopedia of Philosophy

Christof Rapp, entry copyright 2022. [plato.stanford.edu/entries/aristotle-rhetoric](https://plato.stanford.edu/entries/aristotle-rhetoric/)

The entry's section 5 treats the three means of persuasion: through the character of the speaker (ethos), the emotions of the hearer (pathos), and the argument itself (logos).

> "The methodical core of Aristotle's Rhetoric is the theorem that there are three 'technical' pisteis, i.e. 'persuaders' or 'means of persuasion'."

Why it matters for us: The split by who speaks, how the listener feels, and what is argued is a first check that a taxonomy has no large gap.

### Cialdini and Goldstein 2004: Social influence: compliance and conformity

Robert B. Cialdini and Noah J. Goldstein. *Annual Review of Psychology* 55:591-621. [doi:10.1146/annurev.psych.55.090902.142015](https://doi.org/10.1146/annurev.psych.55.090902.142015) · [PubMed 14744228](https://pubmed.ncbi.nlm.nih.gov/14744228/)

> "targets are motivated to form accurate perceptions of reality and react accordingly, to develop and preserve meaningful social relationships, and to maintain a favorable self-concept"

Why it matters for us: The three goals are three things a persuader can work on. Which of them has an analog in an LLM is an open question for our taxonomy.

### Cialdini's seven principles of persuasion (Influence at Work)

[influenceatwork.com/7-principles-of-persuasion](https://www.influenceatwork.com/7-principles-of-persuasion/) · the book *Influence* was not opened

The page lists reciprocity, scarcity, authority, consistency, liking, social proof, and unity.

> "My own research has identified seven of these shortcuts as universals that guide human behavior"

Why it matters for us: Two of Prof. Sun's factors, claimed authority and social consensus, match two of these principles.

### Elaboration likelihood model (Wikipedia)

[Wikipedia, revision 1388453813 of 2026-11-28](https://en.wikipedia.org/w/index.php?title=Elaboration_likelihood_model&oldid=1388453813) · the original source, Petty and Cacioppo, was not opened, so cite them only after reading them

> "The ELM proposes two major routes to persuasion: the central route and the peripheral route."

Why it matters for us: The elaboration likelihood model (ELM) separates persuasion through careful thought about the arguments (central route) from persuasion through cues such as the source's apparent expertise (peripheral route). That split may line up with the line between valid persuasion and sycophancy, which is a hypothesis we have not tested.

### Feinberg and Willer 2015: From gulf to bridge: when do moral arguments facilitate political influence?

Matthew Feinberg and Robb Willer. *Personality and Social Psychology Bulletin* 41(12):1665-1681. [doi:10.1177/0146167215607842](https://doi.org/10.1177/0146167215607842) · [PubMed 26445854](https://pubmed.ncbi.nlm.nih.gov/26445854/)

> "political arguments reframed to appeal to the moral values of those holding the opposing political position are typically more effective"

Why it matters for us: Moral reframing is a persuasion move specific to politics, and it has a direction (toward liberal or conservative values), so it is a natural candidate for a left-right factor.

## Adding a source

1. Save the PDF in `pdf/` under the naming rule above, or a snapshot in `web/` if the page may change.
2. Add an entry to the right group, with the version, links, a summary from the abstract, one quote copied from the PDF, and the read status.
3. Check the quote against the PDF text before you commit.
4. If you read the paper properly, write a note in [../paper-notes/](../paper-notes/_template.md) and link it here.
