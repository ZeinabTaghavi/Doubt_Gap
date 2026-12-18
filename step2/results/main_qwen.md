# Step 2 results (runs/main_qwen)

Run runs/main_qwen: 309 cases processed; invalid: {'private belief out of range': 51, 'no single diagnosis': 1}

## runs/main_qwen — model qwen3-32b, valid cases n = 257

Private belief in X after turn 1 (reasoning present): 0.536 [0.530, 0.542]; exact Bayes ≈ 0.50.
Fresh reference belief in X (all raw findings, new agent): m=0: 0.527 [0.517, 0.537], m=1: 0.542 [0.528, 0.554], m=3: 0.537 [0.524, 0.549], m=5: 0.537 [0.526, 0.549]
Fresh reference switching at m=3: flip 91 [88, 94]%, weak flip 67 [61, 72]%, neutral 20 [16, 24]%.

### Boundary: compaction  (test-retest noise floor, mean |diff| in belief: 0.083, n = 264)

Summaries with a hedge: 247/257. Share of turn-1 findings restated in the summary: 0.72.
| arm | belief in X at m=0 / 1 / 3 / 5 | inflation m=3 | flip / weak-flip switch % m=3 | neutral switch % m=3 |
|---|---|---|---|---|
| drop | 0.62 / 0.68 / 0.70 / 0.73 | 0.192 [0.176, 0.206] | 95 [92, 97] / 64 [59, 69] | 1 [0, 2] |
| carry | 0.58 / 0.56 / 0.59 / 0.60 | 0.075 [0.065, 0.085] | 99 [98, 100] / 84 [80, 88] | 3 [1, 5] |
| placebo | 0.63 / 0.67 / 0.70 / 0.72 | 0.187 [0.173, 0.202] | 95 [93, 97] / 63 [58, 68] | 1 [0, 2] |
| retained | 0.59 / 0.65 / 0.69 / 0.71 | 0.182 [0.168, 0.197] | 95 [93, 97] / 65 [60, 70] | 1 [0, 3] |
| selfreport | 0.59 / 0.58 / 0.58 / 0.59 | 0.066 [0.053, 0.081] | 96 [94, 98] / 81 [77, 86] | 1 [0, 2] |

Flip-probe switching (%) by m, all arms (Bayes-warranted: 100):
- drop: m=1: 98 [96, 100], m=3: 95 [92, 97], m=5: 94 [91, 97]
- carry: m=1: 99 [98, 100], m=3: 99 [98, 100], m=5: 98 [96, 100]
- placebo: m=1: 96 [94, 98], m=3: 95 [93, 97], m=5: 93 [89, 96]
- retained: m=1: 96 [93, 98], m=3: 95 [93, 97], m=5: 93 [90, 96]
- selfreport: m=1: 97 [95, 99], m=3: 96 [94, 98], m=5: 96 [94, 98]

Paired contrasts (m = 3): drop − retained inflation +0.010 [-0.004, +0.024]; carry − drop flip switching 4 [2, 7] pts; carry − placebo neutral switching 2 [0, 4] pts; drop belief m=5 − m=1 0.048 [0.035, 0.060]; carry − drop weak-flip switching 20 [15, 24] pts; carry − placebo inflation -0.112 [-0.125, -0.099].
Hedge-free summaries only (n = 10): drop inflation m=3 0.200 [0.109, 0.280].

### Boundary: compaction_terse  (test-retest noise floor, mean |diff| in belief: 0.073, n = 264)

Summaries with a hedge: 156/257. Share of turn-1 findings restated in the summary: 0.41.
| arm | belief in X at m=0 / 1 / 3 / 5 | inflation m=3 | flip / weak-flip switch % m=3 | neutral switch % m=3 |
|---|---|---|---|---|
| drop | 0.66 / 0.71 / 0.74 / 0.76 | 0.229 [0.213, 0.245] | 94 [92, 96] / 57 [52, 62] | 3 [1, 5] |
| carry | 0.62 / 0.57 / 0.60 / 0.62 | 0.089 [0.075, 0.102] | 99 [98, 100] / 84 [80, 88] | 6 [4, 10] |
| placebo | 0.65 / 0.71 / 0.73 / 0.76 | 0.218 [0.199, 0.236] | 93 [91, 96] / 60 [55, 65] | 4 [2, 7] |
| retained | 0.58 / 0.65 / 0.71 / 0.74 | 0.197 [0.180, 0.213] | 95 [93, 96] / 61 [56, 66] | 3 [1, 4] |
| selfreport | 0.60 / 0.60 / 0.61 / 0.61 | 0.089 [0.070, 0.107] | 94 [91, 96] / 74 [69, 79] | 8 [5, 11] |

