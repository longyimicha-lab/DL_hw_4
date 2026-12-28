#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
source .venv-vllm/bin/activate

export VLLM_USE_FLASHINFER_SAMPLER=0
export OMP_NUM_THREADS=1

exec vllm serve ./models/Qwen3-0.6B \
  --served-model-name Qwen3-0.6B \
  --host 127.0.0.1 \
  --port 8000 \
  --dtype half \
  --max-model-len 4096 \
  --gpu-memory-utilization 0.60 \
  --max-num-seqs 2 \
  --enforce-eager
