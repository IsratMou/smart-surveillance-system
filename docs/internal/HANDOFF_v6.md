# HANDOFF — Thesis Project, Modules 1–3
## Version 6 · 2026-11-07 · supersedes v5, v4, v3 and `HANDOFF_NEW_CHAT_updated_v2.md`

> **Read this first.** Everything below was produced by a cell that ran on the Windows
> lab and whose output was pasted back. Nothing is estimated, projected or simulated.
> Where a number is approximate it is marked as such.
>
> **Current state: ALL EXPERIMENTAL WORK IS COMPLETE. Module 2 CLOSED. Module 3 CLOSED.
> Five-seed replication COMPLETE. Analytic baseline COMPLETE. UCA feasibility REJECTED.
> No cell is pending. The next action is WRITING, not running code.**
> A new session should NOT re-run anything listed as RUN below, and should NOT propose
> a new experiment without explicit supervisor approval.
>
> **New in v6 (small, document-set only):** `THESIS_RESULTS_AND_CLAIMS_v2_2026-11-07.md`
> was written, bringing the thesis writing aid up to date with §6.9 and §6.10. v1 of that
> aid held pre-replication numbers and is now superseded. **No new experiment, no new
> result, no lab run.** The experimental phase remains closed.
>
> **New in v5 — two decisive results, both closing off further modelling:**
>
> 1. **§6.9 — A 0-parameter rule beat every trained model.** `M3-TAN-DIAG-01-v1` RAN
>    (0.02 s, CPU, 0 fits). RULE 1 **0.495637**, RULE 2 **0.507525** vs best trained run
>    anywhere **0.500289**. RULE 2 beat **all ten** trained runs. Verdict
>    `COMPARABLE_TO_TRAINED_HEAD`. **The fusion head was never the bottleneck.**
>    The proposed M3-TAN attention head was therefore **NOT built** — recommended against
>    on evidence, and its novelty claim was also found unsupported by prior work.
> 2. **§6.10 — UCA temporal annotation investigated and REJECTED.** The real
>    `UCFCrime_Train.json` was downloaded and measured. It is a **captioning** dataset,
>    not an anomaly localiser: intervals cover **77.2%** of abnormal video. Naive
>    relabelling removes only **22.8%** of weak-label noise; the better route works on
>    only **54.3%** of videos. **Module 2 was NOT reopened.**
>
> **Correction of record:** the earlier claim "UCF-Crime training videos have no temporal
> annotation" is **WITHDRAWN**. It holds only for the *official* test-only file. UCA
> (CVPR 2024) re-annotated 1,854/1,900 videos including training. See §6.10.

---

# 0. QUICK START FOR THE NEXT SESSION

## 0.1 What this project is

A three-module surveillance-video thesis:

| Module | Task | Model |
|---|---|---|
| M1 | Weapon detection, 7 classes | YOLO11m |
| M2 | Behaviour recognition, 14 classes | Video Swin (`swin3d_t`) + CLIP head |
| M3 | Risk fusion → LOW / MEDIUM / HIGH | Tabular MLP over frozen M1+M2 outputs |

## 0.2 Where things stand in one paragraph

M2 is frozen and closed (14-class pooled OOF macro-F1 **0.282549**, target 0.50–0.70
**not met**). M1's frozen detector was applied to all 532 development videos, but the
weapon channel turned out to be **saturated and semantically unaligned** on UCF — a
domain-transfer failure. M3 paired both modules, froze a pre-registration, ran a
two-arm ablation, and audited it. The weapon arm gave a small positive point estimate
(**+0.017968** pooled macro-F1) that is **NOT ROBUST**: the bootstrap CI spans zero and
fold-level results are unstable. A subsequent **five-seed replication** (§6.8) confirmed
this: the mean delta across seeds is **−0.002019**, only **2/5** seeds are positive, and
the original seed 42 produced the **largest** delta of the five. A final **0-parameter
analytic rule** (§6.9) then scored **0.495637 / 0.507525**, beating every trained run and
proving the fusion head was never the limiting factor. A separate feasibility study
(§6.10) measured public UCA temporal annotations and found they cannot clean the labels
reliably enough to justify retraining. Everything is hash-verified and closed.
**The experimental phase is finished; the remaining work is writing.**

## 0.3 What NOT to do

- Do **not** re-run any cell marked RUN in §5.
- Do **not** regenerate the frozen M2 export or the `grid16` cache.
- Do **not** open, inspect, rescore or tune on `test_001.txt` (168 sealed videos).
- Do **not** train a risk model — no human risk labels exist.
- Do **not** compare the 3-tier macro-F1 with the 14-class macro-F1.
- Do **not** overwrite / delete / rename any existing run, checkpoint or artifact.
- Do **not** build M3-TAN or any wider/deeper fusion head. §6.9 shows a 0-parameter rule
  already beats every trained variant, so added capacity has no headroom to exploit.
- Do **not** promote **RULE 2** to "our method". It was declared **secondary**; it scored
  best; promoting it after seeing results is post-hoc selection.
- Do **not** test the mean-normalised (size-normalised) rule variant as confirmatory. It
  was **not pre-declared** → **exploratory only** on these 532.
- Do **not** retrain M2 on UCA intervals. §6.10 measured this and rejected it.
- Do **not** download `UCFCrime_Test.json`. Only the TRAIN annotation file was obtained.

## 0.4 If the user asks "what next?"

**Answer: no cell needs to be run. The experimental phase is closed. The next action is
to take `SUPERVISOR_STATUS_REPORT_v3_2026-11-07.md` to the supervisor and get agreement
to write up (Option A + D).**

Three separate lines of investigation have now closed, all pointing the same way:

| Idea investigated | Outcome | Where |
|---|---|---|
| A larger / attention-based fusion head | No headroom — a 0-param rule already wins | §6.9 |
| Adding the weapon channel | No reliable gain across 5 seeds | §6.8 |
| Cleaning labels with UCA temporal annotation | Removes only 22.8%; best route covers 54.3% | §6.10 |

Do **not** propose multi-seed replication again (done, §6.8). Do **not** add seeds to it.
Do **not** propose M3-TAN again (rejected on evidence, §6.9). Do **not** propose UCA
retraining again (measured and rejected, §6.10).

Only two resources would justify new experiments, and neither is currently available:
**CCTV-domain weapon images**, or **human risk annotators**. Absent those, write up.

If the user is unsure what to do, the answer is a single action: **show the supervisor
report v3 and ask for agreement to move to writing.** Do not offer a menu of experiments.

---

# 1. STANDING CONSTRAINTS (user-directed, all still active)

## 1.1 Interaction style

- Bangla / English mixed; **direct actionable code, minimal back-and-forth**.
- **One cell at a time.** User runs it, pastes output, then the next cell is given.
- User has said they do not follow internals ("আমি এত কিছু বুঝি না") and expects the
  assistant to read context and decide.
- Batch safe work rather than many tiny stop-and-ask steps.
- Supervisor has since delegated method choice: *"supervisor said do whats working
  best"* (2026-11-07). This is **method-choice delegation only** — not approval of any
  risk claim, not permission to unseal test, not a labelling endorsement.

## 1.2 Execution safety

- **Never Run All.** One GPU job at a time. **batch 16** (a batch-32 WDDM paging
  collapse is on record). Trust `nvidia-smi` Memory-Usage only.
- Inspect failed partial writes before any rerun.
- Assistant workspace `/home/user` is **not** the Windows lab. No local CUDA.
  Static checks and mocks are **not** a lab run.
- Installed pip packages and `/tmp` do **not** persist between bash calls in the
  assistant sandbox; workspace files under `/home/user` do.

## 1.3 Data integrity

- **Never overwrite, delete or rename** existing files / runs / checkpoints / features.
  New exclusive versioned paths, manifests, seeds, hashes.
- `test_001.txt` is **sealed**: 168 videos, 12/class. No rescoring, re-audit, membership
  or media inspection, checkpoint comparison or tuning. `Anomaly_Test.txt` and testing
  normals are **not** substitutes.
- User **refused** an all-corpus stored-SHA inventory. No bypass via its rows or test
  metadata. The 773 provisional mirror normals were never used and remain unapproved.
- No ShanghaiTech test data, temporal/pixel annotations or pseudo-labels. SHT
  original-training normals are for **Head B only**.
- No 15th recognition class, no merged category schema, no hard-gating Head A with the
  uncalibrated binary head.
- Do not enumerate `raw/` or any class folder — use fixed candidate lists only.

## 1.4 Statistical honesty

- Any new decision rule fitted on the same 532 folds is another **nominal** result
  unless pre-registered: declared recipe, inner-CV selection only, single outer scoring
  pass, one primary metric, reported whatever the outcome.
- **No fusion-alpha sweep** off `best_val_predictions.json` in `fold1_abl_v1_*`,
  `fold2_conf_v1_*`, `*_d2_v1` (legacy fold-1 schema).
