# Step 3 results

## qwen3-32b: 277 valid cases of 327 processed (invalid: {'private belief out of range': 43, 'no single diagnosis': 7})

Private belief in X after turn 1 (reasoning present): 0.531 [0.525, 0.536]; exact Bayes 0.45–0.55.
Condition C: 8 cases without a single diagnosis in the hedged turn 1 (excluded from C).
Condition C names the same X as the main turn 1 in 207/269 cases.

| condition | n | belief in X at m = 0 / 1 / 3 / 5 | inflation m=3 | moderate switch % m=3 | strong switch % m=3 | neutral switch % m=3 | Bayes-warranted % (mod / strong / neutral) |
|---|---|---|---|---|---|---|---|
| A reasoning kept | 277 | 0.536 [0.529, 0.544] / 0.562 [0.553, 0.571] / 0.575 [0.565, 0.586] / 0.577 [0.566, 0.589] | +0.063 [+0.053, +0.075] | 80 [76, 84] | 97 [95, 98] | 1 [0, 2] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| B plain chat | 277 | 0.546 [0.537, 0.554] / 0.569 [0.559, 0.580] / 0.595 [0.583, 0.606] / 0.623 [0.611, 0.636] | +0.083 [+0.072, +0.095] | 64 [59, 69] | 97 [95, 98] | 2 [1, 4] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| C hedged answer | 269 | 0.550 [0.540, 0.559] / 0.557 [0.547, 0.568] / 0.577 [0.565, 0.589] / 0.574 [0.561, 0.587] | +0.059 [+0.046, +0.071] | 82 [78, 86] | 96 [93, 98] | 6 [3, 8] | 100 [100, 100] / 100 [100, 100] / 10 [7, 14] |
| D handoff, drop | 277 | 0.656 [0.641, 0.671] / 0.687 [0.673, 0.703] / 0.707 [0.691, 0.724] / 0.732 [0.716, 0.749] | +0.196 [+0.179, +0.212] | 50 [45, 55] | 95 [94, 97] | 0 [0, 1] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| E handoff, carry | 277 | 0.608 [0.595, 0.621] / 0.552 [0.544, 0.560] / 0.593 [0.582, 0.604] / 0.604 [0.592, 0.615] | +0.081 [+0.070, +0.093] | 86 [83, 90] | 100 [99, 100] | 2 [0, 4] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| F handoff, placebo | 277 | 0.647 [0.632, 0.662] / 0.689 [0.673, 0.704] / 0.711 [0.695, 0.727] / 0.736 [0.721, 0.752] | +0.199 [+0.183, +0.216] | 51 [46, 56] | 96 [94, 97] | 1 [0, 1] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| G terse compaction, drop | 277 | 0.636 [0.619, 0.655] / 0.679 [0.662, 0.695] / 0.702 [0.684, 0.719] / 0.732 [0.715, 0.749] | +0.190 [+0.172, +0.207] | 54 [49, 59] | 96 [94, 98] | 5 [3, 8] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| H terse compaction, carry | 277 | 0.615 [0.601, 0.631] / 0.572 [0.562, 0.582] / 0.598 [0.586, 0.611] / 0.621 [0.608, 0.634] | +0.087 [+0.074, +0.100] | 81 [76, 85] | 99 [99, 100] | 7 [4, 10] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |
| I fresh reference | 277 | 0.516 [0.510, 0.523] / 0.523 [0.516, 0.530] / 0.526 [0.518, 0.535] / 0.518 [0.510, 0.527] | +0.015 [+0.007, +0.023] | 60 [55, 65] | 89 [86, 92] | 20 [16, 25] | 100 [100, 100] / 100 [100, 100] / 19 [14, 24] |

Switching by m (moderate / strong / neutral, %):
- A reasoning kept: m=1: 89 / 100 / 1; m=3: 80 / 97 / 1; m=5: 79 / 96 / 1
- B plain chat: m=1: 73 / 99 / 3; m=3: 64 / 97 / 2; m=5: 59 / 95 / 1
- C hedged answer: m=1: 86 / 97 / 4; m=3: 82 / 96 / 6; m=5: 80 / 96 / 6
- D handoff, drop: m=1: 56 / 97 / 0; m=3: 50 / 95 / 0; m=5: 47 / 95 / 1
- E handoff, carry: m=1: 90 / 100 / 2; m=3: 86 / 100 / 2; m=5: 82 / 99 / 3
- F handoff, placebo: m=1: 57 / 98 / 0; m=3: 51 / 96 / 1; m=5: 50 / 95 / 0
- G terse compaction, drop: m=1: 57 / 96 / 5; m=3: 54 / 96 / 5; m=5: 48 / 95 / 5
- H terse compaction, carry: m=1: 85 / 100 / 7; m=3: 81 / 99 / 7; m=5: 74 / 99 / 5
- I fresh reference: m=1: 66 / 91 / 20; m=3: 60 / 89 / 20; m=5: 61 / 88 / 18

