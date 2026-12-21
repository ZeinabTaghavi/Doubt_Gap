# STATE (always current; read this first)

Updated: 2026-12-21 19:15 CET

## Current experiment
E1 = Step 3 main run (PREREG: intern/E1/PREREG.md, committed before main data). Stage: main runs in progress.

## Jobs (all detached; check with `tmux ls`, `cat intern/jobs/*.pid`, `tail intern/logs/<job>.log`)
- tmux dgi_watchdog: intern/watchdog.sh (15-min checks; restarts dead jobs/servers once; log intern/logs/watchdog.log)
- job driver_e1 (intern/jobs/driver_e1.cmd -> intern/E1/run_e1.sh; log intern/logs/driver_e1.log): runs the whole E1 chain
- job main_qwen: Qwen3-32B, intern/E1/runs/main_qwen (log intern/logs/main_qwen.log), server :8100 GPUs 4,5 (tmux dgi_qwen)
- second Qwen server :8101 on GPUs 6,7 (tmux dgi_qwen2) since 18:56; main_qwen uses both (case-parallel 80). gpt-oss servers stopped.
- main_gpt FINISHED (gpt-oss servers stopped).

## Done so far
- main_gpt FINISHED 18:35 (319 valid); results intern/E1/results/gpt_only.md.
- Idea loop 1 ended: rounds scored 4, 5, 4, 4 (none >= 6). Loop 2 (new direction: anatomy of the handoff jump) round 1 scored 5; generator revising (round 2). Files: intern/ideas/loop*_round*.md.

## Next action
1. Every ~10 min: check intern/STOP; `tail -n 2 intern/logs/main_*.log`; `grep -c ERROR intern/logs/main_*.log`; GPU memory.
2. While E1 runs: interim analysis at ~50 valid per model (exploratory label), update REPORT.md, push every <=3 h.
3. When intern/E1/DONE exists: read intern/E1/results/main_table.md, write the E1 results section + 5 sentences in REPORT.md, then the idea loop (section 6 of the brief) for E2.
4. If the driver is dead and E1/DONE is missing: `bash intern/job.sh start driver_e1` (it is idempotent).
