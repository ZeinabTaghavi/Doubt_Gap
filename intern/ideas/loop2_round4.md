# Idea loop 2, round 4: generator proposal (final revision)

**1. One-line idea**
"Pricing the handoff label": every handoff note declares its findings list complete, so Bayes on the listed findings is the exact answer. Then measure how a stated diagnosis moves belief and warranted revision.

**2. What it tests**
The handoff jump is already present at m = 0. In the Qwen pilot D is 0.64 against 0.55 for B. In E1 gpt-oss D is 0.60 against 0.52. Many notes state percentages (38% for gpt-oss, 64% for Qwen), often 50/50, so lost hedges do not explain the jump.
- H-label: a stated diagnosis raises belief above Bayes and lowers warranted switching.
- H-anchor: a label hedged at about 50%, or a label naming the other condition, still moves belief toward the condition it names.

**3. Design**
- Census first (no GPU, before pre-registering):
  - check the matcher against 60 hand-labelled development notes;
  - report the distributions of Bayes on the yoked findings and of Bayes after the probe;
  - report the hedge rate, and D for hedged vs bare notes (exploratory).
- Cases: E1 turn 1 for 200 Qwen cases (primary) and 319 gpt-oss cases. Every cell has the same system prompt. Every note ends: "These are all the findings assessed so far; nothing else was examined."
- Cells run to m = 3:
  - FN: full findings
  - FL: full + "Working diagnosis: X."
  - YN: yoked findings (only those the note mentions)
  - YL: yoked + label
- Cells at m = 0 only:
  - FLY: full + "Working diagnosis: Y."
  - YL50: YL + "(confidence about 50%)"
  - YLn: yoked + the note's own diagnosis sentence (hedged or bare)
  - O*: the original note
- Probes: belief, K = 3 with thinking. At m = 3, also a moderate LR-2 finding (S = 4) and a neutral finding (S = 2). In full cells, Bayes after the probe always favours Y.

**4. Cost**
- Qwen: about 31 M tokens, 4.3 h.
- gpt-oss: about 20 M tokens, 0.5 h.
- About 6 h on 4 GPUs after E1, with the strong probe and condition I switched off.

**5. Rules**
- Primary: Qwen, paired bootstrap, Holm correction over four tests.
  - P1, harm: Y rate after the probe, FN − FL, at m = 3.
  - P2: logit(YL) − logit(YN) at m = 0.
  - P3: interaction on log-odds, (YL − YN) − (FL − FN).
  - P4, hedge: YL50 − YN. The hedge is inert if the TOST interval lies within ±0.04 (a third of the jump). It still anchors if the lower bound is above 0.
- Power: paired SDs are 0.14 for belief and 40 points for switching. With n = 200 there is 80% power for 0.035 and for 9 points.
- Secondary:
  - symmetry: FN − FLY against FL − FN;
  - YLn, split by hedged vs bare notes;
  - harm in yoked cells, only where Bayes after the probe is at most 0.40;
  - O* − FN split into warranted omission, excess omission, label and prose, with each share judged by its interval bounds;
  - drift from m = 0 to m = 3;
  - all contrasts for gpt-oss.

**6. Risks and controls**
- Closure: FN must be within 0.03 of E1 I, and O* within 0.03 of E1 D.
- Agents without a label commit to a diagnosis on their own at turn 2. Harm is reported separately by that choice.
- No edited histories and no filler lines. All probes use new sample offsets.
