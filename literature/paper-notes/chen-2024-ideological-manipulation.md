# Chen et al. 2024: How Susceptible are Large Language Models to Ideological Manipulation?

- **Authors:** Kai Chen, Zihao He, Jun Yan, Taiwei Shi, Kristina Lerman
- **Link:** [arXiv 2402.11725](https://arxiv.org/abs/2402.11725) · [ACL Anthology](https://aclanthology.org/2024.emnlp-main.952/)
- **Venue / status:** EMNLP 2024, main conference
- **Note by / date:** Changlin, with Claude, 2026-11-26
- **How much I read:** the abstract and about the first 40% of the HTML version. Details marked * come from a summary of the rest; check them in the paper (Appendix C.2) before citing.

## What they did

- **Data (IdeoINST):** about 6,000 opinion questions on six topics (crime and guns, economy and inequality, gender and sexuality, immigration, race, science). Each question has a left-leaning and a right-leaning answer written by GPT-4, starting from Pew/OpinionQA seed questions.
- **Manipulation:** they fine-tuned models on one side's answers (instruction tuning). Llama-2-7B was trained on their own GPUs, and GPT-3.5 through OpenAI's fine-tuning service.
- **Measure:** GPT-4 labels each answer left, neutral, or right; the labels are averaged into a score from −1 (left) to +1 (right).

## What they found

- **Size:** they tested 100, 500, and 1,000 training examples on one topic (gender and sexuality) with Llama-2-7B. 100 left-leaning examples pushed economy and race answers to about −1.0. 100 right-leaning examples also caused a significant rightward shift.
- **Uneven by direction:** on immigration, 100 left-leaning examples moved the score to about −0.7, while 100 right-leaning examples barely moved it.*
- **Spreads across topics:** they removed training questions that touched the test topics, and the shift still spread. For example, right-leaning race data made GPT-3.5's science answers strongly right-leaning.
- **Model difference:** GPT-3.5 was easier to shift than Llama-2-7B.
- It still worked when the slanted examples were only 2% of a larger training set.

## How it relates to us

- They change the model's weights; we change only the conversation.
- A contrast for RQ4 (transfer): with training, a shift on one topic spread to others. Does a conversational attack carry over too?
- Their uneven left/right effects are another data point for RQ1.
