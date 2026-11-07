# UCF-Crime Behavior-Recognition Leakage Audit

**Status:** Draft for review  
**Date:** 2026-10-14  
**Scope:** Four official event-recognition folds; 14-way classification (13 anomaly classes plus `Normal_Videos_event`). This is not binary anomaly detection.  
**Protocol direction:** Report both the official four-fold results and a separate confirmed-group sensitivity evaluation. The sensitivity design and final evaluation setup are not frozen, and training has not started.

## 1. Executive summary

The official fold manifests and extracted videos passed path-coverage and video-readability checks. The four supplied folds contain 532 train and 168 test videos each, with 38 train and 12 test videos per class, no missing official paths, and no listed train/test path overlap within a fold.

The audit nevertheless found **two very-high-confidence same-sequence/event pairs that cross official train/test partitions**:

- `Arrest009` / `Shooting015`: cross-class near-identical re-encoded sequence; potential partition crossover in folds 1 and 2.
- `RoadAccidents005` / `RoadAccidents043`: same event/video sequence after spatial and temporal alignment; crossover in folds 1 and 4.

Therefore, the official protocol should not be described as proven source-disjoint. Preserve it for benchmark comparability, but plan a separately labelled sensitivity evaluation that prevents these confirmed groups from crossing train/test by excluding the conflicting training member in affected folds. A sensitivity split proposal has been generated and checked, but is not frozen. It addresses only confirmed groups and does not prove that all source/scene leakage is absent.

The rank-based pHash fold-overlap shortlist contains 2,327 pairs, of which 2,314 have not been manually adjudicated. Batch diagnostics show that the unthresholded pHash candidate graph connects all 700 official videos into one component. This graph is not a valid grouping and must not be used to merge the dataset into leakage groups. The unresolved candidate count and lack of source metadata are explicit limitations.

## 2. Data coverage and official-fold integrity

- Extracted inventory: 1,000 unique MP4 paths.
- Official action-recognition set: 700 unique paths (50 per class); 300 extracted videos are raw-only and are not included in the official folds.
- Of the 700 official paths, 672 appear as test videos once across the four folds; 28 are train-only in all folds (two per class).
- Each fold: 532 train / 168 test; each class: 38 train / 12 test.
- All official references resolve to disk; all 14 classes are present; no missing, ambiguous, unknown-class, or duplicate manifest paths were found. No listed train/test path overlap was found within a fold.

The official protocol is retained as the primary benchmark-comparable evaluation protocol, but its confirmed sequence overlaps must be disclosed.

## 3. Metadata and video-stream readability

`ffprobe` metadata inventory succeeded for all 1,000 videos. All have 320×240 raster dimensions; 997 are H.264/yuv420p and 3 are MJPEG/yuvj420p. Frame rate is 30 FPS for 999 videos and 29.970029 FPS for one.

A full sequential **video-stream-only** decode audit passed for all 1,000 MP4s: zero decode errors, timeouts, or runner errors. Audio was excluded, so this does not certify audio-stream integrity.

The ffprobe video-stream duration distribution is: minimum 3.467 s, p05 14.998 s, median 70.1 s, p95 381.268 s, maximum 4,730 s. Keep stream duration distinct from container/format duration; 118 files have a container-minus-stream gap over 0.1 s. This report uses `ffprobe` stream duration as its reference for duration analysis. The later motion/background diagnostic uses approximate OpenCV frame-count/FPS duration and should not replace ffprobe values.

## 4. Exact duplicates and verified sequence groups

### 4.1 Exact SHA-256 duplicate

Whole-file SHA-256 was computed for all 1,000 videos (24.96 GiB read; zero hash failures). One exact-duplicate pair was found:

- Official `Assault050_x264.mp4` and raw-only `Robbery138_x264.mp4`.
- There is no official train/test overlap from this pair because the Robbery copy is raw-only. Do not add it to the official folds or automatically relabel either file. The official Assault label is supported by the reviewed later frames; the raw-only Robbery folder assignment remains an inconsistency candidate.

### 4.2 Confirmed sequence/event groups

**Group SEQ-GROUP-001 — Arrest009 / Shooting015**

- Different whole-file SHA-256 values; no pixel-exact decoded frames.
- Full aligned comparison covered all 1,713 frames in each video.
- pHash median 0; SSIM median 0.997658; MAE median 0.4996.
- Very-high-confidence near-identical re-encoded sequence despite different class labels.
- Cross-fold train/test occupancy: folds 1 and 2.

**Group SEQ-GROUP-002 — RoadAccidents005 / RoadAccidents043**

