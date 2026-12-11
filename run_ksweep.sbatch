#!/bin/bash
#SBATCH --job-name=npr_ksweep
#SBATCH --partition=gpu-h200-mig
#SBATCH --gpus=1
#SBATCH --qos=debug
#SBATCH --cpus-per-task=1
#SBATCH --time=00:50:00
#SBATCH --output=logs/%x_%j.out
# Development only (main TRAIN loops; test untouched): LDA/NMF topic-number sweep for Milestone 4.
# CPU-only; MIG = cheapest billable unit.
set -euo pipefail
cd /gpfs/projects/shlneuroai/weihanx/NPR_Milestone_Kit
source .venv/bin/activate
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} OPENBLAS_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}
python k_sweep_loops.py
