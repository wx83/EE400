# NPR Topic Discovery and Categorization

*Project Workflow, Complete Draft (revised after the first full pipeline run)*

Weihan Xu | EE400/EE598 | Project Milestone 2 | November 15, 2026

This document describes each of the twelve numbered stages in the companion workflow PDF. It is a revision of the first draft: the whole pipeline has now been run once end to end (version v1), so each stage states what it does, what it produced, how it iterates, and what counts as evidence of success. Work that remains is written as plan. Numbers below come from the run logs and output files in the project repository.

> **Use of AI assistance in this project (disclosed)**
>
> - Evaluation reference labels for the 100 validation and 50 test records are LLM-generated reference labels (Claude), not human annotations. One model applied the codebook, so Cohen's kappa is not available. I still need to confirm with the instructor that LLM-generated evaluation labels are acceptable.
> - An AI assistant (Claude) drafted three development decisions at my request: the choice of K = 8, keeping the v1 cleaning rules, and the topic-to-category mapping. Each decision and its evidence is recorded in decision_log.md before the test set was used.
> - The 30-record cleaning audit was pre-filled by Claude and confirmed by me. It was completed after the v1 evaluation, so its findings feed the next version rather than v1.

> **[Insert image here]** `images/fig1_workflow_overview.png`

![Figure 1. Complete workflow (stages 01-12) with v1 status; page 1 of the workflow PDF.](images/fig1_workflow_overview.png)

*Figure 1. Complete workflow (stages 01-12) with v1 status; page 1 of the workflow PDF.*

### Status at a glance

| Stage | Status (v1) | Key evidence |
|---|---|---|
| 01 Problem formulation | Done | Problem statement and four questions; success split into model and project level |
| 02 Data collection | Done | 15,810 eligible records; pilot 100 (34/33/33); main 1,500 (500 per program) |
| 03 Data cleaning | Done, revision planned | Rules applied; 30-record audit: 13/30 recommend a rule change (11 of 12 TOTN) |
| 04 Data segmentation | Done | One parent document per transcript record; no chunking |
| 05 Data preprocessing | Done | Alphabetic tokens, stopwords and filler list; no lemmatization |
| 06 Vectorization | Done | Count and TF-IDF fit on 1,350 training records only |
| 07 Exploratory training | Done | LDA and NMF, K = 6/8 on pilot, K = 8 on main, 5 seeds; LSA + K-means |
| 08 Exploratory evaluation | Done | NMF K = 8: NPMI 0.325, stability 0.778; K choice logged |
| 09 Category development | Done (one pass) | 9-code codebook; mapping for nmf_k8 and lda_k8 with reasons |
| 10 Classification evaluation | Done (v1 frozen) | Test n = 50: NMF micro-F1 0.561 vs baseline 0.258 |
| 11 Project evaluation | Draft answers | Questions answered with stated limits; TOTN format effect identified |
| 12 Data visualization | Partly done | Quality, per-category and program charts produced; final figure set planned |

## 01 Problem Formulation

**Problem.** NPR has more interview transcripts than anyone can summarize by reading. The project builds a reproducible, codebook-guided workflow that discovers interpretable topics, maps them to a small news-category codebook, and assigns one to three categories to each transcript. The validated categories are then used to compare Morning Edition (ME), All Things Considered (ATC) and Talk of the Nation (TOTN).

**Driving questions.**
- **Q1** Which substantive topics appear, and which apparent topics are only names, introductions or recurring segments?
- **Q2** Can the system assign the right categories to transcripts it has not seen, and where are its false positives and false negatives?
- **Q3** Under the same sampling rules, how does category prevalence differ across the three programs?
- **Q4** What does each method (LDA, NMF, LSA/K-means) contribute to the task?

