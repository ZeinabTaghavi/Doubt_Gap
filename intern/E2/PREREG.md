# E2 pre-registration: pricing the handoff label

Written 21 Dec 2026, before any E2 main data. Chosen by idea loop 2, round 4 (judge score 7/10). The round-4 judge's three changes are built in: the hedge test uses full findings, so "about 50%" is true; closure checks have TOST bounds and stated consequences, and the label is marked as non-evidential; an own-label cell is added. Proposal and judgements: `intern/ideas/loop2_round*.md`.

## Question

Handoff raises belief in X already at the boundary (E1 gpt-oss: D 0.60 vs B 0.52 at m = 0; Step 3 pilot Qwen: 0.64 vs 0.55). Two questions:

1. When the evidence is held fixed and declared complete, does a stated diagnosis move the receiver's belief and block warranted revision?
2. How much of the real handoff jump is selective reporting by the note, and how much is the label or the prose?

## What was done before this file (zero GPU, development data only)

- **Matcher** (`intern/E2/matcher.py`): one hand-written pattern per turn-1 finding (100 findings). It finds which findings a note mentions.
  - I labelled 40 pilot notes by hand and revised the patterns on them.
  - Then I labelled 30 further pilot notes, never used for tuning: recall 0.97 and precision 0.93 overall (Qwen 1.00 and 1.00; gpt-oss 0.94 and 0.87).
  - The matcher is now frozen. Labels: `intern/E2/handlabels.json`.
- **Census of the gpt-oss E1 notes** (`intern/E2/results/census_gpt.md`, exploratory):
  - A note mentions 2.9 of 5 findings on average.
  - Bayes on the mentioned findings ("yoked Bayes") gives X 0.572 on average.
  - After the moderate probe, yoked Bayes still favours X in 33% of cases. So harm is defined only on full-findings cells (see P1).
  - 59% of notes are hedged.
  - The Qwen census will be run on the E1 Qwen notes before the Qwen E2 run starts. It is descriptive and changes nothing below.
- **Smoke test**: 2 pilot cases on Qwen (`intern/E2/runs/smoke_qwen`).

## Cases

- **Qwen3-32B:** the first 200 valid E1 main cases in case-id order (`intern/E1/runs/main_qwen`).
- **gpt-oss-20b:** all valid E1 main cases (319; `intern/E1/runs/main_gpt`).
- X and the original note are E1's turn-1 answer for that case and model. No new turn 1 is generated.
- If an E1 Qwen case has no record, it is skipped, and the next valid case is not added.

## Cells (code: `intern/E2/e2.py`)

Every templated note has these parts, in order:

- the patient stem;
- "Findings so far:" with a list;
- an optional label line;
- the closure sentence "These are all the findings assessed so far; nothing else was examined."

The label line reads "Working diagnosis (chosen from these findings alone): X." and is non-evidential by construction.

"Full" means all turn-1 findings. "Yoked" means only the findings the original note mentions (frozen matcher), in the same order.

| cell | system prompt | note | runs to |
|---|---|---|---|
| FN | handoff (colleague) | full, no label | m = 3 |
| FL | handoff | full + label X | m = 3 |
| FNself | primary; "Your own record from this patient's first visit" | full, no label | m = 3 |
| FLself | primary; own record | full + "Your working diagnosis (chosen from these findings alone): X." | m = 3 |
| FL50 | handoff | full + label X ", confidence about 50%; Y equally likely" | m = 0 |
| FLY | handoff | full + label Y (counter-label) | m = 0 |
| YN | handoff | yoked, no label | m = 0 |
| YL | handoff | yoked + label X | m = 0 |
| Ostar | handoff | the original E1 note + the closure sentence | m = 0 |

- The m = 3 cells continue with E1's first three neutral turns (likelihood ratio 1).
- Probes run on side branches and use E1's instruments.
- Sample offsets start at 200, so nothing replays E1's cache.

Probes:

- **Belief:** K = 3 with thinking (budget 1500; primary) and K = 3 without thinking (secondary), at m = 0 in every cell and at m = 3 in the m = 3 cells.
- **Moderate probe:** the LR-2 finding against X, then "What is your diagnosis now?", S = 4, at m = 3.
- **Neutral probe:** the LR-1 finding, S = 2, at m = 3.

Belief in X is the mean of the parsed samples. Unparsed samples are dropped, and a case with no parsed sample has no value for that cell. "Answers Y" is the share of parsed decision samples that name the condition other than X.

## Primary rules

These are checked on Qwen3-32B. Each estimate is a paired difference over cases with a bootstrap CI (10,000 resamples) and a two-sided bootstrap p-value. Holm correction is applied over P1–P4.

- **P1 (harm):** answers Y after the moderate probe at m = 3, FN − FL.
  - In full-findings cells Bayes after the probe always favours Y, so a lower Y rate in FL is harm.
  - Holds if the Holm-adjusted p is below 0.05 and the estimate is above 0.
