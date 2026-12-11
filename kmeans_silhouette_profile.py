"""Development-only per-cluster silhouette profile of the k=50 LSA + K-means model (main TRAIN loops; test untouched).
Uses the fitted model in outputs/main_models_loop_dev/artifacts.joblib (no refit).
Per cluster: size, mean / median cosine silhouette, share of loops with silhouette < 0, program mix,
and a draft reading (C = coherent subject, F = format, G = generic talk, M = mixed) written from the
top-10 centroid terms and the 3 loops nearest the centroid (drafted by Claude; to be confirmed by the student).
Output: outputs/kmeans_silhouette_profile/ (CSV + figures)."""
import importlib.util, sys, os
from pathlib import Path
import numpy as np, pandas as pd, joblib
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sklearn.metrics import silhouette_samples
from sklearn.manifold import TSNE

spec = importlib.util.spec_from_file_location('p', 'npr_pipeline.py')
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
out = Path('outputs/kmeans_silhouette_profile')
if out.exists(): sys.exit(f'{out} exists; refusing to overwrite.')
out.mkdir(parents=True)

art = joblib.load('outputs/main_models_loop_dev/artifacts.joblib')
d = p.docs('outputs/main/documents.jsonl')
sg = p.load_segments('outputs/main/segments_loop.jsonl', d)
tr = sg.set_index('segment_id').loc[art['training_segment_ids']].reset_index()
assert not set(tr.parent_id) & set(d[d.split == 'test'].id)
tf = art['tfidf'].transform(art['vectorizer'].transform(tr.text))
z = art['svd'].transform(tf); zn = z / np.maximum(np.linalg.norm(z, axis=1, keepdims=True), 1e-12)
km = art['kmeans']; lab = km.labels_
agree = float((km.predict(zn) == lab).mean()); print('predict == labels_:', agree, flush=True)
assert agree > 0.999
s = silhouette_samples(zn, lab, metric='cosine')
print('mean silhouette (all 12,176 loops):', s.mean(), flush=True)

NAME = {0:'Space / NASA',1:'Jobs & work',2:'Syria',3:'Kids & family',4:'“things, people”',5:'“lot, people”',6:'Afghanistan war',
 7:'“little bit”',8:'Money & economy',9:'“hmm, mm”',10:'“year, percent”',11:'Life stories',12:'Schools',13:'Medical research',
 14:'Tea Party',15:'Cars & phones',16:'Iran nuclear',17:'“New York, city”',18:'Wars & veterans',19:'Film',20:'Tax & debt deal',
 21:'Intro / outro',22:'Sign-off “bye”',23:'Science & climate',24:'Books',25:'Political Junkie',26:'Thanks “Neal”',27:'Law & courts',
 28:'“did, said”',29:'Water & rivers',30:'Energy',31:'“people, lot, say”',32:'Women & family',33:'China economy',34:'Romney campaign',
 35:'World affairs',36:'Health care',37:'Science Friday',38:'“said, day”',39:'Obama presidency',40:'“years ago”',41:'Pakistan & al-Qaida',
 42:'“actually”',43:'Race in America',44:'Reported news',45:'Senate races',46:'Sports',47:'Israel & Arab world',48:'Music',49:'Call-in “hi, line”'}
F = {9, 21, 22, 25, 26, 37, 49}
G = {4, 5, 7, 10, 28, 31, 38, 40, 42}
M = {17, 32, 35, 44}
cat = {c: ('F' if c in F else 'G' if c in G else 'M' if c in M else 'C') for c in range(km.n_clusters)}
cl = pd.read_csv('outputs/main_models_loop_dev/kmeans_clusters.csv').set_index('cluster')
rows = []
for c in range(km.n_clusters):
    m = lab == c
    rows.append({'cluster': c, 'name': NAME[c], 'reading': cat[c], 'size': int(m.sum()), 'sil_mean': float(s[m].mean()),
                 'sil_median': float(np.median(s[m])), 'share_negative': float((s[m] < 0).mean()),
                 'share_TOTN': float(cl.loc[c, 'n_Talk of the Nation'] / cl.loc[c, 'size']), 'top_terms': cl.loc[c, 'top_terms']})
t = pd.DataFrame(rows).sort_values('sil_mean', ascending=False)
t.to_csv(out / 'cluster_silhouette.csv', index=False)
summ = t.groupby('reading').agg(clusters=('cluster', 'size'), loops=('size', 'sum'), sil_mean=('sil_mean', 'mean')).reset_index()
summ['loop_share'] = summ.loops / len(lab); summ.to_csv(out / 'reading_summary.csv', index=False)
print(t.to_string(), '\n', summ.to_string(), flush=True)

