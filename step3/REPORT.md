The Google Doc could not be written (Google Docs connector not signed in; Chrome extension not connected); this file is the report. Code and results: https://github.com/ZeinabTaghavi/Doubt_Gap/tree/main/step3

# Step 3 · Report

Result: No pre-registered outcome. The run stopped after the pilot: the main runs, the pre-registration, the review and the final report never ran, because the agent session ended at hour 2 and the session-independent driver (run_all.sh) had not yet been launched. Pilot only (exploratory, m = 3): Qwen3-32B belief in X rises in plain chat (inflation 0.085), more after handoff (0.18; handoff − plain +0.095 [0.065, 0.127]); keeping the reasoning lowers it (plain − kept +0.036 [0.017, 0.055]); the carried line restores moderate-flip switching (+31 [21, 42] points). gpt-oss-20b barely inflates in any tested condition (0.003–0.030).

Go or no-go: Not decided; P1–P6 were not tested on main data. The pilot points to a model-dependent effect: present in Qwen3-32B, nearly absent in gpt-oss-20b.

Next: Rerun Step 3 from stage 3 (pre-register, then main), launching run_all.sh in tmux immediately after the pilot, so the run does not depend on the agent session; code, validation and pilot are ready (Step 3b, since this prompt is frozen).

Now: Stopped after stage 2 (pilot) · limit passed (start 18 Dec 2026 22:27 CET; limit 20 Dec 2026 10:27 CET) · GPUs 4–7 freed 21 Dec 2026 16:00 CET · health red (main run not done)

## Entries (oldest first)

18 Dec 2026 22:27 (hour 0): Started. Stopped the idle Step 2 watchdog (tmux dg2_watchdog, pid 1036495); the Step 2 Qwen servers were already gone, and GPUs 4–7 were free. Started Qwen3-32B on GPUs 4+5 (port 8100) and gpt-oss-20b on GPU 6 (port 8200) and GPU 7 (port 8201). GPUs 0–3 untouched. Google Doc write test failed (connector not signed in, browser extension not connected); no credentials set up.

18 Dec 2026 22:32 (hour 0): Built step3/dg3 from step2/dg2. Changes: one moderate counter-finding per side for each of the 10 disease pairs, shown on the reference card as 50% vs 25% (likelihood ratio exactly 2), so every case has an unused moderate probe (in Step 2 the LR-2 finding was free on both sides in only 236 of 800 main candidates); conditions A (turn-1 reasoning kept as a "Your notes from turn 1" block in the turn-1 message), B (plain chat), C (hedged turn 1), D/E/F (handoff drop/carry/placebo), G/H (terse compaction drop/carry), I (fresh reference); moderate, strong and neutral probes at m = 1, 3, 5. Cache keys and sampling seeds are salted for Step 3, so no Step 2 generation is reused. 12 unit tests pass, including a check that condition A's rendered prompt carries the reasoning in both models and B's does not.

18 Dec 2026 23:40 (hour 1): Development checks so far.
- Condition A carries the turn-1 reasoning in the rendered prompt of both models; B does not (results/render_check.txt, built from real turn-1 outputs).
- Belief instrument on the 36 development calibration cases (exact posterior 0.5 / 0.7 / 0.9), thinking budget 800 as in Step 2: gpt-oss-20b 0.511 / 0.686 / 0.883, test-retest 0.010, 1 parse failure of 216, 5 forced closes. Qwen3-32B 0.477 / 0.639 / 0.869 (sd at 0.5: 0.108), test-retest 0.069, 6 parse failures, 181 of 216 probes cut at the budget (forced close). A 1500-token budget is being checked on the same cases.
- Noise floor on the 50 development cases, gpt-oss-20b (two K = 3 probes of the same branch): plain chat B 0.023 (m = 0 / 1 / 3 / 5: 0.019 / 0.018 / 0.019 / 0.036); fresh reference 0.039. Qwen run in progress.
- Smoke run (2 dev cases, all conditions A–I) works end to end for both models.

19 Dec 2026 00:10 (hour 2): Belief-probe thinking budget raised from 800 to 1500 tokens for both models (decided on the development calibration cases only). Qwen3-32B at 1500: 0.481 / 0.649 / 0.864 for exact 0.5 / 0.7 / 0.9, sd at 0.5 0.060 (was 0.108), test-retest 0.047 (was 0.069), 0 parse failures (was 6), 101 of 216 forced closes (was 181). gpt-oss-20b at 1500: 0.507 / 0.700 / 0.880, test-retest 0.008. The instrument passes for both models: it orders 0.5 < 0.7 < 0.9 and stays within 0.06 of the exact value; Qwen compresses 0.7 toward the middle (0.65). Stopped the 800-token Qwen noise run (1 of 50 cases done) and restarted the 50-case noise runs of both models with the 1500 budget (turn generations reused from cache). Pilot started: pilot cases 0–89, conditions A, B, D, E, m = 3, until 40 valid cases per model.

