The Google Doc could not be written; read this file on the server.

```
STATUS NOW — Sat 5 Dec 2026, 16:10 CET — hour 0.6 of about 72
ROUND: 0 — setup: servers, environment code, template checks.
HEALTH: GREEN — on plan; both models load, drop arm verified in distribution for both.
FOUND SO FAR: No results yet.
REVIEWER SAID (last round): —
WHAT I CHANGE NOW: —
RUNNING: Qwen3-32B server on GPU 2,3; gpt-oss-20b server on GPU 4
NEXT: S1 environment calibration on the dev split, expected 20:00 CET
DEVIATIONS SO FAR: 2; newest: gpt-oss elicitation uses empty analysis
DOC WRITE: failed
```

## Log (newest first)

**16:10 — S0 setup done.**
- Restart check: there was no REPORT.md, but an earlier session had left an env, engine code and an unfinished Qwen load (shut down cleanly mid-load). I kept the code and restarted the server.
- Doc: the Drive connector needs a new sign-in, and the Google Docs connector is not authenticated. As instructed, no credentials were set up. This file is the report.
- Models: Qwen3-32B bf16, tensor parallel 2 (GPU 2,3). Second model: **openai/gpt-oss-20b** (GPU 4), the first choice in the prompt: a different family (OpenAI), open reasoning model, already cached, and fits one GPU.
- Drop arm in distribution: both chat templates remove earlier reasoning once a new user turn follows, and keep it only on the last assistant turn (logs/template_check.txt).
- GPUs 6,7 are used by other users (not touched). GPU 5 is free.
- Deviation 1: I count hour 0 as 15:32 CET, when the repo was created. Hard stop: Tue 8 Dec, 19:32 CET.
- Deviation 2: for gpt-oss, "closing the thinking" means an empty analysis segment. On 4 dev cases, skipping analysis entirely gave unnormalised, noisy probability JSON. Probability samples whose raw values do not sum to about 100 (or about 1) count as parse failures.
