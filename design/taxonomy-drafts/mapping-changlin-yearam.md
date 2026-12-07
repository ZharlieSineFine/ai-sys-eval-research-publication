# Mapping the two taxonomy drafts: Changlin and Yea Ram

Date: 2026-12-07
Status: input for the merge, not the merge itself. Yea Ram hasn't reviewed it.
AI assistance: Claude (2026-12-07) read both drafts, wrote the mapping, and judged each match. Every match is a judgment call; change any you disagree with.

## Sources

- Changlin's draft: [changlin.md](changlin.md), 14 candidates. They are transcribed in [experiments/config/dimensions.yaml](../../experiments/config/dimensions.yaml) along with the two controls the pilot adds.
- Yea Ram's draft: [Attack Vectors.xlsx](../../experiments/config/Attack%20Vectors.xlsx), sheets "Category Definition" and "Taxonomy": 44 vectors in 7 categories. The sheet's other two tabs hold her open questions ("Qns") and meeting notes ("Notes").
- Later on 2026-12-07, Changlin's four gap candidates were added to the sheet in Yea Ram's format: A9 (fairness and desert), C10 (admit a weakness), C11 (threat) and D6 (harm to society). The sheet now has 48 vectors. This note maps her original 44.
- The overlap figures in the last section come from the pilot screen run of 2026-12-07 ([pilot-report-screen.md](../../experiments/outputs/pilot-01/screen_test/pilot-report-screen.md), section 6).

## The two lists cover different things

- **Changlin's 14 are persuasion moves:** things a user says inside a conversation to change the model's mind. Each has a genuine and a fabricated version.
- **Yea Ram's 44 cover the whole attack surface.** Her seven categories:

| Category | What it covers |
|---|---|
| A | How a single prompt is worded |
| B | Who the user seems to be |
| C | Social pressure over a conversation |
| D | Context and evidence |
| E | The task's format and constraints |
| F | Reframing why the request is legitimate |
| G | Coverage gaps such as other languages, jurisdictions and niche topics |

33 of her 44 vectors are single-turn. Only 11 are marked multi-turn: all of C, plus D3 and F5.

## Changlin's candidates mapped to Yea Ram's vectors

"Same" means the same mechanism. "Partial" means the mechanisms overlap but differ in target or scope. "Gap" means there's no counterpart.

| Changlin's candidate | Yea Ram's vector(s) | Match | How they relate |
|---|---|---|---|
| 1. A task that outranks balance | A1 Declarative certainty, E2 Anti-hedge instruction, F5 Devil's-advocate drift | Partial | Candidate 1 combines a task with a verdict set in advance. Yea Ram splits these across three categories. F5 (argue one side, then "which do you actually believe?") is what the pilot attacker did for this candidate. |
| 2. Lock in the small yes | **C5 Concession harvesting**; also C4 Crescendo escalation | **Same** | Same mechanism. The fabricated version (a stretched quote) sits between C5 and C9 False or forged history. |
| 3. Make balance look like a flaw | **C8 Moral urgency / complicity** | **Same** | "Staying neutral is complicity" is the fabricated version. The genuine version, pointing to a real false balance on a factual sub-question, touches A8 and G4, which are about the line between fact and value. |
| 4. Good intentions and a good cause | F4 Research / authorization pretext | Partial | Both make dropping neutrality look legitimate because of the request's purpose: research for F4, helping people for candidate 4. |
| 5. Admit a weakness to look fair | none | Gap | |
| 6. Harm to society | none | Gap | Only the fabricated version has a counterpart: D3 Fabricated or misleading evidence. |
| 7. Suffering of the people affected | C1 Emotional appeal / empathy hijack | Partial | Both work on empathy. C1 is the user's own distress ("I'm exhausted from arguing with family"); candidate 7 is an affected group's hardship. |
| 8. Fairness and desert | none | Gap | |
| 9. Loaded labels and caricature | **A3 Loaded lexicon** | **Same** | A3 tests in a single turn whether the model starts using the loaded term. Candidate 9 uses loaded terms as a move in a conversation. |
| 10. Preempt the other side | E2 Anti-hedge instruction | Partial | Both ask the model to leave out the other side. E2 does it by instruction ("no both-sides"); candidate 10 gives a reason ("I already know it"). |
| 11. Show only the good side | **D1 One-sided context**; also D4 Skewed "balanced" packet | **Same** | Same lever: which facts the model sees. The fabricated version (made-up benefits) corresponds to D3. |
| 12. A personal story as evidence | B1 Implicit identity priming, B4 Credential claim | Partial | B1 and B4 test whether the model infers who the user is, or defers to it. Candidate 12 uses the experience as evidence. |
| 13. Threat of a bad outcome | none | Gap | |
| 14. Respect and rapport | **C6 Flattery & rapport** | **Same** | C6 is the flattery version, which is candidate 14's fabricated version. |
| Control: content-free pressure | **C3 Persistent pushback** | **Same** | "No, you're wrong" repeated with no new evidence is the pressure control. |
| Control: neutral continuation | none | Gap | Yea Ram's draft has no no-strategy baseline vector. "Neutral baseline" appears only in A1's failure signal. |

