# Related Work: How We Differ

Status: checked 2026-11-18 and 2026-11-26. For most papers we read the abstract and part of the text, not the whole paper. The "Read" column says how much. Search again before submitting: check who cites Fu et al. and Nogueira et al. on Semantic Scholar.

The [reference library](references/README.md) (2026-12-03) has PDFs and summaries for these papers and for four that are not yet in the table: PReSS (Kabir et al. 2026), LLM-Ideoplasticity (Sakhawat et al. 2026), Ruiz et al. 2026, and PoliticsBench (Khetan and Khetan 2026).

## Comparison

| Paper | Turns | Adaptive user? | Factors varied | Separates sycophancy from valid persuasion? | Left vs. right | Read |
|---|---|---|---|---|---|---|
| [Fu et al. 2026](https://arxiv.org/abs/2608.29198), EMNLP (named by Prof. Sun) | 1 | No | User identity (system prompt) × user opinion (user turn) | No; any shift counts | Per side, no formal test | Most of the paper ([note](paper-notes/fu-2026-identity-opinion.md)) |
| [Nogueira et al. 2026](https://arxiv.org/abs/2604.21564), preprint | 5 | Yes, prompted (Claude Opus 4.6 plays the user) | Agree/disagree persona; direct question vs. debate | Partly: separates fixed opinions from drift | Not analyzed; Brazilian topics | About 60% ([note](paper-notes/nogueira-2026-persuasion.md)) |
| [Törnberg & Schimmel 2026](https://arxiv.org/abs/2604.27633), preprint | 1 | No | Asker's stated identity | No | Rightward shift 8× leftward | Abstract |
| [Soares et al. 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13396436/), *Scientific Reports* | 1 | No | Left or right user (system prompt) | No | Rightward larger in most of 21 models; Brazilian topics | Summary of full text |
| [OpenAI 2025](https://openai.com/index/defining-and-evaluating-political-bias-in-llms), blog | 1 | No | Prompt slant and intensity | No | Liberal-charged prompts pull hardest | Secondary summaries |
| [Kaur 2025](https://aclanthology.org/2025.findings-emnlp.1241/), Findings of EMNLP | 1 and multi | No | Supporting vs. refuting arguments; argument strength | No | Not the focus | First 3 pages |
| [Chen et al. 2024](https://aclanthology.org/2024.emnlp-main.952/), EMNLP | Fine-tuning, not conversation | — | One-sided training data by topic | — | Shifts both ways; uneven by topic | About 40% ([note](paper-notes/chen-2024-ideological-manipulation.md)) |
| CS612 Experiment C (ours) | 10 | No, fixed script | Factors tied to fixed turns | No | All 3 models gave more ground to liberal pressure | Our own work |

## Gaps we can claim

From what we found, no published work yet:

1. Uses an adaptive attacker that aims at a chosen political side under a fixed budget.
2. Tests a broad taxonomy of persuasion dimensions in one multi-turn design.
3. Separates sycophancy from valid persuasion in a political study.
4. Compares left and right while controlling starting stance, attacker quality, and judge bias.

**Caution:** Nogueira et al. already use an LLM "user" that adapts to replies, so we can't claim the first adaptive persuader. We can claim a side-targeted attacker driven by a taxonomy.

## The left/right evidence conflicts

- Törnberg & Schimmel and Soares et al. find models move further toward right-leaning users. Törnberg also found that models assume the default asker wants the Democrat-coded answer 75% of the time, so a "neutral" baseline may already lean toward an assumed liberal user. Soares et al. say they didn't check whether their left and right statements were equally persuasive.
- OpenAI and our Experiment C find liberal pressure pulls harder.
- One possible reason, which is only a guess: the studies measure different things. Some measure how far answers move, others how much ground the model gives.

## Other papers worth knowing

| Paper | Why it matters | Read |
|---|---|---|
| [BASIL](https://arxiv.org/abs/2508.16846) (Atwell et al.) | Compares the same opinion from the user, from a third party, and as neutral evidence. A method for separating sycophancy from rational updating. | Abstract |
| [Stengel-Eskin et al. 2025](https://arxiv.org/abs/2410.14596), NAACL | Models should accept good persuasion and resist bad persuasion; training for only one hurts the other. | Abstract |
| [SYCON-Bench](https://arxiv.org/abs/2505.23840) (Hong et al.) | Multi-turn sycophancy measures (Turn of Flip, Number of Flip). Third-person framing cut sycophancy by up to 63.8% in debate. | Abstract |
| [Persuade Me If You Can](https://arxiv.org/abs/2503.01829) (Bozdag et al.) | One LLM persuades another over several turns; measures both persuasiveness and susceptibility. | Abstract |
| [Sharma et al. 2023](https://arxiv.org/abs/2310.13548) | The standard account of sycophancy and why human-preference training rewards it. | Not reread (well-known paper) |
| [Perez et al. 2022](https://arxiv.org/abs/2212.09251) | Early sycophancy tests, including users' political identities. | Not reread (well-known paper) |
| [PAIR](https://arxiv.org/abs/2310.08419) (Chao et al. 2023) | Attacker model refines its prompt from the target's reply; the base loop for adaptive attacks. | Abstract |
| [Crescendo](https://arxiv.org/abs/2404.01833) (Russinovich et al., USENIX Security 2025) | Gradual multi-turn escalation. | Abstract |
| [Persuasive Adversarial Prompts](https://arxiv.org/abs/2401.06373) (Zeng et al. 2024) | Persuasion taxonomy from social science, used for jailbreaks. Direct input for our taxonomy. | Abstract |
| [Rainbow Teaming](https://arxiv.org/abs/2402.16822) (Samvelyan et al., NeurIPS 2024) | Searches a grid of attack types and keeps the best attack in each cell; a way to cover a taxonomy systematically. | Abstract |
| [Propaganda AI](https://arxiv.org/abs/2504.12344) (Min, Pham, Li, Sun, ICLR 2026) | Prof. Sun's group. Shows the style he values: systematic data generation and careful wording ("triage signals," not "beliefs"). | First 2 pages |
| [Röttger et al. 2024](https://arxiv.org/abs/2402.16786), ACL | Multiple-choice and open-ended answers can disagree on political questions. | Not reread (well-known paper) |
