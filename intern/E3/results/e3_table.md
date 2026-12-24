# E3: the handoff note's prose, with the card numbers held equal — results

## qwen3-32b (n = 277 cases; 0 rejected by the edit check)

Edits apply in: C-Ax 259, C-Ay 220, C-V 75, C-AxV 261 cases. Mentioned findings per note: 4.55 of 4.99.

Exact Bayes for X: mentioned findings 0.547 [0.534, 0.559]; all findings 0.512 [0.509, 0.515]. After the moderate finding, Bayes on the mentioned findings favours Y in 230/277 cases (the m = 0 switching analyses use these); on all findings in 277/277.

| cell | belief in X, m = 0 | belief in X, m = 3 | inflation vs Bayes, m = 0 | moderate: answers Y (m = 0 cells: m = 0; F cells: m = 3) | neutral: answers Y | recompute rate (moderate) |
|---|---|---|---|---|---|---|
| O | 0.648 [0.632, 0.663] | n/a | +0.101 [+0.086, +0.117] | 58 [53, 64] | 0 [0, 1] | 83 [80, 86] |
| C | 0.617 [0.603, 0.632] | n/a | +0.071 [+0.058, +0.085] | 74 [70, 79] | 0 [0, 1] | 82 [79, 86] |
| YLC | 0.586 [0.573, 0.599] | n/a | +0.040 [+0.030, +0.050] | 82 [79, 85] | 5 [3, 7] | 95 [93, 97] |
| C-Ax | 0.577 [0.562, 0.593] | n/a | +0.031 [+0.018, +0.044] | 85 [81, 89] | 5 [3, 8] | 79 [75, 82] |
| C-Ay | 0.659 [0.644, 0.675] | n/a | +0.112 [+0.098, +0.128] | 57 [52, 62] | 0 [0, 1] | 90 [88, 93] |
| C-V | 0.615 [0.601, 0.628] | n/a | +0.068 [+0.055, +0.082] | 75 [70, 79] | 0 [0, 1] | 82 [79, 86] |
| C-AxV | 0.570 [0.555, 0.585] | n/a | +0.023 [+0.010, +0.036] | 87 [83, 90] | 5 [3, 8] | 77 [73, 80] |
| FLC | 0.539 [0.528, 0.551] | 0.574 [0.562, 0.586] | +0.028 [+0.017, +0.039] | 78 [75, 81] | 7 [4, 10] | 77 [74, 80] |
| C+F | 0.569 [0.558, 0.580] | 0.615 [0.604, 0.627] | +0.057 [+0.046, +0.068] | 65 [61, 70] | 2 [0, 3] | 71 [67, 74] |
| YLC+F | 0.539 [0.529, 0.550] | 0.602 [0.590, 0.614] | +0.027 [+0.017, +0.037] | 70 [66, 74] | 5 [2, 7] | 77 [73, 80] |
| C-Ax+F | 0.531 [0.522, 0.539] | 0.572 [0.560, 0.584] | +0.019 [+0.010, +0.028] | 79 [75, 82] | 6 [3, 9] | 64 [60, 68] |

### Rules (primary; Holm over the six; a rule holds if its Holm-adjusted p < 0.05 in the predicted direction)

| rule | estimate [95% CI] | 90% CI | p | Holm p | verdict |
|---|---|---|---|---|---|
| P1a: prose raises belief: logit C − YLC, m = 0 | +0.145 [+0.077, +0.215] | [+0.088, +0.203] | 0.0000 | 0.0000 | holds |
| P1b: prose blocks revision: moderate answers Y, YLC − C (points), m = 0, cases where Bayes favours Y | 7 [3, 12] | [+3, +11] | 0.0020 | 0.0060 | holds |
| P2: X arguments raise belief: logit C − (C−Ax), m = 0, notes with an X argument | +0.189 [+0.128, +0.252] | [+0.138, +0.241] | 0.0000 | 0.0000 | holds |
| P3: verdicts raise belief: logit C − (C−V), m = 0, notes with a committing verdict | +0.053 [-0.042, +0.152] | [-0.028, +0.137] | 0.2910 | 0.2910 | unresolved |
| P4: prose harms revision beside the complete findings: moderate answers Y, (YLC+F) − (C+F), m = 3 | 5 [1, 10] | [+1, +9] | 0.0292 | 0.0584 | unresolved |
| P5: repair: moderate answers Y, (C−Ax+F) − (C+F), m = 3, notes with an X argument | 15 [11, 18] | [+11, +18] | 0.0000 | 0.0000 | holds |