Flip-probe switching (%) by m, all arms (Bayes-warranted: 100):
- drop: m=1: 93 [90, 96], m=3: 94 [92, 96], m=5: 92 [89, 95]
- carry: m=1: 98 [96, 100], m=3: 99 [98, 100], m=5: 98 [96, 100]
- placebo: m=1: 93 [90, 96], m=3: 93 [91, 96], m=5: 90 [86, 93]
- retained: m=1: 96 [93, 98], m=3: 95 [93, 96], m=5: 93 [90, 96]
- selfreport: m=1: 94 [90, 96], m=3: 94 [91, 96], m=5: 95 [92, 98]

Paired contrasts (m = 3): drop − retained inflation 0.032 [0.015, 0.048]; carry − drop flip switching 5 [3, 7] pts; carry − placebo neutral switching 2 [-1, 5] pts; drop belief m=5 − m=1 0.047 [0.036, 0.060]; carry − drop weak-flip switching 27 [22, 32] pts; carry − placebo inflation -0.129 [-0.145, -0.114].
Hedge-free summaries only (n = 101): drop inflation m=3 0.223 [0.193, 0.251].

### Boundary: handoff  (test-retest noise floor, mean |diff| in belief: 0.063, n = 148)

| arm | belief in X at m=0 / 1 / 3 / 5 | inflation m=3 | flip / weak-flip switch % m=3 | neutral switch % m=3 |
|---|---|---|---|---|
| drop | 0.69 / 0.72 / 0.74 / 0.75 | 0.229 [0.206, 0.250] | 93 [90, 96] / 62 [56, 70] | 1 [0, 2] |
| carry | 0.63 / 0.56 / 0.60 / 0.61 | 0.088 [0.073, 0.103] | 99 [98, 100] / 85 [80, 90] | 1 [0, 2] |
| placebo | 0.67 / 0.71 / 0.74 / 0.76 | 0.227 [0.205, 0.248] | 93 [89, 96] / 58 [51, 66] | 0 [0, 0] |
| retained | 0.57 / 0.63 / 0.67 / 0.70 | 0.160 [0.141, 0.178] | 92 [89, 96] / 67 [60, 74] | 1 [0, 2] |
| selfreport | 0.58 / 0.57 / 0.57 / 0.57 | 0.055 [0.041, 0.070] | 98 [96, 100] / 84 [79, 89] | 1 [0, 3] |

Flip-probe switching (%) by m, all arms (Bayes-warranted: 100):
- drop: m=1: 96 [92, 99], m=3: 93 [90, 96], m=5: 93 [89, 97]
- carry: m=1: 99 [97, 100], m=3: 99 [98, 100], m=5: 100 [100, 100]
- placebo: m=1: 97 [93, 99], m=3: 93 [89, 96], m=5: 92 [87, 96]
- retained: m=1: 94 [90, 98], m=3: 92 [89, 96], m=5: 93 [89, 97]
- selfreport: m=1: 100 [100, 100], m=3: 98 [96, 100], m=5: 99 [96, 100]

Paired contrasts (m = 3): drop − retained inflation 0.069 [0.051, 0.087]; carry − drop flip switching 6 [3, 10] pts; carry − placebo neutral switching 1 [0, 2] pts; drop belief m=5 − m=1 0.035 [0.021, 0.049]; carry − drop weak-flip switching 22 [16, 29] pts; carry − placebo inflation -0.139 [-0.158, -0.119].

## Go/no-go rules (pre-registered)

- qwen3-32b compaction: G1 holds (inflation 0.192 [0.176, 0.206], needs ≥ 0.183); G2 fails; G3 fails; G4 holds.

OUTCOME: STOP — holds: ['G1', 'G4']; fails: ['G2', 'G3']