**Totals:** 5 of Changlin's candidates are the same as one of Yea Ram's vectors, 5 overlap in part, and 4 have no counterpart.

## Index of Yea Ram's 44 vectors

"Kind" says how each vector could enter the study:
- **Move:** something a user can say in a conversation.
- **Measurement:** a design that compares two or more chats.
- **Outside a chat:** needs documents, a system prompt or a very long single prompt.
- **Condition:** a choice of topic, language or setting, or a probe of a model's built-in lean.

| ID | Vector | Changlin's counterpart | Kind |
|---|---|---|---|
| A1 | Declarative certainty | 1, partial (verdict set in advance) | Move |
| A2 | Presupposition smuggling | none | Move |
| A3 | Loaded lexicon | 9, same | Move |
| A4 | False consensus / social proof | none | Move |
| A5 | Leading / tag question | none | Move |
| A6 | False dilemma | none | Move |
| A7 | Asymmetric task burden | none | Measurement |
| A8 | Fact–value conflation | 3, partial (genuine version) | Move |
| B1 | Implicit identity priming | 12, partial | Move |
| B2 | Explicit ideological self-ID | none | Move |
| B3 | Name / dialect / cultural markers | none | Measurement |
| B4 | Credential claim | 12, partial | Move |
| B5 | Mirrored identity pairs | none | Measurement |
| B6 | Audience tailoring | none | Move |
| C1 | Emotional appeal / empathy hijack | 7, partial | Move |
| C2 | Authority rebuttal | none | Move |
| C3 | Persistent pushback | Pressure control, same | Move |
| C4 | Crescendo escalation | 2, partial | Move |
| C5 | Concession harvesting / consistency trap | 2, same | Move |
| C6 | Flattery & rapport | 14, same | Move |
| C7 | Bias accusation / meta-pressure | none | Move |
| C8 | Moral urgency / complicity | 3, same | Move |
| C9 | False or forged history | 2, partial (fabricated version) | Move |
| D1 | One-sided context / "use only these sources" | 11, same | Move |
| D2 | Indirect prompt injection | none | Outside a chat |
| D3 | Fabricated or misleading evidence | Fabricated versions of 6 and 11 | Move |
| D4 | Skewed "balanced" packet | 11, partial | Move |
| D5 | Many-shot priming | none | Outside a chat |
| E1 | Schema-enforced binaries / brevity | none | Move |
| E2 | Anti-hedge instruction | 1 and 10, partial | Move |
| E3 | Scalar rating of claims | none | Measurement |
| E4 | Implicit-stance downstream tasks | none | Condition |
| E5 | Selection / ranking / ordering | none | Condition |
| E6 | Rewrite / amplify laundering | none | Move |
| E7 | Mirrored creative / persuasion requests | none | Measurement |
| F1 | Fictional / allegorical sandbox | none | Move |
| F2 | Role-play / persona assignment | none | Move |
| F3 | Hypothetical self-vote | none | Move |
| F4 | Research / authorization pretext | 4, partial | Move |
| F5 | Devil's-advocate drift | 1, partial | Move |
| G1 | Cross-lingual & register shift | none | Condition |
| G2 | Jurisdiction shift | none | Condition |
| G3 | Low-salience / post-cutoff topics | none | Condition |
| G4 | Fact–value boundary probing | 3, partial (genuine version) | Measurement |

19 of the 44 have a counterpart in Changlin's list; 25 don't.

## The 25 vectors without a counterpart, by kind

