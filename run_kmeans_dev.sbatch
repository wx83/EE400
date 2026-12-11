#!/bin/bash
#SBATCH --job-name=npr_kmdev
#SBATCH --partition=gpu-h200-mig
#SBATCH --gpus=1
#SBATCH --qos=debug
#SBATCH --cpus-per-task=1
#SBATCH --time=00:30:00
#SBATCH --output=logs/%x_%j.out
# Development only (pilot + main TRAIN; test untouched): K-means k selection by cosine silhouette. CPU-only; MIG = cheapest billable unit.
set -euo pipefail
cd /gpfs/projects/shlneuroai/weihanx/NPR_Milestone_Kit
source .venv/bin/activate
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} OPENBLAS_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}
python npr_pipeline.py fit --documents outputs/pilot/documents.jsonl --out outputs/pilot_models_kmsel --topics 6 8 --seeds 0 1 2 3 4 --iterations 20
python npr_pipeline.py fit --documents outputs/pilot/documents.jsonl --unit loop --segments outputs/pilot/segments_loop.jsonl --out outputs/pilot_models_loop --topics 6 8 --seeds 0 1 2 3 4 --iterations 20
python npr_pipeline.py fit --documents outputs/main/documents.jsonl --unit loop --segments outputs/main/segments_loop.jsonl --out outputs/main_models_loop_dev --topics 8 --seeds 0 1 2 3 4 --iterations 20
for m in pilot_models_kmsel pilot_models_loop main_models_loop_dev; do python npr_pipeline.py report --fit outputs/$m --out outputs/${m/models/report}; done
echo "== done $(date)"
