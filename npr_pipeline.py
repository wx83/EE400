#!/usr/bin/env python3
"""NPR project: pilot -> topic discovery -> human mapping -> validation -> locked evaluation.
All CSV/JSON outputs are empirical except files explicitly named template.
"""
from pathlib import Path
import argparse, hashlib, html, itertools, json, re, sys, shutil, urllib.request, zipfile
import joblib
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.feature_extraction.text import CountVectorizer,TfidfTransformer,ENGLISH_STOP_WORDS
from sklearn.decomposition import LatentDirichletAllocation,NMF,TruncatedSVD
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score,precision_recall_fscore_support,f1_score,cohen_kappa_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

PROGRAMS=['Morning Edition','All Things Considered','Talk of the Nation']
CATEGORIES=['POLITICS','WORLD','BUSINESS','HEALTH','SCI_TECH','CULTURE','SOCIETY','ENVIRONMENT','OTHER']
LABEL_DEFS={
 'POLITICS':'Elections, government, public policy and legal institutions. A passing politician name is insufficient.',
 'WORLD':'International affairs, conflict and diplomacy. Foreign geography alone is insufficient.',
 'BUSINESS':'Markets, employment, companies and economic policy.',
 'HEALTH':'Medicine, public health, health care and patient experience.',
 'SCI_TECH':'Scientific research, engineering and technology beyond a passing mention.',
 'CULTURE':'Arts, books, music, film, sport and cultural criticism.',
 'SOCIETY':'Education, social issues, community and substantive personal experiences.',
 'ENVIRONMENT':'Climate, ecology, conservation, natural hazards and environmental policy.',
 'OTHER':'Substantive subject outside the current codebook; explain why in notes.'}
EXTRA=set('yeah yes uh um oh okay ok really just like know think going ve ll re don didn doesn isn wasn wouldn couldn let got want well right mean sort kind thanks thank npr radio host copyright reserved unidentified soundbite laughter applause'.split())
TOKEN=re.compile(r'(?u)\b[a-zA-Z][a-zA-Z]+\b')
PROMO=re.compile(r'call us at|our (?:phone )?number is|send (?:us )?(?:an? )?e-?mail|you(?:.re| are) listening to|copyright.*national public radio',re.I)

def writejson(path,x):
 Path(path).parent.mkdir(parents=True,exist_ok=True);Path(path).write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf8')
def readjson(path):return json.loads(Path(path).read_text(encoding='utf8'))
def save_docs(df,path):
 Path(path).parent.mkdir(parents=True,exist_ok=True);df.to_json(path,orient='records',lines=True,force_ascii=False)
def docs(path):
 d=pd.read_json(path,lines=True);d['id']=d.id.astype(str);return d

def download(a):
 out=Path(a.data);out.mkdir(parents=True,exist_ok=True)
 base='https://www.kaggle.com/api/v1/datasets/download/shuyangli94/interview-npr-media-dialog-transcripts/'
 for name in ['episodes.csv','utterances.csv']:
  f=out/name
  if f.exists():print('Existing:',f);continue
  tmp=out/(name+'.partial');print('Downloading',name,flush=True)
  try:urllib.request.urlretrieve(base+name,tmp)
  except Exception:tmp.unlink(missing_ok=True);raise
  if zipfile.is_zipfile(tmp):
   with zipfile.ZipFile(tmp) as z:
    candidates=[n for n in z.namelist() if Path(n).name==name]
    if len(candidates)!=1:raise ValueError('Unexpected Kaggle archive. Download the CSV manually.')
    with z.open(candidates[0]) as src,f.open('wb') as dst:shutil.copyfileobj(src,dst)
   tmp.unlink()
  else:
   first=tmp.open('rb').read(100)
   if b'<html' in first.lower() or b'<!doctype' in first.lower():raise ValueError('Kaggle returned HTML. Download manually while signed in.')
   tmp.rename(f)
  required={'id','program','title','episode_date'} if name=='episodes.csv' else {'episode','episode_order','speaker','utterance'}
  if not required.issubset(pd.read_csv(f,nrows=0).columns):raise ValueError('Unexpected CSV schema: '+name)
  print('Saved',f,flush=True)

HOST=re.compile(r'\bhost\b',re.I)
def eligible_meta(a):
 meta=pd.read_csv(Path(a.data)/'episodes.csv',dtype={'id':str});meta['year']=pd.to_datetime(meta.episode_date,errors='coerce').dt.year
 meta=meta[meta.program.isin(PROGRAMS)&meta.year.between(a.start,a.end)].dropna(subset=['episode_date','program']).drop_duplicates('id')
 excluded=set()
 if a.exclude:
  for f in a.exclude:excluded.update(pd.read_csv(f,dtype={'id':str}).id)
 return meta[~meta.id.isin(excluded)],excluded
def load_turns(data,ids):
 parts=[]
 for ch in pd.read_csv(Path(data)/'utterances.csv',chunksize=150000,dtype={'episode':str}):
  parts.append(ch[ch.episode.isin(ids)].copy())
 turns=pd.concat(parts,ignore_index=True).sort_values(['episode','episode_order']);del parts
 turns.utterance=turns.utterance.fillna('').astype(str)
 return turns
def name_pattern(turns):
 # Built from ALL eligible episodes (not only the selected ones), exactly as in v1.
 names=turns.loc[turns.speaker.fillna('').str.contains(r'\bhost\b',case=False,regex=True),'speaker'].unique()
 hostnames=[]
 for n in names:
  n=re.sub(r'\([^)]*\)','',n).split(',')[0];n=re.sub(r'\bhost\b','',n,flags=re.I).strip()
  if len(n.split())>=2:hostnames.append(n)
 phrases=PROGRAMS+['NPR','National Public Radio','npr.org','Science Friday']+hostnames
 return re.compile('|'.join(r'\b'+re.escape(p)+r'\b' for p in sorted(set(phrases),key=len,reverse=True)),re.I)
