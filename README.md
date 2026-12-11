# EE 400/598 Final Project: What do NPR interviews talk about?

Topic discovery and zero-shot categorization of 1,500 NPR interview transcripts
(Morning Edition, All Things Considered, Talk of the Nation; 2010-2012), cut into
13,510 host-to-guest "loops". Methods compared: k-means on LSA, LDA, NMF, BERTopic,
zero-shot NLI (bart-large-mnli) and embedding similarity (all-MiniLM-L6-v2).

The final report (IEEE format) is in `submissions/submission_final_report/ieee_report/main.tex`;
the final presentation deck sources are in `submissions/submission_final_report/project/`.

## What is and is not in this repository

**Included**
- `*.py`, `*.sbatch`, `requirements.txt`: the full pipeline and the Slurm scripts used on the UW Tillicum cluster.
- `outputs/`: every metric, sweep, keyword list, topic profile, prediction file and decision log
  (`outputs/decision_log.md`, `outputs/results_summary.md`). Example loops are referenced by
  transcript id and title only.
- `submissions/`: milestone deliverables (workflow PDF/DOCX, Milestone 4 report, slide decks, final IEEE report and figures).
- `logs/`: Slurm job logs.

**Not included (on purpose)**
- Raw and cleaned transcript text (`data/`, `outputs/*/documents.jsonl`, `segments_loop.jsonl`,
  `cleaning_audit.csv`, label sheets with a `text` column). The INTERVIEW corpus is NPR copyrighted
  material; download it from Kaggle (`shuyangli94/interview-npr-media-dialog-transcripts`) and place
  `episodes.csv` and `utterances.csv` under `data/` to reproduce.
- Fitted model binaries (`artifacts.joblib`), cached embeddings (`*.npy`), virtual environments and
  Hugging Face model weights.

## Reproducing

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
sbatch run_main.sbatch          # sample, clean, segment, split, fit LDA/NMF/k-means (npr_pipeline.py)
sbatch run_ksweep.sbatch        # LDA/NMF K sweep on loops (k_sweep_loops.py)
sbatch run_kmeans_silprof.sbatch# k-means silhouette profile (kmeans_silhouette_profile.py)
sbatch run_bert_zeroshot.sbatch # BERTopic (bertopic_loops.py) and zero-shot NLI / embedding (zeroshot_nli.py)
```

All jobs were sized for a single H200 MIG slice or one full H200 under the `debug`/`normal` QoS;
adjust the `#SBATCH` headers for another cluster.

## Disclosures

- Validation and test reference labels are **LLM-generated (Claude) from the codebook, not human gold**;
  all F1 values measure agreement with that labelling. Cohen's kappa is N/A (single annotator).
- Topic-to-category maps, cluster readings and the 30-transcript cleaning-audit pre-fill were drafted
  by Claude and reviewed by the student. The audit was completed after the frozen models were evaluated.
- The held-out test split (50 transcripts) was decoded exactly once.
- `README_milestone2_zh.md` is the original Chinese working README from Milestone 2, kept for provenance.
