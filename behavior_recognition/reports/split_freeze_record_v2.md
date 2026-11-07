# UCF-Crime Split Freeze Record v2

**Supersedes:** `reports/split_freeze_record_v1.md` (3,381 bytes, SHA-256 `d202788ee0ffe56a13ba846297d771e360d214ac6f066c5e0d9827eaf9a1f02c`), retained unmodified on disk as provenance. Record v1 is never edited in place.

**Freeze status:** FROZEN — the freeze itself was executed exactly once, at `2026-11-03T08:06:52+06:00`, by Cell 8 of `01_dataset_audit.ipynb` with `CONSENT = True`. This document corrects the **written record** of that freeze; it does not re-run, re-decide or re-time anything.

**Frozen manifest (unchanged, authoritative):** `data/ucf_crime/manifests/split_proposal_confirmed_groups_v2_frozen.json` (203,098 bytes, SHA-256 `69e29743126b8369bf3d78f6d0e12131802a64a9c89bc4b292102dffec30e4b4`)

**Authority documents**

| Artifact | SHA-256 | Bytes |
|---|---|---:|
| `reports/leakage_audit_report_draft_v5.md` | `aa0154bc8b0a9bf5034abc4112b4d739de249a1ac4c277b495e077b7d11435a3` | 25,284 |
| `reports/sensitivity_design_draft_v3.md` | `49d572d98def0884415d473602b06a7d51e205c02166a0304c4cf950e7e6cac8` | 4,673 |
| `data/ucf_crime/manifests/split_proposal_confirmed_groups_v1.json` (draft, superseded but retained) | `6f08d7e15d662c1ae4f7deb552b1d8530df2c11a610289ad47464870a2e316bc` | 206,563 |

## Why v2 exists — documentation-only correction, no data change

The freeze was executed by a Jupyter kernel that still held the **pre-Cell-13.5 build** of the cell. The wording patch had been applied and verified on disk at 08:00:18, but the notebook was not re-read from disk before the cell was run, so the code that actually executed was the older build. This is a procedural defect in how the cell was run, not a defect in the split, the gates or the manifest.

Evidence, measured from the artefacts rather than assumed:

| Check | Record v1 as written | Patched build would have produced |
|---|---|---|
| record size | 3,381 B | ~4.3 KB (REC_TEXT template 4,246 chars) |
| `common validation of 56 videos` | 1 | 0 |
| `Sizes 476/474/56/168/2` | 1 | 0 |
| `test sets identical to the official test files` | 1 | 0 |
| manifest `freeze.clarifications_recorded_at_freeze` | absent | present |

**The frozen split data is unaffected, and this was verified rather than asserted.** Parsing the draft v1 manifest and the frozen v2 manifest and comparing them as objects gives: keys only in v2 = `['freeze']`; keys only in v1 = none; values changed = `['status']`; payload identical when `status` and `freeze` are excluded = **True**; per-fold sizes read from the frozen file = [(476, 474, 56, 168, 2), (476, 475, 56, 168, 1), (476, 476, 56, 168, 0), (476, 475, 56, 168, 1)], which matches the recorded expectations 476/474/56/168/2, 476/475/56/168/1, 476/476/56/168/0, 476/475/56/168/1 exactly. The byte size *fell* from 206,563 to 203,098 only because the draft was serialised at a deeper JSON indent and the freeze re-serialised the same payload at indent 2; a smaller re-dumped JSON is not a smaller payload.

## What is frozen

- Per fold: a **fold-specific** validation set of 56 videos (4 per class), an official training set of 476 videos, a sensitivity training set of 474 (fold 1) / 475 (fold 2) / 476 (fold 3) / 475 (fold 4), and that fold's unchanged official test set of 168 videos.
- Validation is **not shared across folds**. Measured by the Cell 13 split-structure audit: 0 of the 56 videos are common to all four folds and the union of the four validation sets is 200 videos. The manifest key `common_validation` is a legacy name meaning "the validation set this fold shares with its own sensitivity run", not "one validation set shared by every fold".
- The four official test files are **four different partitions** of the 700 official videos, not one shared test set. Measured: each fold has 532 train + 168 test = 700 with zero within-fold overlap and exactly 12 test videos per class; the union of the four test sets is 672 videos; 28 videos appear in no test fold; all six pairwise test overlaps are 0. Every official video is tested exactly once and trained on in the other three folds, so "the official test set" must always be cited as fold k's test set.
- The eight protected candidates excluded from validation selection: `Arrest009`, `Shooting015`, `RoadAccidents005`, `RoadAccidents043`, `RoadAccidents007`, `RoadAccidents050`, `Assault008`, `Fighting044`.
- Selection rule: `random.Random(42 + fold)` over sorted class names and sorted candidate paths (fold seeds 43-46).
- Sensitivity rule: when a confirmed group straddles a fold's official train and test, the original training member is excluded from that fold's sensitivity training set; the test member is retained.
- Environment recorded at freeze: Python 3.12.0; Windows-11-10.0.26300-SP0.

