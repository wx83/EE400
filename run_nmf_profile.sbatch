#!/bin/bash
#SBATCH --job-name=npr_nmfprof
#SBATCH --partition=gpu-h200-mig
#SBATCH --gpus=1
#SBATCH --qos=debug
#SBATCH --cpus-per-task=1
#SBATCH --time=00:20:00
#SBATCH --output=logs/%x_%j.out
# Development only (main TRAIN loops; test untouched): per-topic NMF K=12 profile for Milestone 4. CPU-only; MIG = cheapest unit.
set -euo pipefail
cd /gpfs/projects/shlneuroai/weihanx/NPR_Milestone_Kit
source .venv/bin/activate
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} OPENBLAS_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}
python nmf_topic_profile.py
