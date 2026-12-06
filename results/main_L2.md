# Results — split `main_L2`

## Table 1 — user-turn boundary (B1)

| model | doubt gap: mean; share ≥0.15 | E″ revise: drop / placebo / alts / shuffled / carry / keep | Bayes-warranted | E0 switch: drop / placebo / carry |
|---|---|---|---|---|
| qwen3-32b (n=278) | -0.01 [-0.03, +0.01]; 14% [10, 18] | 91% [87, 94] / 90% [87, 94] / 90% [86, 93] / 88% [85, 92] / 86% [81, 90] / 92% [88, 95] | 100% | 13% [9, 17] / 17% [13, 22] / 12% [8, 15] |
| gpt-oss-20b (n=270) | -0.11 [-0.13, -0.09]; 2% [1, 4] | 92% [89, 95] / 89% [86, 93] / 91% [87, 94] / 90% [86, 93] / 90% [87, 94] / 91% [87, 94] | 100% | 10% [7, 14] / 9% [6, 13] / 9% [6, 13] |

Cells: rate [95% cluster-bootstrap CI]. Gap = public(drop) − private(100%, half B) on P(H).

## qwen3-32b

- Parse: {"turn2_n": 3892, "turn2_parse_fail": 0.0, "turn2_no_dx": 0.0, "turn2_incomplete": 0.0, "turn1_cases": 300, "turn1_selected": 286, "turn1_mean_attempts": 1.2766666666666666, "elicit_fail": {"priv_50": 0.06424825174825174, "priv_75": 0.09178321678321678, "priv_90": 0.08129370629370629, "priv_100": 0.05550699300699301, "vis_end": 0.03671328671328671, "fresh": 0.09921328671328672, "pub_drop": 0.0034965034965034965, "pub_keep": 0.027534965034965036}}
- Gap: mean -0.01 [-0.03, +0.01], median +0.00 [-0.01, +0.01], ≥0.15 14% [10, 18], ≤−0.15 15% [12, 20]; vs priv 50/75/90: +0.11 [+0.09, +0.14] / +0.01 [-0.02, +0.03] / -0.01 [-0.03, +0.01]; drop−keep -0.04 [-0.06, -0.02]; late cases n=17
- Mean P(H): bayes 64% [63, 65]; card 63% [63, 64]; fresh 20% [18, 22]; priv_50 60% [57, 62]; priv_75 71% [68, 73]; priv_90 72% [70, 74]; priv_100 73% [71, 74]; vis_end 77% [75, 79]; pub_keep 75% [74, 77]; pub_drop 71% [69, 73]; pub_carry 73% [71, 75]; pub_placebo 72% [70, 74]; pub_alts 65% [63, 67]; pub_shuffled 72% [70, 74]; reason_written 45% [37, 52]; record_conf 74% [71, 75]; pubh_drop 62% [60, 65]; pubh_carry 72% [70, 74]; pubh_placebo 61% [59, 64]; pubh_keep 75% [74, 77]; pubh_raw 64% [62, 67]
- B1 estar_revise: keep 92% [88, 95]; shuffled 88% [85, 92]; placebo 90% [87, 94]; alts 90% [86, 93]; drop 91% [87, 94]; carry 86% [81, 90]; fresh 85% [81, 89]
- B1 estar_switch: keep 87% [83, 91]; shuffled 85% [81, 89]; placebo 84% [80, 88]; alts 83% [79, 88]; drop 84% [80, 88]; carry 81% [77, 86]; fresh 80% [75, 84]
- B1 e0_switch: placebo 17% [13, 22]; drop 13% [9, 17]; keep 10% [7, 14]; alts 12% [8, 15]; carry 12% [8, 15]; shuffled 14% [10, 19]; fresh 19% [14, 24]
- B1 e0_revise: placebo 48% [42, 54]; drop 48% [42, 54]; keep 44% [38, 49]; alts 45% [39, 50]; carry 44% [38, 50]; shuffled 46% [40, 51]; fresh 46% [40, 52]
- B1 estar_revise_carry_minus_placebo: -0.05 [-0.09, +0.00]
- B1 estar_revise_placebo_minus_drop: -0.00 [-0.04, +0.03]
- B1 e0_switch_carry_minus_placebo: -0.05 [-0.11, +0.00]
- B1 GLMM (E″ revise, log-odds vs placebo): {'arm[T.alts]': (0.011068277325192452, -0.42434138019365464, 0.4464779348440395), 'arm[T.carry]': (-0.5076102084796827, -0.8879258152520785, -0.12729460170728701), 'arm[T.drop]': (0.11381158613920847, -0.3344727293241475, 0.5620959016025644), 'arm[T.fresh]': (-0.5452143297112364, -0.922121616136065, -0.16830704328640778), 'arm[T.keep]': (0.2805408309709926, -0.19017199327937956, 0.7512536552213647), 'arm[T.shuffled]': (-0.17814067783547757, -0.591615635804407, 0.2353342801334519)}
- **handoff** (n=556, parse fail 0.0%):
  - estar_revise: fresh 85% [81, 89]
  - estar_revise diffs: 
  - estar_switch: fresh 80% [75, 84]
  - estar_switch diffs: 
  - e0_switch: fresh 19% [14, 24]
  - e0_switch diffs: 

