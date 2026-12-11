#!/bin/bash
#SBATCH --job-name=npr_pilot
#SBATCH --partition=gpu-h200-mig
#SBATCH --gpus=1
#SBATCH --qos=debug
#SBATCH --cpus-per-task=1
#SBATCH --time=00:40:00
#SBATCH --output=logs/%x_%j.out
# CPU-only sklearn workflow (README sections 5-6). MIG instance = cheapest billable unit; GPU unused.
set -euo pipefail
cd /gpfs/projects/shlneuroai/weihanx/NPR_Milestone_Kit
source .venv/bin/activate
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} OPENBLAS_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}
echo "== prepare $(date)"
python npr_pipeline.py prepare --data data --out outputs/pilot --size 100 --start 2010 --end 2012 --seed 2026 --exclude previous_exploration_ids.csv
echo "== quick fit $(date)"
python npr_pipeline.py fit --documents outputs/pilot/documents.jsonl --out outputs/pilot_quick --topics 6 8 --seeds 0 --iterations 10
echo "== stability fit $(date)"
python npr_pipeline.py fit --documents outputs/pilot/documents.jsonl --out outputs/pilot_models --topics 6 8 --seeds 0 1 2 3 4 --iterations 20
echo "== report $(date)"
python npr_pipeline.py report --fit outputs/pilot_models --out outputs/pilot_report
echo "== done $(date)"
