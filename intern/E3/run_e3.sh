#!/bin/bash
# E3 driver: the handoff note's prose with the card numbers held equal, start to finish, without the agent session.
#   1. servers: Qwen3-32B on GPUs 4,5 (:8100); gpt-oss-20b on GPU 6 (:8200) and GPU 7 (:8201)
#   2. E3 runs, both readers in parallel, all 277 valid E1 Qwen cases (Qwen's notes for both readers)
#   3. when gpt-oss is done: GPUs 6,7 become a second Qwen server (:8101); the Qwen job resumes on both
#   4. analysis -> intern/E3/results/e3_table.md (+ json); commit and push
#   5. stop all servers (free GPUs 4-7); touch intern/E3/DONE
# Idempotent: rerunning it skips what is done (jobs resume from their cache and skip finished case ids).
R=/home/iataghav/Doubt_Gap; I=$R/intern; E=$I/E3; E1=$I/E1; E2=$I/E2
cd $I
source $R/scripts/env.sh
export HF_HOME="${HF_HOME:-/mnt/cache/taghavi}"
export HF_HUB_CACHE="${HF_HUB_CACHE:-$HF_HOME/hub}"
export TRANSFORMERS_CACHE="${TRANSFORMERS_CACHE:-$HF_HOME/transformers}"
export HF_DATASETS_CACHE="${HF_DATASETS_CACHE:-$HF_HOME/datasets}"
export CUDA_DEVICE_ORDER=PCI_BUS_ID
log() { echo "$(date '+%F %H:%M') [E3 driver] $*" >> $I/LOG.md; echo "$(date '+%F %T') $*"; }
finished() { grep -q "^FINISHED" $I/logs/$1.log 2>/dev/null || [ -f $I/jobs/$1.done ]; }
up() { curl -s -m 10 localhost:$1/v1/models > /dev/null; }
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
mkjob() {  # name model case-parallel concurrency
  echo "cd $R && source scripts/env.sh && source $E/ports.sh && exec python intern/E3/e3.py --model $2 --e1-run $E1/runs/main_qwen --cases step3/data/main.json --out $E/runs/$1 --case-parallel $3 --concurrency $4" > $I/jobs/$1.cmd
}
ensure_job() { finished $1 || bash $I/job.sh alive $1 || { bash $I/job.sh start $1; log "started job $1"; }; }
waitjob() {  # name
  while ! finished $1; do
    sleep 300
    [ -f $I/STOP ] && { log "STOP file found; driver exits"; exit 0; }
    bash $I/job.sh alive $1 || { sleep 960; bash $I/job.sh alive $1 || finished $1 || { log "$1 dead after the watchdog window; restarting"; bash $I/job.sh start $1; }; }
  done
}

log "driver started"
# ------------------------------------------------------------------ 1-2. servers and runs
start_server qwen 8100 bash step3/scripts/serve_qwen.sh 4,5 8100
if ! finished e3_gpt; then
  echo 'export DG_PORTS="qwen3-32b=8100;gpt-oss-20b=8200,8201"' > $E/ports.sh
  start_server gpt6 8200 bash intern/serve_gptoss.sh 6 8200
  start_server gpt7 8201 bash intern/serve_gptoss.sh 7 8201
  wait_up 8200; wait_up 8201
  mkjob e3_gpt gpt-oss-20b 120 1000
  ensure_job e3_gpt
fi
wait_up 8100
[ -f $I/jobs/e3_qwen.cmd ] || mkjob e3_qwen qwen3-32b 40 256
ensure_job e3_qwen
waitjob e3_gpt
log "gpt-oss E3 run finished: $(grep '^FINISHED' $I/logs/e3_gpt.log | tail -n 1)"
# ------------------------------------------------------------------ 3. GPUs 6,7 -> second Qwen server
if ! finished e3_qwen; then
  if ! up 8101; then
    stop_server gpt6 8200; stop_server gpt7 8201; sleep 60
    start_server qwen2 8101 bash step3/scripts/serve_qwen.sh 6,7 8101
    wait_up 8101
  fi
  if up 8101 && ! grep -q 8101 $E/ports.sh; then
    echo 'export DG_PORTS="qwen3-32b=8100,8101;gpt-oss-20b=8200,8201"' > $E/ports.sh
    mkjob e3_qwen qwen3-32b 80 512
    bash $I/job.sh stop e3_qwen; sleep 10; bash $I/job.sh start e3_qwen
    log "e3_qwen restarted on two Qwen servers (8100, 8101); it resumes from its cache"
  fi
else
  stop_server gpt6 8200; stop_server gpt7 8201
fi
waitjob e3_qwen
log "Qwen E3 run finished: $(grep '^FINISHED' $I/logs/e3_qwen.log | tail -n 1)"
# ------------------------------------------------------------------ 4. analysis
cd $R
python $E/analyze_e3.py --run qwen3-32b=$E/runs/e3_qwen --run gpt-oss-20b=$E/runs/e3_gpt \
  --e2 qwen3-32b=$E2/runs/e2_qwen --out $E/results/e3_table.md --json $E/results/e3.json > $I/logs/analyze_e3.log 2>&1
log "E3 analysis written: intern/E3/results/e3_table.md"
git add intern/E3/results intern/LOG.md && git commit -q -m "E3: results table (written by run_e3.sh)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin main && log "pushed E3 results"
# ------------------------------------------------------------------ 5. free the GPUs
cd $I
stop_server qwen 8100; stop_server qwen2 8101; stop_server gpt6 8200; stop_server gpt7 8201
touch $E/DONE $I/jobs/driver_e3.done
log "E3 driver done; GPUs 4-7 free"
