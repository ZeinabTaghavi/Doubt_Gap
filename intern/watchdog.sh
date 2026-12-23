#!/bin/bash
# Every 15 min: every job in intern/jobs/*.cmd without jobs/<name>.done and without FINISHED in its log must be alive,
# and (if it has --out) its output must grow. A dead job, or one with no output growth for 60 min, is restarted once.
# Servers listed in jobs/server_<name>.on ("<port> <start command>") must answer; a dead one is restarted once.
cd /home/iataghav/Doubt_Gap/intern
declare -A last_size last_change restarted
while true; do
  now=$(date +%s)
  for cmd in jobs/*.cmd; do
    [ -e "$cmd" ] || continue
    n=$(basename $cmd .cmd)
    [ -f jobs/$n.done ] && continue
    grep -q "^FINISHED" logs/$n.log 2>/dev/null && continue
    out=$(grep -o -- '--out [^ ]*' $cmd | awk '{print $2}')
    stalled=0
    if [ -n "$out" ]; then
      size=$( (cat ../step3/$out/cases.jsonl ../step3/$out/gen_cache.jsonl $out/cases.jsonl $out/gen_cache.jsonl 2>/dev/null) | wc -c)
      if [ "${last_size[$n]}" != "$size" ]; then last_size[$n]=$size; last_change[$n]=$now; fi
      [ $(( now - ${last_change[$n]:-$now} )) -gt 3600 ] && stalled=1
    fi
    if ! bash job.sh alive $n || [ $stalled = 1 ]; then
      if [ -z "${restarted[$n]}" ]; then
        echo "$(date '+%F %T') $n dead or stalled (stalled=$stalled): restarting once" >> logs/watchdog.log
        bash job.sh stop $n; sleep 5; bash job.sh start $n
        restarted[$n]=1; last_change[$n]=$now
      else
        echo "$(date '+%F %T') $n dead or stalled again; already restarted once" >> logs/watchdog.log
      fi
    fi
  done
  for f in jobs/server_*.on; do
    [ -e "$f" ] || continue
    name=$(basename $f .on); name=${name#server_}
    read port startcmd < $f
    [ $(( $(date +%s) - $(stat -c %Y $f) )) -lt 2400 ] && continue   # a server started < 40 min ago may still be loading
    if ! curl -s -m 20 localhost:$port/v1/models > /dev/null; then
      if [ -z "${restarted[srv_$name]}" ]; then
        echo "$(date '+%F %T') server $name (port $port) not answering: restarting once" >> logs/watchdog.log
        tmux kill-session -t dgi_$name 2>/dev/null; pkill -u $USER -f -- "--port $port " ; sleep 20
        tmux new-session -d -s dgi_$name "cd /home/iataghav/Doubt_Gap && nohup $startcmd >> intern/logs/serve_$name.log 2>&1"
        restarted[srv_$name]=1
      fi
    fi
  done
  echo "$(date '+%F %T') tick" >> logs/watchdog.log
  sleep 900
done