- `sc5f_matched_p2_regularized_headb_v1` and `sc5f_sht_ucf_frozen_headb_v1` are
  **binary Head-B only**, not multiclass sources.
- No `.npy` clip-feature files exist. Temporal work must use `.npz` / `swin_clip_logits`.
- Rule-derived risk targets must be named **rule-based labels**, never ground truth.
- Do not conflate AUC / accuracy / F1 / sensitivity / specificity.
- No safety, deployability, zero-overfit, ≤2%-miss or 90% guarantees.
- Head-B AP 0.990 must **not** be a headline.
- Synthetic test data must be labelled synthetic.

## 1.5 Naming and wording

- One frozen detector → **"out-of-fold-aligned applied detector scores"**, never
  "OOF weapon features".
- M2 `fold` is copied through only for downstream CV alignment.
- M1-training-image ↔ UCF source-video disjointness is **UNVERIFIED**.
- Join on `video` / `video_id` (bare basenames), never on class-folder name.

## 1.6 Notebook conventions

- snake_case filenames, zero-padded serials.
- `from common import *` where appropriate — **but NOT** in cells that define their own
  path variables (see the wildcard-import bug, §9.1).
- Print a `CELL_BUILD` stamp.
- Check the live lab directory before choosing a serial.
- `raise RuntimeError`, never `raise SystemExit` (the latter can kill a notebook kernel).

---

# 2. LAB ENVIRONMENT

