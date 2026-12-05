#!/bin/bash
# usage: job.sh <logname> <run.py args...>   (runs in foreground; launch via tmux/nohup)
source /home/iataghav/Doubt_Gap/scripts/env.sh
cd /home/iataghav/Doubt_Gap
name=$1; shift
python scripts/run.py "$@" >> logs/$name.log 2>&1
echo "EXIT $?" >> logs/$name.log
