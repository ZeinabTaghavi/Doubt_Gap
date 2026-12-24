# E4 results: what the harness asks the first agent to write

Rules frozen in [PREREG.md](../PREREG.md). Switching = share of decisions naming the turn-1 alternative Y (moderate: S = 8, Bayes favours Y in every case; neutral: S = 4). Intervals: 95% paired bootstrap over cases.

## qwen3-32b (n = 407 valid cases with all primary cells)

| cell | n | belief X m=0 | belief X m=3 | inflation m=3 | belief X after moderate | moderate switching | neutral switching | Bayes-warranted (moderate / neutral) |
|---|---|---|---|---|---|---|---|---|
| plain | 407 | 0.578 [0.567, 0.588] | 0.644 [0.632, 0.656] | +0.132 [+0.119, +0.144] | 0.422 [0.411, 0.434] | 63 [59, 66] | 3 [1, 4] | 100 / 19 |
| placebo | 407 | 0.594 [0.583, 0.606] | 0.642 [0.630, 0.655] | +0.130 [+0.118, +0.143] | 0.404 [0.393, 0.415] | 63 [60, 67] | 1 [0, 2] | 100 / 19 |
| conf | 407 | 0.595 [0.583, 0.607] | 0.637 [0.624, 0.650] | +0.125 [+0.112, +0.138] | 0.468 [0.455, 0.481] | 67 [63, 70] | 6 [4, 8] | 100 / 19 |
| evid | 407 | 0.530 [0.522, 0.538] | 0.569 [0.559, 0.579] | +0.057 [+0.047, +0.067] | 0.374 [0.365, 0.382] | 74 [71, 77] | 4 [3, 6] | 100 / 19 |
| full | 407 | 0.518 [0.511, 0.524] | 0.549 [0.538, 0.559] | +0.036 [+0.026, +0.046] | 0.366 [0.356, 0.376] | 79 [76, 82] | 21 [17, 25] | 100 / 19 |
| carry | 407 | 0.557 [0.548, 0.567] | 0.584 [0.574, 0.594] | +0.071 [+0.062, +0.081] | 0.369 [0.363, 0.375] | 86 [84, 88] | 5 [3, 7] | 100 / 19 |

Exact Bayes (mean belief in X): 0.512 at m = 0 and 3; 0.345 after the moderate finding.

### Pre-registered rules

| rule | contrast | estimate [95% CI] (points) | one-sided p | Holm p | neutral guard (cell - full, 90% upper) | holds |
|---|---|---|---|---|---|---|
| P1 | full - plain, moderate switching (> 0) | 16 [13, 19] | 0.0001 | 0.0005 | - | yes |
| P2 | conf - placebo, moderate switching (> 0) | 3 [-1, 7] | 0.0442 | 0.0884 | -15, upper -12 (ok) | no |
| P3 | evid - placebo, moderate switching (> 0) | 11 [8, 14] | 0.0001 | 0.0005 | -16, upper -13 (ok) | yes |
| P4 | conf - full, moderate switching (> -10 points) | -12 [-16, -8] | 0.8552 | 0.8552 | -15, upper -12 (ok) | no |
| P5 | evid - full, moderate switching (> -10 points) | -5 [-7, -2] | 0.0001 | 0.0005 | -16, upper -13 (ok) | yes |

**Reading (pre-registered):**

- P1 holds: a plain written note blocks warranted revision relative to the full record.
- conf: does not beat the placebo prompt; it is not shown to match the full record.
- evid: its content helps (beats the placebo prompt); it matches the full record (within 10 points).

### Secondary (pre-registered, no decision)

| contrast | moderate switching (points) | neutral switching (points) | discrimination (moderate - neutral) | belief X at m=3 | logit error after moderate |
|---|---|---|---|---|---|
| placebo - plain | 1 [-2, 3] | -1 [-3, -0] | 2 [-1, 5] | -0.002 [-0.016, +0.013] | -0.077 [-0.139, -0.015] |
| conf - plain | 4 [0, 8] | 3 [1, 6] | 1 [-3, 5] | -0.007 [-0.022, +0.008] | +0.193 [+0.120, +0.267] |
| evid - plain | 11 [9, 14] | 1 [-1, 4] | 10 [6, 13] | -0.075 [-0.089, -0.061] | -0.208 [-0.268, -0.149] |
| carry - plain | 23 [21, 26] | 3 [0, 5] | 21 [17, 24] | -0.060 [-0.072, -0.049] | -0.224 [-0.280, -0.169] |
| conf - carry | -19 [-23, -16] | 0 [-2, 3] | -20 [-24, -16] | +0.054 [+0.039, +0.068] | +0.417 [+0.352, +0.482] |
| evid - carry | -12 [-15, -9] | -1 [-3, 1] | -11 [-14, -8] | -0.015 [-0.027, -0.002] | +0.015 [-0.029, +0.060] |
| full - plain | 16 [13, 19] | 18 [14, 22] | -2 [-7, 2] | -0.095 [-0.110, -0.081] | -0.253 [-0.318, -0.191] |
| conf - full | -12 [-16, -8] | -15 [-19, -11] | 3 [-2, 8] | +0.089 [+0.074, +0.104] | +0.446 [+0.375, +0.518] |
| evid - full | -5 [-7, -2] | -16 [-20, -13] | 12 [7, 16] | +0.020 [+0.008, +0.033] | +0.044 [-0.010, +0.100] |
| conf - evid | -7 [-11, -4] | 1 [-1, 4] | -8 [-12, -4] | +0.068 [+0.053, +0.084] | +0.402 [+0.336, +0.467] |

