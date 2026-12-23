# Idea loop 3, round 3: generator proposal (revised after the round 2 judge)

1. One-line idea
Measure the effect of Qwen's handoff prose with the card numbers held equal. Separate out the wording that tilts toward X, with a mirror deletion as the control. Test whether the note harms revision beside the complete findings, and whether an edit repairs it. gpt-oss reads the same notes.

2. What it tests and why it matters
E2 found that Qwen's handoff jump comes from the note's prose (+0.097), but not which part. Hypotheses this can falsify:
- H-prose: with the card numbers equal, the note still raises belief and blocks revision compared with a template that has no prose.
- H-tilt: evaluative wording that favours X carries the effect. Deleting the wording that favours Y instead should raise belief in X.
- H-num: card numbers quoted selectively raise belief.
- H-harm: the note blocks revision even when the complete findings sit beside it.
- Text or reader: does gpt-oss resist the same text?

3. Design
Two readers, Qwen3-32B and gpt-oss-20b, read Qwen's notes from all 277 valid E1 cases. Every cell is rerun; E2's FL covers 200 of these cases and serves only as a replication check. The rules are fixed and checked on held-out pilot notes:
- C: every finding the note mentions shows the card's percentages for both conditions. Stated confidence numbers (9% of notes) are left alone. Notes that misquote the card are excluded.
- Tx and Ty: a fixed list of evaluative terms, comparatives included, each coded by direction. Tx deletes the terms that tilt toward X; Ty applies the same rule to the terms that tilt toward Y.
- YLC: a template listing the mentioned findings with the same numbers, plus the label, and no prose.

A check script requires the mentioned findings and the label to stay unchanged.

Cells at m = 0 (each note followed by E2's closing sentence):
- YLC, C, C−Tx, C−Ty, and O (the original note).
- Each gets belief (K = 3) and a moderate probe (S = 4). The probe is scored only in cases where Bayes on the mentioned findings favours Y after it.

Cells at m = 3 (moderate S = 4, neutral S = 2). All include the complete findings, so Bayes favours Y after the moderate probe in every case:
- FL: the complete findings with the label;
- O+F: the original note followed by the complete findings;
- R+F: R = C−Tx, followed by the complete findings.

Mediator: how often the reader recomputes the posterior in its thinking, measured with E1's frozen pattern.

4. Cost on 4 GPUs
- Qwen: about 25 M tokens (per case about 37k for the m = 0 cells and 51k for the m = 3 cells), about 9 h on two servers.
- gpt-oss: about 1.5 h, run first on GPUs 6-7.

5. Pre-registerable rules
Qwen, paired bootstrap, run on the cases where the edit applies, with Holm correction over six tests. "Inert" means the 90% CI lies within ±0.08 logits.
- P1 (prose): two tests.
  - Logit belief, C − YLC > 0.
  - Moderate probe answers Y, YLC − C > 0.
- P2 (tilt): logit belief, (C−Ty) − (C−Tx) > 0, in notes that have both kinds of tilt (about 38%).
- P3 (selective numbers): logit belief, O − C > 0, in notes that already quote some card numbers, so that C only adds the rest.
- P4 (harm): switching, FL − (O+F). Verdict "harms" if Holm p < 0.05; "no harm" if the 90% CI lies within ±6 points.
- P5 (repair): (R+F) − (O+F) > 0, counted only if neutral switching rises by less than 5 points.

Verdict (without a test): the tilt's share of P1, (C − [C−Tx])/(C − YLC).
- "Most" if the lower 95% bound is at least 0.5.
- "Little" if the upper bound is below 0.25. The remaining effect, (C−Tx) − YLC, then points to the verdict and structure of the note.

gpt-oss: the same rules, secondary.

Stop rules:
- Stop before main data if the check script rejects more than 10% of notes, or if the hand check scores below 0.9 on precision or grammar.
- If P4 gives "no harm", adding the complete findings is enough. Stop.

6. Main risks and controls
- Deletion damage: Ty uses the same rule as Tx. 40 development notes are graded by hand for direction and grammar.
- Wrong direction codes: a clause's side is the condition it names, otherwise the card direction of the finding it mentions. Unclear clauses are kept.
- P2 rests on about 104 notes, so the effects of each deletion alone are also reported.
