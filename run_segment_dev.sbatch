#!/bin/bash
#SBATCH --job-name=npr_segdev
#SBATCH --partition=gpu-h200-mig
#SBATCH --gpus=1
#SBATCH --qos=debug
#SBATCH --cpus-per-task=1
#SBATCH --time=00:50:00
#SBATCH --output=logs/%x_%j.out
# CPU-only sklearn workflow: loop segmentation + K-means k selection on DEVELOPMENT data (pilot/train only; no test labels used).
# MIG instance = cheapest billable unit; GPU unused.
set -euo pipefail
cd /gpfs/projects/shlneuroai/weihanx/NPR_Milestone_Kit
source .venv/bin/activate
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} OPENBLAS_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}
echo "== regression: refactored prepare must reproduce v1 pilot $(date)"
rm -rf outputs/_regress_pilot
python npr_pipeline.py prepare --data data --out outputs/_regress_pilot --size 100 --start 2010 --end 2012 --seed 2026 --exclude previous_exploration_ids.csv
cmp outputs/_regress_pilot/documents.jsonl outputs/pilot/documents.jsonl && echo "REGRESSION OK: identical documents.jsonl" && rm -rf outputs/_regress_pilot
echo "== segment pilot $(date)"
python npr_pipeline.py segment --data data --documents outputs/pilot/documents.jsonl --out outputs/pilot/segments_loop.jsonl --exclude previous_exploration_ids.csv
echo "== segment main $(date)"
python npr_pipeline.py segment --data data --documents outputs/main/documents.jsonl --out outputs/main/segments_loop.jsonl --exclude previous_exploration_ids.csv
echo "== fit pilot, document unit + K-means selection $(date)"
python npr_pipeline.py fit --documents outputs/pilot/documents.jsonl --out outputs/pilot_models_kmsel --topics 6 8 --seeds 0 1 2 3 4 --iterations 20
python npr_pipeline.py report --fit outputs/pilot_models_kmsel --out outputs/pilot_report_kmsel
echo "== fit pilot, loop unit + K-means selection $(date)"
python npr_pipeline.py fit --documents outputs/pilot/documents.jsonl --unit loop --segments outputs/pilot/segments_loop.jsonl --out outputs/pilot_models_loop --topics 6 8 --seeds 0 1 2 3 4 --iterations 20
python npr_pipeline.py report --fit outputs/pilot_models_loop --out outputs/pilot_report_loop
echo "== done $(date)"
