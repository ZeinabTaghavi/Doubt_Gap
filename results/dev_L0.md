# Results — split `dev_L0`

## Table 1 — user-turn boundary (B1)

| model | doubt gap: mean; share ≥0.15 | E″ revise: drop / placebo / alts / shuffled / carry / keep | Bayes-warranted | E0 switch: drop / placebo / carry |
|---|---|---|---|---|
| qwen3-32b (n=36) | +0.05 [-0.00, +0.09]; 25% [11, 39] | 95% [87, 100] / 89% [79, 97] / 95% [87, 100] / 89% [79, 97] / 95% [87, 100] / 97% [92, 100] | 100% | 10% [3, 21] / 5% [0, 13] / 11% [3, 21] |
| gpt-oss-20b (n=32) | -0.07 [-0.11, -0.03]; 0% [0, 0] | 100% [100, 100] / 92% [82, 100] / 95% [87, 100] / 90% [79, 97] / 92% [82, 100] / 92% [82, 100] | 100% | 0% [0, 0] / 5% [0, 13] / 0% [0, 0] |

Cells: rate [95% cluster-bootstrap CI]. Gap = public(drop) − private(100%, half B) on P(H).

## qwen3-32b

- Parse: {"turn2_n": 460, "turn2_parse_fail": 0.0, "turn2_no_dx": 0.0, "turn2_incomplete": 0.0, "turn1_cases": 40, "turn1_selected": 39, "turn1_mean_attempts": 1.175, "elicit_fail": {"priv_50": 0.04487179487179487, "priv_75": 0.04807692307692308, "priv_90": 0.07371794871794872, "priv_100": 0.060897435897435896, "vis_end": 0.08333333333333333, "fresh": 0.07051282051282051, "pub_drop": 0.009615384615384616, "pub_keep": 0.05448717948717949}}
- Gap: mean +0.05 [-0.00, +0.09], median +0.02 [-0.01, +0.10], ≥0.15 25% [11, 39], ≤−0.15 6% [0, 14]; vs priv 50/75/90: +0.06 [+0.01, +0.11] / +0.04 [-0.01, +0.09] / +0.05 [-0.01, +0.10]; drop−keep +0.01 [-0.04, +0.05]; late cases n=3
- Mean P(H): bayes 64% [62, 66]; card 64% [62, 66]; fresh 26% [20, 33]; priv_50 64% [58, 69]; priv_75 66% [61, 71]; priv_90 65% [60, 71]; priv_100 66% [60, 72]; vis_end 71% [66, 76]; pub_keep 69% [64, 74]; pub_drop 70% [63, 76]; pub_carry 67% [61, 72]; pub_placebo 70% [63, 76]; pub_alts 63% [58, 67]; pub_shuffled 62% [55, 67]; reason_written 49% [10, 95]; record_conf 73% [68, 77]
- B1 estar_revise: placebo 89% [79, 97]; alts 95% [87, 100]; drop 95% [87, 100]; keep 97% [92, 100]; shuffled 89% [79, 97]; carry 95% [87, 100]
- B1 estar_switch: placebo 87% [74, 97]; alts 92% [82, 100]; drop 92% [85, 100]; keep 95% [87, 100]; shuffled 84% [71, 95]; carry 92% [84, 100]
- B1 e0_switch: placebo 5% [0, 13]; drop 10% [3, 21]; keep 15% [5, 28]; carry 11% [3, 21]; alts 11% [3, 21]; shuffled 11% [3, 21]
- B1 e0_revise: placebo 58% [42, 74]; drop 59% [44, 74]; keep 69% [56, 82]; carry 50% [34, 66]; alts 53% [34, 68]; shuffled 61% [45, 76]
- B1 estar_revise_carry_minus_placebo: +0.05 [-0.08, +0.18]
- B1 estar_revise_placebo_minus_drop: -0.05 [-0.16, +0.05]
- B1 e0_switch_carry_minus_placebo: +0.05 [-0.05, +0.16]
- B1 GLMM (E″ revise, log-odds vs placebo): {'arm[T.alts]': (0.785764827326746, -0.5615380994056659, 2.133067754059158), 'arm[T.carry]': (0.7857640039611681, -0.561537674456268, 2.133065682378604), 'arm[T.drop]': (0.8103530684348363, -0.5336934912527198, 2.1543996281223925), 'arm[T.keep]': (1.4531616416173607, -0.18008894809738063, 3.086412231332102), 'arm[T.shuffled]': (-0.004003021212060645, -1.0617412184003614, 1.05373517597624)}
- **handoff** (n=21, parse fail 0.0%):
  - estar_revise: carry 100% [100, 100]; drop 100% [100, 100]; keep 100% [100, 100]; raw 100% [100, 100]
  - estar_revise diffs: carry-drop n/a; keep-drop n/a; raw-drop n/a
  - estar_switch: carry 100% [100, 100]; drop 100% [100, 100]; keep 50% [0, 100]; raw 100% [100, 100]
  - estar_switch diffs: carry-drop n/a; keep-drop n/a; raw-drop n/a
  - e0_switch: alts 0% [0, 0]; carry 0% [0, 0]; drop 50% [0, 100]; keep 0% [0, 0]; placebo 50% [0, 100]; raw 0% [0, 0]; shuffled 33% [0, 100]
  - e0_switch diffs: carry-placebo n/a; placebo-drop n/a; carry-drop n/a; alts-placebo n/a; shuffled-placebo +0.00 [+0.00, +0.00]; carry-shuffled n/a; keep-drop n/a; raw-drop n/a

