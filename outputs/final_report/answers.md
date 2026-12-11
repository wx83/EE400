# NPR project: evidence for the next milestone

## Automatically measured topic quality

model  k     npmi  diversity  stability
  lda  8 0.135079     0.6150   0.498942
  nmf  8 0.324993     0.9225   0.778272

NPMI is document-level, computed on training documents. These values measure different properties; no single number establishes the best model.

## What the interviews discuss

Read topic_keywords.csv and at least three representative interviews per retained topic. Record a human label and flag format-only factors. **No automatic claim of human-verified topic meaning is made here.**

## External categorization

Test records with LLM-generated reference labels (Claude; NOT human annotations): 50

- most_frequent_validation_category: micro-F1=0.258, supported-union macro-F1=0.063, fixed-codebook macro-F1=0.056.
- nmf_k8_seed0: micro-F1=0.561, supported-union macro-F1=0.366, fixed-codebook macro-F1=0.366.
- lda_k8_seed0: micro-F1=0.468, supported-union macro-F1=0.390, fixed-codebook macro-F1=0.390.

Kappa: N/A (single LLM reference annotator; no human raters).

## Questions that require interpretation

1. Which factors are coherent substantive subjects, and which are introductions, names or recurring segments? Cite keywords and example IDs.
2. Which news categories occur in each program? Cite the frozen-model predicted prevalence CSV, distinguish predictions from gold labels, and discuss classification errors.
3. What does each method contribute? Use LDA mixtures, NMF terms and LSA/K-means neighborhoods as complementary views.
4. Which preprocessing errors remain? Cite cleaning_audit.csv.
5. What are the largest false-positive and false-negative categories? Cite per-category support, precision and recall.

All full-sample program comparisons are descriptive of the selected years and records, not all NPR content or public opinion.