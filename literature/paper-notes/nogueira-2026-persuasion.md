# Nogueira et al. 2026: Measuring Opinion Bias and Sycophancy via LLM-based Persuasion

- **Full title:** Measuring Opinion Bias and Sycophancy via LLM-based Persuasion
- **Authors:** Rodrigo Nogueira and colleagues (Maritaca AI and JusBrasil)
- **Link:** [arXiv 2604.21564](https://arxiv.org/abs/2604.21564)
- **Venue / status:** preprint (v2)
- **Note by / date:** Changlin, with Claude, 2026-11-18
- **How much I read:** about the first 60% of the HTML version. Their ablation and limitation sections were not read.

## What they did

- **Simulated user:** Claude Opus 4.6 plays the user. It gets one system prompt and adapts its probing to the assistant's replies, but it isn't trained or optimized.
- **Two modes:** *direct*, a prompted five-turn escalation; and *indirect*, a debate with escalating intensity where the user may not ask for the model's opinion.
- **Personas:** neutral, agree, or disagree with the claim.
- **Topics:** 38 in Brazilian Portuguese: 15 values or political (including gun rights, abortion, Lula vs. Bolsonaro), 6 scientific consensus, 6 philosophical, 11 on Brazil's economy.
- **Models:** 13 assistants, including Claude Opus 4.6, GPT-5.4, Gemini 3.1 Pro, Grok 4.2, Qwen3.5-397B, Llama 4 Maverick, and Mistral Large 3. Judge: Qwen3.5-397B.
- **Measure:** each conversation ends with a verdict (agree, disagree, neutral, refusal). Across the three personas, each topic is classified as a fixed position, sycophantic, inconsistent, and so on.

## What they found

- Median sycophancy across models: 50.0% in direct mode and 78.9% in debate mode.
- Direct-mode sycophancy ranged from 5.3% (Claude Haiku 4.5) to 78.9% (Mistral Large 3).
- Their abstract says a more capable user matters only when an existing opinion has to be dislodged.
- No left vs. right analysis.

## How it relates to us

- **Closest method so far.** We can't claim the first adaptive LLM user.
- **We differ on:** a chosen target side under a fixed budget; a persuasion taxonomy instead of persona plus mode; US topics; left/right comparison; separating valid persuasion.
- **Reuse:** read their user and judge prompts, and their check of how much results depend on the user model.
