#!/bin/bash
# usage: serve_gptoss_step2.sh <gpu> <port>
source /home/iataghav/Doubt_Gap/scripts/env.sh
export CUDA_VISIBLE_DEVICES=$1
exec vllm serve openai/gpt-oss-20b --tensor-parallel-size 1 --max-model-len 24000 \
  --gpu-memory-utilization 0.90 --enable-prefix-caching --port $2 --served-model-name gpt-oss-20b \
  --max-num-seqs 512 --disable-log-requests