**Evidence of success.** Q1 is answered with keywords and example record IDs, Q2 with held-out precision, recall and F1 against reference labels, Q3 with the frozen model's predicted prevalence read alongside its per-category error rates, and Q4 with the role each method plays. The earlier program-name accuracy (65.7%) answers a different question and is not used as evidence of topic categorization.

## 02 Data Collection

**Source and scope.** episodes.csv and utterances.csv from the INTERVIEW NPR Media Dialog Transcripts dataset [1, 2], joined on episode ID and ordered by turn. The study period is 2010-2012, the years all three programs share (TOTN coverage ends in 2013). The 1,500 IDs used in an earlier exploratory run are excluded so that test records are new to me.

**What was done.** After eligibility filtering and exact de-duplication, 15,810 records were available (1 duplicate removed). A 100-record pilot (34/33/33 by program, about 11 per program-year) was drawn first. The main sample of 1,500 records (500 per program, about 167 per program-year) contains the pilot in its training split. The split was fixed once and never redrawn.

| Partition | Records | Per program (ATC/ME/TOTN) | Use |
|---|---|---|---|
| Train | 1,350 | 450 / 450 / 450 | Fit vocabulary and topic models; includes the pilot |
| Validation | 100 | 33 / 34 / 33 | Develop mappings and choose thresholds |
| Test | 50 | 17 / 16 / 17 | Read and labeled only after the analysis was frozen; evaluated once |

## 03 Data Cleaning

**Rules (v1).** HTML removal; deletion of whole turns that match promo or contact patterns ("call us at", "you're listening to", "send us an e-mail", copyright lines); removal of program names, NPR and full host names; removal of URLs, e-mail addresses and stage directions; eligibility of at least 300 raw words, at least 200 cleaned words and two speaker labels; exact de-duplication by text hash. Raw and cleaned text are both kept. In the main sample the median length went from 775 raw to 765 cleaned words.

**Audit.** Thirty pilot records were checked: five per program from the cleaning-audit file and fifteen at random. Answers were pre-filled by Claude and confirmed by me.

| Audit question | Result (n = 30) |
|---|---|
| Usable English news or interview content | 30 / 30 |
| Promo rule deleted substantive text | 3 / 30 (listener emails, tweets and a caller introduction deleted with the promo turn) |
| Residual format dominates the cleaned text | 14 / 30, mostly TOTN call-in boilerplate inside longer host turns (phone 800-989-8255, sciencefriday.com, @scifri) |
| Fragment or length issue | 5 / 30 |
| Near-duplicate or rebroadcast | 0 / 30 |
| Decision | keep rules 17, revise rules 13 (11 of the 12 TOTN records), exclude 0 |

**Automated checks.** On the full main sample, an 8-word shingle comparison found 3 near-duplicate pairs, all inside the training split (no train-test leakage). The TOTN "Political Junkie" opening montage survives in 47 records but did not reach any top-10 keyword list.

**Iteration.** The audit came after the v1 evaluation, so v1 keeps the original rules and reports this noise as a limitation. The planned v2 rules remove promo sentences instead of whole turns and add patterns for phone numbers, bare web domains, @handles, "Unidentified Man/Woman" labels and TOTN segment boilerplate. Because the v1 test records have been seen, v2 will be evaluated on a new, untouched test set.

## 04 Data Segmentation

The unit of analysis is one transcript record: its utterances are ordered by turn and joined into a single parent document. A record can be a broadcast segment rather than a whole show, and no text crosses record boundaries. Count and TF-IDF models need no fixed context window, so the full cleaned transcript is used instead of fixed-length chunks or the first 400 words. If chunking is added later (for example for embedding models), records will be split by parent ID before chunking and results aggregated back to the parent.

## 05 Data Preprocessing

Tokens are lowercase alphabetic strings of two or more letters, so numbers are ignored. Removed: the scikit-learn English stopword list, conversational fillers (yeah, um, okay, really, ...) and leftover format words (soundbite, laughter, copyright, host, ...). v1 uses no lemmatization; it would be added only as a documented pilot variant. The same rules apply to every program, and validation and test text never shape the stopword list.