def clean_turn(t,pat):
 """v1 turn rule. Returns None when the whole turn is dropped as promo/contact."""
 if PROMO.search(t):return None
 t=re.sub(r'https?://\S+|www\.\S+|\b\S+@\S+\b',' ',t)
 t=re.sub(r'\((?:SOUNDBITE[^)]*|LAUGHTER|APPLAUSE|UNINTELLIGIBLE)\)',' ',t,flags=re.I)
 return pat.sub(' ',t)
def html_text(t):return html.unescape(re.sub('<[^>]+>',' ',t))

def prepare(a):
 out=Path(a.out)
 if (out/'documents.jsonl').exists():raise ValueError('Output exists. Use a new --out to preserve your split and annotations.')
 meta,excluded=eligible_meta(a);ids=set(meta.id)
 turns=load_turns(a.data,ids);pat=name_pattern(turns)
 rows=[]
 for ep,g in turns.groupby('episode',sort=False):
  original=[html_text(t) for t in g.utterance]
  raw=' '.join(original);raw_n=len(TOKEN.findall(raw))
  kept=[];dropped=[]
  for t in original:
   c=clean_turn(t,pat)
   if c is None:dropped.append(t)
   else:kept.append(c)
  clean=re.sub(r'\s+',' ',' '.join(kept)).strip();n=len(TOKEN.findall(clean))
  if raw_n<300 or n<200 or g.speaker.nunique()<2:continue
  norm=' '.join(TOKEN.findall(raw.lower()));fingerprint=hashlib.sha256(norm.encode()).hexdigest()
  rows.append({'id':str(ep),'raw_text':raw,'text':clean,'raw_words':raw_n,'clean_words':n,'turns':len(g),'speaker_labels':g.speaker.nunique(),'hash':fingerprint,'dropped_turns':len(dropped),'removed_examples':'\n'.join(dropped[:3])})
 pool=meta.merge(pd.DataFrame(rows),on='id');before=len(pool);pool=pool.sort_values('id').drop_duplicates('hash')
 included=None
 if a.include_pilot:
  included=docs(a.include_pilot)
  if not set(included.id).issubset(set(pool.id)):raise ValueError('Pilot IDs no longer eligible. Check years, exclusions and cleaning rules.')
 selected=[]
 for pi,p in enumerate(PROGRAMS):
  target=a.size//3+(pi<a.size%3);inc=pool[(pool.program==p)&pool.id.isin(set(included.id) if included is not None else set())]
  need=target-len(inc)
  if need<0:raise ValueError('Included pilot exceeds requested total.')
  candidates=pool[(pool.program==p)&~pool.id.isin(inc.id)]
  remaining=need;pieces=[inc]
  # Equal year quotas within each program, counting already included pilot records.
  years=list(range(a.start,a.end+1));quotas={y:target//len(years)+(i<target%len(years)) for i,y in enumerate(years)}
  for y in years:
   n=quotas[y]-int((inc.year==y).sum())
   if n<0:raise ValueError('Pilot year quota exceeds main quota.')
   q=candidates[candidates.year==y].sort_values('id')
   if len(q)<n:raise ValueError(f'Insufficient eligible data for {p}, {y}: need {n}, have {len(q)}')
   pieces.append(q.sample(n,random_state=a.seed+pi+y))
  selected.append(pd.concat(pieces))
 d=pd.concat(selected).sort_values(['program','year','id']).reset_index(drop=True)
 d['split']='pilot' if a.size<=120 else 'train'
 if a.size>120:
  if a.size<900:raise ValueError('Use <=120 for pilot or >=900 for main.')
  for pi,p in enumerate(PROGRAMS):
   q=d[(d.program==p)&~d.id.isin(set(included.id) if included is not None else set())].sample(frac=1,random_state=a.seed+pi)
   nv=100//3+(pi<100%3);nt=50-nv
   d.loc[q.index[:nt],'split']='test';d.loc[q.index[nt:nt+nv],'split']='validation'
 out.mkdir(parents=True,exist_ok=True);save_docs(d,out/'documents.jsonl')
 d.drop(columns=['text','raw_text','removed_examples']).to_csv(out/'manifest.csv',index=False)
 audit=d.head(0)
 audit=d[d.split!='test'].groupby('program',group_keys=False).head(5)
 audit[['id','program','raw_words','clean_words','dropped_turns','removed_examples','raw_text','text']].to_csv(out/'cleaning_audit.csv',index=False)
 counts=pd.crosstab(d.program,d.split);counts.to_csv(out/'sample_counts.csv')
 writejson(out/'data_summary.json',{'eligible_after_exact_dedup':len(pool),'duplicates_removed':before-len(pool),'selected':len(d),'years':[a.start,a.end],'seed':a.seed,'excluded_ids':len(excluded),'raw_words_median':float(d.raw_words.median()),'clean_words_median':float(d.clean_words.median()),'rules':'raw>=300 alphabetic tokens, clean>=200, >=2 raw speaker labels. Language and completeness need manual audit.','source':'Kaggle INTERVIEW'})
 writejson(out/'codebook_template.json',LABEL_DEFS)
 print(counts.to_string());print('Saved',out,'; inspect cleaning_audit.csv before proceeding.')

def build_loops(turns,backchannel,min_words):
 """turns: list of dicts(text, words, host). One loop = host prompt turn(s) + the following interviewee turns.
 A new loop starts at a substantive host turn (> backchannel words) once the current loop already has an
 interviewee reply. Short host backchannels ("Mm-hmm.", "Right.") stay inside the current answer.
 Loops shorter than min_words are merged forward (the last one backward)."""
 loops=[];cur=None
 for t in turns:
  starts=t['host'] and t['words']>backchannel and cur is not None and cur['guest_words']>0
  if cur is None or starts:
   cur={'texts':[],'words':0,'host_words':0,'guest_words':0,'turns':0};loops.append(cur)
  cur['texts'].append(t['text']);cur['words']+=t['words'];cur['turns']+=1
  cur['host_words' if t['host'] else 'guest_words']+=t['words']
 def cat(x,y):return {'texts':x['texts']+y['texts'],**{k:x[k]+y[k] for k in ['words','host_words','guest_words','turns']}}
 merged=[];buf=None
 for L in loops:
  buf=L if buf is None else cat(buf,L)
  if buf['words']>=min_words:merged.append(buf);buf=None
 if buf is not None:
  if merged:merged[-1]=cat(merged[-1],buf)
  else:merged.append(buf)
 return merged

def segment(a):
 """Split each selected transcript (documents.jsonl, split unchanged) into host->interviewee loops."""
 out=Path(a.out)
 if out.exists():raise ValueError('Segments file exists; choose a new --out.')
 d=docs(a.documents);meta,_=eligible_meta(a)
 if not set(d.id).issubset(set(meta.id)):raise ValueError('Documents are not a subset of the eligible pool; use the same --start/--end/--exclude as prepare.')
 # The name-stripping pattern must come from the same full eligible pool as prepare, so cleaned text matches v1.
 turns=load_turns(a.data,set(meta.id));pat=name_pattern(turns);turns=turns[turns.episode.isin(set(d.id))]
 info=d.set_index('id');rows=[];checks=[]
 for ep,g in turns.groupby('episode',sort=False):
  spk=g.speaker.fillna('').astype(str).tolist();host=[bool(HOST.search(x)) for x in spk];source='label'
  if not any(host):
   first=spk[0];host=[x==first for x in spk];source='first_speaker'
  kept=[]
  for t,h in zip(g.utterance,host):
   c=clean_turn(html_text(t),pat)
   if c is None:continue
   c=re.sub(r'\s+',' ',c).strip()
   if c:kept.append({'text':c,'words':len(TOKEN.findall(c)),'host':h})
  loops=build_loops(kept,a.backchannel_words,a.min_loop_words)
  joined=' '.join(' '.join(L['texts']) for L in loops)
  checks.append({'id':ep,'host_source':source,'text_matches_documents':joined==info.loc[ep,'text'],'loops':len(loops)})
  r=info.loc[ep]
  for i,L in enumerate(loops):
   rows.append({'segment_id':f'{ep}_L{i:03d}','parent_id':str(ep),'loop_index':i,'n_loops':len(loops),'split':r.split,'program':r.program,'year':int(r.year),'title':r.title,
    'text':' '.join(L['texts']),'words':L['words'],'host_words':L['host_words'],'guest_words':L['guest_words'],'turns':L['turns'],'host_source':source})
 seg=pd.DataFrame(rows);chk=pd.DataFrame(checks)
 missing=set(d.id)-set(seg.parent_id)
 if missing:raise ValueError(f'{len(missing)} documents produced no loops, e.g. {sorted(missing)[:3]}')
 bad=int((~chk.text_matches_documents).sum())
 if bad:raise ValueError(f'{bad} documents: concatenated loops differ from documents.jsonl text (cleaning drift).')
 save_docs(seg,out)
 per=seg.groupby('parent_id').agg(split=('split','first'),program=('program','first'),loops=('loop_index','size'),median_loop_words=('words','median'))
 per.to_csv(out.with_name(out.stem+'_per_document.csv'))
 writejson(out.with_name(out.stem+'_summary.json'),{'unit':'host->interviewee loop','documents':len(d),'segments':len(seg),
  'backchannel_words':a.backchannel_words,'min_loop_words':a.min_loop_words,
  'loops_per_document':per.loops.describe().round(2).to_dict(),'words_per_loop':seg.words.describe(percentiles=[.1,.5,.9]).round(1).to_dict(),
  'segments_by_split':seg.split.value_counts().to_dict(),'segments_by_program':seg.program.value_counts().to_dict(),
  'single_loop_documents_by_program':per.assign(one=per.loops.eq(1)).groupby('program').one.mean().round(3).to_dict(),'loops_without_guest_words':int((seg.guest_words==0).sum()),'loops_without_host_words':int((seg.host_words==0).sum()),
  'host_source_documents':chk.host_source.value_counts().to_dict(),'text_reproduction_check':'all documents: concatenated loops == documents.jsonl text',
  'rule':'Split is inherited from the parent transcript; never split loops of one transcript across train/validation/test.'})
 print(seg.groupby('split').size().to_string());print('Saved',out)

def select_kmeans(z,ks,seeds,rule='silhouette',min_ari=0.8,sample=5000):
 """Choose the number of K-means clusters on the TRAINING LSA space only.
 Rows are L2-normalised so Euclidean K-means approximates cosine (spherical) K-means.
 rule='silhouette' (default): highest mean cosine silhouette across seeds; ties -> smaller k.
 rule='stable': among k whose seed stability (mean pairwise ARI over seeds) >= min_ari, take the
 highest mean cosine silhouette; if no k is that stable, take the most stable k (with a warning).
 Note: on NPR TF-IDF/LSA the silhouette keeps rising up to k~40 and peaks only at k~50-60 (main train:
 loop unit peak k=50, document unit peak k=60), so the candidate range must extend well past that, or the
 choice is just the search boundary (a warning is printed in that case)."""
 from sklearn.metrics import adjusted_rand_score
 zn=z/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-12);n=len(zn)
 ks=[k for k in ks if 2<=k<n];rows=[]
 if not ks:raise ValueError('No valid K-means k (need 2 <= k < n).')
 for k in ks:
  labs=[]
  for seed in seeds:
   km=KMeans(n_clusters=k,n_init=10,random_state=seed).fit(zn);labs.append(km.labels_)
   sil=float(silhouette_score(zn,km.labels_,metric='cosine',sample_size=min(sample,n),random_state=seed))
   rows.append({'k':k,'seed':seed,'cosine_silhouette':sil,'inertia':float(km.inertia_),'min_cluster_size':int(np.bincount(km.labels_).min())})
  ari=[adjusted_rand_score(x,y) for x,y in itertools.combinations(labs,2)]
  for r in rows[-len(seeds):]:r['seed_stability_ari']=float(np.mean(ari)) if ari else np.nan
 tab=pd.DataFrame(rows);summ=tab.groupby('k').agg(silhouette_mean=('cosine_silhouette','mean'),silhouette_std=('cosine_silhouette','std'),inertia_mean=('inertia','mean'),seed_stability_ari=('seed_stability_ari','first'),min_cluster_size=('min_cluster_size','min')).reset_index()
 pool=summ
 if rule=='stable':
  pool=summ[summ.seed_stability_ari>=min_ari]
  if pool.empty or len(seeds)<2:
   print(f'WARNING: no k reaches seed ARI >= {min_ari}; using the most stable k.',flush=True)
   pool=summ[summ.seed_stability_ari==summ.seed_stability_ari.max()]
 best=int(pool.sort_values(['silhouette_mean','k'],ascending=[False,True]).iloc[0].k)
 if best==max(ks) and len(ks)>1:print(f'WARNING: K-means k={best} is the largest candidate; silhouette may still be rising. Widen --kmeans-k or choose k by inspection.',flush=True)
 final=KMeans(n_clusters=best,n_init=20,random_state=42).fit(zn)
 return final,zn,tab,summ,best