## Gate re-verified immediately before freezing

Sizes (official_train / sensitivity_train / validation / test / exclusions) fold 1 476/474/56/168/2, fold 2 476/475/56/168/1, fold 3 476/476/56/168/0, fold 4 476/475/56/168/1; each fold's test set identical to that fold's official test file; validation a subset of the official training pool; three-way disjoint partition; official + validation = 532; sensitivity = official minus the recorded exclusions; class counts 34 (train), 4 (validation), 12 (test), 33 for sensitivity-affected classes; no protected candidate in any validation list; both confirmed groups separated in every sensitivity fold; official split-file SHA-256 values unchanged since the draft was written. All 56 checks returned Y (14 per fold) and printed ALL GATE CHECKS PASSED, and all eight `train_00N.txt` / `test_00N.txt` re-hashed to their recorded values.

## Clarifications recorded at freeze

These are the clarifications the stale run failed to embed in the frozen manifest. They are recorded here and in `data/ucf_crime/manifests/split_freeze_clarifications_v1.json`; the frozen manifest file itself is left byte-identical.

    {
      "validation_is_fold_specific": "0 of 56 validation videos are common to all four folds; the union of the four validation sets is 200 videos. The manifest key common_validation is a legacy name and does not mean one shared validation set.",
      "official_test_is_four_partitions": "the four official test files are different partitions of the 700 official videos: test union 672, 28 videos in no test fold, all six pairwise test overlaps 0. Always cite fold k's test set.",
      "sensitivity_train_sizes": {
        "1": 474,
        "2": 475,
        "3": 476,
        "4": 475
      },
      "measured_by": "01_dataset_audit.ipynb Cell 13 split-structure audit",
      "recorded_in": "reports/split_freeze_record_v2.md (the stale freeze run did not write this block into the frozen manifest)"
    }

## Defect register for record v1

| # | record v1 passage | why it is wrong | corrected wording |
|---|---|---|---|
| D1 | "common validation of 56 videos" | implies one validation set shared by all folds; measured 0 of 56 common to all four folds, union 200 | "a **fold-specific** validation set of 56 videos (4 per class)" |
| D2 | "official training set of 476 videos ... sensitivity training set as recorded (474/475/476/475) ... the unchanged official test set of 168 videos" | numbers are right but unlabelled and "the official test set" implies a single shared set | each fold's own official test set; four different partitions, union 672 |
| D3 | "Sizes 476/474/56/168/2, ..." | five unlabelled figures per fold, no field order given | "Sizes (official_train / sensitivity_train / validation / test / exclusions) fold 1 ..., fold 2 ..." |
| D4 | "test sets identical to the official test files" | true per fold but reads as one shared test set | "each fold's test set identical to that fold's official test file" |
| D5 | manifest `freeze.clarifications_recorded_at_freeze` missing | the stale run did not contain that block | recorded in this document and in the sidecar JSON |

## What this freeze does not authorise

Clip sampling policy, input resolution and FPS, long-video handling, pretrained weight selection, ShanghaiTech acquisition and audit, and any model training remain open and undecided. Freezing the split does not start training.

## Limitations carried forward (unchanged)

The sensitivity evaluation addresses only the two confirmed groups. 2,314 pHash fold-overlap candidates remain unreviewed; full source disjointness is not claimed. External pretraining provenance (for example Kinetics-400 weights) is an additional unquantified leakage channel. Cross-dataset overlap with any second dataset used for multi-task training is unchecked. Fold-level results are not independent observations because videos recur across folds in different roles.

## Change policy and citation rule

Validation membership, the protected-candidate list, the seeds and the exclusion rules were fixed at `2026-11-03T08:06:52+06:00` and must not change. Any change to the split requires a new frozen manifest version, a new report draft and a fresh verification pass. **Cite this v2 record in the thesis appendix**; record v1 remains on disk only as provenance for the sequence of events above, and this repair changes documentation only.