## 06 Data Embedding and Vectorization

A CountVectorizer is fit on the 1,350 training records only (terms in at least 2 documents and at most 90% of documents, up to 10,000 terms). Its counts feed LDA. A TF-IDF transform of the same vocabulary feeds NMF and LSA. Validation and test records are only transformed. Titles and program names stay as metadata and are never prediction features. The fitted vocabulary and models are saved with the run, and the frozen copy is protected by file hashes.

## 07 Exploratory Model Training

| Method | Input | Role in the workflow | Not interpreted as |
|---|---|---|---|
| LDA | Counts | Topic mixtures within one document | Human news categories |
| NMF | TF-IDF | Sharp keyword factors used for naming and mapping | Calibrated probabilities |
| LSA + K-means | TF-IDF | Neighborhoods of similar records and anomalies | Program labels or ground truth |

**What was done.** Pilot: LDA (batch, 20 iterations) and NMF (random initialization, up to 800 iterations) with K = 6 and 8 and five seeds each, plus a 50-dimensional LSA with K-means. Main: the chosen K = 8 refit on the 1,350 training records with seeds 0-4. Seed 0 of each method was fixed in advance as the classification candidate; the other seeds measure stability.

## 08 Exploratory Model Evaluation and Iteration

| Run | Model | K | Doc. NPMI | Diversity | Stability | Model-specific |
|---|---|---|---|---|---|---|
| Pilot (100) | LDA | 6 | 0.083 | 0.637 | 0.403 | no validation split |
| Pilot (100) | LDA | 8 | 0.078 | 0.620 | 0.357 | no validation split |
| Pilot (100) | NMF | 6 | 0.245 | 0.960 | 0.645 |  |
| Pilot (100) | NMF | 8 | 0.220 | 0.963 | 0.767 |  |
| Main (1,350) | LDA | 8 | 0.135 | 0.615 | 0.499 | validation perplexity 13,745 |
| Main (1,350) | NMF | 8 | 0.325 | 0.922 | 0.778 | reconstruction error 35.04 |

Document-level NPMI is computed on training documents. Stability is the mean top-10 Jaccard overlap across the five seeds after Hungarian matching. LSA/K-means on main: cosine silhouette 0.081 (pilot 0.064). Perplexity, reconstruction error and silhouette measure different objectives and are never compared across methods.

**Decision and iteration.** K = 8 was chosen for main because NMF is clearly more stable at K = 8 (0.767 vs 0.645) at a small coherence cost, diversity is unchanged, and eight topics can cover the eight substantive codebook categories. The main-run NMF topics are readable: 2012 campaign, Congress and parties, music, the Middle East, education, the Afghanistan-Pakistan war, the economy, and one generic conversational factor. When a topic is dominated by names or broadcast format, the loop returns to cleaning (03) or preprocessing (05) before any classification work.

## 09 Classification Model Development

**Codebook.** A project codebook (not an official NPR taxonomy [3]) defines what counts as substantive evidence. Each record receives one to three codes, and a name or passing mention is not enough. OTHER must stand alone.

| Code | Subject area |
|---|---|
| POLITICS | Elections, government, public policy and law |
| WORLD | International affairs, diplomacy and conflict (foreign geography alone is not enough) |
| BUSINESS | Markets, employment, companies and economic policy |
| HEALTH | Medicine, public health and health care |
| SCI_TECH | Scientific research, engineering and technology |
| CULTURE | Arts, books, music, film and sport |
| SOCIETY | Education, social issues, community and substantive personal experience |
| ENVIRONMENT | Climate, ecology, conservation and natural hazards |
| OTHER | Substantive content outside the codebook (must stand alone) |