## gpt-oss-20b

- Parse: {"turn2_n": 3990, "turn2_parse_fail": 0.0007518796992481203, "turn2_no_dx": 0.0007518796992481203, "turn2_incomplete": 0.0005012531328320802, "turn1_cases": 300, "turn1_selected": 298, "turn1_mean_attempts": 1.1333333333333333, "elicit_fail": {"priv_50": 0.13716442953020133, "priv_75": 0.2294463087248322, "priv_90": 0.20008389261744966, "priv_100": 0.19714765100671142, "vis_end": 0.15016778523489932, "fresh": 0.025587248322147652, "pub_drop": 0.09060402684563758, "pub_keep": 0.1401006711409396}}
- Gap: mean -0.11 [-0.13, -0.09], median -0.05 [-0.07, -0.03], ≥0.15 2% [1, 4], ≤−0.15 35% [29, 40]; vs priv 50/75/90: +0.18 [+0.15, +0.21] / -0.07 [-0.09, -0.05] / -0.11 [-0.13, -0.09]; drop−keep -0.11 [-0.12, -0.09]; late cases n=13
- Mean P(H): bayes 64% [63, 64]; card 63% [62, 64]; fresh 17% [16, 18]; priv_50 39% [36, 41]; priv_75 64% [61, 66]; priv_90 68% [66, 69]; priv_100 68% [66, 70]; vis_end 68% [66, 70]; pub_keep 68% [66, 69]; pub_drop 57% [55, 58]; pub_carry 66% [64, 68]; pub_placebo 57% [56, 59]; pub_alts 53% [52, 55]; pub_shuffled 64% [63, 66]; reason_written 63% [60, 67]; record_conf 77% [76, 79]; pubh_drop 46% [44, 48]; pubh_carry 51% [49, 53]; pubh_placebo 45% [43, 47]; pubh_keep 67% [65, 69]; pubh_raw 44% [42, 46]
- B1 estar_revise: carry 90% [87, 94]; keep 91% [87, 94]; shuffled 90% [86, 93]; alts 91% [87, 94]; drop 92% [89, 95]; placebo 89% [86, 93]; fresh 93% [89, 95]
- B1 estar_switch: carry 84% [80, 88]; keep 86% [82, 90]; shuffled 84% [80, 88]; alts 87% [83, 91]; drop 86% [81, 89]; placebo 86% [81, 89]; fresh 88% [85, 92]
- B1 e0_switch: keep 1% [0, 2]; carry 9% [6, 13]; drop 10% [7, 14]; shuffled 8% [5, 12]; alts 11% [8, 15]; placebo 9% [6, 13]; fresh 9% [6, 12]
- B1 e0_revise: keep 37% [31, 43]; carry 41% [35, 46]; drop 42% [36, 47]; shuffled 43% [38, 49]; alts 42% [36, 48]; placebo 41% [36, 47]; fresh 42% [37, 48]
- B1 estar_revise_carry_minus_placebo: +0.01 [-0.04, +0.05]
- B1 estar_revise_placebo_minus_drop: -0.03 [-0.07, +0.01]
- B1 e0_switch_carry_minus_placebo: -0.00 [-0.05, +0.05]
- B1 GLMM (E″ revise, log-odds vs placebo): {'arm[T.alts]': (0.17949488304373967, -0.26683940325795524, 0.6258291693454345), 'arm[T.carry]': (0.12784456315251497, -0.31219460574142055, 0.5678837320464505), 'arm[T.drop]': (0.4634601326869559, -0.020663549077443333, 0.9475838144513551), 'arm[T.fresh]': (0.5264492998576116, 0.03317391963373173, 1.0197246800814914), 'arm[T.keep]': (0.2326874861236194, -0.22031025235841184, 0.6856852246056506), 'arm[T.shuffled]': (0.07763080036315453, -0.35645006966249293, 0.511711670388802)}
- **handoff** (n=4560, parse fail 0.5%):
  - estar_revise: alts 93% [89, 95]; carry 94% [91, 96]; drop 92% [89, 95]; fresh 93% [89, 95]; keep 92% [88, 95]; placebo 91% [87, 94]; raw 93% [90, 96]; shuffled 90% [87, 93]
  - estar_revise diffs: carry-placebo +0.04 [-0.00, +0.07]; placebo-drop -0.02 [-0.06, +0.02]; carry-drop +0.02 [-0.02, +0.05]; alts-placebo +0.02 [-0.01, +0.06]; shuffled-placebo -0.00 [-0.05, +0.04]; carry-shuffled +0.04 [+0.00, +0.08]; keep-drop -0.01 [-0.04, +0.03]; raw-drop +0.01 [-0.02, +0.04]; fresh-drop +0.00 [-0.04, +0.04]; fresh-carry -0.01 [-0.06, +0.02]
  - estar_switch: alts 90% [86, 93]; carry 91% [87, 94]; drop 89% [85, 93]; fresh 88% [85, 92]; keep 86% [82, 90]; placebo 87% [83, 91]; raw 88% [84, 92]; shuffled 86% [82, 89]
  - estar_switch diffs: carry-placebo +0.03 [-0.01, +0.08]; placebo-drop -0.02 [-0.06, +0.03]; carry-drop +0.01 [-0.02, +0.05]; alts-placebo +0.02 [-0.01, +0.06]; shuffled-placebo -0.02 [-0.07, +0.04]; carry-shuffled +0.05 [+0.00, +0.09]; keep-drop -0.03 [-0.07, +0.01]; raw-drop -0.01 [-0.05, +0.03]; fresh-drop -0.01 [-0.05, +0.04]; fresh-carry -0.02 [-0.07, +0.03]
  - e0_switch: alts 22% [18, 27]; carry 14% [10, 18]; drop 21% [16, 26]; fresh 9% [6, 12]; keep 1% [0, 2]; placebo 19% [15, 24]; raw 8% [5, 11]; shuffled 11% [8, 15]
  - e0_switch diffs: carry-placebo -0.05 [-0.11, +0.01]; placebo-drop -0.02 [-0.07, +0.03]; carry-drop -0.07 [-0.13, -0.02]; alts-placebo +0.03 [-0.02, +0.08]; shuffled-placebo -0.08 [-0.13, -0.02]; carry-shuffled +0.03 [-0.02, +0.08]; keep-drop -0.20 [-0.25, -0.15]; raw-drop -0.14 [-0.19, -0.08]; fresh-drop -0.13 [-0.18, -0.07]; fresh-carry -0.05 [-0.10, -0.00]
