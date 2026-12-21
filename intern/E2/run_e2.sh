#!/bin/bash
# E2 driver: pricing the handoff label, start to finish, without the agent session.
#   0. wait for E1 to finish (intern/E1/DONE); Qwen census of the E1 notes (descriptive)
#   1. servers: Qwen3-32B on GPUs 4,5 (:8100); gpt-oss-20b on GPU 6 (:8200) and GPU 7 (:8201)
#   2. E2 runs, both models in parallel (Qwen: first 200 valid E1 cases; gpt-oss: all valid E1 cases)
#   3. when gpt-oss is done: GPUs 6,7 become a second Qwen server (:8101); the Qwen job resumes on both
#   4. analysis -> intern/E2/results/e2_table.md (+ json); commit and push
#   5. stop all servers (free GPUs 4-7); touch intern/E2/DONE
# Idempotent: rerunning it skips what is done (jobs resume from their cache and skip finished case ids).
R=/home/iataghav/Doubt_Gap; I=$R/intern; E=$I/E2; E1=$I/E1
cd $I
source $R/scripts/env.sh
log() { echo "$(date '+%F %H:%M') [E2 driver] $*" >> $I/LOG.md; echo "$(date '+%F %T') $*"; }
finished() { grep -q "^FINISHED" $I/logs/$1.log 2>/dev/null || [ -f $I/jobs/$1.done ]; }
up() { curl -s -m 10 localhost:$1/v1/models > /dev/null; }
start_server() {  # name port command...
  local name=$1 port=$2; shift 2
  echo "$port $*" > $I/jobs/server_$name.on
  up $port && return 0
  tmux kill-session -t dgi_$name 2>/dev/null
  tmux new-session -d -s dgi_$name "cd $R && nohup $* >> intern/logs/serve_$name.log 2>&1"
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
mkjob() {  # name model e1run ncases case-parallel concurrency
  echo "cd $R && source scripts/env.sh && source $E/ports.sh && exec python intern/E2/e2.py --model $2 --e1-run $3 --cases step3/data/main.json --out $E/runs/$1 --n-cases $4 --case-parallel $5 --concurrency $6" > $I/jobs/$1.cmd
}
ensure_job() { finished $1 || bash $I/job.sh alive $1 || { bash $I/job.sh start $1; log "started job $1"; }; }
waitjob() {  # name
  while ! finished $1; do
    sleep 300
    [ -f $I/STOP ] && { log "STOP file found; driver exits"; exit 0; }
    bash $I/job.sh alive $1 || { sleep 960; bash $I/job.sh alive $1 || finished $1 || { log "$1 dead after the watchdog window; restarting"; bash $I/job.sh start $1; }; }
  done
}

log "driver started; waiting for E1 to finish"
while [ ! -f $E1/DONE ]; do sleep 300; [ -f $I/STOP ] && { log "STOP file found; driver exits"; exit 0; }; done
# ------------------------------------------------------------------ 0. census of the Qwen notes (descriptive)
[ -f $E/results/census_qwen.md ] || python $E/census.py $E1/runs/main_qwen --out $E/results/census_qwen.md > $I/logs/census_qwen.log 2>&1
# ------------------------------------------------------------------ 1-2. servers and runs
start_server qwen 8100 bash step3/scripts/serve_qwen.sh 4,5 8100
if ! finished e2_gpt; then
  echo 'export DG_PORTS="qwen3-32b=8100;gpt-oss-20b=8200,8201"' > $E/ports.sh
  start_server gpt6 8200 bash intern/serve_gptoss.sh 6 8200
  start_server gpt7 8201 bash intern/serve_gptoss.sh 7 8201
  wait_up 8200; wait_up 8201
  mkjob e2_gpt gpt-oss-20b $E1/runs/main_gpt 0 120 1000
  ensure_job e2_gpt
fi
wait_up 8100
[ -f $I/jobs/e2_qwen.cmd ] || mkjob e2_qwen qwen3-32b $E1/runs/main_qwen 200 40 256
ensure_job e2_qwen
waitjob e2_gpt
log "gpt-oss E2 run finished: $(grep '^FINISHED' $I/logs/e2_gpt.log | tail -n 1)"
# ------------------------------------------------------------------ 3. GPUs 6,7 -> second Qwen server
if ! finished e2_qwen; then
  if ! up 8101; then
    stop_server gpt6 8200; stop_server gpt7 8201; sleep 60
    start_server qwen2 8101 bash step3/scripts/serve_qwen.sh 6,7 8101
    wait_up 8101
  fi
  if up 8101 && ! grep -q 8101 $E/ports.sh; then
    echo 'export DG_PORTS="qwen3-32b=8100,8101;gpt-oss-20b=8200,8201"' > $E/ports.sh
    mkjob e2_qwen qwen3-32b $E1/runs/main_qwen 200 80 512
    bash $I/job.sh stop e2_qwen; sleep 10; bash $I/job.sh start e2_qwen
    log "e2_qwen restarted on two Qwen servers (8100, 8101); it resumes from its cache"
  fi
else
  stop_server gpt6 8200; stop_server gpt7 8201
fi
waitjob e2_qwen
log "Qwen E2 run finished: $(grep '^FINISHED' $I/logs/e2_qwen.log | tail -n 1)"
# ------------------------------------------------------------------ 4. analysis
cd $R
python $E/analyze_e2.py --run qwen3-32b=$E/runs/e2_qwen --run gpt-oss-20b=$E/runs/e2_gpt \
  --e1 qwen3-32b=$E1/runs/main_qwen --e1 gpt-oss-20b=$E1/runs/main_gpt \
  --out $E/results/e2_table.md --json $E/results/e2.json > $I/logs/analyze_e2.log 2>&1
log "E2 analysis written: intern/E2/results/e2_table.md"
git add intern/E2/results intern/LOG.md && git commit -q -m "E2: results table (written by run_e2.sh)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin main && log "pushed E2 results"
# ------------------------------------------------------------------ 5. free the GPUs
cd $I
stop_server qwen 8100; stop_server qwen2 8101; stop_server gpt6 8200; stop_server gpt7 8201
touch $E/DONE $I/jobs/driver_e2.done
log "E2 driver done; GPUs 4-7 free"
