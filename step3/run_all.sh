#!/bin/bash
# Step 3 driver. Runs without the agent's session (start: tmux + nohup, see REPORT.md):
#   1. main runs, both models in parallel: conditions A-F + I (fresh), 200 valid cases each;
#      when gpt-oss is done (and its G/H pass), GPUs 6,7 become a second Qwen server
#   2. analysis + draft Table 1 (results/main.md), commit and push
#   3. if time remains: secondary pass G/H (terse compaction drop/carry) on the same cases; analysis again; push
#   4. at the 36-hour limit: stop every job, run the analysis on what exists, free GPUs 4-7
# Every job is resumable (finished case ids are skipped; generations are cached).
cd /home/iataghav/Doubt_Gap/step3
source ../scripts/env.sh
source scripts/ports.sh
DEADLINE=$(date -d '2026-12-20 10:27' +%s)          # 36 h after the start (18 Dec 2026 22:27 CET)
STOP_JOBS=$((DEADLINE - 3600))                       # stop jobs 1 h before the limit, to analyse and report
GH_LATEST_START=$((DEADLINE - 9 * 3600))             # start G/H only with at least 9 h left
log() { echo "$(date '+%F %T') $*" | tee -a logs/run_all.log; }

mkjob() {  # name model out conds extra-args
  local n=$1 model=$2 out=$3 conds=$4; shift 4
  local cp=40 cc=256
  [ "$model" = "gpt-oss-20b" ] && cp=80 && cc=400
  echo "cd /home/iataghav/Doubt_Gap/step3 && source ../scripts/env.sh && source scripts/ports.sh && exec python dg3/pipeline.py --model $model --cases data/main.json --out $out --conds $conds --n-valid 200 --case-parallel $cp --concurrency $cc $*" > jobs/$n.cmd
}

finished() { grep -q FINISHED logs/$1.log 2>/dev/null || [ -f jobs/$1.done ]; }

wait_jobs() {  # wait until all named jobs are finished or the stop time is reached
  while true; do
    local all=1
    for n in "$@"; do finished $n || all=0; done
    [ $all = 1 ] && return 0
    if [ $(date +%s) -ge $STOP_JOBS ]; then
      log "stop time reached; stopping: $*"
      for n in "$@"; do finished $n || { bash scripts/job.sh stop $n; touch jobs/$n.done; }; done
      return 1
    fi
    sleep 300
  done
}

analyse() {  # tag
  local args="--run qwen3-32b=runs/main_qwen --run gpt-oss-20b=runs/main_gpt"
  [ -f runs/gh_qwen/cases.jsonl ] && args="$args --extra qwen3-32b=runs/gh_qwen"
  [ -f runs/gh_gpt/cases.jsonl ] && args="$args --extra gpt-oss-20b=runs/gh_gpt"
  python scripts/analyze.py $args --out results/main.md --json results/main.json > logs/analyze_$1.log 2>&1
  log "analysis ($1) written to results/main.md"
  cd /home/iataghav/Doubt_Gap && git add step3/results/main.md step3/results/main.json step3/logs/run_all.log \
    && git commit -q -m "Step 3: main results ($1), written by run_all.sh" && git push -q origin main \
    && log "pushed ($1)"; cd step3
}

log "run_all.sh started"
# ---------------------------------------------------------------- 1. main runs (both models in parallel)
mkjob main_qwen qwen3-32b runs/main_qwen A,B,C,D,E,F
mkjob main_gpt gpt-oss-20b runs/main_gpt A,B,C,D,E,F
for n in main_qwen main_gpt; do finished $n || bash scripts/job.sh alive $n || bash scripts/job.sh start $n; done
log "main runs started (or already running/finished)"
wait_jobs main_gpt
log "gpt-oss main run finished"
# gpt-oss secondary pass (G/H) while its servers are up
if [ $(date +%s) -lt $GH_LATEST_START ]; then
  mkjob gh_gpt gpt-oss-20b runs/gh_gpt G,H --no-fresh --cache runs/main_gpt/gen_cache.jsonl
  finished gh_gpt || bash scripts/job.sh alive gh_gpt || bash scripts/job.sh start gh_gpt
  log "gpt-oss G/H pass started"
  wait_jobs gh_gpt
fi
# ---------------------------------------------------------------- 2. GPUs 6,7 -> second Qwen server
if ! finished main_qwen && [ $(date +%s) -lt $STOP_JOBS ]; then
  log "switching GPUs 6,7 from gpt-oss to a second Qwen3-32B server (port 8101)"
  rm -f jobs/server_gpt6.on jobs/server_gpt7.on
  tmux kill-session -t dg3_gpt6 2>/dev/null; tmux kill-session -t dg3_gpt7 2>/dev/null; sleep 60
  tmux new-session -d -s dg3_qwen2 "nohup bash scripts/serve_qwen.sh 6,7 8101 >> logs/serve_qwen2.log 2>&1"
  for k in $(seq 1 60); do curl -s -m 10 localhost:8101/v1/models > /dev/null && break; sleep 30; done
  if curl -s -m 10 localhost:8101/v1/models > /dev/null; then
    echo "8101 bash scripts/serve_qwen.sh 6,7 8101" > jobs/server_qwen2.on
    echo 'export DG_PORTS="qwen3-32b=8100,8101;gpt-oss-20b=8200,8201"' > scripts/ports.sh
    sed -i 's/--case-parallel 40 --concurrency 256/--case-parallel 80 --concurrency 512/' jobs/main_qwen.cmd
    bash scripts/job.sh stop main_qwen; sleep 5; bash scripts/job.sh start main_qwen
    log "second Qwen server up; main_qwen restarted on ports 8100,8101 (resumes from its cache)"
  else
    log "second Qwen server did not come up; main_qwen continues on port 8100"
  fi
fi
wait_jobs main_qwen
log "Qwen main run finished"
analyse main
# ---------------------------------------------------------------- 3. Qwen secondary pass (G/H)
if [ $(date +%s) -lt $GH_LATEST_START ]; then
  cp=40; cc=256; grep -q 8101 scripts/ports.sh && cp=80 && cc=512
  mkjob gh_qwen qwen3-32b runs/gh_qwen G,H --no-fresh --cache runs/main_qwen/gen_cache.jsonl
  sed -i "s/--case-parallel 40 --concurrency 256/--case-parallel $cp --concurrency $cc/" jobs/gh_qwen.cmd
  finished gh_qwen || bash scripts/job.sh alive gh_qwen || bash scripts/job.sh start gh_qwen
  log "Qwen G/H pass started"
  wait_jobs gh_qwen
  analyse gh
else
  log "not enough time left for the Qwen G/H pass; skipped"
fi
# ---------------------------------------------------------------- 4. the limit
while [ $(date +%s) -lt $DEADLINE ] && [ ! -f jobs/release_gpus_now ]; do sleep 300; done
log "36-hour limit (or release requested): stopping servers and the watchdog"
for n in $(ls jobs/*.cmd 2>/dev/null | xargs -n1 basename | sed 's/.cmd$//'); do
  bash scripts/job.sh alive $n && { bash scripts/job.sh stop $n; touch jobs/$n.done; }
done
rm -f jobs/server_*.on
tmux kill-session -t dg3_watchdog 2>/dev/null
tmux kill-session -t dg3_qwen 2>/dev/null; tmux kill-session -t dg3_qwen2 2>/dev/null; tmux kill-session -t dg3_gpt6 2>/dev/null; tmux kill-session -t dg3_gpt7 2>/dev/null
analyse final
log "run_all.sh done; GPUs 4-7 released"
