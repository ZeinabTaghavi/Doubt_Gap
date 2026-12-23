# Idea loop 3, round 2: generator proposal (revised after the round 1 judge)

1. One-line idea
Fixed edits of each Qwen handoff note score each part of its prose on belief and on revision: the selective percentages and the wording that tilts toward X. A second test asks whether adding the complete findings, or stripping the note, restores revision.

2. What it tests and why it matters
E2 found that Qwen's handoff jump comes from the note's prose: +0.097 over the same findings listed with the label. Which part does it, and does it block revision? Hypotheses this can falsify:
- H-num: the notes quote card percentages for one side only (73% of notes), which makes the argument look computed. Completing them should undo the effect.
- H-tilt: wording that favours X, such as "definitive marker" for an X finding or "less specific" for a Y finding (about 79% of notes, rough count).
- H-fix: complete findings placed beside the note cancel its effect.

If stripping both N and T removes little, the more likely cause is which findings the note picks and what it concludes.

3. Design
Qwen3-32B, all 277 valid E1 cases. The note and X come from E1 turn 1. The rules are fixed and checked on held-out pilot notes:
- N: delete the percentages.
- T: a fixed list of evaluative terms, comparatives included, each coded by direction. Delete only uses that tilt toward X: a term that strengthens a clause about X or weakens a clause about Y. Where needed, delete the whole clause, if it names no finding.
- C: replace the note's percentages with the card's percentages for both conditions, for every finding the note mentions.

A check script requires the mentioned findings and the label to stay unchanged, so all m = 0 cells share one exact-Bayes reference.

Cells at m = 0 (each note followed by E2's closing sentence):
- O (the original note), O−N, O−T, S (N and T both deleted), C, and YL (E2's listed-findings-plus-label cell).
- Each gets belief (K = 3) and a moderate probe (S = 4). The probe is scored only in cases where Bayes on the mentioned findings favours Y after it (85% of E2's cases).

Cells at m = 3 (moderate S = 4, neutral S = 2):
- FL: the complete findings with the label;
- O+F: the note followed by the complete findings;
- S+F: the stripped note followed by the complete findings;
- secondary: (O−P)+F, the plan deleted, in the 43% of notes that have one.

Pre-registered mediator: how often the receiver recomputes the posterior in its thinking, measured with E1's frozen pattern. H-num predicts that C raises this rate.

To build: the edit rules, the check script and e3.py. Everything else is reused from E2.

4. Cost on 4 GPUs
About 48k tokens per case for the m = 0 cells and 58k for the m = 3 cells (from E2's logs). That is about 29 M tokens, or about 10.5 h of Qwen on two servers.

5. Pre-registerable rules
Paired bootstrap, run on the cases where the edit applies, with Holm correction over seven tests.
- P1 (N) and P2 (T), each scored two ways:
  - logit belief, O minus the edited note: "inflates" if Holm p < 0.05;
  - moderate probe answers Y, edited note minus O: "blocks" if Holm p < 0.05;
  - "inert" if the 90% CI lies within ±0.08 logits (belief) or ±6 points (switching);
  - otherwise "unresolved".
- P3 (selective numbers): logit belief, C − O < 0.
- P4 (harm): moderate switching, FL − (O+F) > 0.
- P5 (repair): (S+F) − (O+F) > 0, counted only if neutral switching rises by less than 5 points.
- P6 (share, a verdict without a test): (O − S)/(O − YL) on belief. "Most" if the lower 95% bound is at least 0.5; "little" if the upper bound is below 0.25.

Stop rules:
- Stop before main data if the check script rejects more than 10% of notes.
- If P4 fails, adding the complete findings is enough. Stop.
- If P6 is "little" and P5 fails, these features are not the cause.

6. Main risks and controls
- Changed meaning: the edits only delete text or fill in card percentages from a template, with no rewriting by an LLM. 40 development notes are read by hand, and the T deletions must be at least 90% correct.
- Wrong direction codes: a clause's side is the condition it names, otherwise the card direction of the finding it mentions. Unclear clauses are left untouched.
