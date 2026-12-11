#!/bin/bash
# Pass an absolute frozen bundle path, then smoke, case or collect.
# scavenger has PriorityTier=3; the account admits normal QoS only.
# Restrict to the HGX H100 nodes used for the 80GB comparison, excluding H100 NVL.
#SBATCH --job-name=a-judge-lr
#SBATCH --account=dilek-ic
#SBATCH --partition=scavenger,secondary
#SBATCH --qos=normal
#SBATCH --nice=0
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --gres=gpu:H100:1
#SBATCH --constraint=G84688&H100
#SBATCH --time=04:00:00
#SBATCH --output=a_work/slurm/logs/%x-%A_%a.out
#SBATCH --no-requeue

set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?Submit from the repository root}"
BUNDLE="${1:?Pass a frozen bundle}"
MODE="${2:?Pass smoke or case}"
VLLM_ENV="${VLLM_ENV:-/projects/illinois/eng/cs/dilek/xzhu81/envs/vllm}"
export VLLM_ENV
export PYTHONPATH="${LORA_EXTRA:-/projects/illinois/eng/cs/dilek/xzhu81/envs/lora_extra}"
export HF_HOME="${HF_HOME:-/projects/illinois/eng/cs/dilek/xzhu81/hf_home}"
export HF_HUB_OFFLINE=1 PYTHONUNBUFFERED=1 VLLM_USE_FLASHINFER_SAMPLER=0
export PATH="$VLLM_ENV/bin:$PATH"
ARGS=("$MODE" --bundle "$BUNDLE")
if [[ "$MODE" == case ]]; then
    ARGS+=(--case "${SLURM_ARRAY_TASK_ID:?Submit the three cases as an array}")
fi
exec "$VLLM_ENV/bin/python" "$BUNDLE/runner/judge_lr_sweep.py" "${ARGS[@]}"
