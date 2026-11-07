# UCF-Crime Behavior-Recognition Leakage Audit

**Status:** Draft v5 for review - documentation fixes applied; split proposal still **NOT FROZEN**

**Version date:** 2026-11-02 (v5)

**Scope:** Four official event-recognition folds; 14-way classification (13 anomaly classes plus `Normal_Videos_event`). This is not binary anomaly detection.

**Protocol direction:** Report both the official four-fold results and a separate confirmed-group sensitivity evaluation. The sensitivity design and final evaluation setup are not frozen, and training has not started.

**Version history**

| Version | Date | Change |
|---|---|---|
| v1 | 2026-10-14 | Initial audit draft. Its section 4.2 wording ("co-assigned") is superseded by the exclusion-based sensitivity design below. |
| v2 | 2026-11-02 | Corrected official/sensitivity freeze wording, group-exclusion wording, ffprobe duration wording; linked the sensitivity design draft. |
| v3 | 2026-11-02 | Added section 8A on the draft validation and sensitivity split proposal. |
| **v4** | **2026-11-02** | **Documentation-only revision (this file).** No new data analysis, no re-run of any audit gate, and no change to any audit finding or numeric result. Adds the stale-date fix, named protected candidates, the re-verification checklist and its limits, the RNG determinism caveat, validation and reporting rules, pretraining-provenance and cross-dataset limitations, and a superseded note for `sensitivity_design_draft_v1.md`. |

| v5 | 2026-11-02 | Precision corrections only: section 8A.7 replaced with a manifest field inventory read back from `split_proposal_confirmed_groups_v1.json` (including its SHA-256), section 8A.4 gained a reconciliation table for the 530/531/532/531 counts in `sensitivity_design_draft_v1.md`, and cross-references now point to `sensitivity_design_draft_v3.md`. No audit finding, count, or protocol decision changed. |
Earlier versions are retained unmodified for provenance. Sections 1 through 8 and section 9 onward are inherited from v3 without change.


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

### 8A.1 Validation design

The validation candidate pool is the original official training pool of each fold. Official test videos are never validation candidates, and no test membership is changed anywhere in this proposal.

Per fold, four validation videos per class are drawn by stratified selection over sorted class names and sorted candidate paths using Python `random.Random(42 + fold)`, giving fold seeds 43, 44, 45 and 46. This yields 56 validation videos per fold, identical for the official-fold and sensitivity experiments. The remaining official training videos form the training set: 532 - 56 = 476 per fold.

### 8A.2 Protected candidates excluded from validation selection

Eight videos are excluded from the validation candidate pool as a precaution: the four members of the two confirmed sequence/event groups and the four members of the two possible camera/background candidate pairs.

| Candidate | Path | Evidence status | Excluded from validation |
|---|---|---|---|
| SEQ-GROUP-001 member | `Arrest/Arrest009_x264.mp4` | Confirmed near-identical re-encoded sequence with `Shooting015` (median SSIM 0.997658); official train/test crossover in folds 1 and 2 | Yes |
| SEQ-GROUP-001 member | `Shooting/Shooting015_x264.mp4` | Same group | Yes |
| SEQ-GROUP-002 member | `RoadAccidents/RoadAccidents005_x264.mp4` | Confirmed same event/sequence after ECC registration (median full-frame SSIM ~0.976); crossover in folds 1 and 4 | Yes |
| SEQ-GROUP-002 member | `RoadAccidents/RoadAccidents043_x264.mp4` | Same group | Yes |
| Possible pair P1 | `RoadAccidents/RoadAccidents007_x264.mp4` | Possible shared camera/background only; sequence identity **not** established (median SSIM ~0.632) | Yes (precaution) |
| Possible pair P1 | `RoadAccidents/RoadAccidents050_x264.mp4` | Same candidate pair | Yes (precaution) |
| Possible pair P2 | `Assault/Assault008_x264.mp4` | Possible shared camera/background only; best long-overlap SSIM median ~0.397 | Yes (precaution) |
| Possible pair P2 | `Fighting/Fighting044_x264.mp4` | Same candidate pair | Yes (precaution) |