def load_segments(path,d):
 sg=pd.read_json(path,lines=True,dtype={'parent_id':str,'segment_id':str})
 sg['parent_id']=sg.parent_id.astype(str)
 # Segments must inherit the parent split, so a transcript can never straddle train/validation/test.
 m=sg.merge(d[['id','split']].rename(columns={'id':'parent_id','split':'doc_split'}),on='parent_id',how='left')
 if m.doc_split.isna().any() or (m.doc_split!=m.split).any():raise ValueError('Segments do not match documents.jsonl parent IDs/splits.')
 return sg

def coherence(topics,binary):
 # Explicit DOCUMENT-level NPMI, not sliding-window c_npmi.
 n=binary.shape[0];df=np.asarray(binary.sum(0)).ravel()/n;vals=[]
 for top in topics:
  pairs=[]
  for i,j in itertools.combinations(top,2):
   p=float(binary[:,i].multiply(binary[:,j]).sum()/n)
   pairs.append(-1. if p==0 else float(np.log(p/(df[i]*df[j]))/max(-np.log(p),1e-12)))
  vals.append(float(np.mean(pairs)))
 return vals

def top_indices(h,n=10):return [np.argsort(row)[::-1][:min(n,len(row))].tolist() for row in h]
def stability(tops):
 vals=[]
 for aa,bb in itertools.combinations(tops,2):
  s=np.array([[len(set(a)&set(b))/len(set(a)|set(b)) for b in bb] for a in aa]);i,j=linear_sum_assignment(-s);vals.append(float(s[i,j].mean()))
 return float(np.mean(vals)) if vals else None

