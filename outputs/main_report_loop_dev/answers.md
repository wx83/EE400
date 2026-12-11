# NPR project: evidence for the next milestone

## Automatically measured topic quality

model  k     npmi  diversity  stability
  lda  8 0.143414       0.68   0.499572
  nmf  8 0.248443       0.93   0.687876

NPMI is document-level, computed on training documents. These values measure different properties; no single number establishes the best model.

## K-means cluster number (LSA view)

Unit: loop. Selected k = 50 (max mean cosine silhouette over seeds on L2-normalised training LSA; ties -> smaller k).

  k  silhouette_mean  silhouette_std  inertia_mean  seed_stability_ari  min_cluster_size
  2           0.0752          0.0019     9433.6676              0.9949              4460
  3           0.0715          0.0013     9188.1055              0.9649              1860
  4           0.0680          0.0085     8975.4054              0.7464              1447
  5           0.0710          0.0045     8779.8469              0.7725              1258
  6           0.0788          0.0013     8602.4180              0.9739              1168
  8           0.0920          0.0015     8322.3222              0.8737               635
 10           0.1021          0.0020     8073.5974              0.8544               548
 12           0.1092          0.0029     7866.1055              0.7724               318
 15           0.1201          0.0021     7590.4915              0.7041               213
 20           0.1398          0.0027     7189.8719              0.6274               208
 25           0.1557          0.0017     6833.7549              0.6643               170
 30           0.1691          0.0023     6523.8826              0.7273               141
 40           0.1871          0.0028     6047.2288              0.7697               119
 50           0.1964          0.0031     5720.3944              0.8103                30
 60           0.1950          0.0030     5502.0052              0.7843                30
 80           0.1785          0.0034     5251.5372              0.7427                30
100           0.1624          0.0038     5099.3835              0.6752                28
150           0.1299          0.0022     4855.1301              0.5652                14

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