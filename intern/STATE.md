# STATE (always current; read this first)

Updated: 2026-12-23 22:55 CET

## Current experiment
E3 (idea loop 3 round 4, chosen): the handoff note's prose with the card numbers held equal. Stage: pre-data checks and
smoke test; PREREG drafted (intern/E3/PREREG.md, grammar-check line still to fill). Not yet committed as PREREG.

## Jobs (all detached; check with `tmux ls`, `cat intern/jobs/*.pid`, `tail intern/logs/<job>.log`)
- tmux dgi_qwen: Qwen3-32B server, GPUs 4,5, port 8100 (log intern/logs/serve_qwen.log)
- tmux dgi_gpt6 / dgi_gpt7: gpt-oss-20b servers, GPU 6 port 8200, GPU 7 port 8201
- smoke test (nohup, not tmux): intern/E3/runs/smoke_qwen (log intern/logs/e3_smoke_qwen.log); smoke_gpt done
- tmux dgi_watchdog: intern/watchdog.sh

## Done so far
- E1 (STOP) and E2 done and written up in REPORT.md (b868066). Idea loop 3 done (6, 6, 5, 6; round 4 chosen).
- E3 code: edits.py (frozen rule; held-out agreement 0.927), e3.py, analyze_e3.py, run_e3.sh. Validation files in intern/E3/validation/.

## Next action
1. When intern/E3/validation/grammar2_grades.json exists: score it with grammar2_key.json (edited cells' not-ok rate must be <= 10%); fill the grammar line in PREREG.
2. When the Qwen smoke test finishes: run analyze_e3.py on smoke runs to check it runs.
3. Commit + push PREREG and code; then start the driver: `echo "exec bash /home/iataghav/Doubt_Gap/intern/E3/run_e3.sh" > intern/jobs/driver_e3.cmd; bash intern/job.sh start driver_e3` (servers already up; the driver reuses them).
4. Then idea loop 4 for E4 while E3 runs; pre-register E4 and queue its driver (wait on intern/E3/DONE).
