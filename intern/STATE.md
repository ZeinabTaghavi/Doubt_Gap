# STATE (always current; read this first)

Updated: 2026-12-24 05:35 CET

## Current experiment
E3 running (pre-registered, commit 6fe6ca0): driver intern/E3/run_e3.sh started 22:53 as job driver_e3.

## Jobs (all detached; E4 driver queued: job driver_e4 (log logs/driver_e4.log) waits for intern/E3/DONE, then runs E4 on GPUs 4-7 by itself; check with `tmux ls`, `cat intern/jobs/*.pid`, `tail intern/logs/<job>.log`)
- driver_e3 (job.sh; log intern/logs/driver_e3.log): runs everything to the end, then touches intern/E3/DONE.
- e3_gpt: gpt-oss-20b on GPUs 6,7 (ports 8200, 8201); out intern/E3/runs/e3_gpt; log intern/logs/e3_gpt.log
- e3_qwen: Qwen3-32B on GPUs 4,5 (port 8100), later also 6,7 (8101); out intern/E3/runs/e3_qwen; log intern/logs/e3_qwen.log
- servers: tmux dgi_qwen, dgi_gpt6, dgi_gpt7 (later dgi_qwen2). Watchdog: tmux dgi_watchdog.

## Done so far
- E1 (STOP), E2 done and written up. Idea loop 3 done; E3 pre-registered and running.

## Next action
1. Every ~20 min: check intern/STOP; E3 progress (`wc -l intern/E3/runs/e3_qwen/cases.jsonl`, driver_e3.log); errors; driver_e4 alive.
2. (done 01:50) E4 smoke passed on both paths; result appended to intern/E4/PREREG.md (commit 0dcb501).
   Old note: intern/E4/runs/smoke_qwen (2 pilot cases) and smoke_qwen_new (2 dev cases, fresh turn 1).
   When both log FINISHED: `python intern/E4/analyze_e4.py --run qwen3-32b=intern/E4/runs/smoke_qwen --out /tmp/claude-1004/s/161069354634/scratchpad/smoke_e4.md`
   (and smoke_qwen_new); check records (notes, cells, belief_mod, decisions S=8/4); append a dated "Smoke result" line to
   intern/E4/PREREG.md; fix code if needed (never rules); push. Must happen before E3 ends (~08:00).
3. When E3/DONE exists: read intern/E3/results/e3_table.md; check surprises for bugs; write the E3 section (five sentences,
   main-table rows/table, a case story); push. E4 then runs by itself (~12-16 h).
4. Then idea loop 5 for E5 while E4 runs; pre-register and queue its driver on intern/E4/DONE.