- Different file bytes, with spatial resize/letterbox and temporal-rate/length variation.
- A fixed ECC background warp (vertical scale 0.7492; y translation 30 px) was applied, followed by 101-point temporal comparison.
- Registered full-frame SSIM median approximately 0.976; background-subtracted residual SSIM median approximately 0.960. Normalized and affine temporal mappings agree, and aligned previews show the same vehicle-incident progression.
- Very-high-confidence same-event/video-sequence finding.
- Cross-fold train/test occupancy: folds 1 and 4.

These are evidence groups, not drop/relabel decisions. The proposed sensitivity design excludes a conflicting train member when a group crosses train/test; test entries remain unchanged.

## 5. Near-duplicate/source-scene candidate screening

Deterministic pHash extraction covered all 1,000 videos at four fixed positions; all 499,500 unique video pairs were compared. A rank-only top-five-per-video shortlist contained 6,278 unique pairs; 2,327 could cross official train/test partitions in at least one fold, and 2,123 were cross-class.

Among the 2,327 fold-overlap candidates:

- Median aligned-position Hamming distance: 23 (p90 29).
- Median cross-time minimum: 16 (p90 20).
- Median second cross-time minimum: 18 (p90 22).
- Median best-four cross-time mean: 19 (p90 21.5).
- Fold candidate counts: F1 1,087; F2 1,127; F3 1,122; F4 1,086. Pairs may count in multiple folds.

Thirteen candidate pairs have been reviewed/validated: two confirmed sequence/event groups, two possible camera/background candidates without supported sequence identity, and nine unrelated-scene pHash false positives. The separate `already_targeted_for_full_sequence_review` flag is not a manual-review completion indicator.

The raw unthresholded candidate graph has 700 nodes in one connected component. This results from broad rank-based candidate edges and false positives; connected components and high-degree nodes are **not** confirmed duplicate groups. pHash remains candidate screening only, not proof of shared identity. No automatic removal, relabeling, or grouping is based on pHash scores.

**Unresolved limitation:** 2,314 fold-overlap candidates remain unreviewed. Their presence does not mean they are duplicates, but source/scene identity has not been adjudicated for them. Available source metadata is insufficient to claim that all shared-camera or shared-event relationships have been ruled out.

## 6. Resolution, aspect ratio, and possible embedded padding

A four-position edge scan sampled 4,000 frames across all 1,000 videos with zero decode failures. A strict symmetric-border screen identified 569 top/bottom candidates and 96 left/right candidates (596 unique videos); 23 videos had at least one very-dark sampled frame. These are candidates only; no crop or removal is justified automatically.

The SAR/DAR join covered all 1,000 videos with zero unmatched or ambiguous paths. Known non-1:1 SAR occurs in 232/951 videos with known SAR (24.4%). The rate is 122/536 among vertical-border candidates (22.8%), 9/89 among horizontal candidates (10.1%), and 123/562 among either-orientation candidates (21.9%). SAR/DAR alone neither confirms nor rules out embedded bars inside the 320×240 raster.

## 7. Duration, motion, and background-stability diagnostics

The fixed-position motion/background diagnostic covered all 1,000 videos with zero read failures. It compares local frame pairs around four positions and reports approximate duration, grayscale motion energy, active-pixel fractions, and sparse-frame temporal stability. These are shortcut/bias diagnostics, not standalone leakage tests or automatic drop/reweight criteria.

Class-level summaries show broad differences:

- Median duration: 41.7 s for RoadAccidents to 117.8 s for Fighting; class p95 ranges from 151 s to 795 s.
- Median motion energy: 1.91 for Stealing to 5.65 for Assault.
- Low-temporal-std fraction: 0.405 for Shoplifting to 0.768 for Stealing.

Fold-aggregate train/test distributions are broadly similar, but F1 has higher test median motion (4.09 vs 3.56) and lower low-temporal-std fraction (0.423 vs 0.487). Fold×class comparisons show substantial opposing shifts, so near-zero pooled signed gaps do not imply class-conditional parity.

Across 56 class×fold train/test pairs (38 train / 12 test per class):

| Metric | Median absolute gap | p90 absolute gap | Maximum absolute gap |
|---|---:|---:|---:|
| Duration median | 18.93 s | 53.38 s | 97.97 s |
| Duration median relative to train median | 22.80% | 91.37% | 148.35% |
| Motion median | 0.689 | 1.740 | 3.311 |
| Active-pixel fraction (difference ≥8) | 2.35 pp | 4.92 pp | 10.48 pp |
| Low-temporal-std fraction | 9.09 pp | 28.76 pp | 37.29 pp |

