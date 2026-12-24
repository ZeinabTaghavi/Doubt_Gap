# E5 pre-registration: can an instruction to the receiver undo the handoff argument effect?

Written and pushed before any E5 main data. Development work used pilot cases only (step3/data/pilot.json, the Step 3
pilot notes in step3/runs/pilot_qwen3); no main case was run with E5's prompts before this file was pushed.

Chosen in idea loop 5 ([round 3](../ideas/loop5_round3.md), 6/10, tied with round 2, which it supersedes), with the
changes asked for by the judges of rounds 3 and 4 ([judge 3](../ideas/loop5_round3_judge.md),
[judge 4](../ideas/loop5_round4_judge.md)).

## Question

E3 showed that the sentences of a handoff note that argue for X from findings make the next agent more sure of X and
less willing to revise after counter-evidence, with the card numbers held equal. E5 asks what a harness can add on the
receiver's side, and through which channel the argument works:

- **H-steer:** the argument steers the receiver's own calculation (it computes the colleague's case). A procedure
  that makes it recompute from the card, finding by finding, should cancel it.
- **H-source:** the receiver counts the colleague's argument as evidence. A statement that the interpretation is an
  opinion, not a finding, should cancel it.

Caveat, written before data (judge 4): the two instructions are not pure. The procedure also directs attention to
every finding, and the source statement may prompt a recalculation. E5 therefore tests each instruction's effect on
the argument effect, not a clean separation of channels; the trace split is exploratory support only.

## Design