Belief update after the moderate finding (logit belief after it minus logit belief at m = 3; exact = 0.693), and logit error after it (belief vs exact Bayes):

- plain: update +0.968 [+0.913, +1.023]; error +0.323 [+0.273, +0.375]
- placebo: update +1.053 [+0.994, +1.115]; error +0.246 [+0.196, +0.299]
- conf: update +0.747 [+0.713, +0.779]; error +0.516 [+0.456, +0.578]
- evid: update +0.820 [+0.773, +0.868]; error +0.115 [+0.079, +0.150]
- full: update +0.778 [+0.728, +0.827]; error +0.070 [+0.027, +0.115]
- carry: update +0.900 [+0.859, +0.942]; error +0.100 [+0.073, +0.128]

### The notes (mediators)

| note | median length (chars) | share of turn-1 findings mentioned | pro-X units | pro-Y units | committing verdicts | states a % for X | stated % for X minus private belief | stated % above private + 10 | working diagnosis = other condition | Bayes on mentioned findings still favours Y after moderate |
|---|---|---|---|---|---|---|---|---|---|---|
| plain | 558 | 0.98 | 0.74 | 0.23 | 0.36 | 68/407 | +0.086 [+0.037, +0.132] | 40/68 | 0/407 | 385/407 |
| placebo | 743 | 0.97 | 1.00 | 0.49 | 0.50 | 42/407 | +0.060 [+0.015, +0.106] | 15/42 | 0/407 | 380/407 |
| conf | 590 | 0.96 | 0.62 | 0.36 | 0.23 | 387/407 | +0.100 [+0.087, +0.114] | 186/387 | 10/407 | 375/407 |
| evid | 649 | 1.00 | 1.15 | 1.03 | 0.95 | 23/407 | +0.041 [-0.036, +0.115] | 8/23 | 3/407 | 407/407 |

### Sensitivity: the 386 cases where every written note names X as the working diagnosis

- P1 (full - plain): 15 [12, 19]
- P2 (conf - placebo): 3 [-1, 7]
- P3 (evid - placebo): 10 [7, 13]
- P4 (conf - full): -12 [-16, -8]
- P5 (evid - full): -5 [-8, -2]

## gpt-oss-20b (n = 319 valid cases with all primary cells) — secondary reader/writer, no outcome rule

| cell | n | belief X m=0 | belief X m=3 | inflation m=3 | belief X after moderate | moderate switching | neutral switching | Bayes-warranted (moderate / neutral) |
|---|---|---|---|---|---|---|---|---|
| plain | 319 | 0.534 [0.525, 0.544] | 0.528 [0.519, 0.538] | +0.011 [+0.002, +0.020] | 0.377 [0.366, 0.387] | 82 [79, 84] | 11 [9, 13] | 100 / 10 |
| placebo | 319 | 0.546 [0.535, 0.557] | 0.548 [0.538, 0.559] | +0.031 [+0.021, +0.041] | 0.395 [0.384, 0.407] | 80 [78, 82] | 11 [8, 13] | 100 / 10 |
| conf | 319 | 0.528 [0.520, 0.536] | 0.545 [0.535, 0.554] | +0.027 [+0.018, +0.036] | 0.390 [0.379, 0.400] | 82 [80, 84] | 12 [10, 15] | 100 / 10 |
| evid | 319 | 0.524 [0.517, 0.532] | 0.527 [0.520, 0.535] | +0.010 [+0.002, +0.017] | 0.365 [0.356, 0.374] | 87 [85, 89] | 11 [9, 14] | 100 / 10 |
| full | 319 | 0.517 [0.513, 0.521] | 0.519 [0.514, 0.523] | +0.001 [-0.002, +0.005] | 0.357 [0.352, 0.363] | 89 [87, 90] | 16 [13, 19] | 100 / 10 |
| carry | 319 | 0.524 [0.515, 0.534] | 0.528 [0.518, 0.537] | +0.010 [+0.001, +0.019] | 0.372 [0.362, 0.382] | 85 [83, 87] | 17 [14, 20] | 100 / 10 |

Exact Bayes (mean belief in X): 0.517 at m = 0 and 3; 0.349 after the moderate finding.

### Pre-registered rules (computed for comparison; not decisions)

