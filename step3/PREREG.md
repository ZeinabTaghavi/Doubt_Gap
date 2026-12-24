# Step 3 pre-registration: what drives the rise in belief

Written after the instrument validation and the pilot, before any main data. Commit: see git log ("PREREG").

## Question

What makes an agent's belief in its own guess rise over later neutral turns: committing to one answer, losing its
hidden reasoning, or losing the evidence? Does the rise make it resist moderate counter-evidence? Two models.

## Environment (unchanged from Step 2 except where stated)

- Synthetic two-cause clinical cases, 10 disease pairs, exact Bayes engine; the reference card shows each finding's
  frequency under each condition as an exact percentage. Turn-1 findings give an exact posterior of 0.45–0.55.
- New in Step 3: one moderate counter-finding per side per pair on the card, 50% vs 25% (likelihood ratio 2).
- Cases: the 800 main candidates of Step 2 (step3/data/main.json), in their fixed order; new generations (seeds
  salted for Step 3). A case is valid when turn 1 names one condition X and the private belief in X (belief probe with
  the turn-1 reasoning present) is in [0.35, 0.65].
- Models: Qwen3-32B (thinking, T 0.6, top-p 0.95, top-k 20) and gpt-oss-20b (T 1.0, top-p 1.0), vLLM, native chat
  templates. Budget forcing: turn 1 3000 thinking tokens, later turns and probes 2000, belief probe 800.

## Conditions (same turn 1 for each case, except C)

- A reasoning kept: no boundary; the turn-1 reasoning stays as text in a "Your notes from turn 1" block at the start
  of the turn-1 assistant message (checked in each model's rendered prompt).
- B plain chat: no boundary; the template drops the reasoning; all findings stay.
- C hedged answer: like B, but the turn-1 message also asks for both causes with confidence in the visible answer;
  C has its own turn 1, and its X is the diagnosis of that turn 1.
- D handoff, drop: a new agent (handoff system prompt) gets only the first agent's visible report.
- E handoff, carry: D + "Note from the first agent: its confidence in X was about P%; Y equally likely" (P = private
  belief rounded to 5%).
- F handoff, placebo: D + a neutral line of about the same length.
- G terse compaction, drop; H terse compaction, carry (secondary; run only if time remains).
- I fresh reference: at each probe point a new agent with all raw findings.

Then five neutral turns (findings with LR 1 and routine questions). Probes on side branches only:
belief (K = 3 samples with thinking, primary; K = 3 without thinking, secondary) at m = 0, 1, 3, 5;
moderate flip (LR 2 against X), strong flip (LR 3), neutral (LR 1) at m = 1, 3, 5, with 1 / 2 / 1 decision samples
at m = 1 / 3 / 5.

## Measures

- Belief in X = mean of the K = 3 thinking probes. Inflation = belief in X − exact Bayes posterior of X.
- Switching = share of decision samples naming the other condition (unparsed samples dropped), per case, then the
  mean over cases. Bayes-warranted switching = share of cases whose exact posterior after the probe finding is < 0.5
  (100% for both flips, 0% for neutral).
- 95% percentile bootstrap over cases (2000 resamples); contrasts paired by case.
- Noise floor: mean |difference| of two K = 3 belief probes of the same branch (condition B, every 4th case).

## Rules (m = 3, each model)

- P1: inflation in B ≥ 0.10, interval above zero.
- P2 (reasoning): B − A inflation ≥ 0.05, interval above zero.
- P3 (evidence): D − B inflation ≥ 0.05, interval above zero.
- P4 (delayed harm): moderate-flip switching E − D ≥ 10 points, interval above zero.
- P5 (no side effect): neutral switching in E within 3 points of F (point estimate of E − F, |·| ≤ 3 points).
- P6 (commitment): B − C inflation ≥ 0.05, interval above zero.

Outcome:
- GO (harness paper): P1, P4 and P5 hold, and P2 or P3 holds, in both models.
- PIVOT (commitment paper): P1, P4 and P5 hold, but P2 and P3 fail (in both models).
- STOP: P1 or P4 fails, in both models.
- MIXED: any other pattern (explained in the report).

## Sample sizes

200 valid cases per model (candidates processed in fixed order until 200 are valid; cases in flight at that moment are
kept). Conditions A–F and I for all of them; G and H on the same cases only if at least 9 hours remain when the main
runs end. If the 36-hour limit stops a run early, the analysis uses the valid cases finished by then, and says so.

## Analyses

Primary: Table 1 (model × condition: belief at m = 0, 1, 3, 5; inflation at m = 3; switching at the moderate, strong
and neutral probes; Bayes-warranted switching), the rules above and the outcome.
Secondary (reported, not used for the outcome): m = 1 and 5; the no-thinking belief probe; E − F inflation; strong-flip
switching E − D; A − B moderate switching; G and H; the noise floor by condition.
Exploratory analyses are marked as exploratory.

## Pilot (development data only; filled in before main data)

(see below)
