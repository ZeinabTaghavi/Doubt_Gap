#!/bin/bash
# usage: serve_qwen.sh <gpus e.g. 2,3> <port>
source /mnt/data/zeinab/Doubt_Gap/scripts/env.sh
export CUDA_VISIBLE_DEVICES=$1
exec vllm serve Qwen/Qwen3-32B --dtype bfloat16 --tensor-parallel-size 2 --max-model-len 20000 \
  --gpu-memory-utilization 0.92 --enable-prefix-caching --port $2 --served-model-name qwen3-32b \
  --max-num-seqs 128 --disable-log-requests