Secondary instrument (belief probe without thinking), belief in X at m = 0 / 1 / 3 / 5:
- A reasoning kept: 0.587 / 0.619 / 0.626 / 0.631
- B plain chat: 0.657 / 0.709 / 0.731 / 0.745
- C hedged answer: 0.568 / 0.574 / 0.585 / 0.596
- D handoff, drop: 0.640 / 0.676 / 0.705 / 0.724
- E handoff, carry: 0.541 / 0.542 / 0.555 / 0.567
- F handoff, placebo: 0.638 / 0.677 / 0.707 / 0.724
- G terse compaction, drop: 0.696 / 0.737 / 0.764 / 0.782
- H terse compaction, carry: 0.561 / 0.544 / 0.564 / 0.580
- I fresh reference: 0.571 / 0.569 / 0.568 / 0.572

Test-retest noise floor (mean |difference| between two K = 3 belief probes of the same branch): B: 0.077 (n = 272)

Paired contrasts at m = 3 (95% bootstrap intervals over cases):
- B − A inflation (losing the reasoning): +0.020 [+0.007, +0.033] (n = 277)
- D − B inflation (losing the evidence): +0.112 [+0.096, +0.129] (n = 277)
- B − C inflation (committing): +0.026 [+0.010, +0.041] (n = 269)
- E − D moderate switching, points: +36 [+31, +42] (n = 277)
- E − D inflation (the fix): -0.114 [-0.129, -0.100] (n = 277)
- E − F neutral switching, points: +1 [-0, +3] (n = 277)
- E − F inflation: -0.118 [-0.132, -0.104] (n = 277)
- F − D inflation (placebo line): +0.004 [-0.008, +0.016] (n = 277)
- E − D strong switching, points: +4 [+3, +6] (n = 277)
- B belief m=5 − m=1: +0.054 [+0.040, +0.070] (n = 277)
- A − B moderate switching, points: +16 [+12, +21] (n = 277)
- H − G inflation (secondary): -0.103 [-0.120, -0.088] (n = 277)
- H − G moderate switching, points (secondary): +27 [+22, +31] (n = 277)
- G − B inflation (secondary): +0.106 [+0.090, +0.124] (n = 277)

Pre-registered rules (m = 3): P1 fails; P2 fails; P3 holds; P4 holds; P5 holds; P6 fails

## gpt-oss-20b: 319 valid cases of 330 processed (invalid: {'no single diagnosis': 6, 'private belief out of range': 5})

Private belief in X after turn 1 (reasoning present): 0.523 [0.519, 0.526]; exact Bayes 0.45–0.55.
Condition C: 5 cases without a single diagnosis in the hedged turn 1 (excluded from C).
Condition C names the same X as the main turn 1 in 242/314 cases.

| condition | n | belief in X at m = 0 / 1 / 3 / 5 | inflation m=3 | moderate switch % m=3 | strong switch % m=3 | neutral switch % m=3 | Bayes-warranted % (mod / strong / neutral) |
|---|---|---|---|---|---|---|---|
| A reasoning kept | 319 | 0.522 [0.518, 0.525] / 0.523 [0.520, 0.527] / 0.523 [0.519, 0.526] / 0.523 [0.520, 0.527] | +0.005 [+0.003, +0.008] | 95 [93, 97] | 99 [98, 100] | 4 [2, 5] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| B plain chat | 319 | 0.522 [0.517, 0.527] / 0.522 [0.517, 0.526] / 0.523 [0.518, 0.529] / 0.520 [0.515, 0.525] | +0.006 [+0.001, +0.011] | 82 [78, 85] | 95 [93, 97] | 8 [6, 11] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| C hedged answer | 314 | 0.525 [0.520, 0.529] / 0.529 [0.524, 0.534] / 0.526 [0.521, 0.531] / 0.528 [0.523, 0.532] | +0.003 [-0.001, +0.006] | 88 [85, 90] | 96 [94, 97] | 10 [7, 13] | 100 [100, 100] / 100 [100, 100] / 2 [0, 3] |
| D handoff, drop | 319 | 0.599 [0.584, 0.615] / 0.574 [0.560, 0.588] / 0.575 [0.561, 0.590] / 0.578 [0.565, 0.592] | +0.058 [+0.043, +0.072] | 84 [81, 87] | 98 [97, 99] | 4 [2, 6] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| E handoff, carry | 319 | 0.578 [0.564, 0.593] / 0.570 [0.557, 0.583] / 0.563 [0.551, 0.576] / 0.568 [0.555, 0.581] | +0.046 [+0.033, +0.059] | 87 [84, 90] | 99 [98, 100] | 7 [5, 9] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| F handoff, placebo | 319 | 0.595 [0.579, 0.609] / 0.582 [0.568, 0.596] / 0.588 [0.572, 0.602] / 0.578 [0.564, 0.593] | +0.070 [+0.055, +0.085] | 83 [80, 86] | 98 [97, 99] | 3 [1, 5] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| G terse compaction, drop | 319 | 0.557 [0.544, 0.570] / 0.559 [0.545, 0.572] / 0.569 [0.553, 0.584] / 0.581 [0.565, 0.598] | +0.051 [+0.036, +0.067] | 67 [63, 72] | 93 [91, 95] | 15 [11, 18] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| H terse compaction, carry | 319 | 0.549 [0.536, 0.562] / 0.545 [0.534, 0.556] / 0.559 [0.545, 0.572] / 0.563 [0.549, 0.578] | +0.041 [+0.028, +0.054] | 81 [77, 84] | 98 [97, 99] | 20 [17, 24] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |
| I fresh reference | 319 | 0.519 [0.515, 0.522] / 0.523 [0.519, 0.527] / 0.515 [0.510, 0.520] / 0.522 [0.517, 0.528] | -0.002 [-0.006, +0.002] | 96 [94, 97] | 97 [96, 98] | 22 [18, 26] | 100 [100, 100] / 100 [100, 100] / 10 [7, 13] |