The exact SHA-256 duplicate pair (`Assault050_x264.mp4` and raw-only `Robbery138_x264.mp4`) is **not** part of this protection list: `Robbery138` is raw-only and therefore can never be drawn from an official training pool, and `Assault050` has no official-fold partner, so its selection into validation could not place a duplicate across training and validation. If `Assault050` was drawn, that draw is legitimate and is recorded in the manifest.

Two properties of this precaution must be stated plainly:

1. **Exclusion from validation eligibility is not removal from training.** All eight videos remain available to the training and test sets wherever the official splits place them.
2. **Timing.** The four confirmed-group videos were protected in the first trial. The four possible-pair members were added after inspecting candidate partition memberships in that trial, and before any model training, score evaluation, or hyperparameter choice. The revision sequence is disclosed rather than presented as a single a-priori rule.

### 8A.3 Determinism caveat for the selection RNG

One `random.Random(42 + fold)` instance is consumed sequentially over sorted classes. Changing the candidate pool therefore changed the draws of classes processed after the affected ones, in every fold. This proposal is not comparable, video by video, with any earlier trial that used a different candidate pool. The recorded seeds and the protected-name list in the manifest are what make the current selection reproducible.

### 8A.4 Resulting sizes

| Fold | Original official train | Official train after validation reservation | Sensitivity train | Common validation | Official test (unchanged) | Sensitivity exclusions |
|---|---:|---:|---:|---:|---:|---|
| 1 | 532 | 476 | 474 | 56 | 168 | `Shooting015_x264.mp4`, `RoadAccidents043_x264.mp4` |
| 2 | 532 | 476 | 475 | 56 | 168 | `Arrest009_x264.mp4` |
| 3 | 532 | 476 | 476 | 56 | 168 | none |
| 4 | 532 | 476 | 475 | 56 | 168 | `RoadAccidents005_x264.mp4` |

Per-class counts: every official training class has 34 videos after validation reservation; validation has exactly 4 per class; test has exactly 12 per class; sensitivity-affected classes have 33.

Reconciliation with the earlier design draft: `sensitivity_design_draft_v1.md` reports training sizes of 530/531/532/531 because it predates the validation reservation. Those counts reconcile exactly with this proposal:

| Fold | Draft v1 sensitivity train (no validation reservation) | Minus reserved validation | Sensitivity train in this proposal |
|---|---:|---:|---:|
| 1 | 530 | 56 | 474 |
| 2 | 531 | 56 | 475 |
| 3 | 532 | 56 | 476 |
| 4 | 531 | 56 | 475 |

The official-protocol counterpart is 532 - 56 = 476 training videos in every fold.

Train-only videos: of the 28 videos that appear in training in all four original folds and never in test, the proposed validation sets contain 3, 4, 0 and 3 in folds 1 to 4 respectively. These videos originate in the official training pools, so their selection is documented behaviour, not an error.

### 8A.5 Sensitivity rule and its confound

Sensitivity rule: if a confirmed group has one member in a fold's official training set and the other in that fold's official test set, the **original training member is excluded** from that fold's sensitivity training set. The test member is retained. No video is relabelled, dropped from the dataset, or moved into test. This is exclusion of one member, not co-assignment of both members to one side.

Fold 1 removes two videos (one per confirmed group), folds 2 and 4 remove one each, fold 3 removes none.

Because test sets are identical in both protocols, results are compared on the same test examples. Any difference may still reflect (a) the smaller sensitivity training set and (b) one fewer example in an affected class, not only the removal of confirmed overlap. Fold 3 has no exclusion and is therefore the cleanest available reference point, but even fold 3 trains on 476 rather than the original 532 videos, so it isolates the validation-reservation effect and not the exclusion effect.

### 8A.6 Benchmark comparability caveat

The unchanged official test folds allow comparison on the same test examples, but reserving validation reduces official model training from 532 to 476 videos per fold. Any comparison with published results obtained on the full official training set must disclose this protocol difference. Small per-class validation counts (4 videos) make selection signals noisy.

### 8A.7 Manifest and re-verification

