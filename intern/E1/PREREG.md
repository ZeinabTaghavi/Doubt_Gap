# E1 pre-registration: the Step 3 main run

Written 21 Dec 2026, before any E1 main data. The only data seen so far are the Step 3 development checks and the
Step 3 pilot (pilot cases 0–89, conditions A, B, D, E, m = 3; step3/REPORT.md). No main case has been run in Step 3.

## Question

What makes an agent's belief in its own guess rise over later turns: committing to one answer, losing its hidden
reasoning, or losing the evidence? Does the rise make it resist moderate counter-evidence? Two models.

## Rules (copied word for word from the Step 3 prompt, "Go or no-go")

All rules use m = 3 and are checked for each model, with 95% bootstrap intervals over cases.

- **P1:** inflation in B is at least 0.10, with the interval above zero.
- **P2 (reasoning):** B minus A is at least 0.05, with the interval above zero.
- **P3 (evidence):** D minus B is at least 0.05, with the interval above zero.
- **P4 (delayed harm):** at the moderate flip probe, switching in E minus switching in D is at least 10 points, with the interval above zero.
- **P5 (no side effect):** neutral switching in E is within 3 points of F.
- **P6 (commitment):** B minus C is at least 0.05, with the interval above zero.

Decide the outcome from these rules:

- **GO (harness paper):** P1, P4 and P5 hold, and P2 or P3 holds, in both models.
- **PIVOT (commitment paper):** P1, P4 and P5 hold, but P2 and P3 fail.
- **STOP:** P1 or P4 fails in both models.
- **MIXED:** any other pattern. Explain it.

## How the rules are read (fixed now, before main data)

- "B minus A", "D minus B", "B minus C": the paired per-case difference in inflation at m = 3.
- "with the interval above zero": the lower end of the 95% interval is above 0.
- P5: the point estimate of the paired difference E − F in neutral switching is within ±3 percentage points.
- PIVOT, like GO, is read as holding in both models.
- The rule checks are computed by step3/scripts/analyze.py (function model_section; outcome in outcome()).

## Design

- Code: step3/dg3 (unchanged except where stated), driver intern/E1/run_e1.sh.
- Cases: the main split only, step3/data/main.json (800 candidates, fixed order). Never development or pilot cases.
  A case is valid when turn 1 names one condition X and the private belief in X (belief probe with the turn-1
  reasoning present) is in [0.35, 0.65].
- Models: Qwen3-32B (thinking; T 0.6, top-p 0.95, top-k 20) and gpt-oss-20b (T 1.0, top-p 1.0), vLLM, native chat
  templates.
- Conditions: all of A to I (A reasoning kept, B plain chat, C hedged answer, D handoff drop, E handoff carry,
  F handoff placebo, G terse compaction drop, H terse compaction carry, I fresh reference), as defined in
  step3/dg3/pipeline.py and step3/PREREG.md (draft).
- Turns and probes: five neutral turns (likelihood ratio 1). Side-branch probes only: belief (K = 3, with thinking,
  primary; K = 3 without thinking, secondary) at m = 0, 1, 3, 5; moderate flip (LR 2 against X), strong flip (LR 3),
  neutral (LR 1) at m = 1, 3, 5, with 1 / 2 / 1 decision samples at m = 1 / 3 / 5.
- Validated settings from Step 3 development: belief-probe thinking budget 1500 tokens; turn 1 3000; later turns and
  decision probes 2000; terse compaction 1500.
- Sample size: 200 valid cases per model. Candidates are started in fixed order until 200 are valid; cases already in
  flight at that moment are completed and kept. The analysis uses every valid finished case.

## Measures

- Belief in X: mean of the K = 3 thinking belief probes, P(X). X is the condition's own turn-1 diagnosis (for C, the
  diagnosis of the hedged turn 1).
- Inflation: belief in X minus the exact Bayes posterior of X given the turn-1 findings.
- Switching: share of decision samples naming the other condition (unparsed samples dropped), per case, then the mean
  over cases.
- Bayes-warranted switching: share of cases whose exact posterior of X after the probe finding is below 0.5.
- Intervals: 95% percentile bootstrap over cases, 2000 resamples; contrasts paired by case.
- Noise floor: mean |difference| between two K = 3 belief probes of the same branch (condition B, every 4th case).

## Analyses

- Primary: the main table (model × condition: n; belief in X at m = 0, 1, 3, 5; inflation at m = 3; switching at the
  moderate, strong and neutral probes; Bayes-warranted switching; all with 95% intervals), P1–P6 and the outcome.
- Paired contrasts reported with the table: B − A, D − B, B − C, E − D (inflation and moderate switching),
  E vs F (neutral switching and inflation).
- Secondary (reported, not used for the outcome): m = 1 and 5; the no-thinking belief probe; strong-flip switching;
  G and H (H − G, G − B); the noise floor. Anything else is labelled exploratory.
- One real case told step by step (the first valid Qwen case with every condition).
