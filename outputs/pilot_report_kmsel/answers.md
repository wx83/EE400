# NPR project: evidence for the next milestone

## Automatically measured topic quality

model  k     npmi  diversity  stability
  lda  6 0.083372   0.636667   0.403407
  lda  8 0.077726   0.620000   0.357265
  nmf  6 0.245182   0.960000   0.644796
  nmf  8 0.220105   0.962500   0.767078

NPMI is document-level, computed on training documents. These values measure different properties; no single number establishes the best model.

## K-means cluster number (LSA view)

Unit: document. Selected k = 50 (max mean cosine silhouette over seeds on L2-normalised training LSA; ties -> smaller k).

 k  silhouette_mean  silhouette_std  inertia_mean  seed_stability_ari  min_cluster_size
 2           0.0451          0.0013       86.4597              0.6191                39
 3           0.0380          0.0069       84.5513              0.1908                11
 4           0.0438          0.0050       82.5991              0.1794                 9
 5           0.0444          0.0078       80.9243              0.1405                 4
 6           0.0441          0.0075       79.2612              0.1012                 4
 8           0.0572          0.0088       75.6253              0.1387                 4
10           0.0711          0.0040       72.3990              0.1788                 3
12           0.0952          0.0102       68.7685              0.2149                 2
15           0.1173          0.0070       63.4764              0.2486                 2
20           0.1720          0.0117       55.6500              0.2765                 2
25           0.2208          0.0095       48.0416              0.3987                 1
30           0.2662          0.0181       41.3645              0.5178                 1
40           0.3132          0.0078       30.0458              0.6399                 1
50           0.3141          0.0172       21.2498              0.7585                 1
60           0.2983          0.0054       13.8472              0.7738                 1
80           0.2249          0.0016        3.8300              0.9289                 1

See kmeans_selection.png, kmeans_clusters.csv and kmeans_examples.csv.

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