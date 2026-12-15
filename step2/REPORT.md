The Google Doc could not be written; read this file on the server. (Waiting for the Google Docs sign-in: run /mcp.)

STATUS NOW — 2026-12-15 17:30 CET — hour 0.3 of 24 (restarted run; hard stop 2026-12-16 17:15 CET)
STAGE: 3 Pilot — 50 valid cases, Qwen3-32B, compaction, drop / carry-forward / evidence retained, m = 0, 1, 3, 5.
HEALTH: GREEN — instrument validated; pilot and a full-design smoke test are running.
FOUND SO FAR: Instrument (thinking, evidence present) tracks the exact posterior: 0.52 / 0.69 / 0.87 at exact 0.5 / 0.7 / 0.9, test-retest |diff| 0.038. On dev, 22/40 cases pass the private-belief filter (median private belief 0.64).
REVIEWER SAID: not yet
RUNNING: pilot_qwen and smoke2_qwen on GPUs 4,5 + 6,7 (two Qwen3-32B servers)
NEXT: pre-registration, expected 19:30; main run Qwen from about 19:45
DEVIATIONS: 7; newest: handoff on first 180 candidates
DOC WRITE: failed

## Log (newest first)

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
