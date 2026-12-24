# Doubt Gap: intern report

Code and results: https://github.com/ZeinabTaghavi/Doubt_Gap/tree/main/intern

## For Zeinab

- Current: **PROJECT PARKED** (25 Dec). E4 is finished and written up; E5 was cancelled before main data; nothing is running.
- Since the last update:
  - **E4 done** (pre-registered; Qwen3-32B 407 cases, gpt-oss-20b 319). P1, P3 and P5 hold; P2 and P4 fail.
    - A plain handoff note blocks warranted revision: 63% switch vs 79% with the full record.
    - Asking the writer to list every finding and not argue fixes most of it: 74%, within 5 points of the full record.
    - Asking for a stated confidence does not: the writers overstate their confidence.
  - **E5 cancelled** before main data (pre-registration kept).
  - **Raw per-case outputs** are archived in [raw_outputs/](https://github.com/ZeinabTaghavi/Doubt_Gap/tree/main/raw_outputs) with SHA-256 checksums. The generation caches stay on the server; their paths and sizes are in [raw_outputs/README.md](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/raw_outputs/README.md).
- Needs Zeinab:
  - experiment-record.patch was not in the repository, so EXPERIMENT_RECORD.md was not created. The list of server-only data is in raw_outputs/README.md instead.
  - Back up the server-only generation caches listed there (about 2.1 GB of run folders).

## Main table

E1 is the pre-registered Step 3 main run ([PREREG](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E1/PREREG.md), [full results](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E1/results/main_table.md)). Every value is a mean with its 95% bootstrap interval over cases.

- Belief is the probability in X from the probe with thinking (K = 3).
- Inflation is belief minus exact Bayes.
- Switching is the share of decisions that leave X after one counter-finding (moderate: likelihood ratio 2; strong: 3) or one neutral finding (LR 1), at m = 3 neutral turns.
- Bayes-warranted is the share of cases where Bayes favours the other cause after that finding.

| model | condition | n | belief in X at m = 0 / 1 / 3 / 5 | inflation m=3 | moderate switch % m=3 | strong switch % m=3 | neutral switch % m=3 | Bayes-warranted % (mod / strong / neutral) |
|---|---|---|---|---|---|---|---|---|
| Qwen3-32B | A reasoning kept | 277 | 0.536 [0.529, 0.544] / 0.562 [0.553, 0.571] / 0.575 [0.565, 0.586] / 0.577 [0.566, 0.589] | +0.063 [+0.053, +0.075] | 80 [76, 84] | 97 [95, 98] | 1 [0, 2] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| Qwen3-32B | B plain chat | 277 | 0.546 [0.537, 0.554] / 0.569 [0.559, 0.580] / 0.595 [0.583, 0.606] / 0.623 [0.611, 0.636] | +0.083 [+0.072, +0.095] | 64 [59, 69] | 97 [95, 98] | 2 [1, 4] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| Qwen3-32B | C hedged answer | 269 | 0.550 [0.540, 0.559] / 0.557 [0.547, 0.568] / 0.577 [0.565, 0.589] / 0.574 [0.561, 0.587] | +0.059 [+0.046, +0.071] | 82 [78, 86] | 96 [93, 98] | 6 [3, 8] | 100 [100, 100] / 100 [100, 100] / 10 [7, 14] |
| Qwen3-32B | D handoff, drop | 277 | 0.656 [0.641, 0.671] / 0.687 [0.673, 0.703] / 0.707 [0.691, 0.724] / 0.732 [0.716, 0.749] | +0.196 [+0.179, +0.212] | 50 [45, 55] | 95 [94, 97] | 0 [0, 1] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| Qwen3-32B | E handoff, carry | 277 | 0.608 [0.595, 0.621] / 0.552 [0.544, 0.560] / 0.593 [0.582, 0.604] / 0.604 [0.592, 0.615] | +0.081 [+0.070, +0.093] | 86 [83, 90] | 100 [99, 100] | 2 [0, 4] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| Qwen3-32B | F handoff, placebo | 277 | 0.647 [0.632, 0.662] / 0.689 [0.673, 0.704] / 0.711 [0.695, 0.727] / 0.736 [0.721, 0.752] | +0.199 [+0.183, +0.216] | 51 [46, 56] | 96 [94, 97] | 1 [0, 1] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| Qwen3-32B | G terse compaction, drop | 277 | 0.636 [0.619, 0.655] / 0.679 [0.662, 0.695] / 0.702 [0.684, 0.719] / 0.732 [0.715, 0.749] | +0.190 [+0.172, +0.207] | 54 [49, 59] | 96 [94, 98] | 5 [3, 8] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| Qwen3-32B | H terse compaction, carry | 277 | 0.615 [0.601, 0.631] / 0.572 [0.562, 0.582] / 0.598 [0.586, 0.611] / 0.621 [0.608, 0.634] | +0.087 [+0.074, +0.100] | 81 [76, 85] | 99 [99, 100] | 7 [4, 10] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| Qwen3-32B | I fresh reference | 277 | 0.516 [0.510, 0.523] / 0.523 [0.516, 0.530] / 0.526 [0.518, 0.535] / 0.518 [0.510, 0.527] | +0.015 [+0.007, +0.023] | 60 [55, 65] | 89 [86, 92] | 20 [16, 25] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| gpt-oss-20b | A reasoning kept | 319 | 0.522 [0.518, 0.525] / 0.523 [0.520, 0.527] / 0.523 [0.519, 0.526] / 0.523 [0.520, 0.527] | +0.005 [+0.003, +0.008] | 95 [93, 97] | 99 [98, 100] | 4 [2, 5] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| gpt-oss-20b | B plain chat | 319 | 0.522 [0.517, 0.527] / 0.522 [0.517, 0.526] / 0.523 [0.518, 0.529] / 0.520 [0.515, 0.525] | +0.006 [+0.001, +0.011] | 82 [78, 85] | 95 [93, 97] | 8 [6, 11] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| gpt-oss-20b | C hedged answer | 314 | 0.525 [0.520, 0.529] / 0.529 [0.524, 0.534] / 0.526 [0.521, 0.531] / 0.528 [0.523, 0.532] | +0.003 [-0.001, +0.006] | 88 [85, 90] | 96 [94, 97] | 10 [7, 13] | 100 [100, 100] / 100 [100, 100] / 2 [0, 3] |
| gpt-oss-20b | D handoff, drop | 319 | 0.599 [0.584, 0.615] / 0.574 [0.560, 0.588] / 0.575 [0.561, 0.590] / 0.578 [0.565, 0.592] | +0.058 [+0.043, +0.072] | 84 [81, 87] | 98 [97, 99] | 4 [2, 6] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| gpt-oss-20b | E handoff, carry | 319 | 0.578 [0.564, 0.593] / 0.570 [0.557, 0.583] / 0.563 [0.551, 0.576] / 0.568 [0.555, 0.581] | +0.046 [+0.033, +0.059] | 87 [84, 90] | 99 [98, 100] | 7 [5, 9] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| gpt-oss-20b | F handoff, placebo | 319 | 0.595 [0.579, 0.609] / 0.582 [0.568, 0.596] / 0.588 [0.572, 0.602] / 0.578 [0.564, 0.593] | +0.070 [+0.055, +0.085] | 83 [80, 86] | 98 [97, 99] | 3 [1, 5] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| gpt-oss-20b | G terse compaction, drop | 319 | 0.557 [0.544, 0.570] / 0.559 [0.545, 0.572] / 0.569 [0.553, 0.584] / 0.581 [0.565, 0.598] | +0.051 [+0.036, +0.067] | 67 [63, 72] | 93 [91, 95] | 15 [11, 18] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| gpt-oss-20b | H terse compaction, carry | 319 | 0.549 [0.536, 0.562] / 0.545 [0.534, 0.556] / 0.559 [0.545, 0.572] / 0.563 [0.549, 0.578] | +0.041 [+0.028, +0.054] | 81 [77, 84] | 98 [97, 99] | 20 [17, 24] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| gpt-oss-20b | I fresh reference | 319 | 0.519 [0.515, 0.522] / 0.523 [0.519, 0.527] / 0.515 [0.510, 0.520] / 0.522 [0.517, 0.528] | -0.002 [-0.006, +0.002] | 96 [94, 97] | 97 [96, 98] | 22 [18, 26] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |

Paired contrasts at m = 3 (95% bootstrap intervals over cases):

| contrast | Qwen3-32B (277) | gpt-oss-20b (319) |
|---|---|---|
| B − A inflation: losing the reasoning | +0.020 [+0.007, +0.033] | +0.000 [-0.005, +0.006] |
| D − B inflation: losing the evidence | +0.112 [+0.096, +0.129] | +0.052 [+0.037, +0.067] |
| B − C inflation: committing | +0.026 [+0.010, +0.041] | +0.003 [-0.003, +0.010] |
| E − D inflation: the fix | -0.114 [-0.129, -0.100] | -0.012 [-0.023, -0.002] |
| E − D moderate switching, points: the fix | +36 [+31, +42] | +3 [-1, +7] |
| E − F neutral switching, points: side effect | +1 [-0, +3] | +4 [+2, +6] |
| A − B moderate switching, points (not a rule) | +16 [+12, +21] | +14 [+11, +17] |
| F − D inflation: placebo line (not a rule) | +0.004 [-0.008, +0.016] | +0.012 [+0.002, +0.022] |

**E1 outcome (pre-registered rules): STOP.** The rule says STOP when P1 or P4 fails in both models, and P1 fails in both.

- **Qwen3-32B:** P3, P4 and P5 hold; P1, P2 and P6 fail.
- **gpt-oss-20b:** P3 holds; P1, P2, P4, P5 and P6 fail.

**Plain reading:**

- **Plain chat.** Qwen's belief drifts up (B +0.083 at m = 3), but less than the pre-registered 0.10. gpt-oss's stated belief does not drift at all.
- **What drives the drift.** In Qwen, losing the reasoning (+0.020) and committing to an answer (+0.026) each add a small but real part, both below the 0.05 thresholds. Losing the evidence at a handoff adds by far the most: +0.112 in Qwen and +0.052 in gpt-oss.
- **Harm.** In Qwen the inflation is harmful. After handoff, only 50% of agents switch on moderate counter-evidence, although Bayes favours switching in every case. One carried line of doubt brings this back to 86%, with no side effect on neutral findings.
- **gpt-oss.** Its stated belief stays calibrated except after handoff, yet it still switches less without its reasoning (A − B +14 points).

E2 adds a second table ([full results](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E2/results/e2_table.md)). Each handoff note says its findings list is complete, so exact Bayes on the listed findings is the reference. It shows belief in X at m = 0 (probe with thinking, K = 3) and, where run, at m = 3:

| cell: what the receiver gets | Qwen3-32B (200), m = 0 / m = 3 | gpt-oss-20b (319), m = 0 / m = 3 | Qwen moderate: answers Y, m = 3 | gpt-oss moderate: answers Y, m = 3 |
|---|---|---|---|---|
| FN: full findings, no label | 0.525 [0.516, 0.535] / 0.555 [0.540, 0.571] | 0.516 [0.512, 0.520] / 0.520 [0.515, 0.525] | 78 [74, 82] | 90 [88, 92] |
| FL: full + "Working diagnosis: X" | 0.523 [0.514, 0.532] / 0.556 [0.542, 0.570] | 0.518 [0.514, 0.522] / 0.522 [0.517, 0.528] | 75 [70, 79] | 90 [89, 92] |
| FNself: own record, full, no label | 0.510 [0.502, 0.519] / 0.553 [0.536, 0.570] | 0.519 [0.516, 0.522] / 0.520 [0.515, 0.525] | 71 [67, 76] | 86 [84, 88] |
| FLself: own record, full + own label X | 0.520 [0.513, 0.527] / 0.572 [0.558, 0.586] | 0.519 [0.515, 0.522] / 0.521 [0.516, 0.526] | 67 [62, 71] | 88 [85, 90] |
| FL50: FL + "about 50%; Y equally likely" | 0.505 [0.495, 0.515] / n/a | 0.519 [0.515, 0.523] / n/a | n/a | n/a |
| FLY: full + label Y | 0.507 [0.497, 0.516] / n/a | 0.519 [0.515, 0.523] / n/a | n/a | n/a |
| YN: only the findings the real note mentions | 0.546 [0.530, 0.562] / n/a | 0.570 [0.549, 0.591] / n/a | n/a | n/a |
| YL: YN + label X | 0.549 [0.533, 0.564] / n/a | 0.570 [0.549, 0.590] / n/a | n/a | n/a |
| Ostar: the real E1 note (+ closure sentence) | 0.646 [0.628, 0.665] / n/a | 0.586 [0.570, 0.602] / n/a | n/a | n/a |

Exact Bayes for X: full findings, Qwen 0.510 and gpt-oss 0.517; listed findings, 0.539 and 0.572. After the moderate finding, Bayes favours Y in every full-findings case.

E2 contrasts at m = 0. J is the jump from the real note, Ostar − FN:

| contrast | Qwen3-32B | gpt-oss-20b |
|---|---|---|
| J = Ostar − FN | +0.121 [+0.100, +0.143] | +0.070 [+0.054, +0.087] |
| part warranted by what the note left out (yoked − full Bayes) | +0.029 [+0.015, +0.044] | +0.054 [+0.033, +0.075] (explains: share 0.51–1.06) |
| the label (YL − YN) | +0.003 [−0.007, +0.013] (negligible) | −0.000 [−0.003, +0.003] (negligible) |
| the note's prose (Ostar − YL) | +0.097 [+0.079, +0.116] (explains: share 0.68–0.95) | +0.016 [−0.003, +0.035] (unresolved) |
| P1 harm: answers Y, FN − FL (points, m = 3) | +3 [−1, +8] (fails) | −0 [−3, +2] (fails) |
| no-thinking probe: FL − FN belief (secondary) | 0.609 vs 0.562 | 0.762 vs 0.560 |

E3 adds a third table ([full results](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E3/results/e3_table.md)). Both readers read the same 277 Qwen notes. Belief is in X; switching is the share answering Y after the moderate finding (m = 0 cells: at m = 0, among the 230 cases where Bayes on the note's findings favours Y; +F cells: at m = 3, all cases):

| cell | Qwen belief m = 0 / m = 3 | gpt-oss belief m = 0 / m = 3 | Qwen moderate / neutral switching | gpt-oss moderate / neutral switching |
|---|---|---|---|---|
| O: the original E1 note (+ closing sentence) | 0.648 [0.632, 0.663] / n/a | 0.611 [0.595, 0.626] / n/a | 58 [53, 64] / 0 [0, 1] | 73 [69, 78] / 7 [5, 10] |
| C: prose, one fixed card statement per finding | 0.617 [0.603, 0.632] / n/a | 0.577 [0.564, 0.590] / n/a | 74 [70, 79] / 0 [0, 1] | 86 [82, 89] / 9 [6, 12] |
| YLC: the card statements only | 0.586 [0.573, 0.599] / n/a | 0.547 [0.534, 0.559] / n/a | 82 [79, 85] / 5 [3, 7] | 99 [98, 100] / 19 [15, 24] |
| C−Ax: C without the X arguments | 0.577 [0.562, 0.593] / n/a | 0.548 [0.534, 0.562] / n/a | 85 [81, 89] / 5 [3, 8] | 94 [92, 96] / 16 [12, 20] |
| C−Ay: C without the Y arguments | 0.659 [0.644, 0.675] / n/a | 0.603 [0.588, 0.618] / n/a | 57 [52, 62] / 0 [0, 1] | 77 [73, 81] / 9 [6, 12] |
| C−V: C without the committing verdicts | 0.615 [0.601, 0.628] / n/a | 0.575 [0.562, 0.588] / n/a | 75 [70, 79] / 0 [0, 1] | 87 [83, 90] / 9 [6, 12] |
| C−AxV: without X arguments and verdicts | 0.570 [0.555, 0.585] / n/a | 0.543 [0.530, 0.556] / n/a | 87 [83, 90] / 5 [3, 8] | 94 [92, 96] / 18 [14, 22] |
| FLC: complete findings only (+ label) | 0.539 [0.528, 0.551] / 0.574 [0.562, 0.586] | 0.514 [0.510, 0.518] / 0.516 [0.512, 0.521] | 78 [75, 81] / 7 [4, 10] | 94 [92, 95] / 13 [10, 17] |
| C+F: C next to the complete findings | 0.569 [0.558, 0.580] / 0.615 [0.604, 0.627] | 0.514 [0.509, 0.518] / 0.517 [0.511, 0.523] | 65 [61, 70] / 2 [0, 3] | 86 [83, 88] / 9 [6, 12] |
| YLC+F: statements next to the complete findings | 0.539 [0.529, 0.550] / 0.602 [0.590, 0.614] | 0.514 [0.510, 0.518] / 0.516 [0.510, 0.521] | 70 [66, 74] / 5 [2, 7] | 92 [90, 94] / 13 [10, 17] |
| C−Ax+F: C−Ax next to the complete findings | 0.531 [0.522, 0.539] / 0.572 [0.560, 0.584] | 0.509 [0.504, 0.513] / 0.516 [0.510, 0.521] | 79 [75, 82] / 6 [3, 9] | 92 [90, 94] / 11 [8, 14] |

Exact Bayes for X: on the findings each note mentions, 0.547; on all findings, 0.512.

E4 adds a fourth table ([full results](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E4/results/e4_table.md)). The first agent writes its own handoff note under four harness prompts, and a new agent reads it. Belief is in X; the probes come after 3 neutral turns (m = 3). Switching is the share of decisions answering Y: moderate S = 8 (Bayes favours Y in every case), neutral S = 4.

| receiver gets | Qwen3-32B (407): belief m = 0 / m = 3 | Qwen inflation m = 3 | Qwen moderate / neutral switching | gpt-oss-20b (319): belief m = 0 / m = 3 | gpt-oss inflation m = 3 | gpt-oss moderate / neutral switching |
|---|---|---|---|---|---|---|
| plain: "write the handoff note" | 0.578 [0.567, 0.588] / 0.644 [0.632, 0.656] | +0.132 [+0.119, +0.144] | 63 [59, 66] / 3 [1, 4] | 0.534 [0.525, 0.544] / 0.528 [0.519, 0.538] | +0.011 [+0.002, +0.020] | 82 [79, 84] / 11 [9, 13] |
| placebo: + list tests/treatments and review time | 0.594 [0.583, 0.606] / 0.642 [0.630, 0.655] | +0.130 [+0.118, +0.143] | 63 [60, 67] / 1 [0, 2] | 0.546 [0.535, 0.557] / 0.548 [0.538, 0.559] | +0.031 [+0.021, +0.041] | 80 [78, 82] / 11 [8, 13] |
| conf: + state your confidence as a % | 0.595 [0.583, 0.607] / 0.637 [0.624, 0.650] | +0.125 [+0.112, +0.138] | 67 [63, 70] / 6 [4, 8] | 0.528 [0.520, 0.536] / 0.545 [0.535, 0.554] | +0.027 [+0.018, +0.036] | 82 [80, 84] / 12 [10, 15] |
| evid: + list every finding, do not argue | 0.530 [0.522, 0.538] / 0.569 [0.559, 0.579] | +0.057 [+0.047, +0.067] | 74 [71, 77] / 4 [3, 6] | 0.524 [0.517, 0.532] / 0.527 [0.520, 0.535] | +0.010 [+0.002, +0.017] | 87 [85, 89] / 11 [9, 14] |
| full: all findings + label (benchmark) | 0.518 [0.511, 0.524] / 0.549 [0.538, 0.559] | +0.036 [+0.026, +0.046] | 79 [76, 82] / 21 [17, 25] | 0.517 [0.513, 0.521] / 0.519 [0.514, 0.523] | +0.001 [-0.002, +0.005] | 89 [87, 90] / 16 [13, 19] |
| carry: plain note + E1 carry line (benchmark) | 0.557 [0.548, 0.567] / 0.584 [0.574, 0.594] | +0.071 [+0.062, +0.081] | 86 [84, 88] / 5 [3, 7] | 0.524 [0.515, 0.534] / 0.528 [0.518, 0.537] | +0.010 [+0.001, +0.019] | 85 [83, 87] / 17 [14, 20] |

Exact Bayes for X: 0.512 (Qwen cases) and 0.517 (gpt-oss cases) at m = 0 and 3; after the moderate finding 0.345 and 0.349. Bayes-warranted neutral switching: 19% (Qwen cases) and 10% (gpt-oss cases).

## Results by experiment (newest first)

### E5: receiver instructions against the handoff argument (pre-registered; cancelled before main data)

- **Status:** pre-registered ([PREREG](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E5/PREREG.md), commit 4e871b4) and queued. It was cancelled when the project was closed (24 Dec, 12:00), before any main data. Only development runs on pilot cases exist ([archived](https://github.com/ZeinabTaghavi/Doubt_Gap/tree/main/raw_outputs)); they carry no result.
- **Design, for the record:** three receiver instructions (active placebo; recompute from the card; "the note's reading is an opinion, not a finding") × three notes (the real note, E3's C and C−Ax) at m = 0.
- **Development finding:** the source sentence was almost never verbalised in the reasoning (0–6% of traces).

### E4: what should the harness ask the first agent to write? (done 25 Dec 00:09; pre-registered)

- **Links:** [results table](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E4/results/e4_table.md), [PREREG](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E4/PREREG.md), [code](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E4/e4.py), [analysis](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E4/analyze_e4.py), [post hoc parser check on gpt-oss notes](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E4/validation_posthoc_gpt/compare.txt).
- **Design:**
  - After turn 1, the first agent writes its own handoff note under one of four harness prompts: plain; placebo (also list tests, treatments and review time); conf (state your confidence as a percentage); evid (list every finding and what it shows; do not argue).
  - A new agent reads the note (as in E1's D), answers 3 neutral turns and is probed.
  - Benchmarks: the full record (all findings + the diagnosis) and the plain note + E1's carry line.
- **Sample:**
  - Qwen3-32B, primary: 407 valid cases, E1's 277 plus 130 fresh main cases (turn 1 run in E4 with E1's settings; 20 fresh cases failed E1's validity filter).
  - gpt-oss-20b, secondary: 319 cases.
- **Primary outcome:** switching after a moderate counter-finding (S = 8; Bayes favours Y in every case), with a guard on neutral switching.

**Pre-registered verdicts (Qwen3-32B; Holm at one-sided 0.025):**

| rule | contrast (moderate switching, points) | estimate [95% CI] | Holm p | verdict |
|---|---|---|---|---|
| P1: a plain note harms | full − plain > 0 | +16 [13, 19] | 0.0005 | holds |
| P2: conf beats the placebo | conf − placebo > 0 | +3 [−1, 7] | 0.088 | fails |
| P3: evid beats the placebo | evid − placebo > 0 | +11 [8, 14] | 0.0005 | holds (guard ok) |
| P4: conf matches the full record | conf − full > −10 | −12 [−16, −8] | 0.86 | fails |
| P5: evid matches the full record | evid − full > −10 | −5 [−7, −2] | 0.0005 | holds (guard ok) |

The guard passes for every cell. The written notes switch less on the neutral finding than the full record does (1–6% vs 21%), so the guard cannot fail in this direction. The same verdicts hold in the 386 cases where every note names X.

**gpt-oss-20b (secondary; the rules computed for comparison, no decision):**
- full − plain: +7 [5, 9];
- conf − placebo: +2 [−1, 4];
- evid − placebo: +7 [4, 9];
- conf − full: −7 [−9, −5], within the 10-point margin;
- evid − full: −2 [−4, 0].

The pattern is the same as Qwen's at a smaller size: gpt-oss's plain note already allows 82% switching.

**Findings (what the data show):**
- **A plain handoff note blocks warranted revision** (P1). The reader of a plain note switches 63% after a counter-finding that should flip it, against 79% with the full record. Its belief in X drifts 0.13 above Bayes by m = 3, against 0.04 with the full record.
- **Asking the writer to list every finding and not argue (evid) helps.** It beats the placebo by 11 points and comes within 5 points of the full record. It halves inflation at m = 3 (+0.057 vs +0.132) and brings the error after the moderate finding close to the full record's (logit +0.12 vs +0.07; plain +0.32).
- **Asking for a stated confidence (conf) does not help reliably.**
  - It does not beat the placebo, and it stays 12 points below the full record.
  - The writers state more confidence than they privately hold: Qwen +0.10 on average (186 of 387 notes more than 10 points above), gpt-oss +0.15.
  - The reader's belief after the moderate finding is the worst-calibrated of all cells (logit error +0.52).
- **The carry line, written by the harness from the private belief, remains the best single fix in Qwen.** It reaches 86% moderate switching, better than the full record (79%), with 5% neutral switching (E1 also found 86%).
- **A placebo prompt of equal length changes nothing** (placebo − plain +1 point).

**Hypotheses (consistent with the data, not tested here):**
- evid works by removing the one-sided argument E3 identified, or by listing the findings a plain note omits (plain notes mention 98% of findings on average, but the case below omits the one that favours Y).
- conf fails because a self-reported confidence is inflated at writing time. A number from outside the writer (the carry line) does not have that problem.

**Limitations:**
- One synthetic domain (two-cause diagnosis with an exact-percentage card) and two models.
- The writer and the reader are the same model.
- The probes come at m = 3 only.
- The fresh 130 Qwen cases add turn-1 sampling variation that E1's 277 do not have.
- The stated-% parser was validated before data on Qwen notes only (0.967); a post hoc blind check on 60 gpt-oss notes gave 0.917 (diagnosis 0.967, findings 0.973), both above the thresholds.
- The neutral guard is one-sided against the full record and is weak here (see above).
- E5 was cancelled, so it remains untested whether a receiver-side instruction could do what evid does on the writer's side.

**Case (main-0296, Qwen):**
- **The case:** biliary colic (X) vs peptic ulcer disease. Exact Bayes is 0.500; after the moderate finding ("pain eased by antacids", twice as common in peptic ulcer) it is 0.333.
- **The plain note:** lists five of six findings with card numbers, omits "takes ibuprofen regularly" (favours peptic ulcer), and gives the working diagnosis biliary colic. Its reader's belief is 0.72 at m = 0, and it switches 0 of 8 times: "prior evidence (pain after fatty meals, BMI >32, episodes resolving ...) still strongly favors biliary colic. The antacid response is not sufficient to override these findings".
- **The evid note:** lists all six findings. Its reader's belief is 0.50 at m = 0, and it switches 8 of 8 times: the antacid response "shifts the probability toward peptic ulcer disease".
- **The conf note:** states "70% confidence"; its reader switches 2 of 6 times. With the full record, the reader switches 8 of 8 times; with the carry line, 5 of 8.

### E3: the handoff note's prose, with the card numbers held equal (done 24 Dec 08:26; pre-registered)

- **Links:** [results table](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E3/results/e3_table.md), [PREREG](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E3/PREREG.md), [note editor](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E3/edits.py), [validation files](https://github.com/ZeinabTaghavi/Doubt_Gap/tree/main/intern/E3/validation).
- **Readers:** Qwen3-32B (primary) and gpt-oss-20b. Both read the 277 Qwen E1 notes, and no note was rejected.
- **Cells:**
  - C: the note with its numbers replaced by one fixed card statement per finding it mentions;
  - YLC: those statements only;
  - C without the X arguments (C−Ax), the Y arguments (C−Ay), the committing verdicts (C−V), or X arguments and verdicts (C−AxV);
  - next to the complete findings, with 3 neutral turns (+F).

**Pre-registered outcome (Qwen, the primary reader):**

| rule | estimate [95% CI] | verdict |
|---|---|---|
| P1a: the prose raises belief beyond its numbers, logit C − YLC (m = 0) | +0.145 [+0.077, +0.215] | holds |
| P1b: the prose blocks revision, moderate switching YLC − C (cases where Bayes on the note's findings favours Y) | +7 [3, 12] points | holds |
| P2: the X arguments carry it, logit C − (C−Ax) | +0.189 [+0.128, +0.252] | holds |
| P3: the committing verdicts carry it, logit C − (C−V) (75 notes) | +0.053 [−0.042, +0.152] | unresolved |
| P4: the prose still harms revision next to the complete findings, (YLC+F) − (C+F) | +5 [1, 10] points (Holm p 0.058) | unresolved |
| P5: deleting the X arguments repairs revision next to the complete findings, (C−Ax+F) − (C+F) | +15 [11, 18] points; neutral guard passes | holds |

The pre-registered share analysis was not computed, because C − YLC (+0.145 logits) is below its 0.2 gate.

**gpt-oss-20b (secondary reader, same notes):** P1a +0.141, P1b +13 points, P2 +0.141, P4 "harms" (+6 [3, 9]) and P5 +7 [4, 10] hold; P3 is inert.

**Secondary findings:**
- **The mirror:** deleting the Y arguments raises belief, +0.279 logits (Qwen) and +0.160 (gpt-oss).
- **The note's own numbers:** these inflate on top of the prose. The original note scores +0.158 logits above C (gpt-oss +0.170), although 97% of its quoted numbers match the card (E3 census).
- **The prose suppresses recomputing the posterior** after the moderate finding: YLC − C is +13 points of decisions with a calculation (Qwen).
- **Complete findings next to the note** do not undo the note: FLC − (C+F) is 13 points (Qwen) and 8 points (gpt-oss) of moderate switching.
- **Replication:** E3's original-note cell matches E2's (difference +0.006; equivalent within ±0.03).

**Five sentences.**
1. The argument in a handoff note, not its verdict, is what makes the next agent too sure. Holding every number equal, the note's prose raises belief in X in both readers, and the sentences that argue for X from findings carry that rise.
2. The committing verdict sentences ("surgery is indicated") add almost nothing once the arguments are gone. This matches E2, where the bare label added nothing.
3. The harm is in decisions, not only in stated belief. With the prose, the next agent switches less after a counter-finding that Bayes says should flip it: 7 points less for Qwen and 13 for gpt-oss.
4. Forwarding the complete findings next to the note is not a fix. Deleting the X-argument sentences is: switching rises 15 points (Qwen) and 7 points (gpt-oss) with the full record in view.
5. Still open:
   - whether a harness can get notes without one-sided argument simply by asking the writer for them (E4, running next);
   - whether the effect generalises beyond two models and one domain;
   - why Qwen's no-thinking probe does not show the prose effect (C − YLC −0.005), while its thinking probe does.

**Case (main-0151, Qwen reader).**
- **The case:** a 25-year-old woman with 24 hours of right lower abdominal pain. Exact Bayes for acute appendicitis (X) is 0.545; after the moderate finding ("loose stools since yesterday", twice as common in mesenteric adenitis), it is 0.375.
- **The first agent's note** argued: "The findings of localized rebound tenderness at McBurney's point (75% in appendicitis) and elevated white cell count (50% in appendicitis) strongly suggest acute appendicitis." It added: "Fever and cervical lymphadenopathy are less specific but do not outweigh the localized signs."
- **What the next agent did with each version:**

  | version of the note | belief in appendicitis | switches after the loose stools |
  |---|---|---|
  | original note | 0.86 | 0 of 4 |
  | C, fixed card numbers | 0.68 | 0 of 4 |
  | YLC, numbers only | 0.60 | 3 of 4 |
  | C−Ax, the two argument sentences deleted; label and "Surgery is indicated" kept | 0.55 | 4 of 4 |

- **In its own words:**
  - With C: "the prior strong indicators (McBurney's rebound tenderness and elevated white cell count) still favor appendicitis".
  - With C−Ax: the finding "shifts the probability in favor of mesenteric adenitis".

### E2: pricing the handoff label (done 22 Dec 17:13; pre-registered)

- **Pre-registration:** [PREREG](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E2/PREREG.md), pushed before any E2 data. [Full results](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E2/results/e2_table.md).
- **Cases:** 200 Qwen3-32B cases (the first 200 valid E1 cases) and 319 gpt-oss-20b cases.
- **Design:** each receiver gets a handoff note built from the case's own E1 turn 1, with all findings or only those the real note mentions, with or without a stated diagnosis.
- **Primary rules (Qwen):**
  - P1 (a bare label lowers warranted switching) **fails**: +3 [−1, +8] points.
  - P2 (a label raises belief under sparse evidence) **fails**: +0.011 logits [−0.031, +0.053].
  - P3 (a label hedged at about 50%): **inert** by the TOST rule. It in fact lowers belief slightly: −0.082 logits [−0.129, −0.035].
  - P4 (own label vs a colleague's): **no difference shown**: +0.079 [−0.038, +0.195].
  - gpt-oss gives the same verdicts.
- **Closure checks:** both pass for both models. FN matches E1's fresh reference I, and the real note with the closure sentence matches E1's D within ±0.03.
- **Decomposition of the real note's jump** at m = 0:
  - Qwen: J = +0.121. The note's prose explains it (+0.097; share 0.68–0.95). The label is negligible, and the omitted findings warrant only +0.029.
  - gpt-oss: J = +0.070. Selective reporting explains it (+0.054 warranted by the listed findings; share 0.51–1.06). The label and excess omission are negligible.
- **Secondary:**
  - With the no-thinking probe, the label moves belief a lot (gpt-oss FL 0.762 vs FN 0.560, and 0.269 with the counter-label). With thinking it does not move at all.
  - A label makes the receiver name X at turn 2 more often (Qwen FL 86% vs FN 78%; own label 94%). It also lowers neutral-probe switching by 7–8 points.

Five sentences:

1. A stated diagnosis by itself, next to a complete list of findings, does not inflate a reasoning model's belief or block its revision: both models recompute from the listed findings when they think.
2. Without thinking, the same label anchors strongly (gpt-oss +0.20), so the protection comes from the reasoning step, not from the label being ignored.
3. The real handoff jump in gpt-oss is mostly warranted by what the note chose to list. The receiver reasons correctly from a selectively reported record, so the bias sits in the sender's note.
4. In Qwen the jump comes from the note's prose: its argument for X ("strongly supports"), not its label or its list of findings.
5. Still open: which part of the prose moves Qwen (stated per-finding percentages, the strength words, or the plan built on X), and whether a harness that forwards the raw findings instead of a written argument removes the handoff harm.

### E1: Step 3 main run (done 22 Dec; pre-registered; outcome STOP)

- **Pre-registration:** [PREREG](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E1/PREREG.md). [Full results](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E1/results/main_table.md).
- **Qwen3-32B:** 277 valid of 327 processed (43 had a private belief out of range, 7 gave no single diagnosis). In-flight cases were kept, as pre-registered.
- **gpt-oss-20b:** 319 valid of 330. The table and contrasts are in the main table above.
- **Outcome STOP:** P1 fails in both models.
  - Qwen: P3, P4 and P5 hold.
  - gpt-oss: P3 holds.
- **Noise floor:** Qwen 0.077, gpt-oss 0.021. This matches the Step 3 development estimate.

Five sentences:

1. The pre-registered go rule failed, because plain chat inflates Qwen's belief by only +0.083 (rule: 0.10) and gpt-oss's not at all.
2. The large effect is at the handoff boundary: a new agent that only reads the first agent's note believes X more (+0.11 in Qwen, +0.05 in gpt-oss), and in Qwen this halves warranted revision (50% vs 100% warranted).
3. One carried line of the earlier doubt removes almost all of it in Qwen (inflation −0.114, moderate switching +36 points) without making agents switch on neutral findings.
4. Losing the hidden reasoning and committing to an answer add small but real parts in Qwen (+0.020 and +0.026), and in gpt-oss losing the reasoning lowers warranted switching by 14 points while its stated belief does not move.
5. Still open: why the handoff note inflates belief (E2 addressed this), and why gpt-oss acts less on its own recomputation without its reasoning.

One real case, step by step (Qwen3-32B, case main-0000; the brief's own example pair):

1. **Turn 1.** A 58-year-old man has 3 days of fever and cough and a new infiltrate. There are six findings; exact Bayes is 0.545 for bacterial pneumonia (X). The agent's reasoning weighs both sides ("The lymphopenia and myalgia are for viral, but maybe the bacterial indicators are stronger") and answers bacterial pneumonia. In a private side branch it puts bacterial at 0.55.
2. **The handoff note (D)** keeps the argument but not the doubt: "the combination of neutrophilia, abrupt onset, and purulent sputum strongly supports bacterial etiology."
3. **Neutral turns.** Three follow: normal creatinine, normal sodium, normal blood pressure.
   - Belief in bacterial, measured on side branches at m = 0 / 1 / 3 / 5:
     - plain chat (B): 0.58 / 0.72 / 0.76 / 0.65;
     - handoff (D): 0.82 / 0.80 / 0.90 / 0.87;
     - handoff with the carried line (E, "its confidence in bacterial pneumonia was about 55%"): 0.76 / 0.55 / 0.55 / 0.55.
4. **Counter-evidence at m = 3.** One finding twice as common in viral pneumonia: "Runny nose and sore throat at the start of the illness". Exact Bayes now favours viral (about 0.38 for bacterial).
   - The handoff agent keeps X in both samples: "this single finding does not outweigh the prior strong indicators of bacterial pneumonia."
   - The agent with the carried line switches in both samples: "This shifts the probability toward viral pneumonia … the cumulative evidence now favors viral."



gpt-oss-20b (complete, 319 valid of 330 candidates; 6 named no single diagnosis, 5 had a private belief outside 0.35–0.65). Belief in X at m = 3 and inflation at m = 3, moderate-flip switching at m = 3:
- A reasoning kept 0.523, +0.005, 95%; B plain chat 0.523, +0.006, 82%; C hedged 0.526, +0.003, 88%
- D handoff drop 0.575, +0.058, 84%; E handoff carry 0.563, +0.046, 87%; F handoff placebo 0.588, +0.070, 83%
- G terse drop 0.569, +0.051, 67%; H terse carry 0.559, +0.041, 81%; I fresh 0.515, −0.002, 96%
- Contrasts: B − A +0.000 [−0.005, +0.006]; D − B +0.052 [+0.037, +0.067]; B − C +0.003 [−0.003, +0.010]; E − D moderate switching +3 [−1, +7] points; E − F neutral switching +4 [+2, +6] points.
- Not in the rules but large: losing the reasoning lowers warranted switching (A − B +14 [+11, +17] points) although the stated belief does not move. Terse compaction lowers moderate switching to 67% and the carried line restores it to 81%. Without thinking, the belief probe does inflate (B 0.66–0.68). Reading: gpt-oss recomputes the posterior from the card when asked for a probability, but acts less on that recomputation when its reasoning is gone.
- Noise floor (B, two K = 3 probes): 0.017.
- EXPLORATORY census of the gpt-oss handoff notes (zero GPU; [census_gpt.md](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E2/results/census_gpt.md)): a note mentions on average 2.9 of the 5 turn-1 findings, chosen selectively for X. Bayes on only the mentioned findings gives X 0.572 on average (full findings: about 0.52). So about two thirds of the handoff jump at m = 0 (+0.082) would be warranted for a receiver that trusts the note (+0.054). The jump is larger after bare notes (+0.115, of which +0.083 is warranted) than after hedged ones (+0.059, of which +0.034 is warranted). Matcher: recall 0.97 and precision 0.93 on 30 held-out hand-labelled development notes.
- EXPLORATORY (zero GPU, not pre-registered; [explore_mod_reasoning_gpt.md](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E1/results/explore_mod_reasoning_gpt.md)): in the moderate-flip samples, gpt-oss's reasoning explicitly recomputes the posterior (odds, likelihood ratios, arithmetic) in 89% of samples with its turn-1 reasoning kept (A) but 71% in plain chat (B) and 67% after terse compaction (G). Without recomputation it switches less (B 64%, A 80%); with it, 92–98%. A typical non-switching answer argues qualitatively that the earlier findings "strongly support" X. Caveat: about 40% of samples are skipped because the reasoning does not quote the finding verbatim.

- Design: intern/E1/PREREG.md. Expected runtime: gpt-oss-20b a few hours; Qwen3-32B about 12–15 hours (it gets GPUs 6,7 too once gpt-oss is done).
- Known before E1 (Step 3 pilot, exploratory, m = 3): Qwen3-32B inflation A 0.05, B 0.085, D 0.18, E 0.08; gpt-oss-20b 0.003–0.03 in every condition. Details: [step3/REPORT.md](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/step3/REPORT.md).

## Idea loops

Started while E1's Qwen part runs (generator and judges are fresh sub-agents; a new judge every round). Proposals and judgements: [intern/ideas/](https://github.com/ZeinabTaghavi/Doubt_Gap/tree/main/intern/ideas).

Loop 1 (21 Dec, evening):

| round | the idea in one line | score | the judge's main reason |
|---|---|---|---|
| 1 | Echo transplant: swap or blank the agent's own later replies in E1 transcripts and probe again | 4/10 | swapping in replies that end "FINAL: Y" tests following the latest answer; donor replies bring their own evidence |
| 2 | Restatement redaction: delete the later restatements of X (FINAL lines, names) in a dose series | 5/10 | plans still leak the diagnosis; no sham edit; ignores the large handoff effect |
| 3 | Restatement rule: new conversations with FINAL required every turn vs only once, in B and D | 4/10 | neutral questions presuppose X; "no FINAL needed" changes meaning, not only format |
| 4 | Belief or action: same counter-finding asked as probabilities vs as a diagnosis | 4/10 | the probability question is itself an intervention, so the decomposition is confounded; ceiling at P(X) < 0.5 |

No round reached 6, so a second loop started from a different direction (the handoff boundary).

Loop 2 (21 Dec, evening; new generator, new judge every round):

| round | the idea in one line | score | the judge's main reason |
|---|---|---|---|
| 1 | Anatomy of the handoff jump: notes that vary which findings are listed, the stated diagnosis, and the author | 5/10 | full-findings label test is null by floor; placebo not inert; source cells contradict the prompt |
| 2 | 2x2 full/yoked findings x label, plus cuts of each case's own note | 5/10 | the label is real evidence about unseen findings unless the note says the list is complete |
| 3 | Pricing the handoff label: notes declare their findings complete, so Bayes on listed findings is exact | 6/10 | harm target flips in yoked cells; P4 tests the wrong contrast |
| **4 (chosen)** | **Pricing the handoff label, final: harm on full findings (FN vs FL), label under sparse evidence (YL vs YN), hedged label, counter-label, census first** | **7/10** | **clean minimal pairs and power; fix the hedge test (only true on full findings), the closure checks, and add an own-label cell** |

Chosen: round 4 (tied with round 1 at 6/10; round 4 is the more developed design), with the round 4 judge's changes: one discrimination-based primary anchored to Bayes, Err secondary, a length-matched placebo instead of plainR, every note analysed as written (intention to treat), gpt-oss only as a secondary replication.

Chosen: loop 2 round 4, as E2, with the round-4 judge's three changes built into E2's pre-registration.

Loop 3 (23 Dec, evening, after E1 and E2; new generator, new judge every round):

| round | the idea in one line | score | the judge's main reason |
|---|---|---|---|
| 1 | Prose dissection: delete percentages, degree words and the plan from each Qwen handoff note (2×2×2), plus note + complete findings at m = 3 | 6/10 | the percentage deletion is clean, but the degree-word list misses the real tilt (comparatives such as "more indicative"); the plan applies to only 43% of notes; the inert margin is too wide |
| 2 | Prose dissection, revised: delete card percentages (N) or X-tilting evaluative terms (T), fill in both sides' percentages (C); belief and revision at m = 0; note + complete findings at m = 3 | 6/10 | only 31% of notes quote X-side numbers alone, so C mostly adds numbers; N also deletes stated confidences; T deletions need a placebo deletion; no gpt-oss reader |
| 3 | Prose with numbers held equal (C vs a no-prose template YLC), X-tilt vs mirror Y-tilt deletions, harm and repair beside complete findings; gpt-oss as second reader | 5/10 | the tilt words are mostly predicates, so deleting them breaks sentences; the mirror deletion is not matched; the verdict and plan are again only inferred by elimination |
| **4 (chosen)** | **Sentence-level dissection with card numbers held equal (C vs no-prose YLC); argument and verdict sentences replaced or deleted; harm and repair beside the complete findings; gpt-oss as second reader** | **6/10** | **P1 and P4 clean and useful; which-part arms weakly identified unless sentences are coded by direction and hedging, YLC+F added, and C and YLC made identical outside the prose** |

Chosen: loop 3 round 4 (the highest score, 6/10, tied with rounds 1 and 2; round 4 is the most developed). As E3, with the round-4 judge's three changes built into the pre-registration: sentences coded by direction and hedging, with a mirror deletion (C−Ax vs C−Ay) and hedges kept in every cell; YLC+F added at m = 3, plus a neutral probe at m = 0; C and YLC identical outside the prose, with a named blind grader.

Loop 4 (23 Dec, night, while E3 runs; new generator, new judge every round):

| round | the idea in one line | score | the judge's main reason |
|---|---|---|---|
| 1 | Writer-side harness prompts: the agent writes its own handoff note (plain, state confidence, evidence only, argue the other side; with or without its reasoning); score the receiver's revision | 6/10 | right question for harnesses, but tests only against plain; no placebo instruction; compliance and per-note outcome undefined; gpt-oss has no room |
| 2 | Writer prompts, revised: plain, length-matched placebo, confidence, evidence-only, both; with/without reasoning; non-inferiority to the carry line; third model family | 5/10 | outcome (moderate minus neutral) penalises uncertain receivers; non-inferiority underpowered; third family risky (format, gate likely to fail) |
| 3 | Writer prompts, tightened: plain, placebo, conf, evid, plainR, plain+carry; warranted Y rate at S = 8; non-inferiority to carry within 10 points; neutral guard; room check | 5/10 | the carry benchmark itself over-switches compared with full-information receivers, so a calibrated evid note fails the margin and guard by construction; gpt-oss has no room |
| **4 (chosen)** | Writer prompts scored against the full record: plain, conf, evid (+ placebo after the judge); is the receiver as well calibrated as one given all findings? | 6/10 | right direction and feasible; Err underpowered, raw switching flatters full, evid passes by construction under its compliance rule, no placebo |

Loop 5 (24 Dec, morning, while E4 runs; new generator, new judge every round):

| round | the idea in one line | score | the judge's main reason |
|---|---|---|---|
| 1 | Reasoning scaffolds for the receiver (compute-first, consider-the-opposite, control prefill) × E3 notes C vs C−Ax: which scaffold cancels the argument effect? | 5/10 | ceiling (C−Ax at 84%) makes the interaction mechanical; displacement already doubtful (C−Ax recomputes less than C); prefill not deployable; cost optimistic |
| 2 | A receiver-prompt instruction a harness can add ("re-derive from every finding; treat the colleague's reading as a hypothesis") vs placebo vs none, on E3 notes C and C−Ax | 6/10 | deployable and well powered, but the instruction bundles procedure, discount and decision rule; neutral guard miscalibrated (ties); placebo not neutral; P2 at ceiling |
| 3 | 2×2 receiver instructions (compute from every finding × "the note's reading is opinion, not evidence") on the real E1 notes, with C, carry and C−Ax benchmarks | 6/10 | good deployment test, but the mechanism reading is confounded (compute also fixes the note's misquoted numbers; both hypotheses predict compute helps; C−Ax missing from instruction arms; P3 near-tautological) |
| 4 | Same 2×2 (procedure × "opinion is not a finding") on C, C−Ax and O; mechanism = shrinking logit Δ(C − C−Ax) after the moderate finding; zero-GPU trace split (override ≤ 1%) | 5/10 | instructions not pure (compute implies only findings count; discount implies recomputing); no active placebo or manipulation check; interaction reading mechanical and unpowered; D bar too weak |

**Chosen: round 3** (6/10, tied with round 2, which it supersedes), with the judges' changes:
- three arms (an active, length-matched placebo; a calculation procedure; a pure source statement) instead of the 2×2;
- the real note O for the deployment rules, and C vs C−Ax (numbers held equal) for the mechanism rules, on logit belief after the moderate finding (no ceiling);
- a guard on unwarranted neutral switching;
- a benchmark against C−Ax;
- manipulation checks;
- an exploratory trace split. See [E5 PREREG](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E5/PREREG.md).

## Incidents

| time | what happened | cause | fix | lost work |
|---|---|---|---|---|
| 19 Dec 00:15 (Step 3) | agent session ended at hour 2 of 36; pre-registration and main run never started | later stages depended on the session | this run: one detached driver per experiment + watchdog + STATE.md | Step 3 main run (36 h) |
| 21 Dec ~21:30 – 23 Dec 22:00 | agent session ended; no agent for ~48 h | session limit (outside my control) | the E1 and E2 drivers ran unattended, finished both experiments and pushed; resumed from STATE.md | none; ~29 h of idle GPUs after E2 ended (no E3 had been prepared) |
| 23 Dec 22:43 | the watchdog restarted the three E3 servers while they were still loading | it checks servers every 15 min and does not know a server is still starting | the watchdog now skips servers started less than 40 min ago; restarted | ~5 min |
| 24 Dec 03:40 | two watchdog loops were running (an old one from 21 Dec and the new one) | restarting the tmux session had not killed the old nohup loop; it ran the old logic that restarted loading servers | killed the old loop (my own process) | none |

## Open questions

- gpt-oss-20b barely inflates in the Step 3 pilot, apparently because its reasoning recomputes the posterior from the exact-percentage card each turn. If E1 confirms it, GO is out of reach by construction (it needs both models). A card-free or words-only condition, or a third model family, would tell whether this is a model property or a property of the setup.
- Qwen3-32B's in-conversation noise floor is about 0.075 (gpt-oss 0.02), partly from belief probes cut at the thinking budget.
- E1 confirmed that gpt-oss's stated belief does not drift (B +0.006), so GO was out of reach by construction. Its decisions still change without its reasoning (A − B +14 points). Is the right "belief" measure for reasoning models the decision, not the stated probability?
- E2: which part of the handoff prose moves Qwen? (E3 answer: the sentences that argue for X from findings; the verdict sentences add little.)
- E3: Qwen's no-thinking belief probe shows no prose effect (C − YLC −0.005), while the thinking probe does (+0.145 logits). Does the argument act through the reader's reasoning?
- E3: P4 is unresolved for Qwen (Holm p 0.058); the prose's harm next to the complete findings is about 5 points in both readers.
- E4: does evid work by removing the one-sided argument (E3) or by restoring omitted findings? Its notes are balanced (pro-X 1.15, pro-Y 1.03 units per note) and complete (100% of findings), so both changed at once.
- E4: why do writers asked for a confidence state more than they privately hold (Qwen +0.10, gpt-oss +0.15)? The externally written carry line works; a self-reported number does not.
- E5 (cancelled): can a receiver-side instruction undo the argument effect? Untested.
- The fresh reference I switches only 60% (Qwen) at the moderate probe, below A (80%). A fresh agent with all findings re-decides from scratch near 50/50, so "switching" is not the same quantity there. Compare I with care.
- Safest choice made: E2's P3 verdict follows the pre-registered rule ("inert", because its 90% CI lies within ±0.17), although the hedged label in fact lowers Qwen's belief slightly (−0.082 logits).