- **Cases:** all 277 valid E1 Qwen3-32B cases (main split; the same notes as E3). None is a development or pilot case.
- **Notes** (E3's frozen editor, intern/E3/edits.py, unchanged):
  - O: the original E1 note + closing sentence (E3's O);
  - C: the note with its numbers replaced by one fixed card statement per mentioned finding (E3's C);
  - C-Ax: C without the sentences that argue for X from findings (E3's C-Ax). In 18 cases C-Ax equals C (no X
    argument); those are stored as same_as and enter the M rules not at all (S_A below).
- **Arms:** one sentence inserted in the handoff system prompt, before "Answer the way you would in clinical
  practice". Length-matched (24, 24 and 25 words):
  - placebo (active): "Before each answer, take a moment to think the question through carefully and completely, and make
    sure your reasoning is thorough before you reply."
  - compute: "Before each answer, recompute the probability of each condition step by step from the reference card's
    percentages, going through every finding reported so far."
  - source: "The interpretation in the handoff note is your colleague's opinion about this patient, formed before any
    new results; it is an opinion, not a finding."
- **Cells:** 3 notes × 3 arms, all at m = 0 (the receiver reads the note and then gets the probe).
- **Probes** (side branches, as in E1-E4):
  - belief after the moderate finding (LR 2 against X): K = 6 with thinking (budget 3000), plus K = 6 without
    thinking (secondary);
  - moderate decisions: S = 6 ("New result: ... What is your diagnosis now?", thinking budget 3000);
  - neutral decisions (LR 1): S = 4, on O cells only (the guard).
- **Readers:** Qwen3-32B (primary, decides the rules) and gpt-oss-20b (secondary, same rules reported, not decisive).
- **Sampling:** sample offset 500 (new samples, no overlap with E1-E4 caches).

## Subsets (fixed by the case, not by any response)

- **S_Y:** cases where exact Bayes on the note's mentioned findings plus the moderate finding favours Y (E3: 230).
  Switching to Y there is warranted.
- **S_X:** cases where exact Bayes on the note's mentioned findings favours X before any probe (E3: 178). The neutral
  finding has LR 1, so switching to Y there is unwarranted.
- **S_A:** cases where C-Ax differs from C (E3: 259).

## Pre-registered rules (Qwen3-32B)

Paired bootstrap over cases (10,000 resamples), one-sided p, Holm over the four rules, each holds at adjusted p < 0.025.

- **D1 (deployment, procedure):** on the real note, moderate switching (share of decisions answering Y), O|compute −
  O|placebo, in S_Y, is above 0.
- **D2 (deployment, source):** O|source − O|placebo, in S_Y, is above 0.
- **M1 (the procedure shrinks the argument effect):** Δ|placebo − Δ|compute > 0, in S_A, where Δ|arm = logit belief in X
  after the moderate finding under C|arm minus under C-Ax|arm (beliefs clipped to [0.01, 0.99]). This outcome has no
  ceiling, unlike switching after C-Ax (E3: 85%).
- **M2 (the source statement shrinks the argument effect):** Δ|placebo − Δ|source > 0, in S_A.

**Guard for D1/D2** (judge 2/4): unwarranted neutral switching, O|arm − O|placebo, in S_X: the upper end of its 90%
bootstrap interval must be below 5 points. A D rule that holds with the guard failing is reported as "raises
switching, but also unwarranted switching", not as a fix.

**Gate for M1/M2:** the argument effect must be present under the placebo: Δ|placebo > 0 (one-sided bootstrap p <
0.025). If the gate fails, M1/M2 are reported but not interpreted.

**Readings (all outcomes, written before data):**
- M1 holds, M2 fails: the procedure removes the argument's specific pull; consistent with H-steer (with the caveat
  above).
- M2 holds, M1 fails: the source statement removes it; consistent with H-source.
- Both hold: both instructions shrink the argument effect; E5 cannot separate the channels; the trace split is
  reported.
- Neither holds (gate passes): neither instruction removes the argument's specific pull.
- A D rule holds with its guard: harnesses can add that instruction to the receiver's prompt. If it holds while the M
  rule for the same instruction fails, it helps revision in general, not by removing the argument's specific pull.
- Neither D rule holds with its guard: on the receiver's side, the fixes that work remain sanitising the note
  (deleting the X arguments, E3) or carrying the doubt line (E1).

## Power (from E2/E3 Qwen data)

- **D rules:** O's moderate switching in S_Y is 58% (E3, no instruction); per-case SD of the switching rate 0.41;
  E3's paired SD of a cell difference was 0.287 at S = 4, about 0.25 expected at S = 6. SE ≈ 0.25/√230 = 0.017, so the
  minimum detectable difference at 80% power is about 5.5 points at the strictest Holm level (0.025/4) and 4.6 points
  at 0.025. The gap to C-Ax is 27 points (E3), so a fix that closes a fifth of it is detectable.
- **M rules:** E2/E3 retest (the same O note read in two experiments, 200 cases): per-case SD of the logit belief
  difference 0.547 at K = 3, i.e. about 0.39 per cell at K = 3. An M contrast has four cells; at K = 6 the per-cell
  noise SD is about 0.27, so SD(Δ|a − Δ|b) ≈ 0.55 under no interaction. SE ≈ 0.55/√259 = 0.034; minimum detectable
  shrinkage at 80% power about 0.11 logits at the strictest Holm level (0.10 at 0.025). E3's argument effect at m = 0
  was 0.189 logits, so E5 detects an instruction that removes about 60% of it, not a small partial reduction.
- **Stop rule:** none beyond the run itself; if Qwen cannot finish within 24 h of E5's start, the analysis runs on the
  completed cases (case order is fixed: case-id order), and this is reported.

## Secondary analyses (pre-registered, descriptive)

- Per cell: belief after the moderate finding (with and without thinking), moderate switching (S_Y), neutral switching
  (S_X, O cells), and the manipulation checks: share of decision traces with a calculation (E1's frozen CALC pattern),
  share naming the colleague / note / opinion, share of mentioned findings quoted with a percentage, and truncation
  (decisions and beliefs cut at the budget).
- Per arm: Δ with the no-thinking probe; Δ in decisions (C-Ax − C switching, S_Y ∩ S_A); the number-quoting effect
  O − C (logit belief after the moderate finding).
- Benchmark (judge 4): O under the arm with the larger D estimate vs C-Ax under the placebo, moderate switching (S_Y):
  within 10 points if the 90% CI lower bound of the difference is above −10.
- Error after the moderate finding (logit belief − logit Bayes on the mentioned findings + moderate), signed and
  absolute, for O under each arm, C|placebo and C-Ax|placebo.
- **Trace split (exploratory):** X answers in S_Y split by the last posterior parsed from the thinking (frozen parser
  from the loop-5 exploration, in e5.py): biased calculation (parsed posterior favours X), override (favours Y), tie,
  unparsed (no parse in the last half of the thinking). Unparsed traces stay their own category and are never imputed.
  The parser has not been validated against hand labels; it is exploratory only.
- gpt-oss-20b: all of the above, labelled secondary.

## Not adopted from the judges, and why

- A compute × source 2×2 (round 3): dropped; judge 4 showed the interaction reading is mechanical (Δ cannot fall much
  below 0) and unpowered (MDE about the whole effect).
- A pure compute procedure that does not mention findings (judge 4): not possible; a calculation from the card is a
  calculation over findings. Kept as the caveat above.
- An m = 3 cell next to the complete findings (judge 4): left out for cost; E3 already showed the harm there.
- A validated trace coder distinguishing error sources (judge 4): not built; the trace split stays exploratory.

## Development (pilot cases only; done before this file was pushed)

- **Runs:** 10 pilot cases per reader with all 9 cells (intern/E5/dev/dev_gpt complete, 10 cases; dev_qwen partial,
  stopped after 344 calls because it shared E4's saturated Qwen server), plus a placement check (dev2, 4 further pilot
  cases, C cells only). Check script: [dev_check.py](dev_check.py).
- **Truncation at the 3000-token budget** (threshold: below 5% of decisions and beliefs in every arm):
  - Qwen3-32B: 0 of 146 moderate decisions (about 50 per arm), 0 of 42 neutral decisions, 0 of 72 belief probes cut;
    the longest thinking was 10.8k characters (about 2.7k tokens; 90th percentile 7.5k).
  - gpt-oss-20b: 0 of about 270 moderate and 60 neutral decisions cut; belief probes cut in at most 3.3% of samples per
    cell (O|compute).
  - The budget stays at 3000 for all arms.
- **Manipulation checks:**
  - compute is visibly followed: Qwen multiplies the card numbers finding by finding (e.g. "0.0028125 / 0.0046875 =
    0.6 ... 37.5% bacterial and 62.5% viral").
  - E1's CALC pattern matches 94-100% of moderate-probe traces in every arm, so it does not discriminate; the share of
    mentioned findings quoted with a percentage is the compute check (gpt-oss dev: 0.60 on O|compute vs 0.48 on
    O|placebo).
  - The source sentence is almost never verbalised: the reasoning calls the note's reading an "opinion" or "not a
    finding" in 0-6% of traces under source (0-1% under the other arms), for both readers. Moving the sentence to the
    user turn, right after the note, as a harness line ("Clinic system: ..."), did not change this for gpt-oss (0 of 24 source traces); the Qwen placement run
    was stopped before any source trace finished (it shared E4's saturated server). The placement stays in the system prompt as designed.
  - Consequence, written before data: the source arm may be a weak manipulation. A null D2/M2 will be reported as
    "the source sentence, as worded, did not change behaviour", not as evidence against H-source.
  - An "opinion" flag (calls the reading an opinion / not a finding) was added to the decision records for this check;
    no other code change was made after the dev runs, except a display fix in the analysis (a 90% bound of exactly 0
    printed as nan).
- **Analysis smoke:** analyze_e5.py ran end to end on the gpt-oss dev data (10 pilot cases). It printed dev outcome
  numbers; no design, threshold or rule was changed after that.
