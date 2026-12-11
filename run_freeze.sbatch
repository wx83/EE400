#!/bin/bash
#SBATCH --job-name=npr_freeze
#SBATCH --partition=gpu-h200-mig
#SBATCH --gpus=1
#SBATCH --qos=debug
#SBATCH --cpus-per-task=1
#SBATCH --time=00:20:00
#SBATCH --output=logs/%x_%j.out
# CPU-only sklearn workflow (README section 8.4 (freeze)). MIG instance = cheapest billable unit; GPU unused.
set -euo pipefail
cd /gpfs/projects/shlneuroai/weihanx/NPR_Milestone_Kit
source .venv/bin/activate
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} OPENBLAS_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}
python npr_pipeline.py freeze --documents outputs/main/documents.jsonl --fit outputs/main_models --mapping outputs/main_models/topic_category_map.json --labels outputs/main/validation_llm_reference_labels.csv --models nmf_k8_seed0 lda_k8_seed0 --out outputs/locked_v1
python npr_pipeline.py annotation --documents outputs/locked_v1/documents.jsonl --split test --out outputs/main/test_labels_blank.csv
cat outputs/locked_v1/lock.json
