#!/bin/bash
#SBATCH --job-name=npr_eval
#SBATCH --partition=gpu-h200-mig
#SBATCH --gpus=1
#SBATCH --qos=debug
#SBATCH --cpus-per-task=1
#SBATCH --time=00:20:00
#SBATCH --output=logs/%x_%j.out
# CPU-only sklearn workflow (README section 9.1 (single LLM reference annotator)). MIG instance = cheapest billable unit; GPU unused.
set -euo pipefail
cd /gpfs/projects/shlneuroai/weihanx/NPR_Milestone_Kit
source .venv/bin/activate
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} OPENBLAS_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}
python npr_pipeline.py evaluate --lock outputs/locked_v1 --labels outputs/main/test_llm_reference_labels.csv --out outputs/final_eval
python npr_pipeline.py report --fit outputs/main_models --evaluation outputs/final_eval/evaluation.json --out outputs/final_report