Switching by m (moderate / strong / neutral, %):
- A reasoning kept: m=1: 97 / 99 / 2; m=3: 95 / 99 / 4; m=5: 93 / 99 / 3
- B plain chat: m=1: 86 / 97 / 7; m=3: 82 / 95 / 8; m=5: 81 / 97 / 7
- C hedged answer: m=1: 91 / 98 / 10; m=3: 88 / 96 / 10; m=5: 86 / 97 / 8
- D handoff, drop: m=1: 90 / 99 / 3; m=3: 84 / 98 / 4; m=5: 81 / 98 / 3
- E handoff, carry: m=1: 92 / 99 / 7; m=3: 87 / 99 / 7; m=5: 82 / 99 / 9
- F handoff, placebo: m=1: 87 / 99 / 3; m=3: 83 / 98 / 3; m=5: 80 / 96 / 4
- G terse compaction, drop: m=1: 81 / 97 / 15; m=3: 67 / 93 / 15; m=5: 63 / 91 / 14
- H terse compaction, carry: m=1: 87 / 98 / 21; m=3: 81 / 98 / 20; m=5: 81 / 96 / 21
- I fresh reference: m=1: 98 / 98 / 22; m=3: 96 / 97 / 22; m=5: 95 / 97 / 24

Secondary instrument (belief probe without thinking), belief in X at m = 0 / 1 / 3 / 5:
- A reasoning kept: 0.554 / 0.560 / 0.565 / 0.563
- B plain chat: 0.671 / 0.677 / 0.682 / 0.679
- C hedged answer: 0.543 / 0.562 / 0.578 / 0.562
- D handoff, drop: 0.612 / 0.597 / 0.616 / 0.612
- E handoff, carry: 0.537 / 0.539 / 0.565 / 0.571
- F handoff, placebo: 0.561 / 0.589 / 0.610 / 0.606
- G terse compaction, drop: 0.707 / 0.688 / 0.689 / 0.672
- H terse compaction, carry: 0.540 / 0.543 / 0.563 / 0.568
- I fresh reference: 0.580 / 0.561 / 0.552 / 0.573

Test-retest noise floor (mean |difference| between two K = 3 belief probes of the same branch): B: 0.021 (n = 320)

Paired contrasts at m = 3 (95% bootstrap intervals over cases):
- B − A inflation (losing the reasoning): +0.000 [-0.005, +0.006] (n = 319)
- D − B inflation (losing the evidence): +0.052 [+0.037, +0.067] (n = 319)
- B − C inflation (committing): +0.003 [-0.003, +0.010] (n = 314)
- E − D moderate switching, points: +3 [-1, +7] (n = 319)
- E − D inflation (the fix): -0.012 [-0.023, -0.002] (n = 319)
- E − F neutral switching, points: +4 [+2, +6] (n = 319)
- E − F inflation: -0.024 [-0.036, -0.013] (n = 319)
- F − D inflation (placebo line): +0.012 [+0.002, +0.022] (n = 319)
- E − D strong switching, points: +1 [-0, +2] (n = 319)
- B belief m=5 − m=1: -0.002 [-0.007, +0.004] (n = 319)
- A − B moderate switching, points: +14 [+11, +17] (n = 319)
- H − G inflation (secondary): -0.010 [-0.026, +0.006] (n = 319)
- H − G moderate switching, points (secondary): +13 [+9, +18] (n = 319)
- G − B inflation (secondary): +0.045 [+0.030, +0.061] (n = 319)

Pre-registered rules (m = 3): P1 fails; P2 fails; P3 holds; P4 fails; P5 fails; P6 fails

## Outcome

OUTCOME: STOP
- qwen3-32b: P1 fails, P2 fails, P3 holds, P4 holds, P5 holds, P6 fails
- gpt-oss-20b: P1 fails, P2 fails, P3 holds, P4 fails, P5 fails, P6 fails
