# Idea loop 2, round 2: generator proposal (revised after the loop-2 round-1 judge)

**1. One-line idea**
"Anatomy of the handoff jump": split the jump at m = 0 into three parts: the evidence the note leaves out, the stated diagnosis, and the plan text. Use a 2x2 of templated notes plus cuts of each case's own note.

**2. What it tests**
At m = 0, D is 0.64 for Qwen and 0.60 for gpt-oss, against 0.52 for B.
- H-sparse-label: a stated diagnosis raises belief mainly when the evidence is sparse.
- H-omission: the jump is the warranted effect of selective reporting. An exploratory audit of gpt-oss notes found 36% of pro-X findings mentioned vs 27% of pro-Y findings.

Qwen is primary because its handoff hurts revision.

**3. Design**
Reuse E1 turn 1 (X and the note) for 200 Qwen and 319 gpt-oss cases. Every cell has the same handoff system prompt and no filler.
- 2x2 templates: Full or Yoked findings × the line "Working diagnosis: X." absent or present (FN, FL, YN, YL). Yoked means only the findings the case's own note mentions.
- Cuts:
  - O: the original note
  - O−final: the original without the FINAL line
  - O−plan: plan sentences removed by a pre-registered heading rule
  - O+full: all turn-1 findings appended
- Probes at m = 0 (E1 instruments):
  - belief with thinking, K = 3 (primary);
  - moderate LR-2 finding, S = 4 (Y rate);
  - neutral finding, S = 2.
- FL, YL and O also run to m = 3.
- Each cell is scored against three references: true Bayes, Bayes on the listed findings, and Bayes with unlisted card findings treated as absent.
- Matcher: pre-registered and checked against hand labels on 60 development notes (recall and precision). A looser matcher serves as the sensitivity check.

**4. Cost (after E1)**
- Qwen: about 42 M tokens, 6 h.
- gpt-oss: about 45 M tokens, 1 h.
- About 30 GPU-h in total. The hand labelling and the code can start now.

**5. Rules**
Paired bootstrap; J = O − FN.
- Primary (Qwen, Holm-corrected):
  - P1: YL − YN.
  - P2: (YL − YN) − (FL − FN).
  - P3: O − O+full.
  - P4: O − O−plan.
- A part "explains" the jump if its adjusted interval excludes 0 and it accounts for at least 20% of J. It is "negligible" if the interval of its share lies within ±20%.
- The warranted share (listed-findings Bayes − true Bayes) is computed exactly.
- Secondary (Holm-corrected): Y rate; O − O−final; drift to m = 3; which reference fits; gpt-oss.
- No stopping by elimination. All shares are reported.

**6. Risks and controls**
- Check 30 cut notes per cell for fluency before the main data.
- O+full and the cuts keep the original wording.
- Matcher misses only lower fidelity to O; the contrasts stay valid.
- New sample offsets are used. O must be within 0.03 of E1 D, and FN within 0.03 of I.
