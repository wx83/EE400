# Development decision log (recorded before any test text was read)

Date: 2026-11-14. Decisions made by the AI assistant (Claude) at the student's request; the student remains responsible for reviewing them.

## D1. Cleaning rules: keep v1 (no pilot_v2)
Evidence (automated screen of the 100 pilot docs only; NOT the required 30-document human audit):
- 26/100 docs had >=1 promo/contact turn removed (34 turns total; median 48 words, max 104).
- Removed text as share of raw words: median 1.8%, max 7.2% (clean/raw ratio min 0.928, median 0.982).
- Known limitation: PROMO deletes the whole turn, so a few TOTN turns that mix "You're listening to..." with
  substantive listener emails/call-in content are lost (seen in at least 4 turns). Sentence-level removal would be a future variant.
- Known limitation: only speakers labelled "host" are name-stripped; recurring contributors (e.g. a film critic in 2 pilot docs)
  remain and formed part of an NMF film topic in the 100-doc pilot.
- Exact-duplicate removal dropped 1 record from the eligible pool; near-duplicates not checked automatically.
Decision: rules unchanged; limitations to be confirmed/revised by the human audit (README 5.2). If the human audit
requires a rule change, regenerate as pilot_v2 -> main_v2 (main has no human labels yet, so this is cheap).

## D2. Number of topics for main: K = 8
Pilot (train-set, internal) quality, seeds 0-4:
| model | K | doc NPMI | diversity | stability |
| LDA | 6 | 0.083 | 0.637 | 0.403 |
| LDA | 8 | 0.078 | 0.620 | 0.357 |
| NMF | 6 | 0.245 | 0.960 | 0.645 |
| NMF | 8 | 0.220 | 0.963 | 0.767 |
Reasons: NMF (primary keyword/mapping model) is markedly more stable at K=8 with a small NPMI cost and equal diversity;
the codebook has 8 substantive categories, so K=6 cannot cover them one-to-one; LDA's small drop is acceptable because its role
is the mixture view, not the selection criterion. Main topics must be re-mapped after refitting (topic IDs change).
Classification candidates: nmf_k8_seed0 (reference), lda_k8_seed0 (secondary). Seed 0 fixed in advance.

## D3. Main-sample cleaning check (train examples only; test text not read)
- Near-duplicates (8-word shingle containment >= 0.5): 3 pairs, all train-train (rebroadcasts, e.g. 6580/8233, 32384/34852,
  104376/104377). No train-validation/test overlap. Listed in outputs/main/near_duplicate_pairs.csv. Kept; noted as limitation.
- TOTN "Political Junkie" opening montage is not removed (47 docs: 42 train, 4 validation, 1 test); its phrases do not appear in
  any K=8 top-10 list. Kept; noted as limitation. Rules therefore remain v1.

## D4. Topic-to-category mapping (AI-drafted, to be reviewed by the student before freeze)
File: outputs/main_models/topic_category_map.json; reasons in topic_mapping_notes.csv. Based only on topic_keywords.csv
and training examples. Rule used: a topic is mapped only when keywords AND examples support the category; generic
conversational factors are mapped to [] (NMF t5, LDA t1, t5). Coverage gaps: NMF has no HEALTH, SCI_TECH or ENVIRONMENT
topic; LDA has no CULTURE or SOCIETY topic. These gaps are results (expected low recall), not things to patch after testing.

## D5. Reference labels: LLM-generated (Claude), disclosed; not human gold (student's decision, 2026-11-15)
- Annotators: fresh Claude subagents given ONLY codebook.md and the transcript text (no keywords, mappings or predictions).
  Validation: 4 agents x 25 records; test: 2 agents x 25 records, exported only after locked_v1 was frozen.
- Files: outputs/main/validation_llm_reference_labels.csv, outputs/main/test_llm_reference_labels.csv; every notes field is
  prefixed "[LLM-generated reference label (Claude); not human]". Single annotator -> Cohen's kappa = N/A.
- Mapping was not iterated on validation (one pass); freeze selected thresholds nmf 0.15, lda 0.20; baseline POLITICS.
- Whether LLM-generated evaluation labels are acceptable for the course must be confirmed by the student with the instructor.
- Interpretation: F1 = agreement with an LLM's application of the codebook, not accuracy against human judgment.

## D6. 30-record cleaning audit (README 5.2) — completed 2026-11-15, AFTER locked_v1 was evaluated
- Method: answers pre-filled by Claude subagents (given only the cleaning rules, the questions and the clean text + removed
  turns); the student states they reviewed all 30 transcripts outside the audit tool and confirmed every answer without changes.
  Report wording: "AI pre-filled (Claude) cleaning audit, confirmed by the student". File: outputs/pilot/audit_notes.csv.
- Results: q1 usable content 30/30; q2 promo rule removed substantive text 3/30 (59510, 8490, 33181: listener emails/tweets/
  caller intro deleted with the promo turn); q3 residual format dominates 14/30 (mostly TOTN call-in boilerplate inside longer
  host turns: phone 800-989-8255, sciencefriday.com, @scifri, "Video Pick of the Week"; one ATC record keeps
  "Unidentified Man #1:" speaker labels); q4 fragment/length issue 5/30; q5 near-duplicate 0/30.
  Decisions: keep_rule 17, revise_rule 13, exclude_record 0.
- Consequence: the audit indicates the v1 cleaning rules should be revised (sentence-level promo removal; regexes for phone
  numbers, bare domains, @handles, "Unidentified Man/Woman" labels; TOTN segment boilerplate). Because locked_v1 was already
  evaluated, the audit could not inform it; v1 results are reported with this limitation. A rule revision requires
  pilot_v2 -> main_v2 -> locked_v2 with a NEW untouched test set (the v1 test records have been seen).

## D7. No v2 for this milestone (student's decision, 2026-11-15)
v1 results are reported as final for Milestone 2, with the D6 audit findings stated as known cleaning limitations.
A rule revision (pilot_v2 -> main_v2 -> locked_v2 with a new untouched test set) is deferred to the final project.
