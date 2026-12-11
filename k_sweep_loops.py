"""Development-only topic-number sweep on the main TRAIN loops (test split untouched).

LDA (counts) and NMF (TF-IDF) for K in KS x 5 seeds, with the same vocabulary, NPMI,
diversity and stability as npr_pipeline.fit. Also writes seed-0 keywords and the two
highest-weight loop titles per topic (no transcript text) for the human rating sheet,
plus K-means at k=20 on the same LSA space for a k=20 vs k=50 human comparison.
Output: outputs/ksweep_loop_dev/ (refuses to overwrite).
"""
import importlib.util, sys, time
from pathlib import Path
import numpy as np, pandas as pd

spec = importlib.util.spec_from_file_location('p', 'npr_pipeline.py')
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
from sklearn.decomposition import LatentDirichletAllocation, NMF, TruncatedSVD
from sklearn.cluster import KMeans

KS = [4, 6, 8, 10, 12, 15, 20]
SEEDS = [0, 1, 2, 3, 4]
out = Path('outputs/ksweep_loop_dev')
if out.exists():
    sys.exit(f'{out} exists; refusing to overwrite.')
out.mkdir(parents=True)

d = p.docs('outputs/main/documents.jsonl')
sg = p.load_segments('outputs/main/segments_loop.jsonl', d)
tr = sg[sg.parent_id.isin(set(d[d.split == 'train'].id))].reset_index(drop=True)
va = sg[sg.parent_id.isin(set(d[d.split == 'validation'].id))].reset_index(drop=True)
assert not set(tr.parent_id) & set(d[d.split == 'test'].id)
print('train loops', len(tr), 'validation loops', len(va), flush=True)

vec = CountVectorizer(token_pattern=r'(?u)\b[a-zA-Z][a-zA-Z]+\b',
                      stop_words=sorted(set(p.ENGLISH_STOP_WORDS) | p.EXTRA),
                      min_df=2, max_df=.9, max_features=10000)
cnt = vec.fit_transform(tr.text); tf = TfidfTransformer().fit_transform(cnt)
binary = cnt.copy(); binary.data[:] = 1
vcnt = vec.transform(va.text); terms = vec.get_feature_names_out()

rows, kw, ex = [], [], []
for kind in ['lda', 'nmf']:
    for k in KS:
        t0 = time.time(); alltop = []; krows = []
        for seed in SEEDS:
            if kind == 'lda':
                m = LatentDirichletAllocation(n_components=k, max_iter=20, learning_method='batch', random_state=seed)
                w = m.fit_transform(cnt)
            else:
                m = NMF(n_components=k, init='random', max_iter=800, random_state=seed)
                w = m.fit_transform(tf)
            ti = p.top_indices(m.components_); alltop.append(ti)
            cp = p.coherence(ti, binary)
            r = {'model': kind, 'k': k, 'seed': seed, 'npmi': float(np.mean(cp)),
                 'diversity': len(set(sum(ti, []))) / sum(len(t) for t in ti),
                 'reconstruction_error': float(m.reconstruction_err_) if kind == 'nmf' else np.nan,
                 'validation_perplexity': float(m.perplexity(vcnt)) if kind == 'lda' else np.nan}
            rows.append(r); krows.append(r)
            if seed == 0:
                norm = w / np.maximum(w.sum(1, keepdims=True), 1e-12)
                for i, top in enumerate(ti):
                    kw.append({'model': kind, 'k': k, 'topic': i, 'npmi': cp[i], 'top_terms': ', '.join(terms[top])})
                    seen = set()
                    for j in np.argsort(norm[:, i])[::-1]:
                        if tr.parent_id[j] in seen: continue
                        seen.add(tr.parent_id[j])
                        ex.append({'model': kind, 'k': k, 'topic': i, 'loop_id': tr.segment_id[j], 'title': tr.title[j],
                                   'program': tr.program[j], 'weight': float(norm[j, i])})
                        if len(seen) == 2: break
        st = p.stability(alltop)
        for r in krows: r['stability'] = st
        print(kind, k, f'{time.time()-t0:.0f}s', 'npmi', round(np.mean([r['npmi'] for r in krows]), 3), 'stab', round(st, 3), flush=True)
        pd.DataFrame(rows).to_csv(out / 'sweep_runs.csv', index=False)

runs = pd.DataFrame(rows)
summ = runs.groupby(['model', 'k']).agg(npmi=('npmi', 'mean'), npmi_sd=('npmi', 'std'), diversity=('diversity', 'mean'),
                                         stability=('stability', 'first'), reconstruction_error=('reconstruction_error', 'mean'),
                                         validation_perplexity=('validation_perplexity', 'mean')).reset_index()
summ.to_csv(out / 'sweep_summary.csv', index=False)
pd.DataFrame(kw).to_csv(out / 'topic_keywords.csv', index=False)
pd.DataFrame(ex).to_csv(out / 'topic_example_titles.csv', index=False)
print(summ.round(4).to_string(index=False), flush=True)

# K-means k=20 on the same LSA space as the k=50 model, for the human k comparison.
svd = TruncatedSVD(n_components=50, random_state=42); z = svd.fit_transform(tf)
zn = z / np.maximum(np.linalg.norm(z, axis=1, keepdims=True), 1e-12)
km = KMeans(n_clusters=20, n_init=20, random_state=42).fit(zn)
cent = km.cluster_centers_ @ svd.components_; crow = []
for c in range(20):
    idx = np.where(km.labels_ == c)[0]; top = np.argsort(cent[c])[::-1][:10]
    sims = zn[idx] @ (km.cluster_centers_[c] / max(np.linalg.norm(km.cluster_centers_[c]), 1e-12))
    near = [tr.title[j] for j in idx[np.argsort(sims)[::-1][:2]]]
    crow.append({'cluster': c, 'size': len(idx), 'top_terms': ', '.join(terms[top]), 'example_1': near[0], 'example_2': near[1]})
pd.DataFrame(crow).to_csv(out / 'kmeans_k20_clusters.csv', index=False)
print('== done', time.strftime('%c'), flush=True)
