# UCF-Crime Split Freeze Record v1

**Freeze status:** FROZEN

**Frozen at (local):** 2026-11-03T08:06:52+06:00

**Frozen manifest:** `data/ucf_crime/manifests/split_proposal_confirmed_groups_v2_frozen.json` (203,098 bytes, SHA-256 `69e29743126b8369bf3d78f6d0e12131802a64a9c89bc4b292102dffec30e4b4`)

**Authority documents**

| Artifact | SHA-256 | Bytes |
|---|---|---:|
| `reports/leakage_audit_report_draft_v5.md` | `aa0154bc8b0a9bf5034abc4112b4d739de249a1ac4c277b495e077b7d11435a3` | 25,284 |
| `reports/sensitivity_design_draft_v3.md` | `49d572d98def0884415d473602b06a7d51e205c02166a0304c4cf950e7e6cac8` | 4,673 |
| `data/ucf_crime/manifests/split_proposal_confirmed_groups_v1.json` (draft, superseded but retained) | `6f08d7e15d662c1ae4f7deb552b1d8530df2c11a610289ad47464870a2e316bc` | 206,563 |

**What is frozen**

- Per fold: common validation of 56 videos (4 per class), official training set of 476 videos, sensitivity training set as recorded (474/475/476/475), and the unchanged official test set of 168 videos.
- The eight protected candidates excluded from validation selection: `Arrest009`, `Shooting015`, `RoadAccidents005`, `RoadAccidents043`, `RoadAccidents007`, `RoadAccidents050`, `Assault008`, `Fighting044`.
- Selection rule: `random.Random(42 + fold)` over sorted class names and sorted candidate paths (fold seeds 43-46).
- Sensitivity rule: when a confirmed group straddles a fold's official train and test, the original training member is excluded from that fold's sensitivity training set; the test member is retained.
- Environment recorded at freeze: Python 3.12.0; Windows-11-10.0.26300-SP0.

**Gate re-verified immediately before freezing**

Sizes 476/474/56/168/2, 476/475/56/168/1, 476/476/56/168/0, 476/475/56/168/1; test sets identical to the official test files; validation a subset of the official training pool; three-way disjoint partition; official + validation = 532; sensitivity = official minus the recorded exclusions; class counts 34 (train), 4 (validation), 12 (test), 33 for sensitivity-affected classes; no protected candidate in any validation list; both confirmed groups separated in every sensitivity fold; official split-file SHA-256 values unchanged since the draft was written.

**What this freeze does not authorise**

Clip sampling policy, input resolution and FPS, long-video handling, pretrained weight selection, ShanghaiTech acquisition and audit, and any model training remain open and undecided. Freezing the split does not start training.

**Limitations carried forward (unchanged)**

The sensitivity evaluation addresses only the two confirmed groups. 2,314 pHash fold-overlap candidates remain unreviewed; full source disjointness is not claimed. External pretraining provenance (for example Kinetics-400 weights) is an additional unquantified leakage channel. Cross-dataset overlap with any second dataset used for multi-task training is unchecked. Fold-level results are not independent observations because videos recur across folds in different roles.

**Change policy**

After this freeze, validation membership, the protected-candidate list, the seeds and the exclusion rules must not change. Any change requires a new frozen manifest version, a new report draft, and a fresh verification pass. Frozen files are never edited in place; the draft manifest and all earlier report drafts are retained unmodified.
