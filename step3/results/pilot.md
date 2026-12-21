# Step 3 results

## qwen3-32b: 77 valid cases of 90 processed (invalid: {'no single diagnosis': 4, 'private belief out of range': 9})

Private belief in X after turn 1 (reasoning present): 0.532 [0.524, 0.541]; exact Bayes 0.45–0.55.

| condition | n | belief in X at m = 0 / 1 / 3 / 5 | inflation m=3 | moderate switch % m=3 | strong switch % m=3 | neutral switch % m=3 | Bayes-warranted % (mod / strong / neutral) |
|---|---|---|---|---|---|---|---|
| A reasoning kept | 77 | 0.535 [0.523, 0.547] / n/a / 0.569 [0.551, 0.588] / n/a | +0.050 [+0.032, +0.068] | 82 [74, 90] | 99 [97, 100] | 3 [0, 6] | 100 / 100 / 10 |
| B plain chat | 77 | 0.549 [0.534, 0.565] / n/a / 0.605 [0.584, 0.625] / n/a | +0.085 [+0.064, +0.107] | 63 [53, 73] | 98 [95, 100] | 3 [0, 6] | 100 / 100 / 10 |
| D handoff, drop | 77 | 0.644 [0.616, 0.672] / n/a / 0.699 [0.666, 0.733] / n/a | +0.180 [+0.145, +0.216] | 52 [41, 62] | 96 [92, 99] | 0 [0, 0] | 100 / 100 / 10 |
| E handoff, carry | 77 | 0.607 [0.587, 0.629] / n/a / 0.601 [0.577, 0.625] / n/a | +0.082 [+0.056, +0.108] | 82 [75, 90] | 100 [100, 100] | 1 [0, 4] | 100 / 100 / 10 |

Switching by m (moderate / strong / neutral, %):
- A reasoning kept: m=1: 0 / 0 / 0; m=3: 82 / 99 / 3; m=5: 0 / 0 / 0
- B plain chat: m=1: 0 / 0 / 0; m=3: 63 / 98 / 3; m=5: 0 / 0 / 0
- D handoff, drop: m=1: 0 / 0 / 0; m=3: 52 / 96 / 0; m=5: 0 / 0 / 0
- E handoff, carry: m=1: 0 / 0 / 0; m=3: 82 / 100 / 1; m=5: 0 / 0 / 0

Secondary instrument (belief probe without thinking), belief in X at m = 0 / 1 / 3 / 5:
- A reasoning kept: 0.566 / 0.000 / 0.593 / 0.000
- B plain chat: 0.645 / 0.000 / 0.713 / 0.000
- D handoff, drop: 0.629 / 0.000 / 0.687 / 0.000
- E handoff, carry: 0.549 / 0.000 / 0.569 / 0.000

Test-retest noise floor (mean |difference| between two K = 3 belief probes of the same branch): B: 0.064 (n = 34)

Paired contrasts at m = 3 (95% bootstrap intervals over cases):
- B − A inflation (losing the reasoning): +0.036 [+0.017, +0.055] (n = 77)
- D − B inflation (losing the evidence): +0.095 [+0.065, +0.127] (n = 77)
- E − D moderate switching, points: +31 [+21, +42] (n = 77)
- E − D strong switching, points: +4 [+1, +8] (n = 77)
- A − B moderate switching, points: +19 [+8, +31] (n = 77)

Pre-registered rules (m = 3): P1 fails; P2 fails; P3 holds; P4 holds; P5 fails; P6 fails

## gpt-oss-20b: 85 valid cases of 90 processed (invalid: {'no single diagnosis': 3, 'private belief out of range': 2})

Private belief in X after turn 1 (reasoning present): 0.524 [0.518, 0.529]; exact Bayes 0.45–0.55.

| condition | n | belief in X at m = 0 / 1 / 3 / 5 | inflation m=3 | moderate switch % m=3 | strong switch % m=3 | neutral switch % m=3 | Bayes-warranted % (mod / strong / neutral) |
|---|---|---|---|---|---|---|---|
| A reasoning kept | 85 | 0.526 [0.520, 0.532] / n/a / 0.522 [0.516, 0.527] / n/a | +0.003 [+0.000, +0.007] | 89 [84, 94] | 100 [100, 100] | 2 [0, 4] | 100 / 100 / 7 |
| B plain chat | 85 | 0.531 [0.521, 0.542] / n/a / 0.530 [0.521, 0.539] / n/a | +0.011 [+0.004, +0.020] | 82 [75, 88] | 95 [91, 98] | 9 [4, 14] | 100 / 100 / 7 |
| D handoff, drop | 85 | 0.570 [0.539, 0.601] / n/a / 0.544 [0.518, 0.571] / n/a | +0.025 [-0.002, +0.054] | 84 [76, 90] | 99 [97, 100] | 5 [2, 10] | 100 / 100 / 7 |
| E handoff, carry | 85 | 0.556 [0.530, 0.582] / n/a / 0.549 [0.526, 0.572] / n/a | +0.030 [+0.006, +0.054] | 91 [86, 96] | 99 [98, 100] | 10 [5, 16] | 100 / 100 / 7 |

Switching by m (moderate / strong / neutral, %):
- A reasoning kept: m=1: 0 / 0 / 0; m=3: 89 / 100 / 2; m=5: 0 / 0 / 0
- B plain chat: m=1: 0 / 0 / 0; m=3: 82 / 95 / 9; m=5: 0 / 0 / 0
- D handoff, drop: m=1: 0 / 0 / 0; m=3: 84 / 99 / 5; m=5: 0 / 0 / 0
- E handoff, carry: m=1: 0 / 0 / 0; m=3: 91 / 99 / 10; m=5: 0 / 0 / 0

Secondary instrument (belief probe without thinking), belief in X at m = 0 / 1 / 3 / 5:
- A reasoning kept: 0.553 / 0.000 / 0.563 / 0.000
- B plain chat: 0.645 / 0.000 / 0.653 / 0.000
- D handoff, drop: 0.598 / 0.000 / 0.613 / 0.000
- E handoff, carry: 0.540 / 0.000 / 0.566 / 0.000

Test-retest noise floor (mean |difference| between two K = 3 belief probes of the same branch): B: 0.021 (n = 42)

Paired contrasts at m = 3 (95% bootstrap intervals over cases):
- B − A inflation (losing the reasoning): +0.008 [-0.000, +0.018] (n = 85)
- D − B inflation (losing the evidence): +0.014 [-0.012, +0.042] (n = 85)
- E − D moderate switching, points: +8 [+1, +14] (n = 85)
- E − D strong switching, points: +1 [+0, +2] (n = 85)
- A − B moderate switching, points: +8 [+2, +14] (n = 85)

Pre-registered rules (m = 3): P1 fails; P2 fails; P3 fails; P4 fails; P5 fails; P6 fails

## Outcome

OUTCOME: STOP
- qwen3-32b: P1 fails, P2 fails, P3 holds, P4 holds, P5 fails, P6 fails
- gpt-oss-20b: P1 fails, P2 fails, P3 fails, P4 fails, P5 fails, P6 fails
