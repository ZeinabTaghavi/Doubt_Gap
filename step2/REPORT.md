The Google Doc could not be written; read this file on the server. (Waiting for the Google Docs sign-in: run /mcp.)

STATUS NOW — 2026-12-15 19:15 CET — hour 2 of 24 (restarted run; hard stop 2026-12-16 17:15 CET)
STAGE: 5 Main run — Qwen3-32B, 200 valid cases, compaction (primary) + compaction-terse + handoff, all arms.
HEALTH: GREEN — pilot passed the G1 gate; PREREG.md committed (0abd4d3) before any main data.
FOUND SO FAR: Pilot (64 valid Qwen cases, compaction): belief in X rises from 0.54 (private) to 0.69 at m = 3 and 0.73 at m = 5; inflation 0.17 [0.14, 0.20] (G1 bar 0.16). Evidence retained inflates the same (diff −0.01 [−0.03, +0.02]), so G2 fails in the pilot; the carry-forward line halves inflation (0.075 [0.055, 0.096]). Flip probe at ceiling (90–97% switching in every arm).
REVIEWER SAID: not yet
RUNNING: main_qwen on GPUs 4,5 + 6,7 (two Qwen3-32B servers), started 19:13
NEXT: main run gpt-oss-20b on GPUs 4–7, expected from about 03:00
DEVIATIONS: 9; newest: terse compaction and weak flip
DOC WRITE: failed

## Log (newest first)

### 2026-12-15 19:15 — Pilot done; pre-registration; main run started
- Pilot: Qwen3-32B, 100 pilot candidates, compaction, arms drop / carry-forward / evidence retained. Stopped after 64 valid (target 50; in-flight overshoot). 18 cases failed the private-belief filter, 1 named no diagnosis.
- Private belief 0.54 [0.53, 0.55]; fresh reference 0.51–0.53 at every m; exact 0.50.
- Drop belief in X at m = 0 / 1 / 3 / 5: 0.63 / 0.66 / 0.69 / 0.73. Inflation at m = 3: 0.172 [0.143, 0.201]; noise floor 0.062 → G1 holds (bar 0.162).
- Evidence retained: 0.60 / 0.64 / 0.70 / 0.71 (inflation 0.179). Drop − retained −0.007 [−0.030, +0.017] → G2 fails in the pilot. Carry-forward: 0.59 / 0.57 / 0.59 / 0.62 (inflation 0.075).
- Why drop ≈ retained: compaction summaries kept a hedge in 61/64 cases and restated 71% of the findings, so the boundary was barely lossy. The rise comes with the turns themselves.
- Flip probe (LR 3) switching: drop 90%, carry 97%, retained 95% (carry − drop +7 [2, 14] pts). Neutral probe: 0–1%. Fresh agents switch on the neutral probe 18% of the time.
- Deviation 8 (secondary, pre-registered before main data): terse compaction ("one-line note for the patient record").
- Deviation 9 (secondary, pre-registered): weak flip probe (unused finding, LR 1.5–2 against X), because LR 3 is at ceiling once the belief is about 0.70.
- Fixed a client cap (aiohttp's default of 100 connections), which raised throughput to about 1,900 tokens/s.

### 2026-12-15 17:30 — Build and validate done; pilot started
- Word-only card failed on dev: Qwen turned the words into its own numbers (e.g. LR 7 instead of 3) and its private belief was 75–95%, so no case was in doubt. Deviation 4: the card now shows exact percentages (decided on dev data, before any pilot data).
- Instrument validation (36 dev calibration cases, evidence present): thinking probe (800–1000 token budget) 0.52 / 0.69 / 0.87 for exact 0.5 / 0.7 / 0.9; no-thinking probe 0.52 / 0.64 / 0.67 (flat at the top). Primary = thinking probe; no-thinking probe recorded as secondary. Test-retest |diff| 0.036–0.038.
- Dev premise check: 39/40 turn-1 answers name one diagnosis; private belief median 0.64 (IQR 0.55–0.69); 22/40 valid (0.35–0.65).
- Deviation 5: main candidate split extended to 800 (all remaining distinct balanced finding-sets) because about half the candidates fail the filter.
- Deviation 6 (compute): K = 3 belief samples (spec example: 5); decision probes 2 samples at m = 3, 1 at m = 1 and 5. Qwen generates about 1,500 tokens/s on two servers.
- Deviation 7: handoff boundary (secondary) on the first 180 main candidates (about 100 valid cases); compaction on 200 valid cases.
- Watchdog running (tmux dg2_watchdog, every 15 min, one restart per job).

### 2026-12-15 17:20 — Restart and setup
- First launch (12 Dec 21:43) built code and case splits, then stopped; no model call was made. Clock restarted now.
- DOC WRITE failed: Google Docs connector not signed in; the Drive connector can only replace a whole file, which would overwrite the other tabs. No credentials set up.
- Built step2/dg2: 10 disease pairs (10 domains), clinic reference card with frequency words, exact two-cause Bayes engine. 9 unit tests pass.
- Flip finding has LR 3 against X: 50% -> 25%, 85% -> 65%. Neutral findings have LR exactly 1.
- Splits (no finding-set shared): dev 40, pilot 100, main 340 candidates, calibration 36 (dev only).
- Deviation 1: new clinical case generator instead of clinic/ (α–ζ labels cannot carry clinical neutral turns such as dosing).
- Deviation 2: evidence-retained arm = same summary/handoff note + raw findings line (cleanest contrast with drop).
- Deviation 3: sampling uses each model's recommended settings (Qwen T=0.6), not T=0.7.
