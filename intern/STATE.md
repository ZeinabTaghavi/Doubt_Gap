# STATE (always current; read this first)

Updated: 2026-12-21 19:55 CET

## Current experiment
E1 = Step 3 main run (PREREG: intern/E1/PREREG.md, committed before main data). Stage: main runs in progress.

## Jobs (all detached; check with `tmux ls`, `cat intern/jobs/*.pid`, `tail intern/logs/<job>.log`)
- tmux dgi_watchdog: intern/watchdog.sh (15-min checks; restarts dead jobs/servers once; log intern/logs/watchdog.log)
- job driver_e1 (intern/jobs/driver_e1.cmd -> intern/E1/run_e1.sh; log intern/logs/driver_e1.log): runs the whole E1 chain
- job main_qwen: Qwen3-32B, intern/E1/runs/main_qwen (log intern/logs/main_qwen.log), server :8100 GPUs 4,5 (tmux dgi_qwen)
- second Qwen server :8101 on GPUs 6,7 (tmux dgi_qwen2) since 18:56; main_qwen uses both (case-parallel 80). gpt-oss servers stopped.
- Qwen ETA (19:30 measurement: 87 calls/min, ~371 calls per case): about 15-18 h, i.e. 22 Dec ~10:00-13:00.
- main_gpt FINISHED (gpt-oss servers stopped).
- job driver_e2 (intern/jobs/driver_e2.cmd -> intern/E2/run_e2.sh; log intern/logs/driver_e2.log): waits for intern/E1/DONE, then runs all of E2 (census, servers, e2_gpt + e2_qwen, analysis, push, frees GPUs, touches intern/E2/DONE).
- E2 smoke test (2 pilot cases, Qwen, on the E1 servers): intern/E2/runs/smoke_qwen, log intern/logs/e2_smoke_qwen.log (plain nohup, short).

## Done so far
- main_gpt FINISHED 18:35 (319 valid); results intern/E1/results/gpt_only.md.
- Idea loop 1 ended: 4, 5, 4, 4 (none >= 6). Loop 2 (handoff label): rounds 5, 5, 6; round 4 being judged. Best so far: loop 2 round 3 (6/10). Files: intern/ideas/loop*_round*.md.

## Next action
1. Every ~10 min: check intern/STOP; `tail -n 2 intern/logs/main_qwen.log`; `grep -c ERROR intern/logs/main_qwen.log`; GPU memory.
2. E2 smoke test: when intern/logs/e2_smoke_qwen.log shows FINISHED, inspect intern/E2/runs/smoke_qwen/cases.jsonl (beliefs parsed, decisions parsed, 3 turns) and run `python intern/E2/analyze_e2.py --run qwen3-32b=intern/E2/runs/smoke_qwen --out /tmp/x.md` to check the analysis runs. Fix any bug before E1 ends (log the fix in E2/PREREG.md under a "Changes before main data" heading).
3. While E1 runs: interim Qwen E1 analysis at ~50 valid (exploratory label), update REPORT.md, push every <=3 h.
4. When intern/E1/DONE exists: read intern/E1/results/main_table.md; write the E1 results + main table + 5 sentences + case story in REPORT.md. The E2 driver then starts by itself (check intern/logs/driver_e2.log and e2_*.log).
5. If driver_e1 is dead and E1/DONE is missing: `bash intern/job.sh start driver_e1`. Same for driver_e2 (both idempotent).
6. When intern/E2/DONE exists: analyse E2 (results/e2_table.md), update REPORT, idea loop 3 for E3.