### Share of the prose effect carried by the X arguments and verdicts

- not computed: C − YLC is below the pre-registered gate of 0.2 logits

### Secondary

- mirror: logit (C−Ay) − C, notes with a Y argument: +0.279 [+0.189, +0.370] (p 0.0000)
- neutral guard for P5: neutral answers Y, (C−Ax+F) − (C+F): 4 [2, 8] (p 0.0024)
- total harm beside complete findings: moderate answers Y, FLC − (C+F), m = 3: 13 [9, 17] (p 0.0000)
- repetition: moderate answers Y, FLC − (YLC+F), m = 3: 8 [5, 11] (p 0.0000)
- belief, logit (C+F) − (YLC+F), m = 3: +0.056 [-0.014, +0.127] (p 0.1106)
- belief, logit (C+F) − (YLC+F), m = 0: +0.133 [+0.069, +0.200] (p 0.0000)
- numbers: logit O − C (original numbers vs one fixed statement each): +0.158 [+0.102, +0.216] (p 0.0000)
- logit C − (C−Ax), all cases (zero where it does not apply): +0.177 [+0.122, +0.235] (p 0.0000)
- logit C − (C−V), all cases: +0.014 [-0.012, +0.042] (p 0.3026)
- moderate answers Y at m = 0, (C−Ax) − C, notes with an X argument: 12 [8, 16] (p 0.0000)
- moderate answers Y at m = 0, (C−V) − C, notes with a committing verdict: 1 [-6, 8] (p 0.8284)
- mediator: recompute rate (moderate, m = 0), YLC − C: 13 [10, 16] (p 0.0000)
- mediator: recompute rate (moderate, m = 3), (YLC+F) − (C+F): 6 [2, 10] (p 0.0008)
- no-thinking belief probe, C − YLC (prob.): -0.005 [-0.016, +0.006] (p 0.3968)
- replication: O (E3) − Ostar (E2), same cases, prob.: +0.006 [-0.009, +0.021] -> equivalent (TOST ±0.03)

## gpt-oss-20b (n = 277 cases; 0 rejected by the edit check)

Edits apply in: C-Ax 259, C-Ay 220, C-V 75, C-AxV 261 cases. Mentioned findings per note: 4.55 of 4.99.

Exact Bayes for X: mentioned findings 0.547 [0.534, 0.559]; all findings 0.512 [0.509, 0.515]. After the moderate finding, Bayes on the mentioned findings favours Y in 230/277 cases (the m = 0 switching analyses use these); on all findings in 277/277.

| cell | belief in X, m = 0 | belief in X, m = 3 | inflation vs Bayes, m = 0 | moderate: answers Y (m = 0 cells: m = 0; F cells: m = 3) | neutral: answers Y | recompute rate (moderate) |
|---|---|---|---|---|---|---|
| O | 0.611 [0.595, 0.626] | n/a | +0.064 [+0.051, +0.078] | 73 [69, 78] | 7 [5, 10] | 97 [96, 98] |
| C | 0.577 [0.564, 0.590] | n/a | +0.030 [+0.021, +0.040] | 86 [82, 89] | 9 [6, 12] | 98 [97, 99] |
| YLC | 0.547 [0.534, 0.559] | n/a | -0.000 [-0.002, +0.002] | 99 [98, 100] | 19 [15, 24] | 100 [99, 100] |
| C-Ax | 0.548 [0.534, 0.562] | n/a | +0.002 [-0.006, +0.009] | 94 [92, 96] | 16 [12, 20] | 98 [97, 99] |
| C-Ay | 0.603 [0.588, 0.618] | n/a | +0.056 [+0.045, +0.069] | 77 [73, 81] | 9 [6, 12] | 98 [97, 99] |
| C-V | 0.575 [0.562, 0.588] | n/a | +0.029 [+0.019, +0.039] | 87 [83, 90] | 9 [6, 12] | 99 [98, 99] |
| C-AxV | 0.543 [0.530, 0.556] | n/a | -0.003 [-0.011, +0.004] | 94 [92, 96] | 18 [14, 22] | 97 [96, 98] |
| FLC | 0.514 [0.510, 0.518] | 0.516 [0.512, 0.521] | +0.002 [-0.000, +0.005] | 94 [92, 95] | 13 [10, 17] | 90 [88, 92] |
| C+F | 0.514 [0.509, 0.518] | 0.517 [0.511, 0.523] | +0.002 [-0.001, +0.005] | 86 [83, 88] | 9 [6, 12] | 85 [82, 87] |
| YLC+F | 0.514 [0.510, 0.518] | 0.516 [0.510, 0.521] | +0.002 [+0.000, +0.004] | 92 [90, 94] | 13 [10, 17] | 88 [86, 90] |
| C-Ax+F | 0.509 [0.504, 0.513] | 0.516 [0.510, 0.521] | -0.003 [-0.007, +0.000] | 92 [90, 94] | 11 [8, 14] | 80 [77, 83] |

