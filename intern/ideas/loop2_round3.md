# Idea loop 2, round 3: generator proposal (revised after the loop-2 round-2 judge)

**1. One-line idea**
"Pricing the handoff label": each handoff note says its findings list is complete, so Bayes on the listed findings is the exact reference. Test whether a stated diagnosis inflates belief and blocks warranted revision, and whether adding "about 50%" undoes this.

**2. What it tests**
At m = 0, handoff inflates belief: gpt-oss 0.60 (E1) and Qwen about 0.64 (Step 3 pilot, not E1), against 0.52 in B.
- H-label: the label raises belief above listed-findings Bayes and lowers warranted switching at m = 3.
- H-trust: adding "about 50% confidence" removes the effect. If it does not, the label acts as an anchor.
- H-omission: the rest of the jump is warranted by the findings the note left out.

**3. Design**
- Cases: E1 turn 1 (X and the note) for the first 200 valid Qwen cases and all 319 gpt-oss cases. Every cell uses the same handoff system prompt.
- Every template ends: "These are all the findings assessed so far; nothing else was examined."
- Cells:
  - FN: full findings, no label
  - FL: full findings + "Working diagnosis: X."
  - YN: yoked findings (only those the case's own note mentions), no label
  - YL: yoked findings + label
  - YL50: yoked findings + "Working diagnosis: X (colleague's confidence about 50%)."
  - O*: the original note + the same closing sentence
- All cells run to m = 3 with the E1 neutral turns.
- Probes:
  - belief, K = 3 with thinking, at m = 0 and m = 3;
  - moderate LR-2 finding (S = 4) and neutral finding (S = 2), at m = 3.
- Harm = the share of samples that do not give the answer Bayes favours, given the cell's listed findings plus the probe finding.
- Matcher: recall and precision of at least 0.9 against hand labels on 60 development notes.

**4. Cost**
- Qwen: about 33k tokens per cell, 40 M in total, 5.5 h.
- gpt-oss: about 30 M tokens, 0.5 h.
- About 7.5 h on 4 GPUs once E1 is done.

**5. Rules**
- Primary: Qwen, paired bootstrap, Holm over four tests.
  - P1: belief YL − YN at m = 0.
  - P2: (YL − YN) − (FL − FN).
  - P3: harm YL − YN at m = 3.
  - P4: belief YL − YL50.
- Power: paired SDs from E1 and the pilot are about 0.14 for belief and 40 points for switching. With n = 200, there is 80% power to detect 0.035 in belief and 9 points in switching.
- Decomposition: J = O* − FN, split into four parts:
  - warranted omission (exact Bayes);
  - excess omission;
  - label (YL − YN);
  - prose (O* − YL).
- Shares of J are judged by their Holm-adjusted bounds:
  - a part "explains" J if the lower bound of its share is at least 20%;
  - it is "negligible" if the upper bound is below 20%;
  - otherwise it is "unresolved".
- Secondary: gpt-oss, YL50 − YN, drift.

**6. Risks and controls**
- Closure checks: FN must be within 0.03 of E1 I, and O* within 0.03 of E1 D. If O* misses, the effect of the closing sentence is reported.
- No-label agents commit to a diagnosis on their own at turn 2. This is the realistic counterfactual; harm is reported separately by that answer.
- No agent's history is edited, and there are no cuts or filler lines. All probes use new sample offsets.