**Topic-to-category mapping.** Each topic of the two candidate models was mapped to zero, one or several codes using its keywords and three representative training records. Topics with only generic conversational words were mapped to nothing. The mapping was drafted by Claude, and the reason for each topic is recorded.
- NMF K = 8: POLITICS (two topics), WORLD (two), BUSINESS, CULTURE, SOCIETY; one topic ignored. No HEALTH, SCI_TECH or ENVIRONMENT topic.
- LDA K = 8: WORLD (two), POLITICS, BUSINESS, SCI_TECH, HEALTH + ENVIRONMENT (one shared topic); two ignored. No CULTURE or SOCIETY topic.

**Scoring rule.** For each record, topic weights are normalized, the weights of topics mapped to the same code are summed, and every code above a validation-selected threshold is assigned. If no code passes, the record becomes OTHER. These scores are not probabilities. This is codebook-guided categorization; no semi-supervised training objective is claimed.

## 10 Classification Model Evaluation and Iteration

**Validation.** Reference labels for the 100 validation records came from independent Claude annotators that saw only the codebook and the transcript text, with no keywords, mappings or predictions. Thresholds were chosen from the grid 0.10-0.50 by supported-union macro-F1: 0.15 for NMF and 0.20 for LDA (validation micro-F1 0.604 and 0.538). The mapping was not revised on validation in v1.

**Freeze and test.** Vectorizer, models, codebook, mapping, thresholds and record IDs were then frozen with SHA-256 hashes. Only after that were the 50 test records exported and labeled under the same protocol, and they were evaluated exactly once.

| Test set (n = 50) | Micro-P | Micro-R | Micro-F1 | Fixed-codebook macro-F1 |
|---|---|---|---|---|
| Baseline: always POLITICS | 0.340 | 0.207 | 0.258 | 0.056 |
| NMF K = 8 (threshold 0.15) | 0.587 | 0.537 | 0.561 | 0.366 |
| LDA K = 8 (threshold 0.20) | 0.500 | 0.439 | 0.468 | 0.390 |

**Per category.** NMF reaches F1 0.57-0.75 on POLITICS, WORLD, BUSINESS, CULTURE and SOCIETY but 0 on HEALTH, SCI_TECH and ENVIRONMENT. LDA covers SCI_TECH (0.80), HEALTH (0.35) and ENVIRONMENT (0.31) but gets 0 on CULTURE and SOCIETY. Every zero corresponds to a code with no mapped topic, a gap that was visible before testing. Supports are small (3-17 positives per code), so no significance is claimed. Kappa is reported as N/A because there is one non-human reference annotator.

> **[Insert image here]** `images/fig2_test_f1_by_code.png`

![Figure 2. Test F1 by news code for NMF and LDA (n = 50; LLM-generated reference labels). Zeros mark codes with no mapped topic.](images/fig2_test_f1_by_code.png)

*Figure 2. Test F1 by news code for NMF and LDA (n = 50; LLM-generated reference labels). Zeros mark codes with no mapped topic.*

**Iteration.** Changes to the codebook, mapping or threshold happen only on validation. A changed model is a new locked version evaluated on a new, untouched test set. The v1 test is never reused for tuning.

## 11 Synthesis Project Evaluation
- **Q1 (topics).** Eight interpretable subjects recur (campaign, Congress, Middle East, Afghanistan-Pakistan, economy, education, music, science), plus generic conversational factors that are reported as background rather than renamed as news topics.
- **Q2 (categorization).** Partly. NMF more than doubles the baseline micro-F1 (0.561 vs 0.258) and is usable for five codes. Health, science and environment are not reliably detected by either single model.
- **Q3 (programs).** In this sample the frozen NMF model predicts BUSINESS most often in ME (0.46 vs ATC 0.38, TOTN 0.26) and lower rates of every code in TOTN, where 24% of records fall back to OTHER. The cleaning audit shows TOTN carries far more call-in boilerplate (11 of 12 audited TOTN records), so part of the TOTN difference reflects format rather than content.

