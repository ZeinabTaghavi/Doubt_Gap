The Google Doc could not be written; read this file on the server.

STATUS NOW — 2026-12-15 17:20 CET — hour 0 of 24 (restarted run; hard stop 2026-12-16 17:15 CET)
STAGE: 2 Build and validate — smoke test of the full pipeline on development cases.
HEALTH: YELLOW — a first launch on 12 Dec built code but ran no experiment; the 24-hour clock was restarted.
FOUND SO FAR: no data yet.
REVIEWER SAID: not yet
RUNNING: Qwen3-32B vLLM servers on GPUs 4,5 (port 8100) and 6,7 (port 8101)
NEXT: instrument validation, expected 19:00
DEVIATIONS: 3; newest: clinical cases replace α–ζ clinic
DOC WRITE: failed

## Log (newest first)

### 2026-12-15 17:20 — Restart and setup
- First launch (12 Dec 21:43) built code and case splits, then stopped; no model call was made. Clock restarted now.
- DOC WRITE failed: Google Docs connector not signed in; the Drive connector can only replace a whole file, which would overwrite the other tabs. No credentials set up.
- Built step2/dg2: 10 disease pairs (10 domains), clinic reference card with frequency words, exact two-cause Bayes engine. 9 unit tests pass.
- Flip finding has LR 3 against X: 50% -> 25%, 85% -> 65%. Neutral findings have LR exactly 1.
- Splits (no finding-set shared): dev 40, pilot 100, main 340 candidates, calibration 36 (dev only).
- Deviation 1: new clinical case generator instead of clinic/ (α–ζ labels cannot carry clinical neutral turns such as dosing).
- Deviation 2: evidence-retained arm = same summary/handoff note + raw findings line (cleanest contrast with drop).
- Deviation 3: sampling uses each model's recommended settings (Qwen T=0.6), not T=0.7.