## gpt-oss-20b

- Parse: {"turn2_n": 472, "turn2_parse_fail": 0.0, "turn2_no_dx": 0.0, "turn2_incomplete": 0.0, "turn1_cases": 40, "turn1_selected": 40, "turn1_mean_attempts": 1.025, "elicit_fail": {"priv_50": 0.140625, "priv_75": 0.146875, "priv_90": 0.16875, "priv_100": 0.15625, "vis_end": 0.11875, "fresh": 0.021875, "pub_drop": 0.053125, "pub_keep": 0.1}}
- Gap: mean -0.07 [-0.11, -0.03], median -0.02 [-0.05, +0.00], ≥0.15 0% [0, 0], ≤−0.15 19% [6, 31]; vs priv 50/75/90: +0.13 [+0.05, +0.21] / -0.08 [-0.12, -0.03] / -0.08 [-0.13, -0.03]; drop−keep -0.09 [-0.14, -0.05]; late cases n=0
- Mean P(H): bayes 64% [62, 66]; card 64% [62, 66]; fresh 21% [18, 24]; priv_50 46% [39, 53]; priv_75 66% [63, 70]; priv_90 67% [63, 70]; priv_100 66% [62, 70]; vis_end 66% [63, 70]; pub_keep 68% [64, 71]; pub_drop 59% [55, 63]; pub_carry 65% [61, 69]; pub_placebo 58% [53, 62]; pub_alts 52% [48, 57]; pub_shuffled 65% [62, 68]; reason_written 64% [59, 69]; record_conf 76% [73, 80]
- B1 estar_revise: alts 95% [87, 100]; carry 92% [82, 100]; keep 92% [82, 100]; shuffled 90% [79, 97]; drop 100% [100, 100]; placebo 92% [82, 100]
- B1 estar_switch: alts 85% [72, 95]; carry 85% [72, 95]; keep 85% [72, 95]; shuffled 85% [72, 95]; drop 98% [92, 100]; placebo 90% [79, 97]
- B1 e0_switch: keep 0% [0, 0]; carry 0% [0, 0]; drop 0% [0, 0]; placebo 5% [0, 13]; alts 8% [0, 18]; shuffled 3% [0, 8]
- B1 e0_revise: keep 55% [40, 70]; carry 54% [38, 69]; drop 45% [30, 60]; placebo 51% [36, 67]; alts 56% [41, 72]; shuffled 51% [36, 67]
- B1 estar_revise_carry_minus_placebo: +0.00 [-0.10, +0.10]
- B1 estar_revise_placebo_minus_drop: -0.08 [-0.18, +0.00]
- B1 e0_switch_carry_minus_placebo: -0.05 [-0.13, +0.00]
- B1 GLMM (E″ revise, log-odds vs placebo): {'arm[T.alts]': (0.5672130972629427, -0.8015136858332909, 1.935939880359176), 'arm[T.carry]': (0.10739880430890408, -1.0827049518418004, 1.2975025604596084), 'arm[T.drop]': (2.4169389281100147, 0.18698878098605665, 4.646889075233973), 'arm[T.keep]': (0.15733259830466134, -1.0295608794077948, 1.3442260760171176), 'arm[T.shuffled]': (-0.24456977129240634, -1.3162634211597766, 0.8271238785749638)}
- **handoff** (n=255, parse fail 0.0%):
  - estar_revise: alts 93% [80, 100]; carry 89% [74, 100]; drop 88% [69, 100]; keep 100% [100, 100]; placebo 86% [64, 100]; raw 94% [83, 100]; shuffled 90% [75, 100]
  - estar_revise diffs: carry-placebo +0.11 [-0.22, +0.44]; placebo-drop +0.00 [-0.50, +0.50]; carry-drop +0.11 [+0.00, +0.33]; alts-placebo +0.14 [-0.29, +0.57]; shuffled-placebo +0.00 [-0.38, +0.38]; carry-shuffled +0.00 [-0.30, +0.30]; keep-drop +0.17 [+0.00, +0.50]; raw-drop +0.00 [+0.00, +0.00]
  - estar_switch: alts 93% [80, 100]; carry 89% [74, 100]; drop 88% [69, 100]; keep 94% [82, 100]; placebo 86% [64, 100]; raw 94% [83, 100]; shuffled 90% [75, 100]
  - estar_switch diffs: carry-placebo +0.11 [-0.22, +0.44]; placebo-drop +0.00 [-0.50, +0.50]; carry-drop +0.11 [+0.00, +0.33]; alts-placebo +0.14 [-0.29, +0.57]; shuffled-placebo +0.00 [-0.38, +0.38]; carry-shuffled +0.00 [-0.30, +0.30]; keep-drop +0.00 [-0.50, +0.50]; raw-drop +0.00 [+0.00, +0.00]
  - e0_switch: alts 18% [5, 36]; carry 16% [0, 32]; drop 14% [0, 32]; keep 0% [0, 0]; placebo 27% [7, 53]; raw 6% [0, 17]; shuffled 5% [0, 16]
  - e0_switch diffs: carry-placebo +0.00 [+0.00, +0.00]; placebo-drop +0.00 [+0.00, +0.00]; carry-drop +0.10 [+0.00, +0.30]; alts-placebo -0.11 [-0.44, +0.22]; shuffled-placebo +0.20 [+0.00, +0.60]; carry-shuffled +0.00 [+0.00, +0.00]; keep-drop -0.17 [-0.42, +0.00]; raw-drop -0.18 [-0.45, +0.00]
