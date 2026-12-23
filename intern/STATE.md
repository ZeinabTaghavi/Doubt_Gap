# STATE (always current; read this first)

Updated: 2026-12-23 23:00 CET

## Current experiment
E3 running (pre-registered, commit 6fe6ca0): driver intern/E3/run_e3.sh started 22:53 as job driver_e3.

## Jobs (all detached; check with `tmux ls`, `cat intern/jobs/*.pid`, `tail intern/logs/<job>.log`)
- driver_e3 (job.sh; log intern/logs/driver_e3.log): runs everything to the end, then touches intern/E3/DONE.
- e3_gpt: gpt-oss-20b on GPUs 6,7 (ports 8200, 8201); out intern/E3/runs/e3_gpt; log intern/logs/e3_gpt.log
- e3_qwen: Qwen3-32B on GPUs 4,5 (port 8100), later also 6,7 (8101); out intern/E3/runs/e3_qwen; log intern/logs/e3_qwen.log
- servers: tmux dgi_qwen, dgi_gpt6, dgi_gpt7 (later dgi_qwen2). Watchdog: tmux dgi_watchdog.

## Done so far
- E1 (STOP), E2 done and written up. Idea loop 3 done; E3 pre-registered and running.

## Next action
1. Every ~20 min: check intern/STOP; `tail -n 2 intern/logs/e3_*.log`; errors (`grep -c ERROR`); GPU memory.
2. Meanwhile: idea loop 4 (fresh generator; a new judge each round) for E4; write intern/E4/PREREG.md and a driver that waits for intern/E3/DONE; start that driver before E3 ends.
3. When E3/DONE exists: read intern/E3/results/e3_table.md; write the E3 section (five sentences, add rows/table to the main table); push.
