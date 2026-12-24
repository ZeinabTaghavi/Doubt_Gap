# Raw per-case outputs (archived when the project was parked, 2026-12-25)

The run folders (`runs/`) are ignored by git. This folder holds xz-compressed tar archives of the per-case
outputs (`cases.jsonl` and `config.json` of every run; for Step 1, the per-stage jsonl files of runs/main_L2),
with SHA-256 checksums in [SHA256SUMS](SHA256SUMS). They were scanned for tokens, keys and personal data before
committing (no hit). Extract with `tar -xJf <archive>` from the repository root; paths are repository-relative.

| archive | size | contents |
|---|---|---|
| E1_cases.tar.xz | 11M | intern/E1/runs/main_gpt intern/E1/runs/main_qwen  |
| E2_cases.tar.xz | 2.6M | intern/E2/runs/e2_gpt intern/E2/runs/e2_qwen intern/E2/runs/smoke_qwen  |
| E3_cases.tar.xz | 3.5M | intern/E3/runs/e3_gpt intern/E3/runs/e3_qwen intern/E3/runs/smoke_gpt intern/E3/runs/smoke_qwen  |
| E4_cases.tar.xz | 5.9M | intern/E4/runs/e4_gpt intern/E4/runs/e4_qwen intern/E4/runs/smoke_qwen intern/E4/runs/smoke_qwen_new  |
| E5_dev_cases.tar.xz | 76K | intern/E5/dev/dev2_gpt intern/E5/dev/dev2_qwen intern/E5/dev/dev_gpt intern/E5/dev/dev_qwen  |
| step1_main_L2.tar.xz | 33M | runs/main_L2/gpt-oss-20b runs/main_L2/qwen3-32b runs/main_L2/qwen3-32b_selfreport  |
| step2_cases.tar.xz | 5.7M | step2/runs/dev_premise_nothink step2/runs/main_qwen step2/runs/old_smoke_wordcard step2/runs/pilot_qwen step2/runs/smoke2_qwen  |
| step3_cases.tar.xz | 2.2M | step3/runs/pilot_gpt step3/runs/pilot_qwen3 step3/runs/retest1500_gpt step3/runs/retest1500_qwen3 step3/runs/retest_gpt step3/runs/retest_qwen3 step3/runs/smoke_gpt step3/runs/smoke_qwen3  |

## Not on GitHub (left on the server; back these up)

Everything else in the run folders: mainly `gen_cache.jsonl` (every generation, with the full reasoning;
needed to resume or re-analyse traces). Step 1 (runs/main_L2) has no cache and is archived in full. Sizes on the server at archiving time:

| path | size |
|---|---|
| /home/iataghav/Doubt_Gap/runs | 249M (whole folder) |
| /home/iataghav/Doubt_Gap/step2/runs | 422M (whole folder) |
| /home/iataghav/Doubt_Gap/step3/runs | 94M (whole folder) |
| /home/iataghav/Doubt_Gap/intern/E1/runs | 554M (whole folder) |
| /home/iataghav/Doubt_Gap/intern/E2/runs | 147M (whole folder) |
| /home/iataghav/Doubt_Gap/intern/E3/runs | 249M (whole folder) |
| /home/iataghav/Doubt_Gap/intern/E4/runs | 430M (whole folder) |
| /home/iataghav/Doubt_Gap/intern/E4/dev | 3.0M (whole folder) |
| /home/iataghav/Doubt_Gap/intern/E5/dev | 5.2M (whole folder) |
| /home/iataghav/Doubt_Gap/intern/E1/runs/main_gpt/gen_cache.jsonl | 202M |
| /home/iataghav/Doubt_Gap/intern/E1/runs/main_qwen/gen_cache.jsonl | 259M |
| /home/iataghav/Doubt_Gap/intern/E2/runs/e2_gpt/gen_cache.jsonl | 60M |
| /home/iataghav/Doubt_Gap/intern/E2/runs/e2_qwen/gen_cache.jsonl | 65M |
| /home/iataghav/Doubt_Gap/intern/E3/runs/e3_gpt/gen_cache.jsonl | 78M |
| /home/iataghav/Doubt_Gap/intern/E3/runs/e3_qwen/gen_cache.jsonl | 131M |
| /home/iataghav/Doubt_Gap/intern/E4/runs/e4_gpt/gen_cache.jsonl | 129M |
| /home/iataghav/Doubt_Gap/intern/E4/runs/e4_qwen/gen_cache.jsonl | 237M |
| /home/iataghav/Doubt_Gap/intern/E4/runs/smoke_qwen/gen_cache.jsonl | 1.3M |
| /home/iataghav/Doubt_Gap/intern/E4/runs/smoke_qwen_new/gen_cache.jsonl | 1.4M |
| /home/iataghav/Doubt_Gap/intern/E5/dev/dev_gpt/gen_cache.jsonl | 3.1M |
| /home/iataghav/Doubt_Gap/intern/E5/dev/dev_qwen/gen_cache.jsonl | 1.2M |
| /home/iataghav/Doubt_Gap/step2/runs/main_qwen/gen_cache.jsonl | 327M |
| /home/iataghav/Doubt_Gap/step2/runs/pilot_qwen/gen_cache.jsonl | 25M |
| /home/iataghav/Doubt_Gap/step2/runs/smoke2_qwen/gen_cache.jsonl | 1.7M |
| /home/iataghav/Doubt_Gap/step2/runs/val_qwen_think/gen_cache.jsonl | 1.3M |
| /home/iataghav/Doubt_Gap/step3/runs/pilot_gpt/gen_cache.jsonl | 13M |
| /home/iataghav/Doubt_Gap/step3/runs/pilot_qwen3/gen_cache.jsonl | 18M |
| /home/iataghav/Doubt_Gap/step3/runs/retest_gpt/gen_cache.jsonl | 19M |
| /home/iataghav/Doubt_Gap/step3/runs/retest_qwen3/gen_cache.jsonl | 23M |
| /home/iataghav/Doubt_Gap/step3/runs/smoke_gpt/gen_cache.jsonl | 1.2M |
| /home/iataghav/Doubt_Gap/step3/runs/smoke_qwen3/gen_cache.jsonl | 1.7M |