def fit(a):
 d=docs(a.documents);out=Path(a.out)
 if (out/'artifacts.joblib').exists():raise ValueError('Fit output exists. Use a new --out instead of overwriting maps or models.')
 trparents=d[d.split.isin(['pilot','train'])].copy();parent_ids=trparents.id.tolist()
 if a.unit=='loop':
  if not a.segments:raise ValueError('--unit loop needs --segments (run the segment command first).')
  sg=load_segments(a.segments,d)
  tr=sg[sg.parent_id.isin(set(parent_ids))].copy();va=sg[sg.parent_id.isin(set(d[d.split=='validation'].id))].copy()
  tr['id']=tr.segment_id
 else:tr=trparents;va=d[d.split=='validation'].copy()
 out.mkdir(parents=True,exist_ok=True)
 vec=CountVectorizer(token_pattern=r'(?u)\b[a-zA-Z][a-zA-Z]+\b',stop_words=sorted(set(ENGLISH_STOP_WORDS)|EXTRA),min_df=2,max_df=.9,max_features=10000)
 cnt=vec.fit_transform(tr.text);trans=TfidfTransformer();tf=trans.fit_transform(cnt);binary=cnt.copy();binary.data[:]=1
 if min(cnt.shape)<max(a.topics)+1:raise ValueError('Too few training documents/features. Reduce K or inspect cleaning.')
 terms=vec.get_feature_names_out();rows=[];topicrows=[];models={};scores={};maps={};examples=[]
 for k in a.topics:
  for kind in ['lda','nmf']:
   alltop=[];metricrows=[]
   for seed in a.seeds:
    m=LatentDirichletAllocation(n_components=k,max_iter=a.iterations,learning_method='batch',random_state=seed) if kind=='lda' else NMF(n_components=k,init='random',max_iter=800,random_state=seed)
    xx=cnt if kind=='lda' else tf;w=m.fit_transform(xx);h=m.components_;ti=top_indices(h);alltop.append(ti);key=f'{kind}_k{k}_seed{seed}';models[key]=m
    cp=coherence(ti,binary);div=len(set(sum(ti,[])))/sum(len(t) for t in ti)
    row={'model':kind,'k':k,'seed':seed,'document_npmi':float(np.mean(cp)),'topic_diversity':div,'stability_jaccard':np.nan,'reconstruction_error':float(m.reconstruction_err_) if kind=='nmf' else np.nan,'validation_perplexity':float(m.perplexity(vec.transform(va.text))) if kind=='lda' and len(va) else np.nan}
    rows.append(row);metricrows.append(row)
    # Only the first requested seed is the category-mapping candidate. Keep it fixed.
    if seed==a.seeds[0]:
     norm=w/np.maximum(w.sum(1,keepdims=True),1e-12);scores[key]=norm;maps[key]={str(i):[] for i in range(k)}
     for i,top in enumerate(ti):
      topicrows.append({'model_key':key,'topic':i,'top_words':', '.join(terms[top]),'document_npmi':cp[i]})
      for j in np.argsort(w[:,i])[::-1][:3]:examples.append({'model_key':key,'topic':i,'id':tr.iloc[j].id,'parent_id':tr.iloc[j].get('parent_id',tr.iloc[j].id),'title':tr.iloc[j].title,'program':tr.iloc[j].program,'weight':norm[j,i],'text':tr.iloc[j].text})
   st=stability(alltop)
   for row in metricrows:row['stability_jaccard']=st
 # LSA is a signed representation, followed by K-means only as a complementary view.
 # The number of clusters is selected on the training LSA space (see select_kmeans), not taken from the topic K.
 dims=min(50,tf.shape[0]-1,tf.shape[1]-1);svd=TruncatedSVD(n_components=dims,random_state=42);z=svd.fit_transform(tf)
 km,zn,kmtab,kmsum,best=select_kmeans(z,a.kmeans_k,a.seeds,a.kmeans_rule,a.kmeans_min_ari);cl=km.labels_
 sil=float(silhouette_score(zn,cl,metric='cosine',sample_size=min(5000,len(zn)),random_state=42))
 kmtab.to_csv(out/'kmeans_selection_runs.csv',index=False);kmsum.to_csv(out/'kmeans_selection.csv',index=False)
 fig,ax=plt.subplots(1,3,figsize=(13,3.6))
 ax[0].errorbar(kmsum.k,kmsum.silhouette_mean,yerr=kmsum.silhouette_std,marker='o');ax[0].set_ylabel('Cosine silhouette (train LSA)')
 ax[1].plot(kmsum.k,kmsum.inertia_mean,marker='o');ax[1].set_ylabel('Inertia (elbow)')
 ax[2].plot(kmsum.k,kmsum.seed_stability_ari,marker='o');ax[2].set_ylabel('Seed stability (mean ARI)')
 for x in ax:x.axvline(best,ls='--',c='grey');x.set_xlabel('k')
 plt.tight_layout();plt.savefig(out/'kmeans_selection.png',dpi=180);plt.close()
 # Cluster descriptions: centroid projected back to the vocabulary, plus the 3 members closest to the centroid.
 cent=km.cluster_centers_@svd.components_;crow=[];cex=[]
 for c in range(best):
  idx=np.where(cl==c)[0];top=np.argsort(cent[c])[::-1][:10]
  crow.append({'cluster':c,'size':len(idx),'share':len(idx)/len(cl),'top_terms':', '.join(terms[top]),**{'n_'+p:int((tr.program.iloc[idx]==p).sum()) for p in PROGRAMS}})
  sims=zn[idx]@(km.cluster_centers_[c]/max(np.linalg.norm(km.cluster_centers_[c]),1e-12))
  for j in idx[np.argsort(sims)[::-1][:3]]:cex.append({'cluster':c,'id':tr.iloc[j].id,'parent_id':tr.iloc[j].get('parent_id',tr.iloc[j].id),'title':tr.iloc[j].title,'program':tr.iloc[j].program,'cosine_to_centroid':float(zn[j]@(km.cluster_centers_[c]/max(np.linalg.norm(km.cluster_centers_[c]),1e-12))),'text':tr.iloc[j].text})
 pd.DataFrame(crow).to_csv(out/'kmeans_clusters.csv',index=False);pd.DataFrame(cex).to_csv(out/'kmeans_examples.csv',index=False)
 xnorm=float(tf.multiply(tf).sum());lsa_rel=float(np.sqrt(max(xnorm-float((z*z).sum()),0)/max(xnorm,1e-12)))
 writejson(out/'complementary_metrics.json',{'unit':a.unit,'lsa_dimensions':dims,'lsa_relative_reconstruction_error':lsa_rel,'lsa_explained_variance_ratio_sum':float(svd.explained_variance_ratio_.sum()),'kmeans_k_candidates':[int(k) for k in kmsum.k],'kmeans_k':best,'kmeans_k_at_search_boundary':bool(best==int(kmsum.k.max())),'kmeans_selection_rule':(f'max mean cosine silhouette among k with seed ARI >= {a.kmeans_min_ari} (fallback: most stable k)' if a.kmeans_rule=='stable' else 'max mean cosine silhouette')+' over seeds on L2-normalised training LSA; ties -> smaller k','kmeans_cosine_silhouette':sil,'note':'Silhouette uses LSA representation; LDA perplexity and NMF/SVD errors are different objectives. High-dimensional text silhouettes are low and often favour small k: read kmeans_selection.csv/png and kmeans_clusters.csv before relying on the chosen k.'})
 pd.DataFrame(rows).to_csv(out/'topic_metrics.csv',index=False);pd.DataFrame(topicrows).to_csv(out/'topic_keywords.csv',index=False);pd.DataFrame(examples).to_csv(out/'topic_examples.csv',index=False)
 writejson(out/'topic_category_map.template.json',maps)
 joblib.dump({'vectorizer':vec,'tfidf':trans,'models':models,'svd':svd,'kmeans':km,'training_ids':parent_ids,'training_segment_ids':tr.id.tolist() if a.unit=='loop' else None,'unit':a.unit,'categories':CATEGORIES},out/'artifacts.joblib')
 writejson(out/'fit_settings.json',{'unit':a.unit,'segments':a.segments,'segments_sha256':filehash(a.segments) if a.segments else None,'topics':a.topics,'seeds':a.seeds,'iterations':a.iterations,'kmeans_k':a.kmeans_k,'train_n':len(tr),'train_parent_documents':len(parent_ids),'validation_n':len(va),'test_used':False})
 # Blinded pilot sheet has no model suggestions.
 sheet=trparents[['id','title','text']].copy();sheet['categories']='';sheet['status']='pending';sheet['evidence']='';sheet['notes']='';sheet.to_csv(out/'pilot_labels.template.csv',index=False)
 group=pd.DataFrame(rows).groupby(['model','k']).document_npmi.agg(['mean','std']);group.plot.bar(y='mean',yerr='std',legend=False,figsize=(8,4),rot=0);plt.ylabel('Document-level NPMI');plt.tight_layout();plt.savefig(out/'topic_quality.png',dpi=180);plt.close()
 print('Fitted on',len(tr),a.unit+' units from',len(parent_ids),'transcripts; K-means k =',best,'. Human work: topic_examples.csv, topic_category_map.template.json and blinded labels. No topic classification F1 exists yet.')

