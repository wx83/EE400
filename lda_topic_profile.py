"""Development-only per-topic profile of LDA on the main TRAIN loops (test untouched).
K=8: the seed-0 model saved in outputs/main_models_loop_dev/artifacts.joblib.
K=12: refit with the same settings (seed 0) as the K sweep.
Per topic: share of loops where it is the dominant topic (overall and within each program),
mean topic weight, and the top-10 term probabilities. Output: outputs/lda_topic_profile/."""
import importlib.util, sys
from pathlib import Path
import numpy as np, pandas as pd, joblib
from sklearn.decomposition import LatentDirichletAllocation

spec = importlib.util.spec_from_file_location('p', 'npr_pipeline.py')
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
out = Path('outputs/lda_topic_profile')
if out.exists(): sys.exit(f'{out} exists; refusing to overwrite.')
out.mkdir(parents=True)

art = joblib.load('outputs/main_models_loop_dev/artifacts.joblib')
d = p.docs('outputs/main/documents.jsonl')
sg = p.load_segments('outputs/main/segments_loop.jsonl', d)
tr = sg.set_index('segment_id').loc[art['training_segment_ids']].reset_index()
assert not set(tr.parent_id) & set(d[d.split == 'test'].id)
vec = art['vectorizer']; cnt = vec.transform(tr.text); terms = vec.get_feature_names_out()
progs = ['Morning Edition', 'All Things Considered', 'Talk of the Nation']
short = {'Morning Edition': 'ME', 'All Things Considered': 'ATC', 'Talk of the Nation': 'TOTN'}

models = {8: art['models']['lda_k8_seed0'],
          12: LatentDirichletAllocation(n_components=12, max_iter=20, learning_method='batch', random_state=0).fit(cnt)}
rows, words = [], []
for k, m in models.items():
    w = m.transform(cnt); dom = w.argmax(1)
    phi = m.components_ / m.components_.sum(1, keepdims=True)
    for t in range(k):
        r = {'k': k, 'topic': t, 'dominant_loops': int((dom == t).sum()), 'dominant_share': float((dom == t).mean()),
             'mean_weight': float(w[:, t].mean())}
        for pr in progs:
            mask = (tr.program == pr).to_numpy()
            r['share_' + short[pr]] = float((dom[mask] == t).mean())
        rows.append(r)
        for rank, j in enumerate(np.argsort(phi[t])[::-1][:10]):
            words.append({'k': k, 'topic': t, 'rank': rank + 1, 'term': terms[j], 'prob': float(phi[t, j])})
    print(k, 'done', flush=True)
pd.DataFrame(rows).to_csv(out / 'topic_profile.csv', index=False)
pd.DataFrame(words).to_csv(out / 'topic_terms.csv', index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
print('loops per program', tr.program.map(short).value_counts().to_dict())
