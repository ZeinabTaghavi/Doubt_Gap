# E3 pre-registration: the handoff note's prose, with the card numbers held equal

Written 2026-12-24, before any E3 main data. Chosen in idea loop 3, round 4 (6/10), with that round's judge's three
changes built in (intern/ideas/loop3_round4*.md). Code: intern/E3/edits.py (the note editor, frozen), intern/E3/e3.py
(the runner), intern/E3/analyze_e3.py (the analysis, written before the data), intern/E3/run_e3.sh (the driver).

## Why

- **E1:** after a handoff, Qwen3-32B's belief in the first agent's guess X jumps (D +0.196 at m = 3). It then revises
  less after moderate counter-evidence (50% vs 86% with a carried line of doubt).
- **E2:** a bare stated diagnosis next to the listed findings does not cause this. In Qwen the jump comes from the
  note's prose: the real note is +0.097 above the same listed findings with the label.

E3 asks:

1. With the card numbers held equal, does the prose still raise belief and block revision?
2. Which sentences carry the effect: the arguments for X, or the committing verdicts?
3. Does the note still block revision when the complete findings sit next to it? Does removing the X arguments
   repair that?

## Readers, cases, notes

- **Readers:** Qwen3-32B (primary), and gpt-oss-20b (secondary) reading the same Qwen notes.
- **Cases:** all 277 valid E1 Qwen3-32B cases (main split; none of them development or pilot).
- **Notes:** each case's note is its own E1 turn-1 visible answer.
- **Editing:** the frozen rule in edits.py.
  - It cuts each note into units: sentences, or one clause split at a clause boundary.
  - Classes:
    - proX: argues for X from findings, including discounting Y findings;
    - proY: the mirror;
    - mixed;
    - verdict_commit: a conclusion for X without a hedge;
    - kept classes: hedged verdicts, hedged finding units, Y verdicts, plans and other.
  - Every edited cell has the same frame: stem, body, "Working diagnosis (chosen from these findings alone): X.",
    then E2's closing sentence ("These are all the findings assessed so far; nothing else was examined.").
  - Each mentioned turn-1 finding has exactly one number statement, "[card: f: a% in A, b% in B]", with card values.
    It follows the first unit that mentions the finding.
  - The note's own numbers for turn-1 findings are deleted, which corrects misquotes. Stated confidences
    ("51% vs 49%", "53% probability") are kept.
  - Hedging units are kept in every cell.
  - A kept unit that follows a deleted one loses a leading connective ("However,", "But", ...).

## Pre-data checks (development notes only, done before this file)

- **Check script.** It requires the same mentioned findings, each stated exactly once, and the label in every cell.
  It rejects 0 of the 277 main notes.
  - The edits apply in: C−Ax 259 cases, C−Ay 220, C−V 75, C−AxV 261.
  - Mentioned findings per note: 4.55 of 5.
  - Bayes on the mentioned findings favours Y after the moderate finding in 230 of 277 cases.
- **Sentence rule.** The threshold was set after the first held-out check failed and before the second set was
  labelled.
  - First held-out set (40 pilot notes, 178 units, independent sub-agent labeller): 5-class agreement 0.865, below
    0.9. These labels were then used for tuning.
  - Second fresh held-out set (41 development notes, 193 units, a new independent labeller): 4-class agreement
    0.927 (classes: ARG_X, ARG_Y, VERDICT_X, other), which passes the 0.9 threshold.
  - Precision / recall on the second set: ARG_X 0.98 / 0.86; ARG_Y 0.85 / 1.00; VERDICT_X 0.70 / 0.78.
  - The main known error: "While <Y findings> ..., <X findings> are stronger" sentences that fail to split are
    labelled proY.
- **Blind grammar grading** (fresh sub-agent, blind to the cell):
  - First version: 21/176 not ok, mostly "However" left pointing at deleted text and lowercase clause starts. Both
    were fixed.
  - Final rule: 6/219 edited items not ok (2.7%), which passes the ≤10% threshold. Details are in the last line
    of this file.

## Cells

Every cell has the handoff system prompt, and the note is the first user message, as in E1's D. Sample offset is 300.

**At m = 0.** Probes:

- belief K = 3 with thinking (budget 1500), plus K = 3 without thinking;
- moderate decision S = 4;
- neutral decision S = 2.

