# Confirmed-Group Sensitivity Evaluation - Design Draft v3

**Status:** Draft v3; **not frozen**. No training has started.

**Supersedes:** `sensitivity_design_draft_v2.md`, retained unmodified. v3 updates the report cross-reference to `leakage_audit_report_draft_v5.md` and records the companion manifest SHA-256 fingerprint. No design rule, exclusion, or count changed.

**Version date:** 2026-11-02

**Supersedes:** `sensitivity_design_draft_v1.md`, which is retained unmodified for provenance. Draft v1 predates the reservation of a common validation set and therefore reports larger training counts (530/531/532/531). Use this draft together with section 8A of `leakage_audit_report_draft_v5.md`.

**Companion manifest:** `data/ucf_crime/manifests/split_proposal_confirmed_groups_v1.json` — 206,563 bytes, SHA-256 `6f08d7e15d662c1ae4f7deb552b1d8530df2c11a610289ad47464870a2e316bc`, recorded `status: DRAFT — not frozen`, `created_local: 2026-11-02T08:16:34`. Field inventory in section 8A.7 of `leakage_audit_report_draft_v5.md`.

## Purpose

Compare the official UCF-Crime action-recognition folds with a separate sensitivity evaluation that addresses the two confirmed sequence/event groups, while reserving one common validation set per fold for model and hyperparameter selection. The official protocol remains unchanged for benchmark comparability.

## Protocol summary

For each fold:

1. Reserve 4 validation videos per class (56 total) from the original official training pool, drawn with `random.Random(42 + fold)` over sorted class names and sorted candidate paths.
2. Train the official-protocol model on the remaining 476 training videos.
3. Train the sensitivity-protocol model on the same 476 minus any confirmed-group member that is in official training while its group partner is in official test.
4. Select the model on the common validation set only. Evaluate both protocols once on the unchanged 168-video official test set.

The eight protected candidates excluded from validation selection are the four confirmed-group members (`Arrest009`, `Shooting015`, `RoadAccidents005`, `RoadAccidents043`) and the four possible camera/background pair members (`RoadAccidents007`, `RoadAccidents050`, `Assault008`, `Fighting044`). Exclusion from validation eligibility does not remove any of them from training or test.

## Sizes

| Fold | Sensitivity train exclusions | Official train (post-validation) | Sensitivity train | Validation | Test (unchanged) |
|---|---|---:|---:|---:|---:|
| 1 | `Shooting015`, `RoadAccidents043` | 476 | 474 | 56 | 168 |
| 2 | `Arrest009` | 476 | 475 | 56 | 168 |
| 3 | none | 476 | 476 | 56 | 168 |
| 4 | `RoadAccidents005` | 476 | 475 | 56 | 168 |

Per class: 34 official training videos after validation reservation, 33 for sensitivity-affected classes, 4 validation videos, 12 test videos. Read-only checks confirmed that neither confirmed group crosses train/test in any sensitivity fold.

## Reconciliation with draft v1

| Fold | v1 train (no validation reservation) | v2 official train | v2 sensitivity train |
|---|---:|---:|---:|
| 1 | 530 | 476 | 474 |
| 2 | 531 | 476 | 475 |
| 3 | 532 | 476 | 476 |
| 4 | 531 | 476 | 475 |

Each v2 sensitivity count equals the v1 count minus 56 reserved validation videos.

## Evaluation considerations

- Train and evaluate the two protocols separately, with identical documented model, preprocessing and evaluation settings.
- Identical test sets permit comparison on the same test examples, but differences may reflect the smaller training set or one fewer example in an affected class, not leakage removal alone.
- Fold 3 has no exclusion; its data are identical under both protocols except for the validation reservation.
- `Arrest009` and `Shooting015` carry different class labels. Excluding a training counterpart does not resolve that label inconsistency; it only prevents the pair from crossing partitions in the sensitivity condition.
- Fold results are not independent observations, because videos recur across folds in different roles.

## Limitations

This design addresses only the two confirmed groups, not all possible shared sources or scenes. The 2,314 unreviewed pHash candidates remain unresolved; the sensitivity folds must not be described as fully leakage-free. External pretraining provenance (for example Kinetics-400 weights) is an additional unquantified leakage channel that this dataset audit cannot address. Cross-dataset overlap with any second dataset used in multi-task training is likewise unchecked. The group rules, class counts and manifests require review before freezing, and no official split file or dataset video has been modified.
