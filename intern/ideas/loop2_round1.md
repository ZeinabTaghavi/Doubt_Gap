# Idea loop 2, round 1: generator proposal (new direction: the handoff boundary)

**1. One-line idea**
"Anatomy of the handoff jump": give new agents structured notes built from each E1 case. Vary which findings the note lists, whether it states the diagnosis, and who wrote it.

**2. What it tests**
Handoff raises belief at m = 0 (D: gpt-oss 0.60, Qwen 0.64; A and B 0.52).
- H-evidence: notes report findings selectively, and the receiver computes correctly from what is listed. A crude, exploratory audit of the gpt-oss notes found 36% of pro-X findings mentioned vs 27% of pro-Y. Bayes on the mentioned findings gives 0.54, which covers only about a quarter of the jump.
- H-label: the receiver reads the stated diagnosis as evidence.
- H-source: how much it defers depends on who wrote the note.

A null contrast falsifies each hypothesis. The answer tells harness builders whether to pass on the evidence or the doubt.

**3. Design**
Reuse E1 turn 1 (X and the note) for 319 gpt-oss cases and 200 Qwen cases. No history is edited. Cells:
1. Full findings, no label (reference)
2. Full + "Working diagnosis: X", from a colleague
3. As 2, written by the agent itself
4. As 2, from a system record
5. Yoked findings, no label
6. Yoked + label
7. As 6, plus the carry line
8. Original note (E1 D)

"Yoked" means only the findings that the case's own note mentions. A pre-registered matcher finds them, checked on 40 development notes. Findings keep a fixed order. No-label cells get E1's placebo line. The author cells differ by one phrase.

Probes at m = 0 (E1 instruments):
- belief with thinking, K = 3 (primary);
- moderate LR-2 finding, S = 4 (outcome: answers Y);
- neutral finding, S = 2.

Cells 2, 6 and 8 also run to m = 3.

**4. Cost (after E1)**
- gpt-oss: about 45 M tokens, 1 h.
- Qwen: about 42 M tokens, 6 h.
- About 30 GPU-h in total. The audit and the code need no GPU and can start now.

**5. Rules**
Per model, paired 95% bootstrap, margin 0.03 (expected half-width about 0.02).
- Check first: cell 8 within 0.03 of E1 D, and cell 1 within 0.03 of I.
- R1, label: 2 − 1 ≥ 0.03 with the interval above 0. Null if the interval lies within ±0.03.
- R2, evidence: 6 − 2.
- R3, source: 3 − 2 and 4 − 2.
- R4, wording: 8 − 6.
- R5, doubt: cell 7 removes at least half of 6 − 1.
- Secondary: Y rate (margin 6 points) and drift to m = 3.

Stop if R1 to R3 are null in both models: the jump then lies in the wording.

**6. Risks and controls**
- Templates are cleaner than real notes; R4 measures what that loses.
- The receiver may read unlisted findings as absent. The header is the same in every cell; inspect 30 samples.
- Matcher errors do not bias the contrasts, because each contrast compares what is listed.
- Yoked can equal full; analyse the cases with at least one omitted finding separately.
- New sample offsets prevent replaying E1's cache.