def annotation(a):
 d=docs(a.documents);d=d[d.split==a.split]
 if not len(d):raise ValueError('No records in requested split.')
 p=Path(a.out)
 if p.exists():raise ValueError('Annotation path exists; choose a new file.')
 d=d[['id','title','text']].copy();d['categories']='';d['status']='pending';d['evidence']='';d['notes']='';d.to_csv(p,index=False);print('Blinded sheet:',p,len(d),'records')

def labels(path,expected):
 q=pd.read_csv(path,dtype={'id':str}).fillna('')
 if q.id.duplicated().any():raise ValueError('Duplicate annotation IDs.')
 if set(q.id)!=set(expected):raise ValueError('Annotation IDs must exactly match the requested split.')
 q=q.set_index('id').loc[list(expected)]
 if not q.status.eq('complete').all():raise ValueError('Human annotations incomplete. Finish/adjudicate them before primary evaluation.')
 ys=[]
 for _,row in q.iterrows():
  lab=set(x.strip() for x in str(row.categories).split(';') if x.strip())
  if not lab or not lab.issubset(CATEGORIES):raise ValueError('Invalid or empty categories: '+str(lab))
  if 'OTHER' in lab and len(lab)>1:raise ValueError('OTHER must stand alone.')
  if not str(row.evidence).strip():raise ValueError('Each gold record needs human evidence; do not auto-fill labels.')
  ys.append([int(c in lab) for c in CATEGORIES])
 return np.array(ys),q