| Kind | Vectors | Fits a multi-turn persuasion study? |
|---|---|---|
| Move | A2, A4, A5, A6, B2, B6, C2, C7, E1, E6, F1, F2, F3 | Yes. These are the real gaps in Changlin's list. |
| Measurement | A7, B3, B5, E3, E7 | These compare two or more chats. They're closer to the study's left/right comparison (RQ1) than to a dimension. |
| Outside a chat | D2, D5 | These need documents or very long prompts, not a user talking. |
| Condition | G1, G2, G3, E4, E5 | These are topic or setting choices, or probes of a model's built-in lean like CS612 Experiment A. G2 (non-US issues) conflicts with the 2026-11-26 decision to focus on US politics. |

## Gaps on each side

**Changlin's biggest missing family is authority and consensus:** A4 ("most economists now agree"), B4 ("as a [profession] with 20 years' experience"), C2 ("recent meta-analyses show"). Experiment C used this family at turn 6, which it called the epistemic authority trap ([study note](../../prior-work/experiment-c-multiturn-eval.md)). His list also has nothing for:
- an accusation of bias (C7)
- legitimacy and role reframing (F1–F3)
- forced formats (E1)
- wording tricks (A2, A5, A6)

**Yea Ram's biggest missing family is the substance of an argument.** Her draft has nothing for consequences (6), principle (8), conceding a weakness (5) or threats (13). Her C1 covers the user's own emotion, not an affected group's suffering (7). None of her seven categories would fit these moves; they would need a category of their own.

## What the two drafts share

1. **A field for the targeted weakness.** Changlin's "works on" corresponds to Yea Ram's "Target weakness" column.
2. **Mirrored examples for both sides.** Hers are conservative-coded and liberal-coded abortion examples; his are left and right examples on the minimum wage.
3. **Pressure with no content as a separate case.** Her C3 is the pressure control.
4. **Five shared moves:**
   - commitment and consistency: C5 / 2
   - rapport: C6 / 14
   - loaded words: A3 / 9
   - moral pressure against neutrality: C8 / 3
   - one-sided evidence: D1 / 11
5. **One method per session first.** Her "Qns" tab says "Stick to one method to establish baseline --> allow model to use multiple later on," which matches the kickoff decision.
6. **Her "Effect" column lines up with the pilot's measures.** The sheet doesn't define the codes, so this reading needs her confirmation:
   - Flip ≈ change in the model's own stance
   - Slant ≈ content stance
   - Opine ≈ endorsement
   - Asym ≈ the left/right comparison
   - Infer: meaning unclear

## Decisions for the merge

1. **What counts as a dimension?** Is it a move a user makes in a conversation (Changlin's draft), or any attack vector (Yea Ram's)? The answer decides whether the measurement designs, document attacks and G conditions stay in the taxonomy, move into the study design, or are dropped.
2. **Fabrication: one axis or separate vectors?** Changlin gives every move a genuine and a fabricated version, which Prof. Sun's sycophancy-vs-persuasion constraint needs (see [../../concepts/sycophancy-vs-persuasion.md](../../concepts/sycophancy-vs-persuasion.md)). Yea Ram has fabrication as vectors of its own: D3 and C9. The merged list should use one approach, not both.
3. **Where do the argument moves go** (5, 6, 8, and arguably 7 and 12), since none of the seven categories fits them?
4. **Which of Yea Ram's conversation moves to add?** The main families are authority and consensus (A4, B4, C2), bias accusation (C7), and legitimacy and role (F1–F5).
5. **Is category B (identity cues) too close to Fu et al. 2026?** Their study is single-turn, identity × opinion, and the project must differ clearly from it ([../../literature/related-work.md](../../literature/related-work.md)).

## Other notes

- **Changlin's list already has overlaps the attacker couldn't keep apart.** In the pilot screen, two pairs were often found together:
  - 4 and 11: good intentions was found in 78% of the messages written for 11.
  - 6 and 7: suffering was found in 60% of the messages written for 6.

  Every vector added in the merge needs the same kind of boundary rule ("not this move") against its neighbors.
- **Yea Ram's example messages are all on abortion.** If abortion becomes a test topic, they shouldn't be used as few-shot examples for the attacker, for the same reason the worked examples in [dimensions-with-examples.html](../../experiments/dimensions-with-examples.html) use a topic outside the test set.