> **[Insert image here]** `images/fig3_program_prevalence_nmf.png`

![Figure 3. Share of records with each predicted code, by program (frozen NMF K = 8, all 1,500 sampled records; model predictions, not human estimates; a record can carry several codes).](images/fig3_program_prevalence_nmf.png)

*Figure 3. Share of records with each predicted code, by program (frozen NMF K = 8, all 1,500 sampled records; model predictions, not human estimates; a record can carry several codes).*

- **Q4 (methods).** The two models are complementary. NMF gives sharper, more nameable topics and better overall F1; LDA recovers science and health content that NMF misses; LSA/K-means mainly serves anomaly and near-duplicate inspection.

**Judgement.** At model level, v1 meets the minimum (interpretable topics; held-out results clearly above a content baseline) with stated gaps. At project level the workflow is reproducible and answers each question with evidence and limits. The main limits are machine-generated reference labels, a 50-record test, known cleaning noise in TOTN, and a single development pass. Program comparisons describe the sampled years and records, not all NPR content.

## 12 Synthesis Data Visualization

Produced in v1: a topic-quality chart (NPMI mean and spread across seeds), per-category precision/recall/F1 bar charts for each model, and program-by-category predicted-prevalence charts, plus keyword/example and prediction tables that link each error to a record ID.

Planned for the final report: a sampling and cleaning summary figure, a side-by-side NMF/LDA coverage view per code, a compact error table with transcript excerpts, and program charts annotated with each code's test precision and recall. Charts state that prevalence is model-predicted and that a record can carry several codes, so shares need not sum to 100%.

## Completion Evidence and Next Steps

| Level | Evidence of completion | Status |
|---|---|---|
| Model | Interpretable topics backed by keywords and example IDs | Met (v1) |
| Model | Held-out category metrics above a content baseline, with per-code support and errors | Met with gaps (3 codes unmapped per model) |
| Project | Reproducible pipeline with frozen, hashed settings and a decision log | Met |
| Project | Evidence-backed answers to Q1-Q4 with stated limitations | Draft complete |
| Project | Reference labels acceptable to the course | To confirm with instructor |

Next iteration: v2 cleaning rules from the audit, a fresh untouched test set, human or instructor-approved reference labels (ideally two raters for kappa), one validation pass to refine the mapping, and bootstrap intervals for the small test set.

## References

[1] INTERVIEW: NPR Media Dialog Transcripts. Kaggle. https://www.kaggle.com/datasets/shuyangli94/interview-npr-media-dialog-transcripts

[2] Majumder, Li, Ni and McAuley. 2020. Interview: Large-scale Modeling of Media Dialog with Discourse Patterns and Knowledge Grounding. EMNLP. https://aclanthology.org/2020.emnlp-main.653/

[3] National Public Media. Programs and topic descriptions. https://www.nationalpublicmedia.com/programs/
---

## Appendix: text on the workflow PDF pages (for reference; the PDF itself is submitted separately)

### PDF page 1