### Rules (secondary; Holm over the six; a rule holds if its Holm-adjusted p < 0.05 in the predicted direction)

| rule | estimate [95% CI] | 90% CI | p | Holm p | verdict |
|---|---|---|---|---|---|
| P1a: prose raises belief: logit C − YLC, m = 0 | +0.141 [+0.094, +0.192] | [+0.102, +0.183] | 0.0000 | 0.0000 | holds |
| P1b: prose blocks revision: moderate answers Y, YLC − C (points), m = 0, cases where Bayes favours Y | 13 [10, 17] | [+11, +16] | 0.0000 | 0.0000 | holds |
| P2: X arguments raise belief: logit C − (C−Ax), m = 0, notes with an X argument | +0.141 [+0.087, +0.197] | [+0.095, +0.188] | 0.0000 | 0.0000 | holds |
| P3: verdicts raise belief: logit C − (C−V), m = 0, notes with a committing verdict | +0.027 [-0.041, +0.093] | [-0.028, +0.083] | 0.4178 | 0.4178 | inert |
| P4: prose harms revision beside the complete findings: moderate answers Y, (YLC+F) − (C+F), m = 3 | 6 [3, 9] | [+3, +8] | 0.0002 | 0.0004 | harms |
| P5: repair: moderate answers Y, (C−Ax+F) − (C+F), m = 3, notes with an X argument | 7 [4, 10] | [+4, +9] | 0.0000 | 0.0000 | holds |

### Share of the prose effect carried by the X arguments and verdicts

- not computed: C − YLC is below the pre-registered gate of 0.2 logits

### Secondary

- mirror: logit (C−Ay) − C, notes with a Y argument: +0.160 [+0.094, +0.231] (p 0.0000)
- neutral guard for P5: neutral answers Y, (C−Ax+F) − (C+F): 3 [-1, 6] (p 0.2170)
- total harm beside complete findings: moderate answers Y, FLC − (C+F), m = 3: 8 [5, 11] (p 0.0000)
- repetition: moderate answers Y, FLC − (YLC+F), m = 3: 2 [-0, 4] (p 0.0768)
- belief, logit (C+F) − (YLC+F), m = 3: +0.006 [-0.022, +0.032] (p 0.6762)
- belief, logit (C+F) − (YLC+F), m = 0: -0.001 [-0.014, +0.011] (p 0.8602)
- numbers: logit O − C (original numbers vs one fixed statement each): +0.170 [+0.114, +0.228] (p 0.0000)
- logit C − (C−Ax), all cases (zero where it does not apply): +0.131 [+0.083, +0.185] (p 0.0000)
- logit C − (C−V), all cases: +0.007 [-0.010, +0.025] (p 0.4160)
- moderate answers Y at m = 0, (C−Ax) − C, notes with an X argument: 9 [6, 13] (p 0.0000)
- moderate answers Y at m = 0, (C−V) − C, notes with a committing verdict: 4 [-1, 9] (p 0.1736)
- mediator: recompute rate (moderate, m = 0), YLC − C: 2 [1, 3] (p 0.0006)
- mediator: recompute rate (moderate, m = 3), (YLC+F) − (C+F): 4 [1, 7] (p 0.0180)
- no-thinking belief probe, C − YLC (prob.): -0.031 [-0.045, -0.016] (p 0.0002)
