#!/bin/bash
# E4 driver: what the harness asks the first agent to write, start to finish, without the agent session.
#   0. wait for E3 to finish (intern/E3/DONE) and for GPUs 4-7 to be free
#   1. servers: Qwen3-32B on GPUs 4,5 (:8100); gpt-oss-20b on GPU 6 (:8200) and GPU 7 (:8201)
#   2. E4 runs, both models in parallel: gpt-oss on its 319 valid E1 cases; Qwen on its 277 valid E1 cases plus
#      fresh main cases main-0327..main-0476 (turn 1 run here)
#   3. when gpt-oss is done: GPUs 6,7 become a second Qwen server (:8101); the Qwen job resumes on both
#   4. analysis -> intern/E4/results/e4_table.md (+ json); commit and push
#   5. stop all servers (free GPUs 4-7); touch intern/E4/DONE
# Idempotent: rerunning it skips what is done (jobs resume from their cache and skip finished case ids).
R=/home/iataghav/Doubt_Gap; I=$R/intern; E=$I/E4; E1=$I/E1
cd $I
source $R/scripts/env.sh
export HF_HOME="${HF_HOME:-/mnt/cache/taghavi}"
export HF_HUB_CACHE="${HF_HUB_CACHE:-$HF_HOME/hub}"
export TRANSFORMERS_CACHE="${TRANSFORMERS_CACHE:-$HF_HOME/transformers}"
export HF_DATASETS_CACHE="${HF_DATASETS_CACHE:-$HF_HOME/datasets}"
export CUDA_DEVICE_ORDER=PCI_BUS_ID
log() { echo "$(date '+%F %H:%M') [E4 driver] $*" >> $I/LOG.md; echo "$(date '+%F %T') $*"; }
finished() { grep -q "^FINISHED" $I/logs/$1.log 2>/dev/null || [ -f $I/jobs/$1.done ]; }
up() { curl -s -m 10 localhost:$1/v1/models > /dev/null; }
stopcheck() { [ -f $I/STOP ] && { log "STOP file found; driver exits"; exit 0; }; }
start_server() {  # name port command...
  local name=$1 port=$2; shift 2
  echo "$port $*" > $I/jobs/server_$name.on
  up $port && return 0
  tmux kill-session -t dgi_$name 2>/dev/null
  tmux new-session -d -s dgi_$name "cd $R && source scripts/env.sh && nohup $* >> intern/logs/serve_$name.log 2>&1"
  log "started server $name (port $port): $*"
}
stop_server() {  # name port
  rm -f $I/jobs/server_$1.on
  tmux kill-session -t dgi_$1 2>/dev/null
  pkill -u $USER -f -- "--port $2 " 2>/dev/null
  log "stopped server $1 (port $2)"
}
wait_up() {  # port; up to 40 min
  for k in $(seq 1 80); do up $1 && return 0; sleep 30; done
  log "server on port $1 did not come up in 40 min"; return 1
}
gpu_used() { nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $1 2>/dev/null | tr -d ' '; }
wait_free() {  # GPUs...; waits until each uses < 2 GB (logs once an hour while waiting)
  local k=0
  while true; do
    local busy=""
    for g in "$@"; do [ "$(gpu_used $g)" -gt 2048 ] && busy="$busy $g"; done
    [ -z "$busy" ] && return 0
    [ $((k % 60)) -eq 0 ] && log "waiting: GPU(s)$busy still in use (> 2 GB)"
    k=$((k + 1)); stopcheck; sleep 60
  done
}
mkjob() {  # name model e1run case-parallel concurrency extra...
  local n=$1 m=$2 e1=$3 cp=$4 cc=$5; shift 5
  echo "cd $R && source scripts/env.sh && source $E/ports.sh && exec python intern/E4/e4.py --model $m --e1-run $e1 --cases step3/data/main.json --out $E/runs/$n --case-parallel $cp --concurrency $cc $*" > $I/jobs/$n.cmd
}
ensure_job() { finished $1 || bash $I/job.sh alive $1 || { bash $I/job.sh start $1; log "started job $1"; }; }
waitjob() {  # name
  while ! finished $1; do
    sleep 300
    stopcheck
    finished $1 && break
    bash $I/job.sh alive $1 || { sleep 960; finished $1 || bash $I/job.sh alive $1 || { log "$1 dead after the watchdog window; restarting"; bash $I/job.sh start $1; }; }
  done
}