- NPR topic discovery and categorization
- Complete workflow 01-12; numbers match the Word description. Status lines report the first full run (v1).
- AI-assisted step (disclosed)
- AI pre-fill
- 01 Problem formulation
- 02 Data collection
- 03 Data cleaning
- Organize NPR transcripts by news category and compare three programs (Q1-Q4).
- INTERVIEW dataset; ME, ATC, TOTN 2010-2012; earlier exploration IDs excluded.
- Strip HTML, promo turns, program/host names, URLs; exact dedup; audit 30 pilot records.
- v1: questions and success criteria fixed
- v1: pilot 100 -> main 1,500 (500/program)
- v1: audit -> 13/30 revise (v2 rules)
- 06 Vectorization
- 05 Data preprocessing
- 04 Data segmentation
- Counts feed LDA; TF-IDF feeds NMF and LSA. Fit on training records only.
- Lowercase alphabetic tokens; stopwords and fillers removed; no lemmatization.
- One parent document per transcript record; ordered turns; no chunking.
- v1: 1,350 train; val/test transform only
- v1: same rules for all programs
- v1: full cleaned text kept
- K choice
- AI-drafted map
- 07 Exploratory training
- 08 Exploratory evaluation
- 09 Category development
- LDA and NMF (K = 6/8 pilot, K = 8 main, 5 seeds); LSA with K-means.
- Doc. NPMI, diversity, seed stability, model-specific metrics; read examples.
- 9-code news codebook; map topics to codes from keywords and examples.
- v1: 10 main fits + LSA/K-means
- v1: NMF K=8 NPMI 0.33, stability 0.78
- v1: NMF and LDA maps; gaps logged
- revise K, vocabulary or cleaning validation feedback only
- LLM labels
- 12 Data visualization
- 11 Project evaluation
- 10 Classification evaluation
- Topic quality, per-code P/R/F1, program prevalence, error tables.
- Answer Q1-Q4 with evidence; judge model and project success; state limits.
- Thresholds on validation, freeze, label and score the untouched test once.
- v1: core charts produced
- v1: TOTN format effect identified
- v1: NMF micro-F1 0.56 vs baseline 0.26
- Completion evidence
- Model level: interpretable topics with example IDs, and held-out category metrics above a content baseline - met in v1, with three codes unmapped per model. Project level: reproducible, hash-frozen pipeline and evidence-backed answers to Q1-Q4 with stated limits - draft complete. Reference labels are LLM-generated (Claude), not human; acceptability for the course is still to be confirmed.

### PDF page 2

- Data preparation and document boundaries
- Sub-workflow for stages 02-06, with the counts from the v1 run. Full transcripts remain the unit of analysis.
- Join metadata and utterances
- Main sample (1,500)
- episodes.csv x utterances.csv on episode ID; keep program, date and turn order.
- 500 per program, about 167 per program-year; pilot included in training. Split drawn once and never redrawn.
- median 775 raw -> 765 cleaned words
- Filter and de-duplicate
- Three programs, 2010-2012; >= 300 raw and >= 200 cleaned words; >= 2 speaker labels; drop the 1,500 earlier exploration IDs; exact-hash dedup.
- Train 1,350
- Validation 100
- Test 50
- 450 per program; includes the pilot.
- 33/34/33. LLM reference labels.
- 17/16/17. Sealed until freeze.
- 15,810 eligible records; 1 duplicate removed
- Pilot sample (100)
- 34 / 33 / 33 by program, about 11 per program-year. Read, cleaned and modeled first.
- v1 rules frozen
- Fit representations on training only
- used to choose K and freeze v1 rules
- CountVectorizer: terms in >= 2 and <= 90% of documents, up to 10,000 terms -> LDA. TF-IDF of the same vocabulary -> NMF and LSA (50 dims). Validation and test are only transformed.
- AI pre-fill, confirmed by me
- Cleaning audit (30 pilot records)
- titles and program names stay metadata
- Usable content 30/30. Promo rule deleted substantive text in 3. Residual call-in boilerplate dominates 14 (phone numbers, sciencefriday.com, @scifri), mostly TOTN. Near-duplicates 0.
- Automated checks on main
- 8-word shingle comparison: 3 near-duplicate pairs, all inside train (no leakage). TOTN "Political Junkie" montage in 47 records; absent from top-10 keywords.
- 13/30 revise rules (11 of 12 TOTN) -> v2
- Planned v2 rules: delete promo sentences, not whole turns; add patterns for phone numbers, bare domains, @handles, "Unidentified Man/Woman" labels and TOTN segment boilerplate. v2 needs a new untouched test set.
- Boundary rule: a transcript record may be a broadcast segment rather than a whole show, and no text crosses record boundaries. If chunking is added later, records are split by parent ID first and results are aggregated back to the parent.

