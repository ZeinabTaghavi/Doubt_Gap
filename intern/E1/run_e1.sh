#!/bin/bash
# E1 driver: the Step 3 main run, start to finish, without the agent session.
#   1. servers: Qwen3-32B on GPUs 4,5 (:8100); gpt-oss-20b on GPU 6 (:8200) and GPU 7 (:8201)
#   2. main runs, both models in parallel: all conditions A-I, 200 valid main cases each
#   3. when gpt-oss is done: GPUs 6,7 become a second Qwen3-32B server (:8101); the Qwen job resumes on both
#   4. analysis -> intern/E1/results/main_table.md (+ json), one real case -> case_story.md; commit and push
#   5. stop all servers (free GPUs 4-7); touch intern/E1/DONE
# Idempotent: rerunning it skips what is done (jobs resume from their cache and skip finished case ids).
R=/home/iataghav/Doubt_Gap; I=$R/intern; E=$I/E1
cd $I
source $R/scripts/env.sh
log() { echo "$(date '+%F %H:%M') [E1 driver] $*" >> $I/LOG.md; echo "$(date '+%F %T') $*"; }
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
mkjob() {  # name model case-parallel concurrency
  echo "cd $R/step3 && source ../scripts/env.sh && source $E/ports.sh && exec python dg3/pipeline.py --model $2 --cases data/main.json --out $E/runs/$1 --conds A,B,C,D,E,F,G,H --n-valid 200 --case-parallel $3 --concurrency $4" > $I/jobs/$1.cmd
}
ensure_job() { finished $1 || bash $I/job.sh alive $1 || { bash $I/job.sh start $1; log "started job $1"; }; }

log "driver started"
# ------------------------------------------------------------------ 1-2. servers and main runs
start_server qwen 8100 bash step3/scripts/serve_qwen.sh 4,5 8100
if ! finished main_gpt; then
  echo 'export DG_PORTS="qwen3-32b=8100;gpt-oss-20b=8200,8201"' > $E/ports.sh
  start_server gpt6 8200 bash step3/scripts/serve_gptoss.sh 6 8200
  start_server gpt7 8201 bash step3/scripts/serve_gptoss.sh 7 8201
  wait_up 8200; wait_up 8201
  mkjob main_gpt gpt-oss-20b 100 480
  ensure_job main_gpt
fi
wait_up 8100
[ -f $I/jobs/main_qwen.cmd ] || mkjob main_qwen qwen3-32b 40 256
ensure_job main_qwen
while ! finished main_gpt; do
  sleep 300
  bash $I/job.sh alive main_gpt || { sleep 960; bash $I/job.sh alive main_gpt || finished main_gpt || { log "main_gpt dead after the watchdog window; restarting"; bash $I/job.sh start main_gpt; }; }
done
log "gpt-oss main run finished: $(grep '^FINISHED' $I/logs/main_gpt.log | tail -n 1)"
# ------------------------------------------------------------------ 3. GPUs 6,7 -> second Qwen server
if ! finished main_qwen; then
  if ! up 8101; then
    stop_server gpt6 8200; stop_server gpt7 8201; sleep 60
    start_server qwen2 8101 bash step3/scripts/serve_qwen.sh 6,7 8101
    wait_up 8101
  fi
  if up 8101 && ! grep -q 8101 $E/ports.sh; then
    echo 'export DG_PORTS="qwen3-32b=8100,8101;gpt-oss-20b=8200,8201"' > $E/ports.sh
    mkjob main_qwen qwen3-32b 80 512
    bash $I/job.sh stop main_qwen; sleep 10; bash $I/job.sh start main_qwen
    log "main_qwen restarted on two Qwen servers (8100, 8101); it resumes from its cache"
  fi
else
  stop_server gpt6 8200; stop_server gpt7 8201
fi
while ! finished main_qwen; do
  sleep 300
  bash $I/job.sh alive main_qwen || { sleep 960; bash $I/job.sh alive main_qwen || finished main_qwen || { log "main_qwen dead after the watchdog window; restarting"; bash $I/job.sh start main_qwen; }; }
done
log "Qwen main run finished: $(grep '^FINISHED' $I/logs/main_qwen.log | tail -n 1)"
# ------------------------------------------------------------------ 4. analysis
cd $R/step3
python scripts/analyze.py --run qwen3-32b=$E/runs/main_qwen --run gpt-oss-20b=$E/runs/main_gpt \
  --out $E/results/main_table.md --json $E/results/main_table.json > $I/logs/analyze_e1.log 2>&1
python scripts/case_story.py $E/runs/main_qwen > $E/results/case_story.md 2>> $I/logs/analyze_e1.log
python scripts/case_story.py $E/runs/main_gpt > $E/results/case_story_gpt.md 2>> $I/logs/analyze_e1.log
log "analysis written: intern/E1/results/main_table.md; $(grep '^OUTCOME' $E/results/main_table.md)"
cd $R && git add intern/E1/results intern/LOG.md && git commit -q -m "E1: main table, contrasts, outcome (written by run_e1.sh)" && git push -q origin main && log "pushed E1 results"
# ------------------------------------------------------------------ 5. free the GPUs
cd $I
stop_server qwen 8100; stop_server qwen2 8101; stop_server gpt6 8200; stop_server gpt7 8201
touch $E/DONE $I/jobs/driver_e1.done
log "E1 driver done; GPUs 4-7 free"