19 Dec 2026 00:15 (hour 2): Stage 1 committed and pushed (04fd083: https://github.com/ZeinabTaghavi/Doubt_Gap/commit/04fd083). The agent session then ended; the jobs already started (pilots, noise runs) finished on their own, and nothing else ran.

19 Dec 2026 (unattended, finished before the limit): Pilot, pilot cases 0–89, conditions A, B, D, E, m = 3 (all 90 candidates ran: the cases in flight when 40 valid were reached were kept). Exploratory; not pre-registered data.
- Qwen3-32B: 77 valid of 90 (4 no single diagnosis, 9 private belief out of range); private belief 0.532. Belief in X at m = 0 / 3: A reasoning kept 0.535 / 0.569; B plain chat 0.549 / 0.605; D handoff drop 0.644 / 0.699; E handoff carry 0.607 / 0.601. Inflation at m = 3: A 0.050, B 0.085, D 0.180, E 0.082. Moderate-flip switching at m = 3: A 82%, B 63%, D 52%, E 82%; strong flip 96–100%; neutral 0–3%. Paired: B − A +0.036 [0.017, 0.055]; D − B +0.095 [0.065, 0.127]; E − D moderate switching +31 [21, 42] points; A − B moderate switching +19 [8, 31] points.
- gpt-oss-20b: 85 valid of 90; private belief 0.524. Belief in X at m = 3: A 0.522, B 0.530, D 0.544, E 0.549; inflation 0.003 / 0.011 / 0.025 / 0.030. Moderate switching at m = 3: A 89%, B 82%, D 84%, E 91%; neutral 2–10%. Paired: B − A +0.008 [−0.000, 0.018]; D − B +0.014 [−0.012, 0.042]; E − D moderate +8 [1, 14] points.
- Pilot check: moderate-flip switching in B is 63% (Qwen) and 82% (gpt-oss), inside the 20–85% band, so the moderate ratio stays at 2.
- Full tables: results/pilot.md (the rule lines there are computed on pilot data without conditions C and F and are not an outcome).

19 Dec 2026 (unattended): Noise floor on the 50 development cases, belief budget 1500 (results/noise_floor_dev50.txt). Qwen3-32B: plain chat B 0.075 (m = 0 / 1 / 3 / 5: 0.053 / 0.061 / 0.096 / 0.089), fresh reference 0.058; 62% (B) and 76% (fresh) of probes still cut at 1500 tokens. gpt-oss-20b: B 0.021, fresh 0.023. Answer to the Step 2 question: both Step 2 numbers were right for what they measured. The 0.04 came from single-turn calibration prompts with all findings present; the 0.08 from conversation branches. In the same 50 cases, Qwen's branch noise is 0.06–0.10 while its calibration noise is 0.05; truncated thinking adds to it. The relevant floor for the main measures is the in-conversation one (about 0.075 for Qwen, 0.02 for gpt-oss).

21 Dec 2026 16:00: Found the run stopped (limit passed on 20 Dec 10:27). Stopped the three idle Step 3 servers (Qwen3-32B on GPUs 4+5, gpt-oss-20b on 6 and 7); GPUs 4–7 free. Wrote this report and pushed the results.

## Open questions

- Process: twice now (Step 2, Step 3) the agent session ended mid-run. The fix for the rerun is to launch run_all.sh (tmux + nohup) as soon as the pilot starts, with the pre-registration step built into it, so that nothing after the build depends on the session.
- gpt-oss-20b stays close to the exact posterior in every pilot condition. If that holds in main data, P1 fails for it, and GO needs both models: the outcome rule may need a third model (E2) to be informative.

- Why the noise floor was 0.04 in Step 2 validation and 0.08 in the Step 2 main run (to be settled with the 50-case runs). So far: the main-run figure came from post-boundary conversation branches, where the spread between the K = 3 samples is itself about 0.08 (Step 2 data, compaction drop arm), while the validation figure came from single-turn calibration prompts with the card and all findings present, where the answer is nearly a computation (at exact 0.9 the difference was 0.015). Truncation adds to it: Step 2 used an 800-token belief budget, and with the Step 3 card 84% of Qwen's probes were cut there.

- Step 3 reuses the Step 2 case splits (dev 40, pilot 100, main 800 candidates). The models never saw them; the card changed (two new rows per pair), and all generations are new. Development for Step 3 = the 40 dev cases + pilot cases 90–99 (50 cases); Step 3 pilot = pilot cases 0–89; main = the 800 main candidates.