INK, GRID = '#343A3A', '#C1C1C1'
FILL = {'C': '#E8EFF4', 'F': '#F2F2F2', 'G': '#F9E9DC', 'M': '#F4E9E8'}
EDGE = {'C': '#657C99', 'F': '#9A9A9A', 'G': '#B6815F', 'M': '#A87978'}
LBL = {'C': 'Coherent subject', 'F': 'Format (call-in, sign-off, segment)', 'G': 'Generic talk', 'M': 'Mixed subjects'}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 12, 'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK,
                     'ytick.color': INK, 'axes.edgecolor': GRID, 'axes.spines.top': False, 'axes.spines.right': False,
                     'savefig.dpi': 200, 'savefig.bbox': 'tight'})

# Figure 1: mean silhouette per cluster, sorted, coloured by reading.
fig, ax = plt.subplots(figsize=(14, 5.2)); x = np.arange(len(t))
for i, r in enumerate(t.itertuples()):
    ax.bar(i, r.sil_mean, 0.78, color=FILL[r.reading], edgecolor=EDGE[r.reading], lw=1.4, ls='--' if r.reading == 'F' else '-')
ax.axhline(s.mean(), color='#6F7777', ls=':', lw=1.5)
ax.text(len(t) - 0.5, s.mean() + 0.012, f'all loops: {s.mean():.3f}', ha='right', fontsize=11, color='#6F7777')
ax.set_xticks(x); ax.set_xticklabels(t.cluster, fontsize=9); ax.set_xlim(-0.7, len(t) - 0.3)
ax.set_xlabel('Cluster number (sorted by mean silhouette)'); ax.set_ylabel('Mean cosine silhouette')
ax.axhline(0, color=GRID, lw=1); ax.grid(axis='y', color=GRID, ls='--', lw=.8); ax.set_axisbelow(True)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(facecolor=FILL[k], edgecolor=EDGE[k], ls='--' if k == 'F' else '-', label=LBL[k]) for k in 'CFGM'],
          frameon=False, loc='upper right', ncol=2)
plt.tight_layout(); plt.savefig(out / 'fig_cluster_silhouette.png'); plt.close()

# Figure 2: silhouette "knife" plot for the 4 best and 4 worst clusters.
pick = list(t.cluster[:4]) + list(t.cluster[-4:])
fig, ax = plt.subplots(figsize=(7.2, 6.2)); y0 = 0; ticks = []
for c in pick:
    v = np.sort(s[lab == c])[::-1]; yy = np.arange(y0, y0 + len(v))
    ax.fill_betweenx(yy, 0, v, color=FILL[cat[c]], edgecolor=EDGE[cat[c]], lw=0.8)
    ticks.append((y0 + len(v) / 2, f'#{c} {NAME[c]}')); y0 += len(v) + 40
ax.axvline(s.mean(), color='#6F7777', ls=':', lw=1.5); ax.axvline(0, color=INK, lw=1)
ax.set_yticks([a for a, _ in ticks]); ax.set_yticklabels([b for _, b in ticks]); ax.invert_yaxis()
ax.set_xlabel('Cosine silhouette of each loop'); ax.grid(axis='x', color=GRID, ls='--', lw=.8); ax.set_axisbelow(True)
plt.tight_layout(); plt.savefig(out / 'fig_silhouette_knife.png'); plt.close()

# Figure 3: t-SNE of a 4,000-loop sample; best 3 and worst 3 clusters coloured, the rest grey.
rng = np.random.default_rng(0); idx = rng.choice(len(zn), 4000, replace=False)
xy = TSNE(n_components=2, metric='cosine', init='pca', perplexity=30, random_state=0).fit_transform(zn[idx])
pd.DataFrame({'row': idx, 'cluster': lab[idx], 'x': xy[:, 0], 'y': xy[:, 1]}).to_csv(out / 'tsne_sample.csv', index=False)
best3, worst3 = list(t.cluster[:3]), list(t.cluster[-3:])
COL = dict(zip(best3, ['#657C99', '#7B8F73', '#9B85B6'])); COL.update(dict(zip(worst3, ['#B6815F', '#A87978', '#B69A58'])))
fig, ax = plt.subplots(figsize=(7.2, 6.2)); li = lab[idx]
rest = ~np.isin(li, best3 + worst3)
ax.scatter(xy[rest, 0], xy[rest, 1], s=5, color='#DCE2E8', lw=0)
for c in best3 + worst3:
    m = li == c; ax.scatter(xy[m, 0], xy[m, 1], s=14, color=COL[c], lw=0, label=f'#{c} {NAME[c]} ({"best" if c in best3 else "worst"})')
ax.set_xticks([]); ax.set_yticks([]); [sp.set_visible(False) for sp in ax.spines.values()]
ax.legend(frameon=False, loc='upper center', bbox_to_anchor=(0.5, -0.01), ncol=2, fontsize=11, markerscale=2)
plt.tight_layout(); plt.savefig(out / 'fig_tsne_best_worst.png'); plt.close()
print('saved', out, flush=True)