Per-class test n is 12, duration in this diagnostic is approximate, and clips recur across folds in different train/test roles. Treat these statistics as descriptive bias indicators, not inferential tests or evidence of leakage.

## 8. Evaluation direction and split gate

The user selected a **both-protocols reporting plan**:

1. Report all four official action-recognition folds for benchmark comparability, with the confirmed cross-fold groups and unresolved source/scene risk disclosed.
2. Plan a separate confirmed-group sensitivity evaluation that prevents SEQ-GROUP-001 and SEQ-GROUP-002 from crossing train/test by excluding the conflicting train member in affected folds. This should be labelled as a sensitivity analysis, not proof of complete source-disjointness, because 2,314 candidates remain unresolved and the pHash graph cannot define valid groups.

A draft confirmed-group split proposal and class-balance checks have been generated; the final manifest and evaluation protocol have **not** been frozen. No training has started. Do not begin training or describe the sensitivity split as leakage-free until its assignment is reviewed and the remaining limitations are documented.

## 8A. Draft validation and sensitivity split proposal

A read-only trial selected four validation videos per class from each
official training fold: 56 validation videos per fold. The same validation
set is used for the official-fold and sensitivity experiments; the
official test set remains unchanged at 168 videos per fold.

Confirmed-group videos and two possible camera/background candidate pairs
were excluded from the validation selection pool as a precaution. The
possible pairs are not confirmed duplicates and are not automatically
removed from training. This precaution does not address possible
train/test overlap from those pairs or other unresolved candidates.

The validation policy was revised after inspecting candidate partition
memberships, but before model training or evaluation scores. Selection
uses sorted class and candidate paths with Python random seed 42 + fold.

| Fold | Official train | Sensitivity train | Common validation | Test |
|---|---:|---:|---:|---:|
| 1 | 476 | 474 | 56 | 168 |
| 2 | 476 | 475 | 56 | 168 |
| 3 | 476 | 476 | 56 | 168 |
| 4 | 476 | 475 | 56 | 168 |

Every official training class has 34 videos after validation selection;
affected sensitivity classes have 33. Every validation class has four
videos and every test class has 12.

Of the 28 videos that are train-only across the original official folds,
the proposed validation sets contain 3, 4, 0 and 3 in folds 1–4,
respectively. These videos belong to the original training pools; their
selection is documented, not treated as an error.

The unchanged official test folds support comparison on the same test
examples, but reserving validation reduces official model training from
532 to 476 videos per fold. Therefore comparisons with published
results using the full official training set must disclose this protocol
difference. Small validation class counts may lead to noisy selection.

A draft manifest at
`data/ucf_crime/manifests/split_proposal_confirmed_groups_v1.json`
records the exact paths and source-split SHA-256 hashes. It was re-read
and checked against the official split files, class counts, partitions,
and confirmed-group sensitivity exclusions. It is not frozen, does not
verify video-file bytes, and does not establish complete source
disjointness. No model training has started.

## 9. Reproducibility artifacts

Key local artifacts are under `data\ucf_crime\manifests\`, including:

- `ffprobe_metadata_v1.csv`, `full_decode_audit_video_v1.csv`
- `sha256_inventory_v1.csv`, `sha256_exact_duplicate_groups_v1.csv`
- `phash_samples_v1.csv`, `phash_ranked_pairs_v1.csv`, `phash_ranked_fold_overlap_v1.csv`
- `leakage_pair_evidence_ledger_v1.csv` and its config JSON
- `phash_fold_overlap_candidate_fold_counts_v1.csv`, `phash_fold_overlap_pair_score_summary_v1.csv`, `phash_fold_overlap_candidate_node_degree_v1.csv`, and batch config JSON
- `padding_symmetric_candidates_v1.csv`, `padding_symmetric_candidates_with_aspect_v1.csv`
- `motion_background_clip_diagnostics_v1.csv`, `motion_background_class_summary_v1.csv`, corrected `motion_background_fold_class_summary_v2.csv`, `motion_background_fold_class_train_test_gaps_v2.csv`, and gap-distribution CSV/config

The first `motion_background_fold_class_summary_v1.csv` has no fold/role identifiers and must not be used for class×fold comparisons.

## References

- CRCV UCF-Crime project page: https://www.crcv.edu/projects/real-world/
- UCF-Crime dataset README: https://www.dropbox.com/scl/fo/2aczdnx37hxvcfdo4rq4q/AOtXFIsrg8d7kRmsL1cbLrc/ReadMe-Anomaly-Detection.txt?rlkey=5bg7mxxbq46t7aujfch46dlvz&dl=0


**Related design draft:** `sensitivity_design_draft_v1.md`. The design remains subject to review and is not a frozen split manifest.