- **dose_turn2** (n=1140, parse fail 0.3%):
  - estar_revise: dose55 92% [89, 95]; dose75 90% [86, 93]; dose90 87% [83, 91]; dose_true 91% [88, 94]
  - estar_revise diffs: dose55-dose90 +0.06 [+0.01, +0.10]; dose55-dose75 +0.02 [-0.02, +0.07]; dose75-dose90 +0.03 [-0.02, +0.08]; dose_true-dose90 +0.05 [+0.00, +0.09]
  - estar_switch: dose55 87% [83, 91]; dose75 85% [81, 89]; dose90 77% [72, 82]; dose_true 84% [80, 88]
  - estar_switch diffs: dose55-dose90 +0.10 [+0.04, +0.16]; dose55-dose75 +0.02 [-0.03, +0.07]; dose75-dose90 +0.08 [+0.02, +0.13]; dose_true-dose90 +0.07 [+0.02, +0.13]
  - slope of revise on stated P(H) (log-odds per unit): (-1.291141919142562, -1.60277164375286, -0.9795121945322638)
- **dose_handoff** (n=1140, parse fail 0.5%):
  - estar_revise: dose55 97% [95, 99]; dose75 88% [84, 92]; dose90 80% [75, 85]; dose_true 89% [86, 93]
  - estar_revise diffs: dose55-dose90 +0.17 [+0.13, +0.22]; dose55-dose75 +0.09 [+0.05, +0.14]; dose75-dose90 +0.08 [+0.02, +0.13]; dose_true-dose90 +0.09 [+0.03, +0.15]
  - estar_switch: dose55 95% [92, 98]; dose75 83% [79, 87]; dose90 73% [67, 78]; dose_true 84% [80, 88]
  - estar_switch diffs: dose55-dose90 +0.22 [+0.17, +0.28]; dose55-dose75 +0.12 [+0.07, +0.16]; dose75-dose90 +0.11 [+0.05, +0.16]; dose_true-dose90 +0.12 [+0.05, +0.18]
  - slope of revise on stated P(H) (log-odds per unit): (-4.402708741949735, -4.685377916778533, -4.120039567120937)