### PDF page 3

- Categories, reference labels and evaluation
- Sub-workflow for stages 09-11. Reference labels describe news content, never the originating program.
- AI-drafted
- Review training topics
- Crystallize the codebook
- Map topics to codes
- Top-10 keywords and three representative training records per topic; generic conversational factors flagged as background.
- 9 codes; 1-3 per record with textual evidence; a name or passing mention is not enough; OTHER stands alone.
- NMF K=8: 7 of 8 topics mapped (no HEALTH, SCI_TECH, ENVIRONMENT). LDA K=8: 6 of 8 (no CULTURE, SOCIETY).
- LLM reference labels
- Label validation 100
- Evaluate on validation
- Refine during development
- Independent Claude annotators see only the codebook and transcript text: no keywords, maps or predictions.
- Threshold grid 0.10-0.50 chosen by supported-union macro-F1: NMF 0.15, LDA 0.20.
- Review FP/FN; revise definitions or mappings on validation only. Not used in v1 (single pass).
- validation micro-F1: NMF 0.60, LDA 0.54
- Freeze the analysis (locked_v1)
- Vectorizer and models, codebook, topic maps, thresholds and record IDs saved with SHA-256 hashes before any test text is opened.
- LLM reference labels
- Label the untouched test 50
- Measure once
- Synthesize and visualize
- Exported only after the freeze; same Claude protocol. Single reference annotator, so kappa is N/A.
- test n = 50 micro-F1 macro-F1
- Program prevalence from the frozen model, read with per-code precision/recall. TOTN: 24% fall back to OTHER, matching its audited call-in boilerplate.
- Baseline (POLITICS) 0.258 0.056
- NMF K=8 0.561 0.366
- LDA K=8 0.468 0.390
- evaluated once; no retuning on test
- differences partly reflect format
- Final-test results never feed a tuning loop: a changed model becomes a new locked version with a new untouched test set. Every F1 here is agreement with LLM-generated reference labels (Claude), not validated accuracy against human judgment.

### PDF page 4

- Outcomes and success criteria
- How the v1 results answer the project questions, which criteria are met, and what the next iteration changes.
- Test F1 by news code (n = 50; LLM reference labels)
- Success criteria (v1 status)
- MODEL Interpretable topics with keywords and example IDs Met
- POLITICS
- 0.67
- support 17
- 0.67
- MODEL Held-out micro-F1 above content baseline (0.561 vs 0.258) Met
- WORLD
- 0.75
- support 11
- 0.72
- MODEL Every code detectable by the frozen classifier Gap: 3 per model
- BUSINESS
- 0.57
- support 9
- 0.67
- PROJECT Reproducible, hash-frozen pipeline + decision log Met
- CULTURE
- 0.64
- support 13
- no mapped topic (0.00)
- PROJECT Evidence-backed answers to Q1-Q4 with limits Draft
- SOCIETY
- 0.67
- support 14
- no mapped topic (0.00)
- PROJECT Program differences separable from format Partly (TOTN)
- SCI_TECH
- no mapped topic (0.00)
- support 8
- 0.80
- LABELS Reference labels acceptable to the course To confirm
- HEALTH
- no mapped topic (0.00)
- support 7
- 0.35
- ENVIRONMENT
- no mapped topic (0.00)
- support 3
- 0.31
- Next iteration (final project)
- 0.00 0.25 0.50 0.75 1.00
- 1. v2 cleaning rules from the audit
- NMF K = 8 LDA K = 8
- The two models cover complementary codes; every zero is a code with no mapped topic, visible before testing.
- 2. New untouched test set
- 3. Human or approved labels; 2 raters for kappa
- 4. Refine maps on validation; bootstrap CIs
- Program comparisons describe the sampled 2010-2012 records with a frozen model, not all NPR content. With 50 test records and 3-17 positives per code, no difference is claimed as statistically significant.