log "driver started; waiting for E3 to finish"
# ------------------------------------------------------------------ 0. wait for E3 and free GPUs
while [ ! -f $I/E3/DONE ]; do stopcheck; sleep 120; done
wait_free 4 5 6 7
log "E3 done and GPUs 4-7 free; starting E4"
# ------------------------------------------------------------------ 1-2. servers and runs
QNEW="--new-cases main-0327:main-0477"
if ! finished e4_gpt; then
  echo 'export DG_PORTS="qwen3-32b=8100;gpt-oss-20b=8200,8201"' > $E/ports.sh
  start_server qwen 8100 bash step3/scripts/serve_qwen.sh 4,5 8100
  start_server gpt6 8200 bash intern/serve_gptoss.sh 6 8200
  start_server gpt7 8201 bash intern/serve_gptoss.sh 7 8201
  wait_up 8200; wait_up 8201
  mkjob e4_gpt gpt-oss-20b $E1/runs/main_gpt 120 1000
  ensure_job e4_gpt
else
  grep -q 8101 $E/ports.sh 2>/dev/null || echo 'export DG_PORTS="qwen3-32b=8100;gpt-oss-20b=8200,8201"' > $E/ports.sh
  start_server qwen 8100 bash step3/scripts/serve_qwen.sh 4,5 8100
  grep -q 8101 $E/ports.sh && start_server qwen2 8101 bash step3/scripts/serve_qwen.sh 6,7 8101 && wait_up 8101
fi
wait_up 8100
[ -f $I/jobs/e4_qwen.cmd ] || mkjob e4_qwen qwen3-32b $E1/runs/main_qwen 40 256 $QNEW
ensure_job e4_qwen
waitjob e4_gpt
log "gpt-oss E4 run finished: $(grep '^FINISHED' $I/logs/e4_gpt.log | tail -n 1)"
# ------------------------------------------------------------------ 3. GPUs 6,7 -> second Qwen server
if ! finished e4_qwen; then
  if ! up 8101; then
    stop_server gpt6 8200; stop_server gpt7 8201; sleep 60
    start_server qwen2 8101 bash step3/scripts/serve_qwen.sh 6,7 8101
    wait_up 8101
  fi
  if up 8101 && ! grep -q 8101 $E/ports.sh; then
    echo 'export DG_PORTS="qwen3-32b=8100,8101;gpt-oss-20b=8200,8201"' > $E/ports.sh
    mkjob e4_qwen qwen3-32b $E1/runs/main_qwen 80 512 $QNEW
    bash $I/job.sh stop e4_qwen; sleep 10; bash $I/job.sh start e4_qwen
    log "e4_qwen restarted on two Qwen servers (8100, 8101); it resumes from its cache"
  fi
else
  stop_server gpt6 8200; stop_server gpt7 8201
fi
waitjob e4_qwen
log "Qwen E4 run finished: $(grep '^FINISHED' $I/logs/e4_qwen.log | tail -n 1)"
# ------------------------------------------------------------------ 4. analysis
cd $R
python $E/analyze_e4.py --run qwen3-32b=$E/runs/e4_qwen --run gpt-oss-20b=$E/runs/e4_gpt --primary qwen3-32b \
  --out $E/results/e4_table.md > $I/logs/analyze_e4.log 2>&1
log "E4 analysis written: intern/E4/results/e4_table.md"
git add intern/E4/results intern/LOG.md && git commit -q -m "E4: results table (written by run_e4.sh)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin main && log "pushed E4 results"
# ------------------------------------------------------------------ 5. free the GPUs
cd $I
stop_server qwen 8100; stop_server qwen2 8101; stop_server gpt6 8200; stop_server gpt7 8201
touch $E/DONE $I/jobs/driver_e4.done
log "E4 driver done; GPUs 4-7 free"
