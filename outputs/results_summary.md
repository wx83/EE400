# NPR project — results summary (locked_v1, evaluated once on 2026-11-15)

**Reference labels are LLM-generated reference labels (Claude), not human annotations.** Single annotator, so Cohen's kappa = N/A.
F1 below measures agreement with an LLM's application of the codebook, not validated accuracy against human judgment.
Course acceptance of LLM-generated evaluation labels: TO BE CONFIRMED by the student with the instructor.
Topic-to-category mappings were drafted by an AI assistant (Claude) from training keywords/examples (outputs/main_models/topic_mapping_notes.csv).

Sample: 1,500 records (ATC / ME / TOTN, 2010-2012, 500 each); train 1,350, validation 100, test 50. K = 8, seed 0.

## Held-out test (n = 50)
| model | micro-P | micro-R | micro-F1 | fixed-codebook macro-F1 |
|---|---:|---:|---:|---:|
| baseline: always POLITICS | 0.340 | 0.207 | 0.258 | 0.056 |
| NMF K=8 (threshold 0.15) | 0.587 | 0.537 | 0.561 | 0.366 |
| LDA K=8 (threshold 0.20) | 0.500 | 0.439 | 0.468 | 0.390 |

Per-category F1 (support): NMF — POLITICS 0.67 (17), WORLD 0.75 (11), BUSINESS 0.57 (9), CULTURE 0.64 (13), SOCIETY 0.67 (14),
HEALTH/SCI_TECH/ENVIRONMENT 0.00 (7/8/3: no mapped topic). LDA — POLITICS 0.67, WORLD 0.72, BUSINESS 0.67, SCI_TECH 0.80,
HEALTH 0.35, ENVIRONMENT 0.31 (8 FP: shares one topic with HEALTH), CULTURE/SOCIETY 0.00 (no mapped topic).
Supported-union macro-F1 equals fixed-codebook macro-F1 here because the OTHER fallback is predicted, so all 9 codes are "active".

Reading: the two methods are complementary — NMF covers politics/world/business/culture/society; LDA covers science and
health/environment but not culture/society. Every zero-F1 category is a coverage gap of the K=8 mapping, visible before testing.
n = 50 with small supports: no significance claims.

## Program comparison (frozen-model predicted prevalence, whole 1,500 sample, in-sample description)
NMF: BUSINESS ME 0.46 / ATC 0.38 / TOTN 0.26; POLITICS ATC 0.35 / ME 0.33 / TOTN 0.20; CULTURE ATC 0.18 / ME 0.11 / TOTN 0.10;
OTHER fallback TOTN 0.24 vs ~0.04 elsewhere. TOTN's lower rates may partly reflect long, generic call-in conversation falling
below the threshold (OTHER), (hypothesis, not checked); cross-program differences may reflect format as well as content.
LDA HEALTH and ENVIRONMENT prevalences are identical by construction (one shared topic).

## Not done / limitations
- Cleaning audit (30 pilot records) was completed only AFTER locked_v1 was evaluated: answers pre-filled by Claude and confirmed
  by the student (student-attested review). It found residual TOTN call-in boilerplate in 14/30 and substantive text removed by
  the whole-turn promo rule in 3/30 (13/30 "revise_rule"). v1 results therefore carry known cleaning noise; see decision_log.md D6.
- Mapping not iterated on validation (single pass).
- Near-duplicates: 3 train-train pairs; TOTN "Political Junkie" montage not removed.
