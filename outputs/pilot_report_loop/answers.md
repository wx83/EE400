# NPR project: evidence for the next milestone

## Automatically measured topic quality

model  k     npmi  diversity  stability
  lda  6 0.081184     0.6300   0.382600
  lda  8 0.080477     0.5975   0.346829
  nmf  6 0.251159     0.9200   0.641371
  nmf  8 0.265800     0.9275   0.724419

NPMI is document-level, computed on training documents. These values measure different properties; no single number establishes the best model.

## K-means cluster number (LSA view)

Unit: loop. Selected k = 60 (max mean cosine silhouette over seeds on L2-normalised training LSA; ties -> smaller k).

  k  silhouette_mean  silhouette_std  inertia_mean  seed_stability_ari  min_cluster_size
  2           0.0468          0.0015      707.7450              0.7345               205
  3           0.0631          0.0051      689.7684              0.4230                45
  4           0.0749          0.0034      673.8226              0.3156                44
  5           0.0881          0.0012      657.8508              0.3795                42
  6           0.0921          0.0066      645.9338              0.2766                33
  8           0.1166          0.0045      620.1005              0.3417                16
 10           0.1359          0.0062      595.2582              0.3329                16
 12           0.1593          0.0060      571.5510              0.4117                16
 15           0.1891          0.0041      538.1694              0.3940                16
 20           0.2348          0.0048      488.4497              0.4384                11
 25           0.2770          0.0041      441.9704              0.5593                11
 30           0.3105          0.0044      406.7580              0.5563                10
 40           0.3458          0.0076      352.5676              0.6419                 8
 50           0.3677          0.0058      314.3185              0.7100                 5
 60           0.3706          0.0072      290.8211              0.7177                 2
 80           0.3516          0.0094      257.8690              0.6900                 1
100           0.3277          0.0117      235.5396              0.6797                 1
150           0.2739          0.0101      192.8450              0.6533                 1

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