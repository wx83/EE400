#!/bin/bash
#SBATCH --job-name=npr_kmwide
#SBATCH --partition=gpu-h200-mig
#SBATCH --gpus=1
#SBATCH --qos=debug
#SBATCH --cpus-per-task=1
#SBATCH --time=00:45:00
#SBATCH --output=logs/%x_%j.out
# Development only (main TRAIN parents; test untouched): does cosine silhouette peak if k is searched widely?
# K-means/LSA only, no topic models. CPU-only; MIG = cheapest billable unit.
set -euo pipefail
cd /gpfs/projects/shlneuroai/weihanx/NPR_Milestone_Kit
source .venv/bin/activate
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} OPENBLAS_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}
python - <<'PY'
import importlib.util
spec=importlib.util.spec_from_file_location('p','npr_pipeline.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
from sklearn.feature_extraction.text import CountVectorizer,TfidfTransformer
from sklearn.decomposition import TruncatedSVD
d=p.docs('outputs/main/documents.jsonl');trp=d[d.split=='train']
sg=p.load_segments('outputs/main/segments_loop.jsonl',d);trl=sg[sg.parent_id.isin(set(trp.id))]
ks=[2,3,4,5,6,7,8,10,12,15,20,25,30,40,50,60,80,100,150]
for unit,texts in [('document',trp.text),('loop',trl.text)]:
  vec=CountVectorizer(token_pattern=r'(?u)\b[a-zA-Z][a-zA-Z]+\b',stop_words=sorted(set(p.ENGLISH_STOP_WORDS)|p.EXTRA),min_df=2,max_df=.9,max_features=10000)
  tf=TfidfTransformer().fit_transform(vec.fit_transform(texts))
  z=TruncatedSVD(n_components=50,random_state=42).fit_transform(tf)
  _,_,_,summ,best=p.select_kmeans(z,ks,[0,1,2,3,4],'silhouette')
  summ.to_csv(f'outputs/kmeans_wide_{unit}_main_train.csv',index=False)
  print('##',unit,'n =',len(z),'silhouette-selected k =',best);print(summ.round(4).to_string(index=False),flush=True)
PY