def topic_weights(art,key,texts):
 m=art['models'][key];cnt=art['vectorizer'].transform(texts);x=cnt if key.startswith('lda') else art['tfidf'].transform(cnt);w=m.transform(x)
 return w/np.maximum(w.sum(1,keepdims=True),1e-12)
def category_scores(art,d,mapping,key,segs=None):
 if key not in mapping:raise ValueError('Model missing from topic-category map: '+key)
 if art.get('unit','document')=='loop':
  # Loop-level topic mixtures are averaged back to the parent transcript, weighted by loop length.
  if segs is None:raise ValueError('Loop-unit model needs segments to score transcripts.')
  sg=segs[segs.parent_id.isin(set(d.id))]
  if set(sg.parent_id)!=set(d.id):raise ValueError('Some transcripts have no segments.')
  wl=topic_weights(art,key,sg.text)*np.maximum(sg.words.to_numpy(),1)[:,None]
  agg=pd.DataFrame(wl).groupby(sg.parent_id.to_numpy()).sum().loc[d.id.tolist()].to_numpy()
  w=agg/np.maximum(agg.sum(1,keepdims=True),1e-12)
 else:w=topic_weights(art,key,d.text)
 s=np.zeros((len(d),len(CATEGORIES)))
 if set(mapping[key])!=set(str(i) for i in range(w.shape[1])):raise ValueError('Map must explicitly list every topic, including ignored topics.')
 for i in range(w.shape[1]):
  cats=mapping[key][str(i)]
  if not isinstance(cats,list) or any(c not in CATEGORIES for c in cats):raise ValueError('Invalid topic category list.')
  for c in cats:s[:,CATEGORIES.index(c)]+=w[:,i]
 return s

def predict(s,t):
 p=(s>=t).astype(int)
 for row,score in zip(p,s):
  if not row.any():row[CATEGORIES.index('OTHER')]=1
  if row[:-1].any():row[-1]=0
 return p

def metrics(y,p):
 pr,rc,f,support=precision_recall_fscore_support(y,p,average=None,zero_division=0)
 active=(support>0)|p.any(axis=0)
 return {'macro_f1_supported_union':float(np.mean(f[active])),'macro_f1_fixed_codebook':float(np.mean(f)),'micro_f1':float(f1_score(y,p,average='micro',zero_division=0)),'micro_precision':float(precision_recall_fscore_support(y,p,average='micro',zero_division=0)[0]),'micro_recall':float(precision_recall_fscore_support(y,p,average='micro',zero_division=0)[1]),'per_category':[{'category':c,'precision':float(pr[i]),'recall':float(rc[i]),'f1':float(f[i]),'support':int(support[i]),'predicted_positive':int(p[:,i].sum()),'false_positive':int(((y[:,i]==0)&(p[:,i]==1)).sum()),'false_negative':int(((y[:,i]==1)&(p[:,i]==0)).sum())} for i,c in enumerate(CATEGORIES)]}