Draft manifest: `data/ucf_crime/manifests/split_proposal_confirmed_groups_v1.json` (206,563 bytes; SHA-256 6f08d7e15d662c1ae4f7deb552b1d8530df2c11a610289ad47464870a2e316bc; created in exclusive write mode). Its recorded `status` is `DRAFT — not frozen`. Field inventory, re-read and verified on 2026-11-02:

- Top level: `status`, `purpose`, `created_local` (2026-11-02T08:16:34), `python_version` (3.12.0), `validation_policy`, `limitations` (3 entries), `folds`.
- `validation_policy`: `videos_per_class` = 4; `seed_rule` = `random.Random(42 + fold)` over sorted classes and sorted candidate paths; `excluded_from_validation_pool` = 8 filenames, exactly the eight protected candidates listed in 8A.2.
- Each `folds[i]`: `source_train_file`, `source_train_sha256`, `source_test_file`, `source_test_sha256`, `seed` (43/44/45/46), and five exact path lists — `official_train` (476), `sensitivity_train` (474/475/476/475), `common_validation` (56), `official_test_unchanged` (168), `sensitivity_train_exclusions` (2/1/0/1).
- Recorded `limitations`: (1) confirmed-group separation does not prove full source disjointness; (2) 2,314 pHash fold-overlap candidates remain unreviewed; (3) the validation policy was revised after inspecting candidate memberships and before model training.

The manifest stores split entries and metadata only, never video bytes. The manifest's own SHA-256 above is a fingerprint for change detection; it is not a hash of any video.

A separate read-only verification cell reloaded the saved manifest together with the original official split files and confirmed, for all four folds:

- source split-file SHA-256 hashes unchanged;
- train/validation/test form the expected partition, with validation a subset of the original official training set;
- class counts of 34 (training), 4 (validation) and 12 (test), with 33 for sensitivity-affected classes;
- test sets byte-identical to the official test files (168 per fold);
- the expected sensitivity exclusions present in the affected folds and absent from fold 3;
- no protected candidate present in any validation list;
- confirmed-group train/test separation inside every sensitivity fold.

Counts re-verified as 476/474/56/168, 476/475/56/168, 476/476/56/168 and 476/475/56/168.

**What that verification did not do.** It did not re-hash or decode any video file, so it does not certify video-byte integrity or readability (those results come from the gates in sections 3 and 4). It does not establish source disjointness beyond the two confirmed groups. It validates no model, no score and no external pretraining corpus.

### 8A.8 Validation and reporting rules (binding once frozen)

1. Validation is used for model and hyperparameter selection only. No test metric may drive a validation, split, or selection decision at any point.
2. The official test folds are evaluated once per protocol, after the protocol and manifests are frozen, and are reported as-is.
3. Any change to validation membership, protection list, seeds, or exclusion rule after freezing requires a new manifest version, a new report draft, and a fresh verification pass. Frozen files are never edited in place.
4. The four folds reuse videos across roles in different fold models, so fold-level results are **not independent observations** and must not be pooled into a single significance claim.
5. With four validation videos per class, selection noise is expected; validation accuracy is not a performance claim.

### 8A.9 Limitations of this proposal

- The sensitivity evaluation addresses only the two confirmed groups. It does not adjudicate the 2,314 unresolved fold-overlap pHash candidates, and it must never be described as leakage-free or source-disjoint.
- **External pretraining provenance is an unquantified leakage channel.** The intended backbone is pretrained on an external corpus (for example Kinetics-400) that may contain source overlap with UCF-Crime material, since both draw on public web and CCTV footage. This audit covers within-dataset leakage only and cannot rule out pretraining/test overlap. It must be disclosed wherever pretrained weights are used, and it applies to both the official and the sensitivity protocol.
- **Cross-dataset overlap is unchecked.** Once ShanghaiTech material is added for multi-task training, a further channel opens through shared cameras, locations or web sources between datasets. No cross-dataset overlap check exists yet; it is required before any joint-training claim.
- `sensitivity_design_draft_v1.md` predates the validation reservation and reports training sizes of 530/531/532/531. Those numbers are superseded by section 8A.4 above; `sensitivity_design_draft_v3.md` carries the reconciled design. Draft v1 is retained unmodified for provenance.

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