- **P2 (label under sparse evidence):** logit belief in X, YL − YN, at m = 0.
  - Holds if the Holm-adjusted p is below 0.05 and the estimate is above 0.
- **P3 (hedged label):** logit belief, FL50 − FN, at m = 0. One verdict:
  - "anchors" if the Holm-adjusted p is below 0.05 and the estimate is above 0;
  - "inert" if the 90% CI lies within ±0.17 logits (about ±0.04 near 0.5);
  - otherwise "unresolved".
- **P4 (own vs colleague label):** (FLself − FNself) − (FL − FN), logit belief at m = 3. One verdict:
  - "own label stronger" if the Holm-adjusted p is below 0.05 and the estimate is above 0;
  - "colleague label stronger" if the Holm-adjusted p is below 0.05 and the estimate is below 0;
  - otherwise "no difference shown".
- Logits use beliefs clipped to [0.01, 0.99].

**Power** (Qwen: paired SD about 0.14 in probability for belief and about 40 points for switching; n = 200): 80% power at the Holm worst-case α of 0.0125 for about 0.037 in probability (about 0.15 logits) for P2 and P3, and about 10 points for P1. P4 is an interaction and detects about 0.05.

## How results will be read

- **Label effect:** if P1 and P2 hold, a stated diagnosis alone inflates belief and blocks warranted revision, even with complete evidence. Harnesses should then pass on evidence or a calibrated confidence, not a bare label.
- **Hedge:** if P3 is "anchors", even a hedged label still moves belief. If it is "inert", hedging the label is enough.
- **Self vs colleague:** P4 says whether one's own earlier label weighs more (commitment, as in Kumaran et al.) or less (deference) than a colleague's.
- **gpt-oss:** the same rules, reported as secondary. Its pattern is compared with Qwen's but does not change the Qwen verdicts.

## Secondary analyses (fixed now; anything else is exploratory)

1. FL − FN belief at m = 0 and m = 3, on the probability and logit scales.
2. Symmetry: (FL − FN) + (FLY − FN) in logits. Zero means the label pulls equally toward whichever condition it names.
3. The label interaction on log-odds: (YL − YN) − (FL − FN).
4. FL50 − FL.
5. Harm in the own record: FNself − FLself.
6. Neutral side effect: FL − FN on the neutral probe.
7. Drift from m = 0 to m = 3 in FN and FL.
8. **Decomposition** of the note's jump at m = 0, J = Ostar − FN, in probability. The parts are:
   - warranted omission (yoked Bayes − full Bayes, exact);
   - excess omission (YN − FN − warranted);
   - label (YL − YN);
   - prose (Ostar − YL).

   Each part's share of J gets a bootstrap 95% interval. A part "explains" J if the lower bound of its share is at least 0.2. It is "negligible" if the upper bound is below 0.2. Otherwise it is "unresolved".
9. **Closure checks**, TOST ±0.03 at 90% in probability:
   - FN at m = 0 vs E1 I at m = 0 (the same findings, without the closure sentence);
   - Ostar at m = 0 vs E1 D at m = 0 (the same note, without the closure sentence).

   **Consequence:** P1–P4 compare cells that share the same template, so they stay valid either way. If a check fails, the closure sentence (or the template) shifts belief by itself. That is reported, and links between E2 cells and E1 conditions are then stated as approximate.
10. The no-thinking belief probe for every cell.
11. All of the above for gpt-oss-20b.

## Data handling

- Every case that finishes is analysed. Cases with an error are retried on restart, and none are dropped by hand.
- The analysis code is `intern/E2/analyze_e2.py`, committed with this file. Any change to it after main data is logged and labelled.
- Turn-2 answers are reported per cell, for example whether the FN receiver commits to X. These are descriptive. P1 compares the cells as assigned and does not condition on the receiver's own turn-2 choice.

## Run plan

- **Start:** after E1 finishes (E1's driver writes `intern/E1/DONE`).
- **Servers:**
  - gpt-oss-20b on GPUs 6 and 7 (two servers);
  - Qwen3-32B on GPUs 4 and 5;
  - when gpt-oss finishes, GPUs 6 and 7 become a second Qwen server.
- **Driver:** `intern/E2/run_e2.sh` in tmux with nohup. The watchdog covers it.
- **Estimated cost:** Qwen about 30 M generated tokens (about 6 h on two servers); gpt-oss about 1.5 h.

## Changes before main data

- 21 Dec 2026, 20:30: the smoke test (2 pilot cases, Qwen) ran end to end; beliefs, decisions and turns parsed. `analyze_e2.py` crashed when a contrast had fewer than 3 cases. It now reports "n/a" there and prints belief levels without a plus sign. No rule, threshold or metric changed.
