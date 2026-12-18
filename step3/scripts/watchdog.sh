#!/bin/bash
# Every 15 min: each job in jobs/*.cmd that is not finished must be alive and its output must grow.
# A dead job, or one whose output has not grown for 60 min, is restarted once (same settings); servers likewise.
cd /home/iataghav/Doubt_Gap/step3
declare -A last_size last_change restarted
while true; do
  now=$(date +%s)
  for cmd in jobs/*.cmd; do
    [ -e "$cmd" ] || continue
    n=$(basename $cmd .cmd)
    log=logs/$n.log
    grep -q "FINISHED" $log 2>/dev/null && continue
    [ -f jobs/$n.done ] && continue
    out=$(grep -o -- '--out [^ ]*' $cmd | awk '{print $2}')
    size=$( (cat $out/cases.jsonl 2>/dev/null; cat $out/gen_cache.jsonl 2>/dev/null) | wc -c)
    if [ "${last_size[$n]}" != "$size" ]; then last_size[$n]=$size; last_change[$n]=$now; fi
    stalled=$(( now - ${last_change[$n]:-$now} > 3600 ))
    if ! bash scripts/job.sh alive $n || [ $stalled = 1 ]; then
      if [ -z "${restarted[$n]}" ]; then
        echo "$(date '+%F %T') $n dead or stalled (stalled=$stalled): restarting once" >> logs/watchdog.log
        bash scripts/job.sh stop $n; sleep 5; bash scripts/job.sh start $n
        restarted[$n]=1; last_change[$n]=$now
      else
        echo "$(date '+%F %T') $n dead or stalled again; already restarted once, leaving it" >> logs/watchdog.log
      fi
    fi
  done
  # servers: jobs/server_<name>.on holds "<port> <start command>"; removed by the driver when a server is retired
  for f in jobs/server_*.on; do
    [ -e "$f" ] || continue
    name=$(basename $f .on); name=${name#server_}
    read port startcmd < $f
    if ! curl -s -m 20 localhost:$port/v1/models > /dev/null; then
      if [ -z "${restarted[srv_$name]}" ]; then
        echo "$(date '+%F %T') server $name (port $port) not answering: restarting once" >> logs/watchdog.log
        tmux kill-session -t dg3_$name 2>/dev/null; sleep 10
        tmux new-session -d -s dg3_$name "nohup $startcmd >> logs/serve_$name.log 2>&1"
        restarted[srv_$name]=1
      fi
    fi
  done
  echo "$(date '+%F %T') tick" >> logs/watchdog.log
  sleep 900
done
