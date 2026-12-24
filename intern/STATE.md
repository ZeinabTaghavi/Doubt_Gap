# STATE (always current; read this first)

Updated: 2026-12-24 08:50 CET

## Current experiment
E4 running (pre-registered, commits b4d236d + 0dcb501): driver intern/E4/run_e4.sh (job driver_e4) started E4 at 08:46 after E3 ended.
E3 done (results pushed b629cc8; written up in REPORT).

## Jobs (all detached; check with `tmux ls`, `cat intern/jobs/*.pid`, `tail intern/logs/<job>.log`)
- driver_e4 (log intern/logs/driver_e4.log): runs E4 to the end, then analysis, push, frees GPUs, touches intern/E4/DONE.
- e4_gpt: gpt-oss-20b on GPUs 6,7 (8200, 8201); out intern/E4/runs/e4_gpt; log intern/logs/e4_gpt.log (about 1-2 h)
- e4_qwen: Qwen3-32B on GPUs 4,5 (8100), later also 6,7 (8101); out intern/E4/runs/e4_qwen; log intern/logs/e4_qwen.log (about 12-16 h)
- servers: tmux dgi_qwen, dgi_gpt6, dgi_gpt7 (later dgi_qwen2). Watchdog: tmux dgi_watchdog (one loop only).

## Done so far
- E1 (STOP), E2, E3 done and written up. E4 pre-registered and running.

## Next action
1. Every ~20-30 min: check intern/STOP; E4 progress (`wc -l intern/E4/runs/e4_*/cases.jsonl`, logs/e4_*.log, driver_e4.log); errors.
2. Now: idea loop 5 (fresh generator; a new judge each round) for E5, using E3's results (idea_brief.md updated with E3).
   Pre-register E5 (dev only on pilot/dev cases; GPUs are busy with E4, so dev runs share E4's servers lightly) and queue
   its driver on intern/E4/DONE.
3. When E4/DONE exists: read intern/E4/results/e4_table.md; check surprises for bugs; post-hoc check of the gpt-oss note
   parser on a sample (labelled as post hoc); write the E4 section (five sentences, main-table rows, a case story); push.
