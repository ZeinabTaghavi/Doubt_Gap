#!/bin/bash
# usage: job.sh <logname> <run.py args...>   (runs in foreground; launch via tmux/nohup)
source /mnt/data/zeinab/Doubt_Gap/scripts/env.sh
cd /mnt/data/zeinab/Doubt_Gap
name=$1; shift
python scripts/run.py "$@" >> logs/$name.log 2>&1
echo "EXIT $?" >> logs/$name.log
