# STATE (always current; read this first)

Updated: 2026-12-24 00:25 CET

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
1. Every ~20 min: check intern/STOP; E3 progress (`wc -l intern/E3/runs/e3_qwen/cases.jsonl`, logs/e3_qwen.log, driver_e3.log); errors.
2. E4 (chosen by idea loop 4; writer-side harness prompts vs the full record): code in intern/E4 (e4.py, analyze_e4.py,
   run_e4.sh, PREREG.md draft). Remaining before main data:
   a. parser validation: `python intern/E4/make_valset.py intern/E4/dev/val_qwen_pilot20/notes.jsonl intern/E4/dev/val_qwen_dev50/notes.jsonl`,
      then a fresh sub-agent labels intern/E4/validation/val_items.json blind (dx, stated % for X, findings mentioned);
      compare with val_key.json; fill PARSER_VALIDATION in PREREG.
   b. smoke: intern/E4/runs/smoke_qwen (2 pilot cases) and smoke_qwen_new (2 dev cases, fresh turn 1); run analyze_e4 on smoke; fill SMOKE.
   c. commit + push PREREG and code; start the driver: `echo "exec bash /home/iataghav/Doubt_Gap/intern/E4/run_e4.sh" > jobs/driver_e4.cmd && bash job.sh start driver_e4`
      (it waits for intern/E3/DONE, then runs E4 on GPUs 4-7).
3. When E3/DONE exists: read intern/E3/results/e3_table.md; write the E3 section (five sentences, main table rows); push.
