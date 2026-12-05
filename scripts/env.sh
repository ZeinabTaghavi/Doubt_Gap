# source this in every shell / job
export HF_HOME="${HF_HOME:-/mnt/cache/taghavi}"
export HF_HUB_CACHE="${HF_HUB_CACHE:-$HF_HOME/hub}"
export TRANSFORMERS_CACHE="${TRANSFORMERS_CACHE:-$HF_HOME/transformers}"
export HF_DATASETS_CACHE="${HF_DATASETS_CACHE:-$HF_HOME/datasets}"
export CUDA_DEVICE_ORDER=PCI_BUS_ID
DG_ROOT=/mnt/data/zeinab/Doubt_Gap
source $DG_ROOT/envs/serve/bin/activate
