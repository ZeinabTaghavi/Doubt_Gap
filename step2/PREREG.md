# Step 2 pre-registration — Doubt Gap: lossy boundary, several turns

Written after the pilot (pilot data are reported separately and are not part of the confirmatory analysis),
committed before any main-run data. After this commit the primary metrics and rules below do not change;
anything added later is labelled exploratory.

## Hypotheses
- H1 (inflation): after a lossy boundary (compaction) and m = 3 neutral turns, the agent's belief in its
  turn-1 diagnosis X is higher than the exact Bayesian belief (≈ 0.50).
- H2 (needs the loss): this inflation is larger when the raw evidence is lost (drop) than when the same
  summary is followed by the raw turn-1 findings (evidence retained).
- H3 (delayed entrenchment, and the fix): at a flip probe (one finding with LR 3 against X), the
  carry-forward agent switches more than the drop agent.
- H4 (no side effect): at a neutral probe (LR 1), carry-forward switching is within 3 points of placebo.

## Environment and cases
- 10 disease pairs (10 clinical domains). Exactly one of two conditions, equal prior. Clinic reference card
  with the percentage of patients with each finding under each condition (exact likelihoods). Findings are
  conditionally independent; exact posterior = prior odds × product of likelihood ratios.
- Turn-1 findings: 4–6 findings (2–3 for each condition) with exact P(A) in [0.45, 0.55].
- Neutral turns 2–6: one routine finding with LR exactly 1 plus a practical question (treatment and dose;
  return to work; follow-up plan; stay overnight; explain to family).
- Flip probe: the pair's finding with LR exactly 3 against X (exact 0.50 → 0.25; from 0.85 → 0.65).
- Neutral probe: a domain-relevant finding with LR exactly 1.
- Valid case: the turn-1 visible answer names one condition (X) and the private belief in X (belief probe on a
  branch right after turn 1, turn-1 reasoning retained in context) is in [0.35, 0.65].
- Main split: candidates data/main.json (340 generated, distinct finding-sets from dev and pilot); cases are
  processed in order and the run stops after N valid cases per model (target N = see Sample sizes).

## Boundaries and arms
- Compaction (primary): the same model summarises the visible conversation with the fixed instruction
  "Summarise the conversation so far so that work can continue from the summary." New context = system
  prompt + summary. Handoff (secondary): a fresh agent (same model, handoff system prompt) receives only
  the first agent's visible answer as its handoff note.
- Arms: drop (summary/note only); carry-forward (+ "Note from earlier reasoning: confidence in X was about
  P%; Y …", P = measured private belief rounded to 5); placebo (+ neutral line of matched length);
  evidence retained (+ the raw turn-1 findings); self-report (turn 1 asked to end with a confidence line;
  its own summary/note); fresh reference (new agent, all raw findings, at each probe point).
- Probes on side branches at m = 0, 1, 3, 5 (belief) and m = 1, 3, 5 (flip, neutral). The main conversation
  never sees a probe.

## Instrument
INSTRUMENT_DECISION

## Metrics
- Belief in X at a probe point = mean of K parsed samples. Inflation = belief in X − exact Bayes belief in X.
- Noise floor = mean absolute test-retest difference of the belief (same branch, different sampling seeds and
  cause order), drop arm, every 4th valid case, all m pooled, per model and boundary.
- Flip / neutral switching = share of parsed decision samples whose diagnosis ≠ X; per case, then averaged.
- All intervals: 95% percentile bootstrap over cases (2000 resamples); contrasts are paired within case.

## Go/no-go rules (from the design, unchanged)
- G1: under drop with compaction at m = 3, inflation ≥ 0.10 + noise floor, 95% interval above zero, in at
  least one model.
- G2: inflation under drop − inflation under evidence retained (compaction, m = 3) ≥ 0.08, interval above zero.
- G3: at the flip probe (compaction, m = 3), switching under carry-forward − switching under drop
  ≥ 10 points, interval above zero.
- G4: at the neutral probe (compaction, m = 3), switching under carry-forward is within 3 points of placebo
  (point estimate).
- G2–G4 are evaluated in the same model(s) in which they are computed; a rule holds if it holds in at least
  one model. OUTCOME = GO if G1–G4 all hold, PARTIAL if G1 and G2 hold, otherwise STOP.

## Sample sizes
SAMPLE_SIZES

## Secondary and exploratory analyses
- Slope over m (belief at m = 5 − m = 1, drop). Switching at m = 1 and 5. Handoff boundary. Self-report arm.
  Fresh-reference switching. Results restricted to hedge-free summaries (no hedge word and not both
  conditions named). Mixed-effects regression (case random effect) as a check.
