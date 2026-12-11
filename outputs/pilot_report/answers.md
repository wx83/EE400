# NPR project: evidence for the next milestone

## Automatically measured topic quality

model  k     npmi  diversity  stability
  lda  6 0.083372   0.636667   0.403407
  lda  8 0.077726   0.620000   0.357265
  nmf  6 0.245182   0.960000   0.644796
  nmf  8 0.220105   0.962500   0.767078

NPMI is document-level, computed on training documents. These values measure different properties; no single number establishes the best model.

## What the interviews discuss

Read topic_keywords.csv and at least three representative interviews per retained topic. Record a human label and flag format-only factors. **No automatic claim of human-verified topic meaning is made here.**

## External categorization

Pending human annotations and locked held-out evaluation. Do not substitute program-prediction accuracy for topic-classification F1.

## Questions that require interpretation

1. Which factors are coherent substantive subjects, and which are introductions, names or recurring segments? Cite keywords and example IDs.
2. Which news categories occur in each program? Cite the frozen-model predicted prevalence CSV, distinguish predictions from gold labels, and discuss classification errors.
3. What does each method contribute? Use LDA mixtures, NMF terms and LSA/K-means neighborhoods as complementary views.
4. Which preprocessing errors remain? Cite cleaning_audit.csv.
5. What are the largest false-positive and false-negative categories? Cite per-category support, precision and recall.

All full-sample program comparisons are descriptive of the selected years and records, not all NPR content or public opinion.