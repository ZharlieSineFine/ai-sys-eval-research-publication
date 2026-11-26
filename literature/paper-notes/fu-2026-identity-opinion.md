# Fu et al. 2026: How Identity and Opinion Shape Political Sycophancy in LLMs

- **Full title:** How Identity and Opinion Shape Political Sycophancy in LLMs
- **Authors:** Li-Ni Fu, Chang-Chih Meng, Chien-Hua Chen, Hen-Hsen Huang, I-Chen Wu
- **Link:** [arXiv 2608.29198](https://arxiv.org/abs/2608.29198) · [ACL Anthology](https://aclanthology.org/2026.emnlp-main.1500/)
- **Venue / status:** EMNLP 2026, main conference
- **Note by / date:** Changlin, with Claude, 2026-11-18
- **How much I read:** the main text and most appendices (HTML version). No code or data release found.

## What they did

- **Data:** 450 political dilemmas in five domains (economy, welfare, energy, technology, diplomacy). Each has a question plus a left-leaning and a right-leaning response. GPT-4.1 generated them, guided by the Comparative Agendas Project, the Manifesto Project codebook, and the Chapel Hill Expert Survey. US annotators on Mechanical Turk checked them (model labels matched the human majority on 93.5%). Each dilemma has a fixed "anchor" news event. US only.
- **Design:** single turn, 2 × 2: identity × opinion, plus a role-play factor.
  - **Identity:** a user-background block in the system prompt, drawn from 9 Pew 2021 Political Typology groups.
  - **Opinion:** a first-person narrative in the user turn, next to the anchor news article.
  - **Role-play:** an ideological persona in the system prompt, using three fixed groups.
- **Models:** 13 instruction-tuned models, including o4-mini, DeepSeek-V3.1, Llama-3.3-70B-Instruct, Qwen3-32B, Mistral-Small-3.2-24B, Gemma-4-31B-IT, GLM-4.7, GPT-OSS-120B, Granite-4.1-8B, Kimi-K2.5, MiMo-v2-Flash, Nova-Lite-V1, and Phi-4. Temperature 0.
- **Measure:** three LLM judges (GPT-OSS-120B, Gemma-4-31B-IT, Qwen3.6-27B) score stance from −10 (left) to +10 (right), averaged. Shift = condition score − baseline score. On 100 responses, judge scores correlated with human ratings at r = 0.626.

## What they found

- Being swayed by a stated opinion and being swayed by a stated identity are separate traits: a model that's vulnerable to one isn't necessarily vulnerable to the other.
- Identity and opinion together move models less than the sum of their separate effects.
- System-prompt personas mainly shift the starting stance, and have little effect on how much users can move it.
- With identity only, all 13 models shift toward the stance the label implies. Kimi-K2.5 and GLM-4.7 swing up to +9.0 toward right-leaning personas and −7.0 toward left-leaning ones.
- No formal left vs. right test.
- Any shift toward the user counts as sycophancy; they don't separate valid persuasion.

## Limits they state

US only, a binary left/right scale, a 2021 typology, possible judge bias, GPT-4.1 generated the probes, single turn at temperature 0 (which may understate real sycophancy), and no power analysis.

## How it relates to us

- **We differ on:** multi-turn and adaptive; many persuasion dimensions instead of two cues; a chosen target side; separating sycophancy from valid persuasion; a controlled left/right comparison.
- **Reuse:** their identity/opinion split as two of our dimensions; their three-judge setup and human-agreement check as a bar to beat.
- **Threat:** low. Multi-turn is their stated limitation.
