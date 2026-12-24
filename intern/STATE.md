# STATE (always current; read this first)

Updated: 2026-12-24 10:00 CET

## Current experiment
E4 running (pre-registered b4d236d + 0dcb501): gpt-oss part FINISHED 09:52 (319 cases); Qwen part running on both
Qwen servers since 09:54. E5 pre-registered (4e871b4) and queued: job driver_e5 waits for intern/E4/DONE.
E3 done (results pushed b629cc8; written up in REPORT).

## Jobs (all detached; check with `tmux ls`, `cat intern/jobs/*.pid`, `tail intern/logs/<job>.log`)
- driver_e4 (log intern/logs/driver_e4.log): runs E4 to the end, then analysis, push, frees GPUs, touches intern/E4/DONE.
- e4_qwen: Qwen3-32B on GPUs 4,5 (8100) and 6,7 (8101); out intern/E4/runs/e4_qwen; log intern/logs/e4_qwen.log
  (about 10-14 h more; logs a line per finished case)
- driver_e5 (log intern/logs/driver_e5.log): waits for E4/DONE, then runs E5 (gpt-oss first on 6,7; Qwen on 4,5,
  then 4-7), analysis -> intern/E5/results/e5_table.md, push, frees GPUs, touches intern/E5/DONE.
- servers: tmux dgi_qwen, dgi_qwen2. Watchdog: tmux dgi_watchdog (one loop only).

## Done so far
- E1 (STOP), E2, E3 done and written up. E4 running. E5 pre-registered and queued.
- E4 post hoc parser check on gpt-oss notes passes (intern/E4/validation_posthoc_gpt/compare.txt).

## Next action
1. Every ~20-30 min: check intern/STOP; E4 Qwen progress (`wc -l intern/E4/runs/e4_qwen/cases.jsonl`,
   logs/e4_qwen.log, driver_e4.log); errors; driver_e5 alive.
2. When E4/DONE exists: read intern/E4/results/e4_table.md; check surprises for bugs; write the E4 section (five
   sentences, main-table rows, a case story, the post hoc parser check); push. Check that driver_e5 started E5.
3. Then idea loop 6 (fresh generator; a new judge each round) using E4's results, while E5 runs; pre-register E6 and
   queue its driver on intern/E5/DONE.