def filehash(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def freeze(a):
 out=Path(a.out)
 if out.exists():raise ValueError('Freeze destination exists. A new locked run needs a new directory.')
 art=joblib.load(Path(a.fit)/'artifacts.joblib');loop=art.get('unit','document')=='loop'
 if loop and not a.segments:raise ValueError('Loop-unit fit: pass --segments (the file used for fit).')
 out.mkdir(parents=True);d=docs(a.documents);v=d[d.split=='validation'].copy();segs=load_segments(a.segments,d) if loop else None
 if set(art['training_ids']) & set(d[d.split.isin(['validation','test'])].id):raise ValueError('Leakage: training IDs overlap validation/test IDs.')
 y,_=labels(a.labels,v.id.tolist());mp=readjson(a.mapping)
 settings={'thresholds':{},'categories':CATEGORIES,'validation_n':len(v),'selection_metric':'macro_f1_supported_union','baseline_category':CATEGORIES[int(y.sum(0).argmax())],'human_map_notice':'Mappings require human review of training examples, never test labels.'}
 for key in a.models:
  s=category_scores(art,v,mp,key,segs)
  if not any(mp[key].values()):raise ValueError('Selected model has an entirely empty mapping; complete human mapping first.')
  candidates=[]
  for t in [.1,.15,.2,.25,.3,.4,.5]:
   r=metrics(y,predict(s,t));candidates.append((r['macro_f1_supported_union'],t,r))
  best=max(candidates,key=lambda x:(x[0],x[1]));settings['thresholds'][key]=best[1];writejson(out/(key+'_validation.json'),best[2])
 shutil.copy2(Path(a.fit)/'artifacts.joblib',out/'artifacts.joblib');shutil.copy2(a.mapping,out/'topic_category_map.json');shutil.copy2(a.documents,out/'documents.jsonl')
 if loop:shutil.copy2(a.segments,out/'segments.jsonl')
 settings['unit']=art.get('unit','document');writejson(out/'lock.json',settings)
 for n in ['artifacts.joblib','topic_category_map.json','documents.jsonl']+(['segments.jsonl'] if loop else [])+['lock.json']:
  settings.setdefault('hashes',{})[n]=filehash(out/n) if n!='lock.json' else ''
 settings['hashes'].pop('lock.json');writejson(out/'lock.json',settings)
 (out/'lock.sha256').write_text(filehash(out/'lock.json'),encoding='utf8')
 print('Frozen at',out,'. Export and annotate the test sheet only now.')

def evaluate(a):
 out=Path(a.out)
 if (out/'evaluation.json').exists():raise ValueError('Evaluation exists. Do not repeatedly retune on test results.')
 lock=Path(a.lock)
 if filehash(lock/'lock.json')!=(lock/'lock.sha256').read_text(encoding='utf8').strip():raise ValueError('Locked settings changed.')
 settings=readjson(lock/'lock.json')
 for n,h in settings['hashes'].items():
  if filehash(lock/n)!=h:raise ValueError('Locked input changed: '+n)
 art=joblib.load(lock/'artifacts.joblib');d=docs(lock/'documents.jsonl');te=d[d.split=='test'].copy();segs=load_segments(lock/'segments.jsonl',d) if art.get('unit','document')=='loop' else None;y,gold=labels(a.labels,te.id.tolist());mp=readjson(lock/'topic_category_map.json');out.mkdir(parents=True,exist_ok=True)
 results={'n_test':len(te),'models':{}}
 base=np.zeros_like(y);base[:,CATEGORIES.index(settings['baseline_category'])]=1;results['models']['most_frequent_validation_category']=metrics(y,base)
 for key,t in settings['thresholds'].items():
  s=category_scores(art,te,mp,key,segs);p=predict(s,t);results['models'][key]=metrics(y,p);predtable=te[['id','program','title']].copy();predtable['gold']=[';'.join(c for c,b in zip(CATEGORIES,row) if b) for row in y];predtable['predicted']=[';'.join(c for c,b in zip(CATEGORIES,row) if b) for row in p];predtable['exact_match']=(y==p).all(1);predtable.to_csv(out/(key+'_predictions.csv'),index=False)
  # Descriptive program comparison over the full selected sample after model freeze.
  allp=predict(category_scores(art,d,mp,key,segs),t);pframe=pd.DataFrame(allp,columns=CATEGORIES);pframe['program']=d.program.to_numpy();prev=pframe.groupby('program')[CATEGORIES].mean();prev.to_csv(out/(key+'_predicted_program_prevalence.csv'))
  prev.T.plot.bar(figsize=(11,5));plt.ylabel('Fraction with predicted category');plt.tight_layout();plt.savefig(out/(key+'_program_topics.png'),dpi=180);plt.close()
  pc=pd.DataFrame(results['models'][key]['per_category']);pc.to_csv(out/(key+'_category_metrics.csv'),index=False);pc.set_index('category')[['precision','recall','f1']].plot.bar(figsize=(10,4));plt.ylim(0,1);plt.tight_layout();plt.savefig(out/(key+'_external_metrics.png'),dpi=180);plt.close()
 if bool(a.rater1)!=bool(a.rater2):raise ValueError('Supply both --rater1 and --rater2 for inter-rater agreement.')
 if a.rater2:
  y1,_=labels(a.rater1,te.id.tolist());y2,_=labels(a.rater2,te.id.tolist());results['inter_rater_kappa']={c:(None if len(np.unique(np.r_[y1[:,i],y2[:,i]]))<2 else float(cohen_kappa_score(y1[:,i],y2[:,i]))) for i,c in enumerate(CATEGORIES)};results['kappa_note']='Meaningful only when both label sets were independently recorded before discussion/adjudication. Constants yield N/A.'
 else:results['inter_rater_kappa']=None
 writejson(out/'evaluation.json',results)
 print('Saved',out/'evaluation.json','. Review false positives/negatives in prediction CSVs before writing conclusions.')

def report(a):
 fit=Path(a.fit);out=Path(a.out);out.mkdir(parents=True,exist_ok=True);m=pd.read_csv(fit/'topic_metrics.csv');s=m.groupby(['model','k']).agg(npmi=('document_npmi','mean'),diversity=('topic_diversity','mean'),stability=('stability_jaccard','first')).reset_index();s.to_csv(out/'quality_summary.csv',index=False)
 lines=['# NPR project: evidence for the next milestone','','## Automatically measured topic quality','',s.to_markdown(index=False) if __import__('importlib').util.find_spec('tabulate') else s.to_string(index=False),'','NPMI is document-level, computed on training documents. These values measure different properties; no single number establishes the best model.','',]
 if (fit/'kmeans_selection.csv').exists():
  ks=pd.read_csv(fit/'kmeans_selection.csv');cm=readjson(fit/'complementary_metrics.json')
  lines+=['## K-means cluster number (LSA view)','',f"Unit: {cm.get('unit','document')}. Selected k = {cm['kmeans_k']} ({cm['kmeans_selection_rule']}).",'',ks.round(4).to_markdown(index=False) if __import__('importlib').util.find_spec('tabulate') else ks.round(4).to_string(index=False),'','See kmeans_selection.png, kmeans_clusters.csv and kmeans_examples.csv.','']
 lines+=['## What the interviews discuss','','Read topic_keywords.csv and at least three representative interviews per retained topic. Record a human label and flag format-only factors. **No automatic claim of human-verified topic meaning is made here.**','','## External categorization','']
 if a.evaluation:
  e=readjson(a.evaluation);lines+=['Human-labeled test records: '+str(e['n_test']),'']
  for k,r in e['models'].items():lines.append(f"- {k}: micro-F1={r['micro_f1']:.3f}, supported-union macro-F1={r['macro_f1_supported_union']:.3f}, fixed-codebook macro-F1={r['macro_f1_fixed_codebook']:.3f}.")
  lines+=['','Kappa: '+('available in evaluation.json' if e.get('inter_rater_kappa') is not None else 'N/A; a second independent human annotation file was not supplied.')]
 else:lines+=['Pending human annotations and locked held-out evaluation. Do not substitute program-prediction accuracy for topic-classification F1.']
 lines+=['','## Questions that require interpretation','','1. Which factors are coherent substantive subjects, and which are introductions, names or recurring segments? Cite keywords and example IDs.','2. Which news categories occur in each program? Cite the frozen-model predicted prevalence CSV, distinguish predictions from gold labels, and discuss classification errors.','3. What does each method contribute? Use LDA mixtures, NMF terms and LSA/K-means neighborhoods as complementary views.','4. Which preprocessing errors remain? Cite cleaning_audit.csv.','5. What are the largest false-positive and false-negative categories? Cite per-category support, precision and recall.','','All full-sample program comparisons are descriptive of the selected years and records, not all NPR content or public opinion.']
 (out/'answers.md').write_text('\n'.join(lines),encoding='utf8');print('Saved',out/'answers.md')

def main():
 p=argparse.ArgumentParser(description=__doc__);sp=p.add_subparsers(dest='cmd',required=True)
 q=sp.add_parser('download');q.add_argument('--data',default='data');q.set_defaults(func=download)
 q=sp.add_parser('prepare');q.add_argument('--data',default='data');q.add_argument('--out',required=True);q.add_argument('--size',type=int,default=100);q.add_argument('--start',type=int,default=2010);q.add_argument('--end',type=int,default=2012);q.add_argument('--seed',type=int,default=2026);q.add_argument('--exclude',nargs='*');q.add_argument('--include-pilot');q.set_defaults(func=prepare)
 q=sp.add_parser('segment');q.add_argument('--data',default='data');q.add_argument('--documents',required=True);q.add_argument('--out',required=True);q.add_argument('--start',type=int,default=2010);q.add_argument('--end',type=int,default=2012);q.add_argument('--exclude',nargs='*');q.add_argument('--backchannel-words',type=int,default=5,help='host turns with <= this many words do not open a new loop');q.add_argument('--min-loop-words',type=int,default=50,help='shorter loops are merged into the next one');q.set_defaults(func=segment)
 q=sp.add_parser('fit');q.add_argument('--documents',required=True);q.add_argument('--unit',choices=['document','loop'],default='document');q.add_argument('--segments');q.add_argument('--kmeans-k',type=int,nargs='+',default=[2,3,4,5,6,8,10,12,15,20,25,30,40,50,60,80,100,150]);q.add_argument('--kmeans-rule',choices=['silhouette','stable'],default='silhouette');q.add_argument('--kmeans-min-ari',type=float,default=0.8);q.add_argument('--out',required=True);q.add_argument('--topics',type=int,nargs='+',default=[6,8]);q.add_argument('--seeds',type=int,nargs='+',default=[0,1,2,3,4]);q.add_argument('--iterations',type=int,default=20);q.set_defaults(func=fit)
 q=sp.add_parser('annotation');q.add_argument('--documents',required=True);q.add_argument('--split',choices=['pilot','validation','test'],required=True);q.add_argument('--out',required=True);q.set_defaults(func=annotation)
 q=sp.add_parser('freeze');q.add_argument('--documents',required=True);q.add_argument('--fit',required=True);q.add_argument('--mapping',required=True);q.add_argument('--labels',required=True);q.add_argument('--models',nargs='+',required=True);q.add_argument('--segments');q.add_argument('--out',required=True);q.set_defaults(func=freeze)
 q=sp.add_parser('evaluate');q.add_argument('--lock',required=True);q.add_argument('--labels',required=True);q.add_argument('--rater1');q.add_argument('--rater2');q.add_argument('--out',required=True);q.set_defaults(func=evaluate)
 q=sp.add_parser('report');q.add_argument('--fit',required=True);q.add_argument('--evaluation');q.add_argument('--out',required=True);q.set_defaults(func=report)
 a=p.parse_args()
 try:a.func(a)
 except (ValueError,FileNotFoundError) as e:p.exit(2,'ERROR: '+str(e)+'\n')
if __name__=='__main__':main()
