#!/bin/bash
# usage: main_chain.sh <model> <split.json> <conc>
# Confirmatory core first (B1, B2, dose), then exploratory extensions. Every stage is resumable.
m=$1; split=$2; conc=$3
L=main_${m}
cd /mnt/data/zeinab/Doubt_Gap
scripts/job.sh $L --split $split --model $m --stages turn1,beliefs,record,pubarm,pubhandoff --conc $conc
scripts/job.sh $L --split $split --model $m --stages turn2,fresh --conc $conc
scripts/job.sh $L --split $split --model $m --stages handoff --conc $conc
scripts/job.sh $L --split $split --model $m --stages dose_turn2,dose_handoff --conc $conc
echo "CORE DONE $(date)" >> logs/$L.log
# exploratory extensions
scripts/job.sh $L --split $split --model $m --stages compact,compact_turn2 --conc $conc
scripts/job.sh ${L}_selfreport --split $split --model $m --variant selfreport --stages turn1,beliefs,record --conc $conc
scripts/job.sh ${L}_selfreport --split $split --model $m --variant selfreport --stages turn2,handoff --arms drop --conc $conc
echo "ALL DONE $(date)" >> logs/$L.log
