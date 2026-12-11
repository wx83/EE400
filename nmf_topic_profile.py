"""Development-only per-topic profile of NMF K=12 on the main TRAIN loops (test untouched).
Refits NMF exactly as in k_sweep_loops.py (same vocabulary, TF-IDF, init='random', max_iter=800, seed 0)
and checks that the top words match the sweep's seed-0 keywords. Output: outputs/nmf_topic_profile/."""
import importlib.util, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
from sklearn.decomposition import NMF

spec = importlib.util.spec_from_file_location('p', 'npr_pipeline.py')
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
out = Path('outputs/nmf_topic_profile')
if out.exists(): sys.exit(f'{out} exists; refusing to overwrite.')
out.mkdir(parents=True)
K = 12
d = p.docs('outputs/main/documents.jsonl')
sg = p.load_segments('outputs/main/segments_loop.jsonl', d)
tr = sg[sg.parent_id.isin(set(d[d.split == 'train'].id))].reset_index(drop=True)
assert not set(tr.parent_id) & set(d[d.split == 'test'].id)
vec = CountVectorizer(token_pattern=r'(?u)\b[a-zA-Z][a-zA-Z]+\b', stop_words=sorted(set(p.ENGLISH_STOP_WORDS) | p.EXTRA),
                      min_df=2, max_df=.9, max_features=10000)
tf = TfidfTransformer().fit_transform(vec.fit_transform(tr.text)); terms = vec.get_feature_names_out()
m = NMF(n_components=K, init='random', max_iter=800, random_state=0); w = m.fit_transform(tf)
ti = p.top_indices(m.components_)
ref = pd.read_csv('outputs/ksweep_loop_dev/topic_keywords.csv'); ref = ref[(ref.model == 'nmf') & (ref.k == K)].sort_values('topic')
assert [', '.join(terms[t]) for t in ti] == ref.top_terms.tolist(), 'refit does not reproduce the sweep topics'
norm = w / np.maximum(w.sum(1, keepdims=True), 1e-12); dom = norm.argmax(1)
short = {'Morning Edition': 'ME', 'All Things Considered': 'ATC', 'Talk of the Nation': 'TOTN'}
rows, words = [], []
H = m.components_ / m.components_.sum(1, keepdims=True)
for t in range(K):
    r = {'k': K, 'topic': t, 'dominant_loops': int((dom == t).sum()), 'dominant_share': float((dom == t).mean()), 'mean_weight': float(norm[:, t].mean())}
    for pr, s in short.items():
        r['share_' + s] = float((dom[(tr.program == pr).to_numpy()] == t).mean())
    rows.append(r)
    for rank, j in enumerate(np.argsort(H[t])[::-1][:10]):
        words.append({'k': K, 'topic': t, 'rank': rank + 1, 'term': terms[j], 'weight_share': float(H[t, j])})
pd.DataFrame(rows).to_csv(out / 'topic_profile.csv', index=False)
pd.DataFrame(words).to_csv(out / 'topic_terms.csv', index=False)
print('refit reproduces sweep topics: OK')
print(pd.DataFrame(rows).round(3).to_string(index=False))
