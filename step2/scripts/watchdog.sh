#!/bin/bash
# Every 15 min: for each job in step2/jobs/*.cmd, if not running and its log has no FINISHED, restart it once.
cd /home/iataghav/Doubt_Gap/step2
mkdir -p jobs
while true; do
  for c in jobs/*.cmd; do
    [ -e "$c" ] || continue
    name=$(basename $c .cmd); log=logs/$name.log
    if grep -q "FINISHED" $log 2>/dev/null; then continue; fi
    if pgrep -f -- "--out runs/$name " >/dev/null || pgrep -f -- "--out runs/$name\$" >/dev/null; then
      # alive: check progress (log modified within 30 min)
      age=$(( $(date +%s) - $(stat -c %Y $log) ))
      [ $age -gt 1800 ] && echo "$(date '+%F %T') $name alive but log idle ${age}s" >> logs/watchdog.log
      continue
    fi
    if [ -e jobs/$name.restarted ]; then
      echo "$(date '+%F %T') $name DEAD again (already restarted once)" >> logs/watchdog.log; continue
    fi
    echo "$(date '+%F %T') $name dead without FINISHED -> restarting" >> logs/watchdog.log
    touch jobs/$name.restarted
    nohup bash $c >> $log 2>&1 < /dev/null &
  done
  for p in 8100 8101 8200 8201; do
    : # servers are checked by the job's own retries; record health
  done
  echo "$(date '+%F %T') tick" >> logs/watchdog.log
  sleep 900
done
