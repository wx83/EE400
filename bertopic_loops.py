"""Development-only BERTopic on the main TRAIN loops (test untouched). Run in .venv_bert on a MIG GPU.
Embeddings: all-MiniLM-L6-v2 (local copy). UMAP (5 dims, cosine, seed 42) once, then HDBSCAN for several
min_cluster_size values; BERTopic decides the number of topics. Topics are scored with the same document-level
NPMI and diversity as LDA/NMF. Output: outputs/bertopic_loop_dev/ (refuses to overwrite)."""
import importlib.util, sys, time
from pathlib import Path
import numpy as np, pandas as pd

spec = importlib.util.spec_from_file_location('p', 'npr_pipeline.py')
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
from sklearn.feature_extraction.text import CountVectorizer
from sentence_transformers import SentenceTransformer
from umap import UMAP
from hdbscan import HDBSCAN
from bertopic import BERTopic
from bertopic.vectorizers import ClassTfidfTransformer

MODEL = 'hf_models/all-MiniLM-L6-v2'
SIZES = [25, 50, 100, 200]
MAIN = 50  # setting whose topics are profiled in detail
out = Path('outputs/bertopic_loop_dev')
if out.exists(): sys.exit(f'{out} exists; refusing to overwrite.')
out.mkdir(parents=True)

d = p.docs('outputs/main/documents.jsonl')
sg = p.load_segments('outputs/main/segments_loop.jsonl', d)
tr = sg[sg.parent_id.isin(set(d[d.split == 'train'].id))].reset_index(drop=True)
assert not set(tr.parent_id) & set(d[d.split == 'test'].id)
texts = tr.text.tolist(); print('train loops', len(texts), flush=True)
stop = sorted(set(p.ENGLISH_STOP_WORDS) | p.EXTRA)

# Same vocabulary / binary matrix as the LDA/NMF sweep, for comparable NPMI
ref = CountVectorizer(token_pattern=r'(?u)\b[a-zA-Z][a-zA-Z]+\b', stop_words=stop, min_df=2, max_df=.9, max_features=10000)
binary = ref.fit_transform(texts); binary.data[:] = 1; vocab = ref.vocabulary_

t0 = time.time()
emb = SentenceTransformer(MODEL, device='cuda').encode(texts, batch_size=128, show_progress_bar=False)
np.save(out / 'embeddings_minilm.npy', emb.astype(np.float32))
print('embedded', emb.shape, f'{time.time()-t0:.0f}s', flush=True)
red = UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric='cosine', random_state=42).fit_transform(emb)
print('umap done', f'{time.time()-t0:.0f}s', flush=True)

class Identity:  # reuse the precomputed UMAP output for every HDBSCAN setting
    def fit(self, X, y=None): return self
    def transform(self, X): return X

short = {'Morning Edition': 'ME', 'All Things Considered': 'ATC', 'Talk of the Nation': 'TOTN'}
rows = []
for size in SIZES:
    tm = BERTopic(embedding_model=None, umap_model=Identity(),
                  hdbscan_model=HDBSCAN(min_cluster_size=size, metric='euclidean', cluster_selection_method='eom', prediction_data=True),
                  vectorizer_model=CountVectorizer(token_pattern=r'(?u)\b[a-zA-Z][a-zA-Z]+\b', stop_words=stop),
                  ctfidf_model=ClassTfidfTransformer(reduce_frequent_words=True), top_n_words=10)
    topics, probs = tm.fit_transform(texts, embeddings=red)
    topics = np.array(topics); ids = sorted(t for t in set(topics) if t != -1)
    tops = [[w for w, _ in tm.get_topic(t)][:10] for t in ids]
    idx = [[vocab[w] for w in ws if w in vocab] for ws in tops]
    npmi = p.coherence([ix for ix in idx if len(ix) >= 2], binary)
    div = len({w for ws in tops for w in ws}) / max(sum(len(ws) for ws in tops), 1)
    rows.append({'min_cluster_size': size, 'n_topics': len(ids), 'outlier_share': float((topics == -1).mean()),
                 'npmi_mean': float(np.mean(npmi)), 'diversity': div})
    print(rows[-1], flush=True)
    if size == MAIN:
        info = []
        for t, ws, c in zip(ids, tops, npmi):
            m = topics == t
            r = {'topic': t, 'n_loops': int(m.sum()), 'share': float(m.mean()), 'npmi': float(c), 'top_words': ', '.join(ws)}
            for pr, s in short.items():
                r['share_' + s] = float((topics[(tr.program == pr).to_numpy()] == t).mean())
            order = np.where(m)[0][np.argsort(-probs[m])]
            seen = []
            for j in order:
                if tr.parent_id[j] not in [tr.parent_id[k] for k in seen]: seen.append(j)
                if len(seen) == 2: break
            for n, j in enumerate(seen, 1):
                r[f'example_{n}_loop'] = tr.segment_id[j]; r[f'example_{n}_title'] = tr.title[j]; r[f'example_{n}_program'] = short[tr.program[j]]
            info.append(r)
        pd.DataFrame(info).sort_values('n_loops', ascending=False).to_csv(out / f'topics_mcs{size}.csv', index=False)
        o = {s: float((topics[(tr.program == pr).to_numpy()] == -1).mean()) for pr, s in short.items()}
        pd.DataFrame([o]).to_csv(out / f'outlier_share_by_program_mcs{size}.csv', index=False)
        pd.DataFrame({'segment_id': tr.segment_id, 'topic': topics}).to_csv(out / f'assignments_mcs{size}.csv', index=False)
pd.DataFrame(rows).to_csv(out / 'sweep.csv', index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False)); print('== done', time.strftime('%c'), flush=True)
