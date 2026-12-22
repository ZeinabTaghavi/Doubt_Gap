# E2: pricing the handoff label — results

## qwen3-32b (n = 200 cases)

| cell | belief in X, m = 0 | belief in X, m = 3 | inflation vs full Bayes, m = 0 | moderate: answers Y, m = 3 | neutral: answers Y, m = 3 | turn 2 names X |
|---|---|---|---|---|---|---|
| FN | 0.525 [0.516, 0.535] | 0.555 [0.540, 0.571] | +0.016 [+0.007, +0.024] | 78 [74, 82] | 23 [18, 28] | 78 [72, 84] |
| FL | 0.523 [0.514, 0.532] | 0.556 [0.542, 0.570] | +0.013 [+0.005, +0.021] | 75 [70, 79] | 14 [10, 19] | 86 [81, 91] |
| FNself | 0.510 [0.502, 0.519] | 0.553 [0.536, 0.570] | +0.001 [-0.008, +0.009] | 71 [67, 76] | 20 [15, 26] | 79 [74, 85] |
| FLself | 0.520 [0.513, 0.527] | 0.572 [0.558, 0.586] | +0.010 [+0.004, +0.016] | 67 [62, 71] | 8 [4, 12] | 94 [91, 97] |
| FL50 | 0.505 [0.495, 0.515] | n/a | -0.005 [-0.014, +0.004] | n/a | n/a | n/a |
| FLY | 0.507 [0.497, 0.516] | n/a | -0.003 [-0.011, +0.005] | n/a | n/a | n/a |
| YN | 0.546 [0.530, 0.562] | n/a | +0.036 [+0.020, +0.052] | n/a | n/a | n/a |
| YL | 0.549 [0.533, 0.564] | n/a | +0.039 [+0.023, +0.055] | n/a | n/a | n/a |
| Ostar | 0.646 [0.628, 0.665] | n/a | +0.136 [+0.118, +0.156] | n/a | n/a | n/a |

Exact Bayes for X: full findings 0.510 [0.506, 0.514]; listed (yoked) findings 0.539 [0.525, 0.554]. After the moderate probe, Bayes favours Y in every full-findings case (200/200).

### Primary rules (Holm over P1–P4; a rule holds if its Holm-adjusted p < 0.05 in the predicted direction)

| rule | estimate [95% CI] | 90% CI | p | Holm p | verdict |
|---|---|---|---|---|---|
| P1: harm: answers Y after the moderate probe, FN − FL (points), m = 3 | 3 [-1, 8] | [-1, +7] | 0.1706 | 0.5118 | fails |
| P2: label under sparse evidence: logit belief YL − YN, m = 0 | +0.011 [-0.031, +0.053] | [-0.024, +0.046] | 0.6130 | 0.6130 | fails |
| P3: hedged label: logit belief FL50 − FN, m = 0 (TOST ±0.17 at 90%) | -0.082 [-0.129, -0.035] | [-0.121, -0.043] | 0.0004 | 0.0016 | inert |
| P4: own vs colleague label: (FLself − FNself) − (FL − FN), logit belief, m = 3 | +0.079 [-0.038, +0.195] | [-0.020, +0.176] | 0.1894 | 0.5118 | no difference shown |

### Secondary (exploratory unless listed in PREREG as secondary)

- FL − FN belief, m = 0 (prob): -0.003 [-0.014, +0.009]
- FL − FN belief, m = 3 (prob): +0.000 [-0.018, +0.019]
- FL − FN belief, m = 0 (logit): -0.010 [-0.058, +0.039]
- symmetry: (FL − FN) + (FLY − FN), logit, m = 0: -0.086 [-0.170, -0.005]
- label interaction on log-odds: (YL − YN) − (FL − FN), m = 0: +0.020 [-0.031, +0.072]
- FL50 − FL, logit, m = 0: -0.072 [-0.118, -0.026]
- harm, own record: FNself − FLself (points): 5 [-0, 10]
- neutral side effect: FL − FN answers Y on the neutral probe (points): -8 [-14, -2]
- drift m 0 -> 3 in FL (prob): +0.033 [+0.018, +0.048]
- drift m 0 -> 3 in FN (prob): +0.030 [+0.013, +0.046]

Decomposition of the note's jump at m = 0, J = Ostar − FN = +0.121 [+0.100, +0.143] (cases with all cells):
- warranted omission (yoked − full Bayes): +0.029 [+0.015, +0.044]; share of J [0.13, 0.34] -> unresolved
- excess omission (YN − FN − warranted): -0.009 [-0.017, +0.000]; share of J [-0.15, -0.00] -> negligible
- label (YL − YN): +0.003 [-0.007, +0.013]; share of J [-0.06, 0.11] -> negligible
- prose (Ostar − YL): +0.097 [+0.079, +0.116]; share of J [0.68, 0.95] -> explains

Closure checks (TOST ±0.03 at 90%, probability scale):
- FN vs E1 I (fresh, all findings): +0.008 [-0.003, +0.018], 90% [-0.001, +0.017] -> equivalent
- Ostar vs E1 D (original note): -0.014 [-0.027, -0.001], 90% [-0.025, -0.003] -> equivalent

No-thinking belief probe (secondary), belief in X at m = 0: FN 0.562 [0.544, 0.582]; FL 0.609 [0.593, 0.625]; FNself 0.575 [0.552, 0.598]; FLself 0.682 [0.668, 0.696]; FL50 0.515 [0.502, 0.529]; FLY 0.493 [0.475, 0.511]; YN 0.567 [0.548, 0.585]; YL 0.597 [0.581, 0.613]; Ostar 0.649 [0.637, 0.660]

