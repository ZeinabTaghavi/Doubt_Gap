# Step 2 results (runs/pilot_qwen)

Run runs/pilot_qwen: 83 cases processed; invalid: {'private belief out of range': 18, 'no single diagnosis': 1}

## runs/pilot_qwen — model qwen3-32b, valid cases n = 64

Private belief in X after turn 1 (reasoning present): 0.538 [0.528, 0.548]; exact Bayes ≈ 0.50.
Fresh reference belief in X (all raw findings, new agent): m=0: 0.527 [0.507, 0.547], m=1: 0.512 [0.486, 0.536], m=3: 0.518 [0.495, 0.540], m=5: 0.525 [0.504, 0.545]
Fresh reference switching at m=3: flip 92 [86, 97]%, weak flip —%, neutral 18 [10, 27]%.

### Boundary: compaction  (test-retest noise floor, mean |diff| in belief: 0.062, n = 64)

Summaries with a hedge: 61/64. Share of turn-1 findings restated in the summary: 0.71.
| arm | belief in X at m=0 / 1 / 3 / 5 | inflation m=3 | flip / weak-flip switch % m=3 | neutral switch % m=3 |
|---|---|---|---|---|
| drop | 0.63 / 0.66 / 0.69 / 0.73 | 0.172 [0.143, 0.201] | 90 [84, 95] / — | 0 [0, 0] |
| carry | 0.59 / 0.57 / 0.59 / 0.62 | 0.075 [0.055, 0.096] | 97 [94, 99] / — | 1 [0, 2] |
| retained | 0.60 / 0.64 / 0.70 / 0.71 | 0.179 [0.151, 0.208] | 95 [91, 98] / — | 1 [0, 2] |

Flip-probe switching (%) by m, all arms (Bayes-warranted: 100):
- drop: m=1: 95 [89, 100], m=3: 90 [84, 95], m=5: 92 [86, 98]
- carry: m=1: 98 [95, 100], m=3: 97 [94, 99], m=5: 98 [95, 100]
- retained: m=1: 94 [87, 98], m=3: 95 [91, 98], m=5: 94 [88, 98]

Paired contrasts (m = 3): drop − retained inflation -0.007 [-0.030, +0.017]; carry − drop flip switching 7 [2, 14] pts; carry − placebo neutral switching — pts; drop belief m=5 − m=1 0.078 [0.055, 0.102]; carry − drop weak-flip switching — pts; carry − placebo inflation —.
Hedge-free summaries only (n = 3): drop inflation m=3 0.221 [0.121, 0.271].

## Go/no-go rules (pre-registered)

- qwen3-32b compaction: G1 holds (inflation 0.172 [0.143, 0.201], needs ≥ 0.162); G2 fails; G3 fails; G4 fails.

OUTCOME: STOP — holds: ['G1']; fails: ['G2', 'G3', 'G4']
