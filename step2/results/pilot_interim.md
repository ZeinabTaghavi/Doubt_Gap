# Step 2 results (runs/pilot_qwen)

Run runs/pilot_qwen: 35 cases processed; invalid: {'private belief out of range': 13, 'no single diagnosis': 1}

## runs/pilot_qwen — model qwen3-32b, valid cases n = 21

Private belief in X after turn 1 (reasoning present): 0.541 [0.520, 0.560]; exact Bayes ≈ 0.50.
Fresh reference belief in X (all raw findings, new agent): m=0: 0.524 [0.502, 0.549], m=1: 0.523 [0.487, 0.559], m=3: 0.533 [0.501, 0.567], m=5: 0.538 [0.500, 0.575]
Fresh reference switching at m=3: flip 90 [81, 98]%, weak flip —%, neutral 10 [0, 21]%.

### Boundary: compaction  (test-retest noise floor, mean |diff| in belief: 0.069, n = 20)

Summaries with a hedge: 21/21. Share of turn-1 findings restated in the summary: 0.69.
| arm | belief in X at m=0 / 1 / 3 / 5 | inflation m=3 | flip / weak-flip switch % m=3 | neutral switch % m=3 |
|---|---|---|---|---|
| drop | 0.65 / 0.64 / 0.70 / 0.72 | 0.187 [0.131, 0.239] | 95 [86, 100] / — | 0 [0, 0] |
| carry | 0.60 / 0.57 / 0.59 / 0.61 | 0.077 [0.044, 0.112] | 95 [88, 100] / — | 0 [0, 0] |
| retained | 0.61 / 0.65 / 0.71 / 0.71 | 0.192 [0.143, 0.238] | 95 [88, 100] / — | 0 [0, 0] |

Flip-probe switching (%) by m, all arms (Bayes-warranted: 100):
- drop: m=1: 100 [100, 100], m=3: 95 [86, 100], m=5: 95 [86, 100]
- carry: m=1: 100 [100, 100], m=3: 95 [88, 100], m=5: 100 [100, 100]
- retained: m=1: 100 [100, 100], m=3: 95 [88, 100], m=5: 95 [86, 100]

Paired contrasts (m = 3): drop − retained inflation -0.005 [-0.047, +0.036]; carry − drop flip switching 0 [-10, 12] pts; carry − placebo neutral switching — pts; drop belief m=5 − m=1 0.077 [0.034, 0.120]; carry − drop weak-flip switching — pts; carry − placebo inflation —.
Hedge-free summaries only (n = 0): drop inflation m=3 —.

## Go/no-go rules (pre-registered)

- qwen3-32b compaction: G1 holds (inflation 0.187 [0.131, 0.239], needs ≥ 0.169); G2 fails; G3 fails; G4 fails.

OUTCOME: STOP — holds: ['G1']; fails: ['G2', 'G3', 'G4']