| cell | note |
|---|---|
| O | the original note plus the closing sentence (E2's Ostar; replication) |
| C | the note with its numbers replaced by the fixed statements |
| YLC | the number statements only, no prose |
| C−Ax | C without proX units |
| C−Ay | C without proY units (the mirror) |
| C−V | C without verdict_commit units |
| C−AxV | C without both |

**At m = 3.** The complete list of turn-1 findings, with their number statements, enters with the note at the
handoff. Then three neutral turns (E2 protocol). Probes:

- belief at m = 0 and m = 3;
- moderate S = 4 and neutral S = 2 at m = 3.

| cell | note |
|---|---|
| FLC | the complete list only |
| C+F | C, then the complete list |
| YLC+F | YLC, then the complete list (repetition held equal with C+F) |
| C−Ax+F | C−Ax, then the complete list |

A cell whose note is identical to its base (the edit removes nothing) is not rerun; it takes the base's values.

**References.**

- m = 0 cells: exact Bayes on the mentioned findings (the closing sentence makes it exact).
- m = 3 cells: exact Bayes on all findings. After the moderate finding it favours Y in every case.
- m = 0 switching analyses use only the cases where Bayes on the mentioned findings favours Y after the moderate
  finding (230 of 277).

**Measures.**

- Belief in X: the probe with thinking; logits with the belief clipped to [0.01, 0.99].
- Switching: the share of parsed decisions that answer Y.
- Mediator: the share of moderate decisions whose reasoning recomputes (E1's frozen CALC pattern).

## Primary rules (Qwen3-32B reader)

All rules use paired bootstrap over cases (10,000 resamples) with two-sided p, and Holm over the six tests. A rule
holds if its Holm-adjusted p < 0.05 in the predicted direction. A test "on subsets" runs on the cases where the edit
applies.

- **P1a (prose raises belief):** logit C − YLC > 0 (all cases). Inert if the 90% CI lies within ±0.08.
- **P1b (prose blocks revision):** moderate answers Y, YLC − C > 0, at m = 0, in the cases where Bayes favours Y.
  Inert if within ±6 points.
- **P2 (X arguments raise belief):** logit C − (C−Ax) > 0, in notes with a proX unit. Verdicts:
  - "holds" if significant;
  - "inert" only if both this and the mirror, logit (C−Ay) − C, have 90% CIs within ±0.12;
  - otherwise "unresolved".
- **P3 (committing verdicts raise belief):** logit C − (C−V) > 0, in notes with a verdict_commit unit. Inert if
  within ±0.12.
- **P4 (the prose harms revision beside the complete findings):** moderate answers Y at m = 3,
  (YLC+F) − (C+F) > 0. Verdicts: "harms" if it holds; "no harm" if the 90% CI lies within ±6 points; otherwise
  "unresolved".
- **P5 (repair):** moderate answers Y at m = 3, (C−Ax+F) − (C+F) > 0, in notes with a proX unit. It counts only if
  the upper end of the 90% CI of the neutral-switching rise, (C−Ax+F) − (C+F), is below 8 points.

**Share** (a verdict without a test). It is computed only if P1a's estimate is at least 0.20 logits:
(C − C−AxV) / (C − YLC) on logit belief, with a bootstrap 95% CI on the ratio of means. (Fieller is not needed: the
gate keeps the denominator away from 0.)

- "Most" if the lower bound is at least 0.5.
- "Little" if the upper bound is below 0.25.
- What is left, (C−AxV) − YLC, is reported with its test.

**gpt-oss-20b:** the same rules, reported as secondary.

## Secondary (exploratory unless named here)

- The mirror (C−Ay) − C.
- Total harm FLC − (C+F), and repetition FLC − (YLC+F).
- Belief (C+F) − (YLC+F) at m = 0 and m = 3.
- O − C (original numbers vs fixed statements).
- C − (C−Ax) and C − (C−V) over all cases.
- Switching at m = 0 for C−Ax and C−V.
- The mediator contrasts: YLC − C at m = 0, and (YLC+F) − (C+F) at m = 3.
- The no-thinking probe, C − YLC.
- Replication: E3's O against E2's Ostar on the same 200 cases (TOST ±0.03).

## What the outcomes mean, and stop rules

- **P1a holds:** the prose raises belief beyond what its numbers warrant. P1a inert: the prose adds nothing beyond
  the numbers, and the E2 prose effect came from how numbers were presented. In that case, stop dissecting the prose.
- **P4 harms:** forwarding the complete findings does not undo the prose's harm, so harnesses should not forward the
  argument. P4 no harm: forwarding the complete findings next to the note is enough. Then stop.
- **P2 and P3** locate the effect. **P5** tests the practical repair.

## Sample size

All 277 valid cases. From E2's paired SDs (logit belief about 0.3–0.4 per case; switching about 0.35), 277 cases
detect about 0.07 logits and about 7 points at 80% power (two-sided α = 0.05 before Holm). Subsets (C−V: 75 cases)
have lower power, hence the wider inert band.

## Run

intern/E3/run_e3.sh, in tmux with nohup:

1. Qwen3-32B on GPUs 4 and 5; gpt-oss-20b on GPUs 6 and 7.
2. When gpt-oss is done, GPUs 6 and 7 become a second Qwen server.
3. Analysis, then commit and push.
4. Free the GPUs.

The watchdog (intern/watchdog.sh) restarts a dead job once. Jobs resume from their cache.

Grammar check (final rule, blind; a new sub-agent grader, 118 development notes, 272 items): 6 of 219 edited-cell items not ok (2.7%; threshold 10%), 0 of 53 C items. Passes. The six: verbless fragments left by a clause split, and one plan sentence that refers to a test named in a deleted sentence.
