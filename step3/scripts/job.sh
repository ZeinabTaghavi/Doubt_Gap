#!/bin/bash
# job.sh start|alive|stop <name>   (job command in jobs/<name>.cmd, pid in jobs/<name>.pid, log in logs/<name>.log)
cd /home/iataghav/Doubt_Gap/step3
act=$1; n=$2
case $act in
  start) setsid nohup bash jobs/$n.cmd >> logs/$n.log 2>&1 < /dev/null & echo $! > jobs/$n.pid
         echo "$(date '+%F %T') start $n pid $(cat jobs/$n.pid)" >> logs/jobs.log ;;
  alive) [ -f jobs/$n.pid ] && kill -0 $(cat jobs/$n.pid) 2>/dev/null ;;
  stop)  [ -f jobs/$n.pid ] && kill -- -$(cat jobs/$n.pid) 2>/dev/null; kill $(cat jobs/$n.pid) 2>/dev/null
         echo "$(date '+%F %T') stop $n" >> logs/jobs.log ;;
esac
