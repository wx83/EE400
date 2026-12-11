"""Zero-shot category classification with an NLI model (facebook/bart-large-mnli, local copy). No training.
Each loop of a validation/test transcript is scored against 8 codebook labels (multi-label entailment);
loop scores are averaged back to the transcript, weighted by loop length (as in npr_pipeline).
Aggregation and threshold are chosen on VALIDATION only (macro_f1_supported_union, as in v1 freeze),
then the test set is scored once. Label phrases were fixed from the codebook before any scoring.
Reference labels are LLM-generated (Claude), not human. Output: outputs/zeroshot_nli/ (refuses to overwrite)."""
import importlib.util, sys, json
from pathlib import Path
import numpy as np, pandas as pd
import torch
from transformers import pipeline

spec = importlib.util.spec_from_file_location('p', 'npr_pipeline.py')
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
out = Path('outputs/zeroshot_nli')
if out.exists(): sys.exit(f'{out} exists; refusing to overwrite.')
out.mkdir(parents=True)

LABELS = {'POLITICS': 'politics, elections and government', 'WORLD': 'international affairs, war and diplomacy',
          'BUSINESS': 'business, the economy and jobs', 'HEALTH': 'health and medicine',
          'SCI_TECH': 'science and technology', 'CULTURE': 'arts, books, music, film and sports',
          'SOCIETY': 'education and social issues', 'ENVIRONMENT': 'the environment, climate and natural disasters'}
TEMPLATE = 'This conversation is about {}.'
json.dump({'labels': LABELS, 'template': TEMPLATE, 'model': 'facebook/bart-large-mnli'}, open(out / 'settings.json', 'w'), indent=1)

d = p.docs('outputs/main/documents.jsonl')
sg = p.load_segments('outputs/main/segments_loop.jsonl', d)
clf = pipeline('zero-shot-classification', model='hf_models/bart-large-mnli', device=0, torch_dtype=torch.float16)
cats = list(LABELS); phrases = [LABELS[c] for c in cats]

def doc_scores(split):
    docs_ = d[d.split == split].reset_index(drop=True)
    segs = sg[sg.parent_id.isin(set(docs_.id))].reset_index(drop=True)
    res = clf(segs.text.tolist(), candidate_labels=phrases, hypothesis_template=TEMPLATE, multi_label=True, batch_size=16, truncation=True)
    L = np.array([[dict(zip(r['labels'], r['scores']))[ph] for ph in phrases] for r in res])
    pd.concat([segs[['segment_id', 'parent_id']], pd.DataFrame(L, columns=cats)], axis=1).to_csv(out / f'loop_scores_{split}.csv', index=False)
    w = np.maximum(segs.words.to_numpy(), 1)[:, None]
    agg = {}
    g = pd.DataFrame(L * w).groupby(segs.parent_id.to_numpy()).sum().div(pd.Series(w[:, 0]).groupby(segs.parent_id.to_numpy()).sum(), axis=0)
    agg['mean'] = g.loc[docs_.id].to_numpy()
    agg['max'] = pd.DataFrame(L).groupby(segs.parent_id.to_numpy()).max().loc[docs_.id].to_numpy()
    full = {}
    for k, v in agg.items():
        s = np.zeros((len(docs_), len(p.CATEGORIES))); s[:, :len(cats)] = v; full[k] = s  # OTHER column stays 0
    return docs_, full

# ---- validation: choose aggregation and threshold
va, sv = doc_scores('validation')
yv, _ = p.labels('outputs/main/validation_llm_reference_labels.csv', va.id.tolist())
cands = []
for agg, s in sv.items():
    for t in [.1, .2, .3, .4, .5, .6, .7, .8, .9]:
        r = p.metrics(yv, p.predict(s, t)); cands.append({'aggregation': agg, 'threshold': t, **{k: v for k, v in r.items() if k != 'per_category'}})
cv = pd.DataFrame(cands); cv.to_csv(out / 'validation_grid.csv', index=False)
best = cv.sort_values(['macro_f1_supported_union', 'threshold'], ascending=False).iloc[0]
agg, t = best.aggregation, float(best.threshold)
json.dump({'aggregation': agg, 'threshold': t}, open(out / 'selected_on_validation.json', 'w'))
print('selected on validation:', agg, t, flush=True)

# ---- test: score once with the selected settings
te, st = doc_scores('test')
yt, _ = p.labels('outputs/main/test_llm_reference_labels.csv', te.id.tolist())
pt = p.predict(st[agg], t); r = p.metrics(yt, pt)
json.dump(r, open(out / 'test_metrics.json', 'w'), indent=1)
pd.DataFrame(r['per_category']).to_csv(out / 'test_category_metrics.csv', index=False)
tab = te[['id', 'program', 'title']].copy()
tab['gold'] = [';'.join(c for c, b in zip(p.CATEGORIES, row) if b) for row in yt]
tab['predicted'] = [';'.join(c for c, b in zip(p.CATEGORIES, row) if b) for row in pt]
tab.to_csv(out / 'test_predictions.csv', index=False)
print({k: v for k, v in r.items() if k != 'per_category'})
print(pd.DataFrame(r['per_category']).round(3).to_string(index=False))

# ---- second ZSC approach from the course: latent embedding similarity (no NLI, no tuning).
# Label descriptions = the codebook definitions; loops and descriptions embedded with all-MiniLM-L6-v2;
# transcript score = length-weighted mean cosine over its loops; the most similar label wins (single label).
from sentence_transformers import SentenceTransformer
book = json.load(open('outputs/main/codebook_template.json'))
desc = [f'{LABELS[c]}. {book[c]}' for c in cats]
enc = SentenceTransformer('hf_models/all-MiniLM-L6-v2', device='cuda')
E = enc.encode(desc, normalize_embeddings=True)
emb_res = {}
for split, lab in [('validation', 'outputs/main/validation_llm_reference_labels.csv'), ('test', 'outputs/main/test_llm_reference_labels.csv')]:
    docs_ = d[d.split == split].reset_index(drop=True)
    segs = sg[sg.parent_id.isin(set(docs_.id))].reset_index(drop=True)
    S = enc.encode(segs.text.tolist(), batch_size=128, normalize_embeddings=True) @ E.T
    w = np.maximum(segs.words.to_numpy(), 1)[:, None]
    g = pd.DataFrame(S * w).groupby(segs.parent_id.to_numpy()).sum().div(pd.Series(w[:, 0]).groupby(segs.parent_id.to_numpy()).sum(), axis=0).loc[docs_.id].to_numpy()
    pred = np.zeros((len(docs_), len(p.CATEGORIES)), dtype=int); pred[np.arange(len(docs_)), g.argmax(1)] = 1
    y, _ = p.labels(lab, docs_.id.tolist()); rr = p.metrics(y, pred); emb_res[split] = rr
    pd.DataFrame(rr['per_category']).to_csv(out / f'embedding_{split}_category_metrics.csv', index=False)
    print('embedding ZSC', split, {k: v for k, v in rr.items() if k != 'per_category'}, flush=True)
json.dump(emb_res, open(out / 'embedding_metrics.json', 'w'), indent=1)
print('== done', flush=True)