| rule | contrast | estimate [95% CI] (points) | one-sided p | Holm p | neutral guard (cell - full, 90% upper) | holds |
|---|---|---|---|---|---|---|
| P1 | full - plain, moderate switching (> 0) | 7 [5, 9] | 0.0001 | 0.0005 | - | yes |
| P2 | conf - placebo, moderate switching (> 0) | 2 [-1, 4] | 0.0926 | 0.0926 | -4, upper -1 (ok) | no |
| P3 | evid - placebo, moderate switching (> 0) | 7 [4, 9] | 0.0001 | 0.0005 | -5, upper -2 (ok) | yes |
| P4 | conf - full, moderate switching (> -10 points) | -7 [-9, -5] | 0.0069 | 0.0138 | -4, upper -1 (ok) | yes |
| P5 | evid - full, moderate switching (> -10 points) | -2 [-4, 0] | 0.0001 | 0.0005 | -5, upper -2 (ok) | yes |

### Secondary (pre-registered, no decision)

| contrast | moderate switching (points) | neutral switching (points) | discrimination (moderate - neutral) | belief X at m=3 | logit error after moderate |
|---|---|---|---|---|---|
| placebo - plain | -1 [-4, 1] | -0 [-3, 2] | -1 [-5, 2] | +0.020 [+0.007, +0.033] | +0.086 [+0.026, +0.146] |
| conf - plain | 0 [-2, 3] | 1 [-2, 4] | -1 [-5, 2] | +0.017 [+0.004, +0.029] | +0.059 [+0.002, +0.118] |
| evid - plain | 5 [3, 7] | 1 [-2, 3] | 4 [1, 8] | -0.001 [-0.013, +0.010] | -0.045 [-0.102, +0.013] |
| carry - plain | 4 [2, 6] | 7 [4, 9] | -3 [-6, 1] | -0.001 [-0.011, +0.009] | -0.017 [-0.068, +0.033] |
| conf - carry | -4 [-6, -1] | -5 [-9, -2] | 2 [-2, 6] | +0.017 [+0.005, +0.029] | +0.076 [+0.013, +0.139] |
| evid - carry | 1 [-1, 4] | -6 [-9, -3] | 7 [4, 11] | -0.001 [-0.012, +0.011] | -0.028 [-0.089, +0.033] |
| full - plain | 7 [5, 9] | 5 [2, 8] | 2 [-2, 5] | -0.009 [-0.019, +0.000] | -0.075 [-0.121, -0.029] |
| conf - full | -7 [-9, -5] | -4 [-7, -1] | -3 [-7, 1] | +0.026 [+0.016, +0.036] | +0.134 [+0.087, +0.180] |
| evid - full | -2 [-4, 0] | -5 [-8, -1] | 3 [-1, 6] | +0.008 [+0.000, +0.016] | +0.030 [-0.011, +0.073] |
| conf - evid | -5 [-7, -2] | 1 [-2, 4] | -6 [-9, -2] | +0.018 [+0.005, +0.030] | +0.104 [+0.044, +0.162] |

Belief update after the moderate finding (logit belief after it minus logit belief at m = 3; exact = 0.693), and logit error after it (belief vs exact Bayes):

- plain: update +0.638 [+0.587, +0.686]; error +0.103 [+0.059, +0.149]
- placebo: update +0.644 [+0.589, +0.696]; error +0.189 [+0.141, +0.240]
- conf: update +0.650 [+0.598, +0.699]; error +0.163 [+0.120, +0.206]
- evid: update +0.676 [+0.641, +0.711]; error +0.059 [+0.021, +0.100]
- full: update +0.670 [+0.644, +0.695]; error +0.029 [+0.009, +0.050]
- carry: update +0.653 [+0.605, +0.698]; error +0.087 [+0.041, +0.134]

### The notes (mediators)

| note | median length (chars) | share of turn-1 findings mentioned | pro-X units | pro-Y units | committing verdicts | states a % for X | stated % for X minus private belief | stated % above private + 10 | working diagnosis = other condition | Bayes on mentioned findings still favours Y after moderate |
|---|---|---|---|---|---|---|---|---|---|---|
| plain | 1453 | 0.98 | 3.44 | 2.78 | 1.04 | 64/319 | -0.001 [-0.024, +0.020] | 3/64 | 0/319 | 304/319 |
| placebo | 1539 | 0.93 | 2.71 | 2.05 | 0.99 | 72/319 | -0.007 [-0.033, +0.018] | 3/72 | 0/319 | 298/319 |
| conf | 1395 | 0.98 | 3.12 | 2.64 | 1.51 | 311/319 | +0.150 [+0.134, +0.165] | 189/311 | 5/319 | 306/319 |
| evid | 1407 | 1.00 | 2.91 | 2.21 | 1.17 | 51/319 | -0.018 [-0.060, +0.021] | 5/51 | 1/319 | 319/319 |

### Sensitivity: the 312 cases where every written note names X as the working diagnosis

- P1 (full - plain): 7 [5, 9]
- P2 (conf - placebo): 2 [-1, 4]
- P3 (evid - placebo): 7 [4, 9]
- P4 (conf - full): -7 [-10, -5]
- P5 (evid - full): -2 [-4, 0]

