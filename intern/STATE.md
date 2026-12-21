# STATE (always current; read this first)

Updated: 2026-12-21 18:55 CET

## Current experiment
E1 = Step 3 main run (PREREG: intern/E1/PREREG.md, committed before main data). Stage: main runs in progress.

## Jobs (all detached; check with `tmux ls`, `cat intern/jobs/*.pid`, `tail intern/logs/<job>.log`)
- tmux dgi_watchdog: intern/watchdog.sh (15-min checks; restarts dead jobs/servers once; log intern/logs/watchdog.log)
- job driver_e1 (intern/jobs/driver_e1.cmd -> intern/E1/run_e1.sh; log intern/logs/driver_e1.log): runs the whole E1 chain
- job main_qwen: Qwen3-32B, intern/E1/runs/main_qwen (log intern/logs/main_qwen.log), server :8100 GPUs 4,5 (tmux dgi_qwen)
- job main_gpt: gpt-oss-20b, intern/E1/runs/main_gpt (log intern/logs/main_gpt.log), servers :8200 GPU 6, :8201 GPU 7 (tmux dgi_gpt6, dgi_gpt7)
- After main_gpt finishes, the driver turns GPUs 6,7 into a second Qwen server :8101 (tmux dgi_qwen2) and restarts main_qwen on both.

## Done so far
- main_gpt FINISHED 18:35 (319 valid); results intern/E1/results/gpt_only.md.
- Idea loop 1 started early (while Qwen runs): round 1 proposal intern/ideas/loop1_round1.md ("echo transplant"), judge running.

## Next action
1. Every ~10 min: check intern/STOP; `tail -n 2 intern/logs/main_*.log`; `grep -c ERROR intern/logs/main_*.log`; GPU memory.
2. While E1 runs: interim analysis at ~50 valid per model (exploratory label), update REPORT.md, push every <=3 h.
3. When intern/E1/DONE exists: read intern/E1/results/main_table.md, write the E1 results section + 5 sentences in REPORT.md, then the idea loop (section 6 of the brief) for E2.
4. If the driver is dead and E1/DONE is missing: `bash intern/job.sh start driver_e1` (it is idempotent).