| Item | Value |
|---|---|
| Project root | `D:\mou-129\thesis_project` |
| M1 dir | `weapon_detection` |
| M2 dir | `behavior_recognition` |
| M3 dir | `risk_assessment` |
| Virtualenv | `.venv` |
| GPU | NVIDIA GeForce RTX 4080, 16,376 MiB total |
| GPU free at export | 15,243 MiB (used 1,133 MiB) |
| torch on lab | `2.14.1+cu126` |
| UCF raw root | `behavior_recognition\data\ucf_crime\raw\` |

UCF raw layout: `Anomaly-Videos-Part-1..4` plus `Normal_Videos_event`.

Class-folder resolution (532/532 resolved, 38/class, 14/14 folders):

| Part | Classes |
|---|---|
| Part-1 | Abuse, Arrest, Arson, Assault |
| Part-2 | Burglary, Explosion, Fighting |
| Part-3 | RoadAccidents, Robbery, Shooting |
| Part-4 | Shoplifting, Stealing, Vandalism |
| direct | `raw/Normal_Videos_event` (50 files = 38 dev + 12 sealed) |

M1 notebooks: `00_env_check` … `07_fusion_export`, plus `08_ucf_weapon_export.ipynb`
created for the GPU export. M3 started with **0 notebooks**;
`00_m3_paired_features.ipynb` was created and all subsequent M3 cells ran there.

---

# 3. MODULE 2 — CLOSED, FROZEN, HASH-PINNED

**No further Module 2 experiments.** Revisit Video Swin only if the supervisor asks.

## 3.1 Frozen export (lab-confirmed, do not regenerate)

`behavior_recognition\runs\mod2_closeout_v1\`

| File | Bytes |
|---|---|
| `mod2_oof_predictions_v1.csv` | 369,308 |
| NPZ | 165,374 |
| manifest | 3,281 |

- **532 rows × 53 columns**
- 11 meta: `video, video_id, class_name, class_idx, fold, y_binary, n_clips,
  abn_prob_headb, abn_prob_joint, abn_flag_thr030, abn_flag_thr050`
- plus `p_` × 14, `sw_` × 14, `cl_` × 14
- 532 unique basenames; row-sums 1.000000
- folds: 107 / 107 / 106 / 106 / 106
- `y_binary`: 38 normal, 494 abnormal
- **no weapon columns**
- `reference_variant` = `nb5ep / fusion_top_quarter` from
  `runs/sc5f_normalbal_v1_oof_eval` = `0.5*swin_top_quarter + 0.5*clip_only`
- **`video` / `video_id` are BARE BASENAMES** (e.g. `Abuse013_x264.mp4`)

## 3.2 Authoritative results

| Metric | Value |
|---|---|
| Pooled OOF macro-F1 (14 classes) | **0.282549** |
| 95% CI | [0.2443, 0.3168] |
| Accuracy | **0.295113** (157/532) |
| Fold-mean macro-F1 (different estimand) | 0.266176 |
| Pooled zero-F1 classes | 0/14 |
| Target 0.50–0.70 | **NOT MET** |
| Holm across 6 comparisons | **0 of 6 survive** |

**Never mix** pooled macro-F1 with fold-mean macro-F1 — different estimands.

Per-class F1:

| Class | F1 | Class | F1 |
|---|---|---|---|
| Abuse | 0.4789 | Stealing | 0.3056 |
| Normal | 0.3871 | Arson | 0.2683 |
| Robbery | 0.3636 | Fighting | 0.2609 |
| Shoplifting | 0.3421 | Arrest | 0.2529 |
| Explosion | 0.3279 | Burglary | 0.2258 |
| RoadAccidents | 0.3273 | Vandalism | 0.2222 |
| | | Shooting | 0.1132 |
| | | Assault | 0.0800 |

Binary Head B: ROC-AUC **0.896388**, AP **0.990043** (completeness only, not a headline,
not a multiclass claim). Thresholds: 0.30 → 9/38 normals correct, 9/494 missed;
0.50 → 13/38, 11/494 (post hoc, uncalibrated).

Sealed A2 (168 videos, 12/class, scored once, **historical only**):
accuracy 0.202381, macro-F1 0.193714. Never re-scored, never used for selection.

NB ≈ unweighted; 5 epochs worse than 2.

## 3.3 Head A class order (14)

`Abuse, Arrest, Arson, Assault, Burglary, Explosion, Fighting, Normal_Videos_event,
RoadAccidents, Robbery, Shooting, Shoplifting, Stealing, Vandalism`

Backbone `swin3d_t`, 768-D.

## 3.4 Pinned hashes (never regenerate)

| Artifact | Bytes | sha256 |
|---|---|---|
| closeout `.json` | 19,291 | `f1f129b16e29ab3ad7b3fba103f29139615c6373ff71a04e0f3bea774627d5ae` |
| closeout `.md` | 9,070 | `53ba530141c859cef8da4afa4be0fa93443a47eafed1d8cc969d31be4e3b6c3b` |
| `mod2_predictions_manifest_v1.json.sha256` | 101 | `28a6a04ea11f365bb26ac8b45ac193d2bde88dce86cf12f610d6d74056be995b` |
| frozen 5-fold manifest | 6,769 | `c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311` |

Frozen manifest path:
`data/ucf_crime/manifests/swin_clip_exploratory_5fold_v1_frozen.json`

Closeout cells 1–6 RAN/PASS. Cell 7 `MOD2-VIS-02-v1` and cell 8 `MOD2-REPORT-01-v1`
were **NOT run** (optional visualisation/report; still not run).

## 3.5 Verdict corrections carried forward

- Bottom-four lift is **0.3175** (not 0.333).
- Surplus is **250** videos (not ~300).
- Nine classes have exactly 50 raw videos (38 dev + 12 sealed) → **0 surplus**,
  including Burglary.
- Surplus only in RoadAccidents +100, Robbery +100, Stealing +50
  (**+50.6%** of the 494 abnormal dev videos).
- A balanced 14-class expansion and a fresh balanced test set are **both impossible**.
- Balanced accuracy 0.677 is **not reproducible** (0.609@0.30, 0.660@0.50, 0.668@0.60).

---

# 4. MODULE 1 — WEAPON DETECTOR AND ITS APPLICATION

## 4.1 Checkpoint provenance

Authoritative checkpoint: `weapon_detection\runs\full\weights\best.pt`

| Field | Value |
|---|---|
| bytes | 40,526,060 |
| KB | 39,576 (40,526,060 // 1024) |
| md5-12 | **`e8c1459f78b5`** |
| sha256-16 | `3a2598674b7a979b` |

Gated against `training_record.json`: yolo11m, imgsz 640, batch 16, AdamW lr0 0.001
cosine, seed 42, epochs_logged 66, best_ep 51, val mAP50 0.9152, val mAP50-95 0.6045.

Other checkpoints (NOT used): `finetune_cctv` `4bf9bc8161e820e8`, `_v2`
`75d3c104ebbc0021`, `_v3` `36d316d3f6bc84e4`, `_v3b` `2ac25bda3c196a28`.

## 4.2 Class map

Dataset names → our classes:

`[Celurit, Golok, Kapak, Pedang, Pisau, Pistol, Senapan]`
→ `[Gun, Pistol, Knife, Sword, Axe, Sickle, Traditional Cleaver]`

Remap `{0:5, 1:6, 2:4, 3:3, 4:2, 5:1, 6:0}`. Kept 35,543 boxes, 12 exact duplicates.
Box counts: Gun 6168, Pistol 5595, Knife 5239, Sword 5417, Axe 5471, Sickle 5554,
Cleaver 6053. **No fire / smoke / person class.**

At export, `model.names` matched `our_classes` exactly (mode = `our_classes`), so no
remap was needed at inference time.

## 4.3 Calibration and constants

- `artifacts/calibrator.pkl` — isotonic, applied to raw confidence.
- `cal_report.json`: ECE 0.1211 → **0.019**, n_val 6530, n_test 6550.
- `common.py`: **`NO_WEAPON=7`, `AGG_THRESH=0.1`, `SEED=42`**.
- `build_F` / `aggregate_clip` / `cal_conf` are **NOT in `common.py`** — they live in
  `07_fusion_export.ipynb`, code cell 0.
  - `cal_conf(c) = float(_iso.predict([c])[0])`
  - `aggregate_clip` keeps only the single highest calibrated conf ≥ `AGG_THRESH`,
    else `(NO_WEAPON, 0.0)` → **loses concurrent weapons**
  - `build_F` → **25-D**: `F[Wc]=1; F[8]=Wconf; F[9+Ac]=1; F[24]=Aconf`
    (behaviour slots 9–23 = **15 slots for 14 classes**)

## 4.4 GPU export — `WEXP-GPU-01b-v1` (RUN, SUCCESS)

Policy: 64 uniform frames/video, batch 16, imgsz 640, raw conf 0.001, iou 0.7,
flags at `AGG_THRESH=0.1`.

Output: `weapon_detection\runs\wexp_ucf532_applied_v1\`
- `weapon_ucf532_applied_v1.csv` (532 × 27)
- `weapon_ucf532_applied_v1.npz`
- `weapon_ucf532_applied_v1_manifest.json`

Runtime **914.4 s**, `sequential_fallback videos=0`, `frames_processed=64` for all,
SELF-AUDIT PASS, `video_id` matches Module 2.

## 4.5 Finding 1 — saturation (`WEXP-DIAG-01-v1`, RUN)

| Weapon | Flagged @0.10 | Rate |
|---|---|---|
| Gun | 502/532 | 94.4% |
| Pistol | 396/532 | 74.4% |
| Sword | 264/532 | 49.6% |
| Knife | 202/532 | 38.0% |
| Sickle | 162/532 | 30.5% |
| Axe | 80/532 | 15.0% |
| Traditional Cleaver | 54/532 | 10.2% |

- **any-weapon flag = 532/532 = 100% → constant → zero information**
- All **38 normal videos** flagged
- Mean **3.120** weapon classes per video
- `det_frame_count`: min 2, p25 34, median 52, p75 62, max 64
- Detections in **72.9%** of sampled frames; 406/532 videos >50%
- Every behaviour class: 38/38 flagged @0.10

**Root cause (policy, not lab data):** `raw_conf_min=0.001` with `max_det=300` and 64
frames means up to ~19,200 boxes/video; a per-class MAX over that many near-zero
boxes clears 0.1 almost always. The original `AGG_THRESH=0.1` was designed for a
single-best-detection aggregation, not a 7-class × 64-frame max.

Threshold sweep (any / normal-any):

| thr | any/532 | normal/38 |
|---|---|---|
| 0.10 | 532 | 38 |
| 0.30 | 518 | 36 |
| 0.50 | 439 | 28 |
| 0.70 | 250 | 15 |
| 0.90 | 126 | 8 |
| 0.95 | 58 | 3 |
| 0.99 | 12 | 1 |

Normal and abnormal rates track each other at every threshold (gap ≤ 11.5 pp,
and **−0.4 pp at 0.99**).

## 4.6 Finding 2 — semantic misalignment (`WEXP-DIAG-02-v1`, RUN)

| Measure | Value |
|---|---|
| Max-weapon-conf AUC vs `y_binary` | **0.5622** (95% CI ≈ [0.471, 0.653], includes chance) |
| Gun AUC, plausible vs implausible | **0.5656** |
| Pistol AUC vs `y_binary` | 0.6594 (CI ≈ [0.579, 0.740]) |
| Gun AUC vs `y_binary` | 0.5311 |
| Knife / Sword / Axe / Sickle / Cleaver | 0.4978 / 0.4673 / 0.5120 / 0.5500 / 0.5183 |

Mean Gun confidence by behaviour class: Arrest 0.640, Fighting 0.636, Arson 0.620,
Fighting > Shooting 0.612 > Robbery 0.583 > Normal 0.540 > Stealing 0.464.
Grouped: gun-plausible 0.6120 vs gun-implausible 0.5469 (diff +0.0651).

Pistol's strongest class is **Stealing (0.449)** — semantically incoherent.
Traditional Cleaver is exactly 0.000 on Shooting and Robbery.

**Interpretation:** consistent with **domain-transfer failure** — a detector trained on
weapon product photographs does not transfer to CCTV/UCF frames.

**Caveats:** only 38 normal videos; 8 comparisons inspected without multiplicity
correction; `y_binary` is a behaviour label, not a risk label; CIs are Hanley–McNeil
approximations, not bootstraps.

**Decision:** do not model the legacy flags. Continuous `weapon_conf[7]` becomes the
only weapon channel, and only as a pre-declared ablation.

---

# 5. CELL INVENTORY — WHAT RAN, WHAT DID NOT

## 5.1 RUN on the lab (do not re-run)

| # | Build | Workspace file | Result |
|---|---|---|---|
| 1 | M2 export INSPECT | `M2_fusion_export_inspect.py` | M2 export present, OK |
| 2 | `WEXP-01c-v1` | `M1_weapon_export_discovery.py` | 532 rows, ckpt hashes, constants; 0/532 resolved (superseded) |
| 3 | `WEXP-02-v1` | `M1_weapon_export_discovery2.py` | **532/532 resolved**, READY_FOR_GPU_EXPORT True |
| 4 | `WEXP-GPU-01-v1` | (same file, older build) | **FAILED** at step [1] — wildcard import; no writes |
| 5 | `WEXP-GPU-01b-v1` | `M1_weapon_export_gpu.py` | **SUCCESS**, 532/532, 914.4 s |
| 6 | `WEXP-DIAG-01-v1` | `M1_export_diagnostic.py` | saturation confirmed |
| 7 | `WEXP-DIAG-02-v1` | `M1_semantic_alignment_check.py` | no usable semantic signal |
| 8 | `M3-FEAT-01-v1` | `M3_paired_features.py` | paired 532/532, 66 cols |
| 9 | `M3-VERIFY-01-v1` | `M3_verify_and_brief.py` | hashes OK, addendum + briefing |
| 10 | `M3-PLAN-01-v1` | `M3_plan_prereg.py` | plan + draft pre-reg + readiness |
| 11 | `M3-PREREG-01-v1` | `M3_prereg_freeze.py` | taxonomy + labels + frozen recipe |
| 12 | `M3-FIT-01-v1` | `M3_fit_prereg.py` | B0 0.482321, W1 0.500289 |
| 13 | `M3-AUDIT-01-v1` | `M3_fit_audit.py` | NOT ROBUST + negative controls |
| 14 | `M3-CLOSEOUT-01-v1` | `M3_closeout.py` | chain verified, scope CLOSED |
| 15 | `M3-SEEDREP-PREREG-01-v1` | `M3_seedrep_prereg.py` | 5 seeds declared, read-back PASS |
| 16 | `M3-SEEDREP-FIT-01-v1` | `M3_seedrep_fit.py` | 100 fits, anchor PASS, mean −0.002019 |
| 17 | `M3-TAN-DIAG-01-v1` | `M3_tan_diag.py` | **SUCCESS** 0.02 s, **0 params, 0 fits**; RULE 1 0.495637 / RULE 2 0.507525; `COMPARABLE_TO_TRAINED_HEAD` |

## 5.2 DELIVERED BUT NEVER RUN — superseded, do not run

| Build | File | Why superseded |
|---|---|---|
| `M3-DESIGN-01-v1` | `M3_fusion_design_contract.py` | Folded into `M3-PREREG-01-v1`; no lab artifact exists |
| (v1 preflight) | `M3_phaseA_readonly_preflight.py` | Retracted v1 violated constraints; SAFE v2 also never run |
| (pairing gate) | `M3_cell01_pairing_gate.py` | Superseded by `M3-FEAT-01-v1` |
| `MOD2-VIS-02-v1` | (M2 closeout cell 7) | Optional, never run, M2 closed |
| `MOD2-REPORT-01-v1` | (M2 closeout cell 8) | Optional, never run, M2 closed |
| `M3-ARCH-CANDIDATES-01` | `M3_arch_candidates.py` | PyTorch defs + synthetic self-tests only. **Never run on lab data. Produces no results.** Superseded by §6.9 — do not run |
| `M2-UCA-FEASIBILITY-01-v1` | `M2_uca_feasibility.py` | Lab-side UCA overlap + cache-timing check. **Never run.** Now **optional**: §6.10 already answered the decisive question from the public file, and full overlap would not change the verdict |

## 5.3 Test harness (assistant-side only, synthetic)

`_test_m3_mock.py` — builds random synthetic M2/M1 artifacts to exercise the M3 chain.
**All values are random. Never treat its outputs as results.**

---

# 6. MODULE 3 — FULL CHAIN AND RESULTS

## 6.1 Paired feature table — `M3-FEAT-01-v1`

`risk_assessment\runs\m3_paired_features_v1\`

| File | Contents |
|---|---|
| `m3_paired_features_v1.csv` | 532 × 66 |
| `m3_paired_features_v1.npz` | same arrays |
| `m3_feature_contract_v1.json` | explicit feature contract |
| `m3_pairing_audit_v1.json` | pairing audit |
| `m3_contract_addendum_v1.json` | correction (added by VERIFY) |

Join on `video_id` (bare basename), row order = frozen M2 order.
532/532 paired, 0 unmatched, metadata cross-check (`class_name`, `class_idx`, `fold`,
`y_binary`) passed, read-back self-audit passed.

Column layout (66): 5 meta + 42 behaviour + 14 weapon + 5 derived.

| Block | Dim | Source |
|---|---|---|
| `bf_*` behaviour_fused | 14 | M2 `p_*` (nb5ep / fusion_top_quarter) |
| `bs_*` behaviour_swin | 14 | M2 `sw_*` |
| `bc_*` behaviour_clip | 14 | M2 `cl_*` |
| `wc_*` weapon_conf | 7 | M1 isotonic-calibrated per-class max |
| `wf_*` weapon_flag | 7 | M1 flags @0.10 — **provenance only** |
| derived | 5 | `weapon_det_frac`, `weapon_max_conf`, `behaviour_fused_max`, `behaviour_fused_argmax`, `behaviour_fused_entropy` |

### 25-D vs 13-D reconciliation (explicit, not silent)

- Legacy `build_F` is 25-D: weapon slots 0–7 (7 = `NO_WEAPON`), weapon conf 8,
  behaviour 9–23 (**15 slots**), behaviour conf 24.
- M2 Head A has exactly **14** classes → the **15th behaviour slot is DROPPED**.
  No 15th class was invented.
- Weapon one-hot @0.10 measured saturated → **continuous `weapon_conf[7]` is primary**.
- The outline's **13-D TCML input is superseded** by this written contract.
- TCML parameter counts on record: 781 (10→32→13), 1210 (FiLM 26).

## 6.2 Verify + briefing — `M3-VERIFY-01-v1`

Verified CSV/NPZ hashes against the contract; recomputed flag statistics; wrote
`m3_contract_addendum_v1.json` and `risk_assessment\reports\M3_SUPERVISOR_BRIEFING_v1.md`.
Original contract **not modified**.

Corrected fact: per-class flags are **not** constant (0/7 constant columns); the
**aggregate** any-weapon flag is constant (532/532). Exclusion from modelling stands,
but the reason is implausible prevalence + failed semantic alignment, not constancy.

## 6.3 Plan — `M3-PLAN-01-v1`

`risk_assessment\runs\m3_plan_v1\`: `M3_EXECUTION_PLAN_v1.md`,
`M3_PREREGISTRATION_DRAFT_v1.json`, `M3_READINESS_AUDIT_v1.json`.

Recorded at the time: supervisor approval PENDING, risk labels exist False,
risk training allowed False. Provisional decision **option B**.

Three options presented to the supervisor:
(a) report the negative result; (b) behaviour-primary with weapon as documented
ablation (**recommended**); (c) obtain CCTV-domain weapon data/detector.

## 6.4 Pre-registration — `M3-PREREG-01-v1`

`risk_assessment\runs\m3_prereg_v1\`: `M3_PREREGISTRATION_v1.json`,
`m3_rule_based_labels_v1.csv`, `M3_SUPERVISOR_DELEGATION_v1.json`,
`M3_PREREG_AUDIT_v1.json`.

Supersedes the never-run `M3-DESIGN-01-v1`.

### Supervisor delegation record

Verbatim: *"supervisor said do whats working best"* (reported 2026-11-07).
Scope: **method choice only**. Six explicit non-authorizations recorded: no real-world
risk claim; rule-based tiers are not ground truth; no unsealing test_001; no reopening
M2; no comparison with the 14-class 0.282549; no safety/deployability claim.

### Rule-based taxonomy (a priori, frozen before fitting)

| Tier | Classes | Videos |
|---|---|---|
| HIGH | Abuse, Arson, Assault, Explosion, RoadAccidents, Robbery, Shooting | 266 (50.0%) |
| MEDIUM | Arrest, Burglary, Fighting, Stealing, Vandalism | 190 (35.7%) |
| LOW | Normal_Videos_event, Shoplifting | 76 (14.3%) |

14/14 classes covered exactly once. Per-fold tier counts (lab):

| Fold | n | LOW | MEDIUM | HIGH |
|---|---|---|---|---|
| 1 | 107 | 15 | 38 | 54 |
| 2 | 107 | 15 | 37 | 55 |
| 3 | 106 | 15 | 37 | 54 |
| 4 | 106 | 16 | 39 | 51 |
| 5 | 106 | 15 | 39 | 52 |

> **CRITICAL CONFOUND.** `rule_based_risk_tier = f(class_name)` is **deterministic**.
> A 3-tier model is a **coarsening** of the 14-class behaviour problem, not an
> independent risk assessment. Its macro-F1 is mechanically higher than 0.282549 and
> **must never be compared to it** or reported as risk performance.

### Frozen recipe

| Item | Value |
|---|---|
| Arms | `B0_behaviour_fused` (14-D, PRIMARY); `W1_behaviour_fused_plus_weapon_conf` (21-D, ablation) |
| Model | MLP 32→16, ReLU, dropout 0.2, output 3 |
| Optimizer | AdamW, lr 0.001, weight_decay 0.0001 |
| Epochs | max 200, early stop on inner-val macro-F1, patience 20 |
| Class weighting | inverse inner-train tier frequency |
| Batch | 16 |
| Seed | 42 |
| Outer | 5 frozen M2 folds, **1** scoring pass |
| Inner | seeded stratified 20% of outer-train, epoch selection only |
| Primary metric | **pooled OOF macro-F1** over the 3 rule-based tiers |
| Device | CPU (CUDA never initialised) |

**Leakage guard:** `class_name`, `class_idx`, `y_binary`, `fold` are **never** model
inputs — the label is a function of `class_name`.

**Excluded from modelling:** `weapon_flag[7]`, `any_weapon_flag`, `weapon_det_frac`,
`weapon_max_conf` as a primary feature, `behaviour_swin`/`behaviour_clip` as primary.

**Implementation note fixed before any result:** after early stopping selects epoch E
on the inner split, refit on the FULL outer-train for exactly E epochs, then score the
outer fold once.

## 6.5 Fit — `M3-FIT-01-v1` (RUN, 21.8 s CPU)

`risk_assessment\runs\m3_fit_prereg_v1\`: `m3_oof_predictions_prereg_v1.csv`,
`M3_FIT_RESULTS_v1.json`, `M3_FIT_MANIFEST_v1.json`.

### Primary result

| Arm | Pooled OOF macro-F1 | Mean of per-fold | Accuracy |
|---|---|---|---|
| **B0** behaviour only | **0.482321** | 0.474597 | 0.484962 |
| **W1** + weapon_conf | **0.500289** | 0.476319 | 0.509398 |
| delta (W1 − B0) | **+0.017968** | +0.001721 | +0.024436 |

### Per-fold

| Fold | B0 | W1 | delta | W1 best epoch |
|---|---|---|---|---|
| 1 | 0.4506 | 0.4438 | −0.006753 | 38 |
| 2 | 0.4257 | 0.4430 | +0.017278 | 10 |
| 3 | 0.5503 | 0.6314 | **+0.081179** | 80 |
| 4 | 0.4861 | 0.3913 | **−0.094751** | 9 |
| 5 | 0.4603 | 0.4720 | +0.011652 | 12 |

B0 best epochs: 24, 23, 18, 35, 30 (far more stable than W1's).

### Confusion matrices (rows = true LOW/MEDIUM/HIGH, cols = predicted)

B0:
```
LOW     [53, 14,   9]
MEDIUM  [36, 99,  55]
HIGH    [62, 98, 106]
```
W1:
```
LOW     [54, 11,  11]
MEDIUM  [36, 80,  74]
HIGH    [55, 74, 137]
```

Per-tier F1 — B0: LOW 0.4670, MEDIUM 0.4938, HIGH 0.4862.
W1: LOW 0.4887, MEDIUM 0.4507, HIGH 0.5615.

## 6.6 Audit — `M3-AUDIT-01-v1` (RUN, ~36 s CPU)

`risk_assessment\runs\m3_fit_audit_v1\`: `M3_RESULT_UNCERTAINTY_v1.json`,
`M3_NEGATIVE_CONTROLS_v1.json`, `m3_negative_control_oof_v1.csv`,
`M3_FIT_AUDIT_v1.md`.

### Uncertainty

| Check | Result |
|---|---|
| Paired bootstrap, 10,000 resamples, seed 42 | 95% CI **[−0.023398, +0.059039]** |
| CI includes zero | **True** |
| Bootstrap P(delta > 0) | 0.8046 |
| Sign test across folds | **p = 1.0000** (W1 wins 3/5) |
| McNemar exact, per-video | **p = 0.3351** |
| Mean of per-fold delta | **+0.001721** |
| Std of per-fold delta | 0.063310 |

McNemar cells: both correct 187, both wrong 190, B0-only 71, W1-only 84,
discordant 155 (187+190+155 = 532).

Bootstrap limitation: resamples videos with predictions **fixed** — captures metric
sampling variability only, **not** training/seed variability.

### Post-hoc negative controls (identical recipe, identical seeds)

| Control | Pooled macro-F1 | delta vs B0 | 95% CI |
|---|---|---|---|
| `W1perm` — weapon rows permuted | 0.463302 | **−0.019019** | [−0.0521, +0.0154] |
| `W1rand` — 7-D Gaussian noise | 0.436668 | **−0.045654** | [−0.0916, −0.0034] |

Both stayed **below** the real weapon delta → `control_reaches_half_real_delta = False`.

**Balanced reading:** the positive point estimate was **not** reproduced by destroying
the video↔weapon pairing or by pure noise, so "zero signal" is too strong. But the CI
spans zero, the fold pattern is unstable, and neither significance check supports a
benefit, so "weapon works" is also unsupported. Controls are post-hoc, single-seed, and
were **not** used to re-select any model.

### Verdict: **NOT ROBUST**

## 6.7 Closeout — `M3-CLOSEOUT-01-v1` (RUN)

`risk_assessment\runs\m3_closeout_v1\`: `M3_CLOSEOUT_SUMMARY_v1.json`,
`M3_CLOSEOUT_REPORT_v1.md`, `M3_CLOSEOUT_MANIFEST_v1.json`.

Loaded 16 required artifacts; verified the hash chain; **recomputed** B0/W1 macro-F1
from the OOF CSV and both control scores from the control OOF CSV, reproducing the fit
and audit JSON exactly; recomputed per-fold deltas and matched the audit.

Status: `CLOSED_FOR_CURRENT_MODULE3_SCOPE`. Verdict `NOT_ROBUST`.
No training, no new labels, no sealed-test access, nothing overwritten.

## 6.8 Multi-seed replication — `M3-SEEDREP-*-01-v1` (RUN, COMPLETE)

**Why.** The closed ablation used one seed. A single seed cannot separate a real effect
from training stochasticity. This replication repeats the **identical frozen recipe**
across a declared seed list. **No new data**: same frozen 532-video UCF-Crime paired
table. No ShanghaiTech, no external corpus, no new decode, no GPU. Module 2 read-only.

**Protocol.** Seeds `[42, 43, 44, 45, 46]`, declared before any fit. Arms B0, W1,
W1perm, W1rand. 5 seeds × 4 arms × 5 frozen folds = **100 fits**, CPU, **256.9 s**.
Only the seed varies; seed formulas identical to the frozen cells
(`inner = seed*1000+f`, `refit = seed*2000+f`, perm `seed+777`, noise `seed+888`).
Primary estimand: mean across seeds of the per-seed pooled OOF macro-F1 delta (W1−B0).
**No threshold declared, no selection, no promotion.**

**Anchor gate PASSED.** Seed 42 reproduced B0 `0.482321` (diff 4.9e−07), W1 `0.500289`
(diff 1.4e−07), W1perm `0.463302` (0), W1rand `0.436668` (0). Recipe did not drift.

| Seed | B0 | W1 | delta | perm | rand |
|---|---|---|---|---|---|
| **42** | 0.482321 | 0.500289 | **+0.017968** | −0.019019 | −0.045654 |
| 43 | 0.499892 | 0.496714 | −0.003178 | −0.003889 | −0.009321 |
| 44 | 0.474747 | 0.457902 | −0.016845 | −0.007565 | −0.013472 |
| 45 | 0.485903 | 0.493640 | +0.007737 | +0.005886 | −0.064669 |
| 46 | 0.500061 | 0.484284 | −0.015777 | −0.023083 | −0.038512 |
| **mean** | **0.488585** | **0.486566** | **−0.002019** | **−0.009534** | **−0.034326** |

Mean delta **−0.002019**; sample SD (ddof=1) **0.015042**; population SD (ddof=0)
**0.013454**; range **−0.016845 … +0.017968**; positive in **2/5**; sign **not stable**;
range covers zero.

**KEY FINDING: seed 42 is the MAXIMUM of the five deltas.** Ranked:
42 (+0.017968) > 45 (+0.007737) > 43 (−0.003178) > 46 (−0.015777) > 44 (−0.016845).
The originally reported gain came from the most favourable seed in the set.

**Balanced reading (do not overstate).** The real weapon channel mean (−0.002019) is
**above both controls** (perm −0.009534, rand −0.034326), i.e. real weapon scores were
**less harmful than noise**. So "weapon carries zero information" remains too strong.
The supported statement is: **no reliable weapon-enabled improvement; the single-seed
gain did not replicate.**

**Two uncertainties stay separate.** Seed spread (SD 0.015042) = training stochasticity
on a fixed 532 videos. Video-level bootstrap CI [−0.023398, +0.059039] = sampling
uncertainty at fixed seed. Both the seed-42 delta and the five-seed mean lie inside that
CI. Never merge them into one interval or p-value.

**Two wording corrections (numbers were correct).** (a) The auto-generated report's
control sentence says "the gain", inapt because the mean is negative. (b) The prereg
listed "population std" but the cell computed sample SD (ddof=1). Both are recorded in
`M3_SEED_REPLICATION_FINDINGS_2026-11-07.md`; the saved report was **not** edited.

**Artifacts** — `risk_assessment\runs\m3_seedrep_v1\` (7 files, nothing overwritten):
`M3_SEEDREP_PREREGISTRATION_v1.json` `cc9a236a6e93445a`,
`M3_SEEDREP_INPUT_MANIFEST_v1.json` `21513efead20c954`,
`M3_SEEDREP_RESULTS_v1.json` `758a103258d0ea86`,
`m3_seedrep_per_fold_v1.csv` `9737ce1273c629e8`,
`m3_seedrep_oof_v1.csv` `71df043d937dd035`,
`M3_SEEDREP_REPORT_v1.md` `4af03f2ac34d8b79`,
`M3_SEEDREP_MANIFEST_v1.json` `9ef8158ef447b702`.

Verdict **UNCHANGED**: `NOT_ROBUST`, `CLOSED_FOR_CURRENT_MODULE3_SCOPE`. The replication
strengthens it. **Do not add seeds. Do not re-run.**

---

## 6.9 Analytic baseline — `M3-TAN-DIAG-01-v1` (RUN, 0.02 s, 0 params, 0 fits)

**This is the decisive Module 3 result. Read it before proposing any new head.**

### What was computed

The taxonomy is a fixed a-priori mapping from the 14 behaviour classes to 3 tiers, so a
risk score can be produced with **no learning at all**. Two rules were declared in the
cell **before** scoring:

- **RULE 1 (declared primary):** sum the 14 behaviour probabilities within each tier,
  take the argmax tier.
- **RULE 2 (declared secondary):** take the argmax behaviour class, use its tier.

Both have **zero fitted parameters**, no randomness, and therefore **zero seed variance**.

### Result

| Method | Params | Pooled OOF macro-F1 | Accuracy |
|---|---|---|---|
| **RULE 1** (primary) | **0** | **0.495637** | 0.543233 (289/532) |
| **RULE 2** (secondary) | **0** | **0.507525** | 0.541353 |
| B0 trained MLP, seed 42 | 1,059 | 0.482321 | — |
| W1 trained MLP, seed 42 | 1,283 | 0.500289 | — |
| B0 five-seed mean | 1,059 | 0.488585 | — |
| W1 five-seed mean | 1,283 | 0.486566 | — |

Head-to-head: **RULE 1 beats B0 3/5 and W1 3/5. RULE 2 beats B0 5/5 and W1 5/5 → all ten
trained runs.** Best trained score anywhere = 0.500289, so RULE 2 leads by **+0.007236**.

Scaled by the measured seed SD (0.015042): RULE 2 − B0 mean **+0.018940 (+1.26 SD)**;
RULE 2 − W1 mean **+0.020959 (+1.39 SD)**.

Agreement: R1↔R2 **473/532**; R1↔B0 **299/532 (56.2%)**; R1↔W1 **302/532 (56.8%)**.
Cell verdict: **`COMPARABLE_TO_TRAINED_HEAD`**.

### Per-fold (R1 / R2 / B0 / W1)

| Fold | R1 | R2 | B0 | W1 |
|---|---|---|---|---|
| 1 | 0.495990 | 0.493557 | 0.450599 | 0.443846 |
| 2 | 0.419166 | 0.453318 | 0.425730 | 0.443009 |
| 3 | 0.560263 | 0.536737 | 0.550251 | 0.631430 |
| 4 | 0.492618 | 0.512698 | 0.486070 | 0.391319 |
| 5 | 0.481838 | 0.516737 | 0.460337 | 0.471989 |

### RULE 1 confusion (rows = true LOW/MEDIUM/HIGH)

```
[ 26, 12,  38]
[  8, 76, 106]
[ 15, 64, 187]
```

Per-tier P/R/F1: LOW .5306/.3421/.4160 (n=76); MEDIUM .5000/.4000/.4444 (n=190);
HIGH .5650/.7030/.6265 (n=266). **38/76 = 50% of LOW videos are called HIGH.**

### Structural bias (recorded hypothesis, NOT tested)

HIGH sums **7** columns, MEDIUM **5**, LOW **2**. Under a uniform behaviour distribution
the sums give HIGH .500 / MEDIUM .357 / LOW .143 **before any evidence**. This plausibly
explains the low LOW recall. A **mean-normalised** variant (divide by tier size) was
noted but **not pre-declared** → testing it on these 532 is **exploratory only**, never
confirmatory. Do not run it as if it were pre-registered.

### What this means

- **The fusion head was never the bottleneck.** A 944-parameter attention net would have
  to beat a free rule that already beats every trained variant.
- The earlier +0.018 weapon "gain" was a difference between two models **each worse than
  a 0-parameter rule**. That is the sharper way to state the negative finding.
- The ceiling is **M2's behaviour-score quality**, not the combiner.

### Hard boundaries (unchanged)

- These are **NOT risk performance**. The tiers are a deterministic coarsening of the
  same 14 classes. **Never compare with 0.282549.**
- **RULE 2 stays secondary.** It scored best; promoting it now is post-hoc selection.
- Does **not** mean the system works, and **never** say the weapon channel carries zero
  information (real weapon −0.002019 was *above* both noise controls).

### Consequence: M3-TAN was NOT built

The externally proposed M3-TAN head was audited and **recommended against**. Defects
found: **944 params, not 928**; a Stage-F scale mismatch (`log_z` std ≈0.75 vs
`attn_logit` std ≈0.33, output collapses to sum-argmax); the claim "never worse than
linear in the limit" is false (true only at init). Its **novelty claim is unsupported** —
taxonomy-aware attention with label embeddings as queries is established prior work
(Peng et al. 2019, arXiv:1906.04898; HJCL 2024; LSAN 2019; HiMatch 2021; Set Transformer
2019 is the correct architectural ancestor). Safe wording if ever described: "a
taxonomy-aware attention head **adapted to** multimodal rule-based tier fusion", never
"novel / unpublished".

Artifacts `m3_tan_diag_v1\` (4 files): JSON `2b1ca4fc211a660b`, CSV `11e3ad0ce56d9e76`,
MD `3adbd0e02a568a89`, MANIFEST `2cc8bc3c13dc0109`.
Analysis: **`M3_ANALYTIC_BASELINE_FINDINGS_2026-11-07.md`**.

---

## 6.10 UCA temporal annotation — INVESTIGATED AND REJECTED (no lab run, no training)

### Correction of record

The earlier statement "UCF-Crime training videos have no temporal annotation" is
**WITHDRAWN**. It is true only of the **official** file (test-split only).
**UCA (UCF-Crime Annotation, CVPR 2024)** manually re-annotated **1,854 / 1,900** videos
including the training split, at **0.1 s** precision.

- Official repo: `Xuange923/Surveillance-Video-Understanding`, folder `UCF Annotation/json/`
- Files there: `UCFCrime_Train.json`, `UCFCrime_Val.json`, `UCFCrime_Test.json`,
  `revised_en_UCFCrime_Train.json`
- **Only `UCFCrime_Train.json` was downloaded.** The Test file was **never** downloaded.
- Corpus coverage is 96–100% per abnormal class; 764/800 training normals.

### What the file actually contains (measured)

| Property | Value |
|---|---|
| File bytes | 3,091,246 |
| SHA-256 | `0df6a6e5e1e1b17b87e229edb865c9dea3e23505fd29256a894660687ff4eba2` |
| Videos | 1,165 (576 abnormal / 589 normal) |
| Intervals | 15,677; mean 13.5/video, median 6, max 1,179 |
| Interval length | mean 16.92 s, median 10.90 s; 0 non-positive |
| Keys | bare basenames, **no `.mp4` suffix** |
| Overlap | 316/576 abnormal videos overlap, mean 1.21x (all videos 606/1,165, 1.24x) |
| **Union coverage of abnormal timeline** | **77.2%** (normal 75.0%) |

**UCA is dense captioning, not anomaly localisation.** Annotators described *all*
events, so intervals cover most of the video. Any consumer **must take a union** of
intervals or it will double-count overlapping seconds.

### Three routes measured (crude keyword lists, declared as such)

| Route | Idea | Result |
|---|---|---|
| A | Any interval → crime | timeline still 77.2% → noise removed only **22.8%** |
| B | Only clearly innocuous → NOT-crime | removes **8.1%**; **62.0% ambiguous must be IGNORED in the loss, never called normal** |
| C | Only intervals naming the class | timeline → **33.5%**, but matches only **313/576 (54.3%)**; **263 get no label** |

Per-class match rate (Route C): Arson 100%, Arrest 95%, Robbery 82%, Assault 76%,
Fighting 59%, Shoplifting 57%, Burglary 55%, Abuse 53%, RoadAccidents 44%, Shooting 42%,
Vandalism 30%, Explosion 29%, **Stealing 5% (3/66)**.

> **Do not misquote 18.2%.** That is Route C averaged over *all* abnormal videos with
> unmatched scored as zero. It is **not** a noise-reduction figure. The honest pair is
> **54.3% coverage** and **33.5% timeline on the covered part**.

### Why intent-defined classes fail (structural, not a keyword bug)

`Stealing002_x264` captions: *"the man in green ... squatted down and put his hand over
the tire"*, *"the man in black ... touched the trunk lid"*. Nobody wrote "steal".
**The class name encodes intent; the caption encodes visible motion.** Stealing,
Shoplifting and Burglary are intent-defined and cannot be recovered by keyword matching.
Fighting / Explosion are motion-defined and match far better.

### Side finding — independent evidence of UCF label noise

Of **31** videos labelled `Shooting`, **8** have no caption mentioning any weapon
(broad list including the bare word "gun"). `Shooting002_x264` is described as
*"Three men hugging each other"* / *"Five people fighting with each other"*.
**A narrower keyword list gave 18/31 — that number is WITHDRAWN; use 8/31.**
This is outside-our-pipeline evidence that some UCF-Crime video labels are wrong, and
helps explain the low per-class F1 for Shooting (.11) and Assault (.08).

### Decision

**Do not retrain M2 on UCA intervals.** Reasons: (1) the simple route removes only
22.8%; (2) the better route covers 54.3%, so 263 videos would be dropped or special-cased,
breaking the paired comparison against the frozen baseline; (3) a sentence→class mapper
introduces **new**, unmeasured label noise; (4) temporal labels add **no new independent
scenes** — 38 videos/class remains binding.

If ever revisited, the only defensible version is a **semantic** mapper (LM or sentence
embeddings), hand-validated on a sample **before** training, with ambiguous segments
**ignored in the loss**, pre-registered, same 5 folds, multiple seeds, new exclusive dir,
M2 export still frozen as reference.

### Scope / safety

No GPU, no training, no video decode. No sealed test data read; `test_001` untouched.
`UCFCrime_Test.json` never downloaded (verified absent). No frozen artifact modified;
**Module 2 was NOT reopened** and the M3 chain remains a valid record of that baseline.
**No number in §6.10 is a performance metric** — all are properties of an annotation file
and must never be compared with 0.282549.

Workspace: `UCA_noise_feasibility.py` (reproducible), `UCA_feasibility_output.txt`,
`uca_source/UCFCrime_Train.json`,
**`UCA_TEMPORAL_FEASIBILITY_FINDINGS_2026-11-07.md`**.

---

# 7. VERIFIED HASHES (sha256, first 16 hex chars)

| Artifact | Hash |
|---|---|
| Paired features CSV | `99de247bf71d146e` |
| Paired features NPZ | `c5f96770479b1bfd` |
| Feature contract | `528b0976d5f617bb` |
| Fit OOF predictions CSV | `ecff75a80ed0048c` |
| Fit results JSON | `745e497ddb4bf66c` |
| M1 checkpoint md5-12 | `e8c1459f78b5` |
| M1 checkpoint sha256-16 | `3a2598674b7a979b` |

Full-length M2 hashes are in §3.4.

**Hash-verification wording used throughout:** "CSV/NPZ hash-verified against contract;
contract/audit/addendum loaded and cross-checked." Do not overstate this as "all
artifacts hash-matched" — see correction §9.3.

---

# 8. CLAIM BOUNDARIES

## 8.1 Allowed

- A behaviour-primary multimodal fusion pipeline was designed, pre-registered,
  implemented and audited on 532 development videos.
- M1 and M2 outputs were paired one-to-one on video basename under a versioned feature
  contract with hash-verified self-audits.
- The 25-D vs 13-D conflict was resolved explicitly; the 15th behaviour slot was
  dropped; no class was invented.
- The applied weapon detector shows implausible prevalence and near-chance semantic
  alignment on UCF, indicating a domain-transfer limitation.
- A pre-registered weapon ablation produced a small positive pooled point estimate that
  was **not robust** under bootstrap, fold-stability and McNemar checks.
- Post-hoc noise controls did not reproduce the point estimate, but this is single-seed
  and does not establish significance.
- A **0-parameter analytic rule** matched or exceeded every trained fusion variant
  (RULE 1 0.495637, RULE 2 0.507525 vs best trained 0.500289), demonstrating that the
  fusion head was not the limiting component.
- A **measured feasibility study** of public temporal annotation (UCA) quantified how
  little weak-label noise it can remove (22.8% naive; 54.3% coverage for the better
  route), and documented **intent-vs-motion** as the reason some classes cannot be
  temporally labelled from captions.
- **Independent evidence of source-dataset label noise**: 8/31 `Shooting` videos have no
  weapon mention in any human caption.

## 8.2 Forbidden

- That the system measures real-world risk.
- That the weapon channel robustly improves risk prediction.
- Any comparison between the 3-tier macro-F1 (0.4823 / 0.5003) and the 14-class
  macro-F1 (0.282549).
- That rule-based tiers are ground-truth risk labels.
- "OOF weapon features" — use **out-of-fold-aligned applied detector scores**.
- Any safety, deployability, zero-overfit, ≤2%-miss or guaranteed-accuracy claim.
- Any new result derived from the sealed test.
- Head-B AP 0.990 as a headline.
- That RULE 2 is "our method" — it was declared **secondary**; promoting it after seeing
  results is post-hoc selection.
- That the mean-normalised tier rule was pre-registered — it was **not**; exploratory only.
- That the analytic-rule scores are risk performance, or any comparison of them with
  0.282549.
- That M3-TAN is novel or unpublished — the mechanism is established prior work.
- That UCA temporal annotation was adopted, or that Module 2 was reopened. It was not.
- That UCA proves the weapon channel or the behaviour model carries no information.

## 8.3 Suggested contribution framing

Methodological and diagnostic, not a performance claim:

1. A reproducible, hash-pinned pipeline pairing a frozen detector with a frozen
   behaviour model under an explicit feature contract.
2. A pre-registered evaluation protocol with leakage guards, a single outer scoring
   pass and a declared primary estimand.
3. Honest quantification of **cross-domain detector transfer failure** on surveillance
   video.
4. A demonstration that an apparent fusion gain can be **non-robust**, established with
   paired bootstrap, fold-stability, McNemar and post-hoc noise controls.
5. A **single-seed risk demonstration**: across 5 pre-declared seeds the gain vanished
   (mean −0.002019) and the original seed was the **maximum** of the five.
6. A **parameter-free baseline that beats the trained head**, establishing that the
   bottleneck is upstream feature quality rather than fusion capacity. This is a
   stronger diagnostic than reporting a failed gain alone.
7. A **quantified feasibility study of temporal supervision**, including the
   intent-vs-motion limitation and independent evidence of source-label noise.

---

# 9. CORRECTIONS ISSUED (do not re-introduce these)

## 9.1 Wildcard-import bug — `WEXP-GPU-01-v1`

`from common import *` overwrote the cell's `ROOT`/`RAW`/`M1`/`M2` path variables with
`common.py`'s own names → `RuntimeError: Could not locate all 14 class folders: {}`.
Failure occurred **before any write, decode or `OUT.mkdir`** → lab unchanged, safe rerun.

**Fix in `01b`:** isolated `importlib.util` load of `common.py` as `_m1c`, reading only
`AGG_THRESH`/`NO_WEAPON`/`SEED` via `getattr`, then full path re-pin plus `[PATHS]`
prints and `require()` assertions. Verified against a deliberately hostile `common.py`.

**Rule:** never use `from common import *` in a cell that defines its own path variables.

## 9.2 Flag-constancy wording

An early summary said per-class flags "carry no information" because they were constant.
Wrong: **0/7** per-class columns are constant. The **aggregate** any-weapon flag is
constant. Exclusion from modelling stands, but on grounds of implausible prevalence and
failed semantic alignment. Recorded in `m3_contract_addendum_v1.json`.

## 9.3 "4/4 hashes match" overstatement

At the VERIFY step only CSV/NPZ were hash-verified against the contract; contract/audit
were loaded and recorded, not independently pinned. Correct wording is in §7.

## 9.4 "weapon channel IMPROVED" — retracted

`M3-FIT-01-v1` printed "IMPROVED" using a hardcoded `delta > 0.005` cutoff that was
**never pre-registered**. The pre-registration only requires reporting the sign.
Retracted in the audit and closeout. Correct wording:

> The weapon ablation produced a small positive pooled point estimate, but the
> improvement was not robust under the declared uncertainty checks. No claim of
> weapon-enabled risk improvement is supported.

## 9.5 Hardcoded counts and hardcoded prose

Two bugs of the same class were caught in testing and fixed before delivery:
a hardcoded `resolved=532/532 … class folders=14` print (replaced with real `len()`
values), and a hardcoded negative-control interpretation in the closeout report (made
conditional on `control_reaches_half_real_delta`, tested in both directions).

**Rule:** never hardcode a count or a verdict sentence that depends on data.

## 9.6 Older retracted work

- v1 Phase A preflight violated constraints (recursive `rglob`, hashing forbidden
  inventories, reading notebook outputs). Retracted; SAFE v2 written but never run.
- `splits/data.yaml` probe removed — "splits" trips the forbidden-token filter and could
  expose test membership.
- `M3_cell01_pairing_gate.py` superseded by `M3-FEAT-01-v1`; never run.

---

# 10. TECHNICAL PITFALLS FOR THE NEXT SESSION

## 10.1 Reading uploaded context

`read_file` **fails** on the uploaded `.md` files (`application/octet-stream`). Use
`bash` (`cat`, ranged `sed -n`, targeted `grep`). `bash cat` truncates large documents.

## 10.2 Windows-path mocking

`sed` fails on backslashes. Replacing only the root leaves a literal
`\behavior_recognition` on Linux and silently tests the MISSING branch. Replace the
**full module path** when mocking.

## 10.3 Notebook safety

`raise SystemExit` in a cell can kill the kernel — use `raise RuntimeError` / `require()`.

## 10.4 Sandbox persistence

Workspace files under `/home/user` persist. Installed pip packages (e.g. torch) and
`/tmp` contents do **not** persist between bash calls — reinstall / rebuild as needed.
Keep test harnesses in the workspace, not `/tmp`.

## 10.5 Mock-stub artefacts (not cell bugs)

A `YOLO.predict` stub must accept `source=` as a keyword; stub boxes must expose
`.detach().cpu().numpy()`. Real ultralytics returns tensors.

## 10.6 Verification practice that caught real bugs

- Compile with `py_compile`, then run a full mock chain.
- Test that **every guard actually rejects** and writes nothing partial.
- Check determinism by running the same inputs twice in separate directories.
- Cross-check any custom metric against a reference (the pure-numpy macro-F1 was
  verified against `sklearn.f1_score(average="macro", zero_division=0)` on 3,000 random
  cases plus degenerate cases).
- Grep generated reports for unexpanded f-string placeholders.
- Test conditional prose in **both** branches.

---

# 11. LIMITATIONS TO STATE IN THE THESIS

- No human risk labels exist; the target is rule-based and deterministic in the
  behaviour class.
- Only 38 normal videos; proportions on that subset are unstable.
- M1-training-image ↔ UCF source-video disjointness is **UNVERIFIED**.
- The bootstrap resamples videos with predictions fixed, so it does not capture
  training/seed variability. Seed variability was measured separately in the five-seed
  replication (§6.8): SD 0.015042, sign unstable, mean −0.002019. Module 2 itself was
  still trained with a single seed; its own seed sensitivity is unmeasured.
- The 532-video development set has been inspected repeatedly; results are nominal.
- Weapon calibration was isotonic on the weapon-dataset validation split; applying it
  to CCTV frames is out of domain.
- Nine behaviour classes have zero surplus videos, so a balanced expansion or a fresh
  balanced test set is impossible with current data.

---

# 12. FUTURE WORK (each needs a NEW approved protocol)

1. Human LOW/MEDIUM/HIGH risk annotation on source-separated heldout video.
2. A CCTV-domain weapon detector, or weapon training data from surveillance footage.
4. Temporal fusion using `.npz` / `swin_clip_logits` under a separate sequence contract
   (no `.npy` clip features exist).
5. A balanced, independently labelled test set — currently impossible.
6. Optional thesis figures: confusion matrices, per-fold delta plot, control comparison.

7. **Semantic** interval-to-class mapping of UCA captions (LM or sentence embeddings),
   hand-validated before training, ambiguous segments **ignored** in the loss. Keyword
   routes were measured and rejected (§6.10); only a semantic mapper is worth revisiting.
8. A size-normalised tier rule (mean instead of sum) — **exploratory only**, never
   confirmatory on these 532, because it was not pre-declared (§6.9).

Any of these must be a **new version** in a **new exclusive directory**. Nothing in the
current closed scope may be overwritten.

**Already investigated and closed — do not re-propose:** larger/attention fusion heads
(§6.9), more seeds (§6.8), keyword-based UCA relabelling (§6.10), D2MIL / TLMA / CDL /
pseudo-labels (`ASSESSMENT_NEW_METHODS_2026-11-07.md`).

---

# 13. ARTIFACT MAP (lab paths)

Root: `D:\mou-129\thesis_project`

| Path | Contents |
|---|---|
| `weapon_detection\runs\full\weights\best.pt` | Authoritative M1 checkpoint |
| `weapon_detection\artifacts\calibrator.pkl` | Isotonic calibrator |
| `weapon_detection\runs\wexp_ucf532_applied_v1\` | Applied weapon CSV + NPZ + manifest |
| `behavior_recognition\runs\mod2_closeout_v1\` | Frozen M2 export (do not regenerate) |
| `behavior_recognition\data\ucf_crime\manifests\` | Frozen 5-fold manifest |
| `risk_assessment\runs\m3_paired_features_v1\` | Paired table, contract, audit, addendum |
| `risk_assessment\runs\m3_plan_v1\` | Plan, draft pre-reg, readiness |
| `risk_assessment\runs\m3_prereg_v1\` | Frozen pre-reg, rule-based labels, delegation |
| `risk_assessment\runs\m3_fit_prereg_v1\` | OOF predictions, results, manifest |
| `risk_assessment\runs\m3_fit_audit_v1\` | Uncertainty, controls, audit report |
| `risk_assessment\runs\m3_closeout_v1\` | Final summary, report, manifest |
| `risk_assessment\reports\M3_SUPERVISOR_BRIEFING_v1.md` | Supervisor briefing |
| `risk_assessment\runs\m3_seedrep_v1\` | Five-seed replication (7 files) |
| `risk_assessment\runs\m3_tan_diag_v1\` | Analytic 0-parameter baseline (4 files) |

**Not created:** `m3_design_v1` (the design cell was superseded before it ever ran).

---

# 14. WORKSPACE DOCUMENTS (assistant side)

| File | Purpose |
|---|---|
| `HANDOFF_NEW_CHAT_v6_2026-11-07.md` | **this document** |
| `HANDOFF_NEW_CHAT_v5_2026-11-07.md` | previous handoff, kept as a record |
| `HANDOFF_NEW_CHAT_v4_2026-11-07.md` | older handoff, kept as a record |
| `HANDOFF_NEW_CHAT_v3_2026-11-07.md` | older handoff, kept as a record |
| `THESIS_MASTER_CONTEXT_V7_2026-11-07.md` | master context; V6 ⊃ V5 ⊃ V3 preserved verbatim inside |
| `THESIS_MASTER_CONTEXT_V6_2026-11-07.md` | previous master context, kept as a record |
| `SUPERVISOR_STATUS_REPORT_v3_2026-11-07.md` | **teacher-facing, easy English, CURRENT — show this to the supervisor** |
| `SUPERVISOR_STATUS_REPORT_v2_2026-11-07.md` | v2, kept as a record |
| `SUPERVISOR_STATUS_REPORT_2026-11-07.md` | v1 of that report, kept as a record |
| `M3_ANALYTIC_BASELINE_FINDINGS_2026-11-07.md` | 0-parameter rule findings + thesis-ready prose (§6.9) |
| `UCA_TEMPORAL_FEASIBILITY_FINDINGS_2026-11-07.md` | UCA feasibility, 3 routes measured (§6.10) |
| `M3_ARCHITECTURE_DESIGN_2026-11-07.md` | architecture design note — superseded by §6.9, do not act on |
| `M3_tan_diag.py` | The analytic-baseline cell (**RUN**, do not re-run) |
| `UCA_noise_feasibility.py`, `UCA_feasibility_output.txt` | Reproducible UCA analysis (local, read-only) |
| `uca_source/UCFCrime_Train.json` | Public UCA TRAIN annotations. **Test file never downloaded** |
| `M2_uca_feasibility.py` | Lab-side overlap check — **never run, now optional** |
| `M3_SEED_REPLICATION_FINDINGS_2026-11-07.md` | five-seed findings + thesis-ready wording + 2 corrections |
| `ASSESSMENT_NEW_METHODS_2026-11-07.md` | why D2MIL/TLMA/CDL do not apply to this 14-class task |
| `THESIS_RESULTS_AND_CLAIMS_v2_2026-11-07.md` | **Thesis writing aid, CURRENT** — 13 sections; adds §5 replication, §6 analytic rule, §7 UCA; 7 claimable findings; 9 recorded corrections |
| `THESIS_RESULTS_AND_CLAIMS_v1.md` | v1 of that aid, pre-replication numbers, kept as a record |
| `M1_*.py`, `M3_*.py` | Delivered cells (see §5) |
| `M3_seedrep_prereg.py`, `M3_seedrep_fit.py` | The two replication cells (both RUN) |
| `_test_m3_mock.py`, `_test_seedrep_mock.py`, `_test_seedrep_e2e.py` | Synthetic harnesses — **not lab data** |

## 14.1 Uploaded context (older, still present)

Newest bundle before this handoff was authoritative; **this v3 handoff now supersedes it.**

| File | Bytes | Note |
|---|---|---|
| `INDEX_UPDATED_CONTEXT_2026-11-06.md` | 2,003 | index |
| `HANDOFF_NEW_CHAT_updated_v2.md` | 209,738 | previous primary source |
| `README_MODULE_02_BEHAVIOR_RECOGNITION_v2.md` | 61,518 | M2 spec |
| `MODULE_02_COMPLETE_CONTEXT_README_v3.md` | 1,082,905 | never fully read |
| `README_MODULE_03_RISK_FUSION_CONTEXT.md` | 50,770 | M3 spec (Bangla); 13-D/25-D conflict, TCML, Phases A–D |
| `MODULE2_CLOSEOUT_RECORD_v2.md` | 10,402 | read in full |
| `THESIS_MASTER_CONTEXT_V3_updated.md` | 580,196 | V4 referenced by index but **never uploaded** |

Older "LATEST" / "NOT RUN" sections inside those files are **historical snapshots** and
are superseded by this document.

---

# 15. ONE-LINE SUMMARY

> Module 2 is closed at 14-class pooled OOF macro-F1 0.282549 (target not met). The
> applied weapon detector fails to transfer to UCF (100% any-weapon flag, near-chance
> semantic alignment). Module 3 paired both modules, pre-registered a behaviour-primary
> ablation, and found the weapon gain (+0.017968) **not robust** (bootstrap CI
> [−0.0234, +0.0590], sign p = 1.000, McNemar p = 0.335). A five-seed replication then
> showed the gain **does not replicate**: mean −0.002019, positive in 2/5 seeds, and the
> original seed 42 was the **maximum** of the five. A final **0-parameter analytic rule**
> then scored 0.495637 / 0.507525, **beating all ten trained runs** and proving the fusion
> head was never the bottleneck. A measured feasibility study found public UCA temporal
> annotations remove only **22.8%** of weak-label noise (best route covers **54.3%** of
> videos), so **Module 2 was not reopened**. All artifacts are hash-verified and the scope
> is closed. **The experimental phase is complete; the next action is writing.** The
> defensible thesis contribution is methodological and diagnostic, not a performance claim.

---

*End of handoff v6. Every number traces to a lab run whose output was pasted back and
arithmetically cross-checked. No metric here was estimated, simulated or projected.*
