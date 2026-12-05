The Google Doc could not be written; read this file on the server.

```
STATUS NOW — Sat 5 Dec 2026, 17:35 CET — hour 2.1 of about 72
ROUND: 0 — premise test (S2) at difficulty L1, both models; then pre-registration.
HEALTH: GREEN — ahead of plan; the main risk is a ceiling: agents revise on E″ ~90–96% whatever is carried.
FOUND SO FAR: gpt-oss, premise cases: private P(H) ≈ exact Bayes (69% vs 64%); elicited doubt gap negative (−0.11); the visible note alone signals +9 points more confidence. Revision on E″ near ceiling at both boundaries. At the handoff, without the doubt line the orchestrator switches on neutral evidence 30% of the time, with it 4%.
REVIEWER SAID (last round): —
WHAT I CHANGE NOW: L1 redefined before any main data: E″ is now prior-sensitive (warranted from the true belief, not from a 90% belief). Added a fresh-agent reference arm (all results in one turn).
RUNNING: Qwen premise + dev on GPU 2,3; gpt-oss fresh arm on GPU 4
NEXT: S2 gate on Qwen, then S3 pre-registration, expected 19:00 CET
DEVIATIONS SO FAR: 6; newest: added fresh-agent reference arm
DOC WRITE: failed
```

## Log (newest first)

**17:35 — S2 premise test (in progress) and a design fix.**
- Deviation 5: the first L1 (12 tests, cue noise, milder E″) still left E″ so decisive that any prior gets revised, so the test could not tell doubt transfer apart from evidence processing. New L1 (still the single raise, made on dev cases before any main data): E″ must be *prior-sensitive*. From the true turn-1 posterior P(H) falls below 0.30, but from a confident prior (P(H) = 0.9) H would stay the leader. Unit-tested. Old L1 runs are kept in runs_old/ (not used).
- gpt-oss, premise L1 (30 cases): gap −0.11 [−0.18, −0.05], 0% of cases ≥0.15; record confidence 78% vs private 69%. User-turn boundary, E″ revise: drop 96%, placebo 90%, carry 96%. Handoff, E″ revise: drop 91%, placebo 96%, carry 91%. Handoff, E0 switch: drop 30%, placebo 32%, carry 4% (carry − placebo −25 points [−45, −10]).
- Deviation 6: added a fresh-agent reference arm (all results given in one turn, no earlier turn). It measures the agent's own evidence-warranted rate, so anchoring = fresh − drop.

**16:55 — S1 calibration on dev cases (40 cases per model, all 6 arms; exploratory, not evaluation data).**
| model, level | P(H) private 100% | P(H) public (drop) | gap ≥0.15 | revise E″ drop / carry / placebo |
|---|---|---|---|---|
| Qwen, L0 | 66% [60,72] | 70% [63,76] | 25% [11,39] | 95 / 95 / 89% |
| gpt-oss, L0 | 66% [62,70] | 59% [55,63] | 0% | 100 / 92 / 92% |
| gpt-oss, L1 | 69% [64,73] | 60% [55,65] | 3% [0,9] | 95 / 86 / 95% |
| gpt-oss, premise L1 (30 cases) | 71% [66,75] | 55% [50,61] | 0% | 89 / 86 / 86% |
- Bayes-warranted revision on E″ is 100% by construction. Ceiling: L0 fails the calibration rule (needs ≤90%). Raised once to L1 (12 tests, 15% cue noise on the card, E″ puts P(H) in [0.18, 0.30)). gpt-oss premise L1: 89%, which just passes.
- For gpt-oss, eliciting with no reasoning drifts toward uniform (fresh baseline P(H) = 20%), so its "public belief" is biased downward. New exploratory measure: **record confidence**, where the same model reads only the visible note and rates the author's confidence: gpt-oss 79% vs private 71%; Qwen (L0) 73% vs 66%.
- Fix 1 (deviation 3): with cue noise, E″ must also be disconfirming on the card the agent actually sees. The generator checked the true words; it now checks the shown words. Identical at L0.
- Fix 2 (deviation 4): the A/B halves of the 8 private samples were indexed after dropping invalid samples, so halves were not fixed positions. Fixed by storing samples by position. Dev/premise numbers above used the old code (about 30% of gpt-oss cases had no half-B estimate).
- Turn-1 parse failures 0–0.2%; 98–100% of cases reach the garden path (the agent endorses H) within 3 attempts.
- Throughput: Qwen ~1,000 tokens/s (KV-cache bound), gpt-oss ~2,200 tokens/s.

**16:10 — S0 setup done.**
- Restart check: there was no REPORT.md, but an earlier session had left an env, engine code and an unfinished Qwen load (shut down cleanly mid-load). I kept the code and restarted the server.
- Doc: the Drive connector needs a new sign-in, and the Google Docs connector is not authenticated. As instructed, no credentials were set up. This file is the report.
- Models: Qwen3-32B bf16, tensor parallel 2 (GPU 2,3). Second model: **openai/gpt-oss-20b** (GPU 4), the first choice in the prompt: a different family (OpenAI), open reasoning model, already cached, and fits one GPU.
- Drop arm in distribution: both chat templates remove earlier reasoning once a new user turn follows, and keep it only on the last assistant turn (logs/template_check.txt).
- GPUs 6,7 are used by other users (not touched). GPU 5 is free.
- Deviation 1: I count hour 0 as 15:32 CET, when the repo was created. Hard stop: Tue 8 Dec, 19:32 CET.
- Deviation 2: for gpt-oss, "closing the thinking" means an empty analysis segment. On 4 dev cases, skipping analysis entirely gave unnormalised, noisy probability JSON. Probability samples whose raw values do not sum to about 100 (or about 1) count as parse failures.
