2026-12-21 16:41 session 1 start; no intern files: first session. Started servers: qwen3-32b GPUs 4,5 :8100 (tmux dgi_qwen); gpt-oss-20b GPU 6 :8200 (dgi_gpt6), GPU 7 :8201 (dgi_gpt7)
2026-12-21 16:42 wrote intern/E1/PREREG.md (P1-P6 + outcome copied word for word from the Step 3 prompt), run_e1.sh, watchdog.sh, job.sh, STATE.md, REPORT.md; analyze.py: bootstrap interval for Bayes-warranted switching, E-D inflation contrast
2026-12-21 16:43 [E1 driver] driver started
2026-12-21 16:43 [E1 driver] started job main_gpt
2026-12-21 16:43 [E1 driver] started job main_qwen
2026-12-21 17:12 gpt-oss servers restarted with max-num-seqs 512 (was 128; KV cache was 12% used, 229 requests queued); main_gpt widened to case-parallel 250 / concurrency 1000 and restarted (resumes from cache). Serving capacity only; model and sampling unchanged.
2026-12-21 17:59 main_gpt restarted with case-parallel 120 (was 250) to limit in-flight overshoot past 200 valid (111 valid done); cases still start in fixed candidate order, resumed from cache
2026-12-21 18:52 gpt-oss E1 part analysed (319 valid): P3 holds, P1 P2 P4 P5 P6 fail; idea loop 1 round 1 proposal saved, judge started