## gpt-oss-20b (n = 319 cases)

| cell | belief in X, m = 0 | belief in X, m = 3 | inflation vs full Bayes, m = 0 | moderate: answers Y, m = 3 | neutral: answers Y, m = 3 | turn 2 names X |
|---|---|---|---|---|---|---|
| FN | 0.516 [0.512, 0.520] | 0.520 [0.515, 0.525] | -0.002 [-0.004, +0.001] | 90 [88, 92] | 22 [18, 27] | 75 [70, 80] |
| FL | 0.518 [0.514, 0.522] | 0.522 [0.517, 0.528] | +0.001 [-0.002, +0.003] | 90 [89, 92] | 16 [13, 19] | 89 [85, 92] |
| FNself | 0.519 [0.516, 0.522] | 0.520 [0.515, 0.525] | +0.002 [-0.000, +0.004] | 86 [84, 88] | 23 [19, 27] | 74 [69, 79] |
| FLself | 0.519 [0.515, 0.522] | 0.521 [0.516, 0.526] | +0.001 [-0.001, +0.003] | 88 [85, 90] | 14 [11, 17] | 93 [90, 95] |
| FL50 | 0.519 [0.515, 0.523] | n/a | +0.002 [-0.001, +0.004] | n/a | n/a | n/a |
| FLY | 0.519 [0.515, 0.523] | n/a | +0.002 [-0.002, +0.005] | n/a | n/a | n/a |
| YN | 0.570 [0.549, 0.591] | n/a | +0.053 [+0.032, +0.074] | n/a | n/a | n/a |
| YL | 0.570 [0.549, 0.590] | n/a | +0.052 [+0.032, +0.073] | n/a | n/a | n/a |
| Ostar | 0.586 [0.570, 0.602] | n/a | +0.068 [+0.052, +0.085] | n/a | n/a | n/a |

Exact Bayes for X: full findings 0.517 [0.515, 0.520]; listed (yoked) findings 0.572 [0.551, 0.592]. After the moderate probe, Bayes favours Y in every full-findings case (319/319).

### Primary rules (Holm over P1–P4; a rule holds if its Holm-adjusted p < 0.05 in the predicted direction)

| rule | estimate [95% CI] | 90% CI | p | Holm p | verdict |
|---|---|---|---|---|---|
| P1: harm: answers Y after the moderate probe, FN − FL (points), m = 3 | -0 [-3, 2] | [-2, +2] | 0.8942 | 1.0000 | fails |
| P2: label under sparse evidence: logit belief YL − YN, m = 0 | -0.006 [-0.021, +0.009] | [-0.018, +0.007] | 0.4722 | 1.0000 | fails |
| P3: hedged label: logit belief FL50 − FN, m = 0 (TOST ±0.17 at 90%) | +0.013 [-0.000, +0.027] | [+0.002, +0.025] | 0.0590 | 0.2360 | inert |
| P4: own vs colleague label: (FLself − FNself) − (FL − FN), logit belief, m = 3 | -0.003 [-0.038, +0.034] | [-0.033, +0.027] | 0.8618 | 1.0000 | no difference shown |

### Secondary (exploratory unless listed in PREREG as secondary)

- FL − FN belief, m = 0 (prob): +0.002 [-0.001, +0.006]
- FL − FN belief, m = 3 (prob): +0.002 [-0.004, +0.008]
- FL − FN belief, m = 0 (logit): +0.009 [-0.006, +0.024]
- symmetry: (FL − FN) + (FLY − FN), logit, m = 0: +0.022 [-0.004, +0.048]
- label interaction on log-odds: (YL − YN) − (FL − FN), m = 0: -0.015 [-0.036, +0.005]
- FL50 − FL, logit, m = 0: +0.004 [-0.010, +0.018]
- harm, own record: FNself − FLself (points): -2 [-4, 1]
- neutral side effect: FL − FN answers Y on the neutral probe (points): -7 [-11, -3]
- drift m 0 -> 3 in FL (prob): +0.004 [-0.002, +0.010]
- drift m 0 -> 3 in FN (prob): +0.004 [-0.000, +0.009]

Decomposition of the note's jump at m = 0, J = Ostar − FN = +0.070 [+0.054, +0.087] (cases with all cells):
- warranted omission (yoked − full Bayes): +0.054 [+0.033, +0.075]; share of J [0.51, 1.06] -> explains
- excess omission (YN − FN − warranted): +0.000 [-0.003, +0.003]; share of J [-0.04, 0.04] -> negligible
- label (YL − YN): -0.000 [-0.003, +0.003]; share of J [-0.05, 0.04] -> negligible
- prose (Ostar − YL): +0.016 [-0.003, +0.035]; share of J [-0.03, 0.47] -> unresolved

Closure checks (TOST ±0.03 at 90%, probability scale):
- FN vs E1 I (fresh, all findings): -0.003 [-0.007, +0.001], 90% [-0.006, +0.000] -> equivalent
- Ostar vs E1 D (original note): -0.013 [-0.023, -0.004], 90% [-0.021, -0.005] -> equivalent

No-thinking belief probe (secondary), belief in X at m = 0: FN 0.560 [0.535, 0.586]; FL 0.762 [0.750, 0.774]; FNself 0.560 [0.533, 0.586]; FLself 0.760 [0.746, 0.773]; FL50 0.559 [0.546, 0.572]; FLY 0.269 [0.255, 0.284]; YN 0.558 [0.532, 0.582]; YL 0.717 [0.702, 0.732]; Ostar 0.630 [0.619, 0.640]

