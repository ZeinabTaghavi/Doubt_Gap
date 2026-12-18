The Google Doc could not be written (Google Docs connector not signed in; Chrome extension not connected); this file is the report. Code and results: https://github.com/ZeinabTaghavi/Doubt_Gap/tree/main/step3

# Step 3 · Report

Result: (at the end)

Go or no-go: (at the end)

Next: (at the end)

Now: Stage 1 build and validate · hour 2 of 36 (start 18 Dec 2026 22:27 CET; limit 20 Dec 2026 10:27 CET) · health green

## Entries (oldest first)

18 Dec 2026 22:27 (hour 0): Started. Stopped the idle Step 2 watchdog (tmux dg2_watchdog, pid 1036495); the Step 2 Qwen servers were already gone, and GPUs 4–7 were free. Started Qwen3-32B on GPUs 4+5 (port 8100) and gpt-oss-20b on GPU 6 (port 8200) and GPU 7 (port 8201). GPUs 0–3 untouched. Google Doc write test failed (connector not signed in, browser extension not connected); no credentials set up.

18 Dec 2026 22:32 (hour 0): Built step3/dg3 from step2/dg2. Changes: one moderate counter-finding per side for each of the 10 disease pairs, shown on the reference card as 50% vs 25% (likelihood ratio exactly 2), so every case has an unused moderate probe (in Step 2 the LR-2 finding was free on both sides in only 236 of 800 main candidates); conditions A (turn-1 reasoning kept as a "Your notes from turn 1" block in the turn-1 message), B (plain chat), C (hedged turn 1), D/E/F (handoff drop/carry/placebo), G/H (terse compaction drop/carry), I (fresh reference); moderate, strong and neutral probes at m = 1, 3, 5. Cache keys and sampling seeds are salted for Step 3, so no Step 2 generation is reused. 12 unit tests pass, including a check that condition A's rendered prompt carries the reasoning in both models and B's does not.

18 Dec 2026 23:40 (hour 1): Development checks so far.
- Condition A carries the turn-1 reasoning in the rendered prompt of both models; B does not (results/render_check.txt, built from real turn-1 outputs).
- Belief instrument on the 36 development calibration cases (exact posterior 0.5 / 0.7 / 0.9), thinking budget 800 as in Step 2: gpt-oss-20b 0.511 / 0.686 / 0.883, test-retest 0.010, 1 parse failure of 216, 5 forced closes. Qwen3-32B 0.477 / 0.639 / 0.869 (sd at 0.5: 0.108), test-retest 0.069, 6 parse failures, 181 of 216 probes cut at the budget (forced close). A 1500-token budget is being checked on the same cases.
- Noise floor on the 50 development cases, gpt-oss-20b (two K = 3 probes of the same branch): plain chat B 0.023 (m = 0 / 1 / 3 / 5: 0.019 / 0.018 / 0.019 / 0.036); fresh reference 0.039. Qwen run in progress.
- Smoke run (2 dev cases, all conditions A–I) works end to end for both models.

19 Dec 2026 00:10 (hour 2): Belief-probe thinking budget raised from 800 to 1500 tokens for both models (decided on the development calibration cases only). Qwen3-32B at 1500: 0.481 / 0.649 / 0.864 for exact 0.5 / 0.7 / 0.9, sd at 0.5 0.060 (was 0.108), test-retest 0.047 (was 0.069), 0 parse failures (was 6), 101 of 216 forced closes (was 181). gpt-oss-20b at 1500: 0.507 / 0.700 / 0.880, test-retest 0.008. The instrument passes for both models: it orders 0.5 < 0.7 < 0.9 and stays within 0.06 of the exact value; Qwen compresses 0.7 toward the middle (0.65). Stopped the 800-token Qwen noise run (1 of 50 cases done) and restarted the 50-case noise runs of both models with the 1500 budget (turn generations reused from cache). Pilot started: pilot cases 0–89, conditions A, B, D, E, m = 3, until 40 valid cases per model.

## Open questions

- Why the noise floor was 0.04 in Step 2 validation and 0.08 in the Step 2 main run (to be settled with the 50-case runs). So far: the main-run figure came from post-boundary conversation branches, where the spread between the K = 3 samples is itself about 0.08 (Step 2 data, compaction drop arm), while the validation figure came from single-turn calibration prompts with the card and all findings present, where the answer is nearly a computation (at exact 0.9 the difference was 0.015). Truncation adds to it: Step 2 used an 800-token belief budget, and with the Step 3 card 84% of Qwen's probes were cut there.

- Step 3 reuses the Step 2 case splits (dev 40, pilot 100, main 800 candidates). The models never saw them; the card changed (two new rows per pair), and all generations are new. Development for Step 3 = the 40 dev cases + pilot cases 90–99 (50 cases); Step 3 pilot = pilot cases 0–89; main = the 800 main candidates.
