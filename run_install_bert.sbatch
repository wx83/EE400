#!/bin/bash
#SBATCH --job-name=npr_bertenv
#SBATCH --partition=gpu-h200-mig
#SBATCH --gpus=1
#SBATCH --qos=debug
#SBATCH --cpus-per-task=1
#SBATCH --time=00:40:00
#SBATCH --output=logs/%x_%j.out
# Build a separate venv for BERTopic + zero-shot (keeps the main .venv untouched), then check the GPU.
set -euo pipefail
cd /gpfs/projects/shlneuroai/weihanx/NPR_Milestone_Kit
if [ ! -d .venv_bert ]; then .py312/bin/python -m venv .venv_bert; fi
source .venv_bert/bin/activate
export PIP_NO_CACHE_DIR=1 OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}
pip install --upgrade pip==24.3.1
pip install numpy==1.26.4 scipy==1.13.1 scikit-learn==1.5.2 pandas==2.2.3 matplotlib==3.9.2 joblib==1.4.2 \
  torch==2.5.1 transformers==4.46.3 sentence-transformers==3.3.1 \
  bertopic==0.16.4 umap-learn==0.5.7 hdbscan==0.8.40
python -c "import torch, transformers, bertopic, umap, hdbscan; print('torch', torch.__version__, 'cuda', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '-'); print('bertopic', bertopic.__version__)"
du -sh .venv_bert
