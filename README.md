# Risk Analysis in Smart Surveillance for Enhancing Public Security

<<<<<<< HEAD
Thesis project — a three-module pipeline that combines weapon detection (YOLO11m) with
behaviour recognition (Video Swin Transformer + CLIP) and evaluates whether fusing them
into a Low / Medium / High risk tier works better than a simple rule.

**The accuracy target was not met.** All three modules are complete and the experimental
phase is closed. This README reports what was measured, including the negative results,
which are kept rather than removed.

| Module | Folder | Status |
|---|---|---|
| 1 — Weapon Detection | `weapon_detection/` | ✅ **Frozen · closed.** Static detector complete & calibrated (TEST mAP50 0.9085). CCTV transfer **fails** — documented as a negative result. Adaptation v3b closed; v2b resume plan **not pursued**. |
| 2 — Behavior Recognition | `behavior_recognition/` | ✅ **Frozen · closed.** Audit passed, trained, evaluated. Pooled OOF macro-F1 **0.282549** — target 0.50–0.70 **not met**. |
| 3 — Risk Assessment (fusion) | `risk_assessment/` | ✅ **Closed.** Pre-registered fit + audit + 5-seed replication + parameter-free baseline. Weapon gain **did not replicate**. |

> **Headline finding:** a **zero-parameter rule** scored higher than every trained fusion
> model. The fusion head was never the bottleneck — the ceiling is set by upstream
> behaviour recognition quality.
=======
**University:** University of Asia Pacific, Dept. of CSE  
**Team:** Ibrahim Hasan (22201142), Faizun Nesa (22201139), Israt Jahan Mou (22201129)

## Overview
>>>>>>> c0f4d014a11e01cb84f7301e12a916fb6b9d8b59

This repository contains the complete, reproducible codebase and experimental pipeline for a three-module multimodal surveillance video analysis thesis. The system is designed to evaluate whether weapon detection and behavior recognition can be reliably fused to estimate real-world risk tiers (LOW / MEDIUM / HIGH) on the UCF-Crime dataset.

## System Architecture

<<<<<<< HEAD
```
                        CCTV clip (UCF-Crime, 320x240)
                                    |
                 +------------------+------------------+
                 |                                     |
      Module 1: YOLO11m                     Module 2: Video Swin-T
      weapon detector                       + frozen CLIP (50/50)
      7 classes + NoWeapon                  14-class event prediction
                 |                                     |
        weapon_conf[7]                        behaviour_fused[14]
                 |                                     |
                 +------------------+------------------+
                                    |
                    paired feature table (532 x 66)
                                    |
                 +------------------+------------------+
                 |                                     |
       Trained MLP fusion arms                Parameter-free rules
       B0 (14-D) / W1 (21-D)                  RULE 1 / RULE 2
       1,059 / 1,283 params                   0 params, 0 training
                 |                                     |
                 +------------------+------------------+
                                    |
                    Risk tier: Low / Medium / High
                    (rule-based labels, NOT ground truth)
```

![System overview](figures/fig01_system_overview.png)

- **Module 1** outputs calibrated per-class weapon confidences (Gun, Pistol, Knife, Sword,
  Axe, Sickle, Traditional Cleaver, plus NoWeapon).
- **Module 2** outputs a 14-class event prediction per clip (13 UCF-Crime anomaly classes
  + Normal).
- **Module 3** tests whether adding weapon evidence improves a rule-based risk tier, using
  a pre-registered protocol, and compares the trained head against a parameter-free
  baseline.

**Design intent vs. outcome.** The original plan was that the MLP "must learn the risk
mapping, not memorize hand-written rules." That was the right thing to test — and the test
came back the other way: the hand-written rule scored **higher**. This is reported as a
finding, not hidden by dropping the baseline.

**Module contract:** modules communicate only through `artifacts/manifest.json` files — no
module reads another module's notebooks or variables. Heavy artifacts (`runs/`, `*.pt`, raw
data) are never committed to git (USB backup instead).

**The risk tiers are not ground truth.** They are a deterministic coarsening of the same 14
behaviour classes, fixed *a priori* before any fitting. Tier scores are **not**
risk-assessment performance and must **never** be compared with the 14-class macro-F1 of
0.282549.
=======
The pipeline is divided into three distinct modules:

1. **Module 1 — Weapon Detection (YOLO11m):** 
   A 7-class weapon detector trained on static imagery. When applied to surveillance video (CCTV), it exposes a documented cross-domain transfer failure.
2. **Module 2 — Behaviour Recognition (Video Swin + CLIP):** 
   A 14-class action recognition model utilizing `swin3d_t` and frozen CLIP embeddings. 
3. **Module 3 — Risk Fusion (Tabular MLP):** 
   A pre-registered fusion ablation evaluating the addition of weapon features to behavior features, alongside a 0-parameter analytic baseline.

## Key Findings
>>>>>>> c0f4d014a11e01cb84f7301e12a916fb6b9d8b59

* **M1 (Weapon Domain Shift):** While achieving an mAP50 of 0.915 on static product photos, the detector flags 100% of CCTV videos (including 38 normal videos) and exhibits near-chance semantic alignment (AUC 0.56).
* **M2 (Behaviour Ceiling):** 14-class pooled OOF Macro-F1 reached **0.2825** (target 0.50–0.70 not met). This is consistent with published transformer baselines on UCF-Crime (10–25%).
* **M3 (Fusion Non-Robustness):** A single-seed run showed a weapon gain of **+0.018**. However, a 5-seed pre-registered replication yielded a mean delta of **−0.002** (positive in only 2/5 seeds, with the original seed being the maximum). 
* **Analytic Baseline:** A zero-parameter rule (summing behavior probabilities within the taxonomy) scored **0.5075**, beating all ten trained neural fusion models. This proves the fusion head was never the bottleneck; the limit is upstream in the behavior model.

## Repository Structure

<<<<<<< HEAD
```
thesis_project/
├── README.md                  # ← this file
├── requirements.txt
├── revised_methodology.md     # full thesis methodology
├── .gitignore                 # excludes media, weights, caches, sealed split
├── LICENSE_NOTE.md            # read before making the repo public
├── MANIFEST.json              # SHA-256 of every shipped file
├── REPRODUCE.md               # how to re-run each stage
├── assets/                    # README figures
├── weapon_detection/          # Module 1 — FROZEN
│   ├── common.py              # paths / classes / seed (SEED=42)
│   ├── README.md
│   ├── CONTEXT_HANDOFF.md
│   ├── 00_env_check.ipynb
│   ├── 01_dataset_audit.ipynb
│   ├── 02_preprocessing.ipynb
│   ├── 03_training.ipynb
│   ├── 04_evaluation.ipynb
│   ├── 05_calibration.ipynb
│   ├── 06_video_eval.ipynb
│   └── 02b_cctv_adapt.ipynb   # CCTV adaptation — closed at v3b
├── behavior_recognition/      # Module 2 — FROZEN
│   ├── common.py
│   ├── README.md
│   ├── CONTEXT_HANDOFF.md
│   ├── 00_env_check.ipynb
│   ├── 01_dataset_audit.ipynb
│   └── 10_module2_closeout.ipynb
├── risk_assessment/           # Module 3 — CLOSED
│   └── README.md
├── docs/                      # reports and findings (new)
│   ├── 01_SUPERVISOR_STATUS_REPORT_v3.md
│   ├── 02_THESIS_RESULTS_AND_CLAIMS_v2.md
│   ├── 03_M3_SEED_REPLICATION_FINDINGS.md
│   ├── 04_M3_ANALYTIC_BASELINE_FINDINGS.md
│   ├── 05_UCA_TEMPORAL_FEASIBILITY_FINDINGS.md
│   ├── 06_ASSESSMENT_NEW_METHODS.md
│   ├── internal/              # working handoff + master context
│   └── archive/               # superseded versions, kept as a record
├── src/                       # exported notebook cells, by module (new)
│   ├── module1_weapon/
│   ├── module2_behaviour/
│   ├── module3_risk/
│   └── superseded_never_run/
├── analysis/                  # UCA feasibility + figure generators (new)
├── figures/                   # SVG + PNG + Mermaid (new)
└── tests/                     # synthetic harnesses, no real data (new)
```

**Convention:** one folder per module, many small numbered notebooks (MLOps-style,
terminal-friendly), `common.py` owns all paths/classes/seeds. The `src/` tree mirrors the
notebook cells as plain `.py` files so they can be read and diffed on GitHub.
=======
* `weapon_detection/` — M1 training, export, and diagnostic notebooks.
* `behavior_recognition/` — M2 preprocessing, 5-fold cross-validation, and video clip caching.
* `risk_assessment/` — M3 feature pairing, pre-registration, multi-seed fitting, and analytic baseline.
* `behavior_recognition/thesis_context/` — Full thesis context, handoff documents, and detailed audit chains.

## Data & Model Weights
>>>>>>> c0f4d014a11e01cb84f7301e12a916fb6b9d8b59

Due to GitHub file size limits and dataset licensing, raw videos, heavy model weights (`.pt`), and large clip caches are **not** included in this repository.

<<<<<<< HEAD
## 3. Module 1 — Weapon Detection ✅ frozen
=======
* **Model Checkpoints & Artifacts:** Available on [Hugging Face Models](https://huggingface.co/MOUcat/weapon-detection-thesis-model).
* **Dataset Manifests & Frozen Splits:** Available on [Hugging Face Datasets](https://huggingface.co/datasets/MOUcat/weapon-detection-thesis-dataset).
>>>>>>> c0f4d014a11e01cb84f7301e12a916fb6b9d8b59

## Reproducibility & Safeguards

* The official action-recognition test set (`test_001.txt`, 168 videos) was **sealed** and never opened, scored, or inspected during Module 3.
* The methodology was pre-registered before fitting. All outputs are hash-pinned (SHA-256) and can be verified against the manifest logs.
* Rule-derived targets (LOW/MEDIUM/HIGH) are documented as a deterministic coarsening of the 14 behavior classes, **not** ground-truth risk labels.

<<<<<<< HEAD
`weapon-detection-smvsm` v7 (Roboflow, CC BY 4.0): 35,555 images / 39,509 boxes / 13,240
image groups (~3× `.rf` augments, 150×150 px).

Deep audit (cells A–G) verdict **USABLE**: 141 native cross-split leaking groups regrouped;
0 coordinate issues; sharp (Laplacian median 1868–2450); 0 EXIF-rotated.

Indonesian → English class map (7/7 gallery-verified): Senapan→Gun, Pistol→Pistol,
Pisau→Knife, Pedang→Sword, Kapak→Axe, Celurit→Sickle, Golok→Traditional Cleaver.

Final: 35,543 images (12 md5 dupes dropped), grouped 70/15/15 split
(24,881 / 5,319 / 5,343 images), zero leakage.

Preprocessing rulings: no offline resize/CLAHE/offline-augmentation; lighting handled via
HSV augmentation.
=======
## Environment Setup
>>>>>>> c0f4d014a11e01cb84f7301e12a916fb6b9d8b59

The pipeline was developed and executed on a Windows lab machine using Python 3.12 and PyTorch 2.14.1+cu126 with an NVIDIA RTX 4080 (16 GB).

<<<<<<< HEAD
Smoke (3 ep): mAP50 .184 → .503 → .718 (small classes Pistol/Knife lag — audit-predicted).

Full run: 100 ep max / patience 15 → stopped ep 66, best ep 51 (trainer log = fitness
argmax = CSV = re-validation, all four agree), 4.80 h, 8.35 GB VRAM stable.

Validation (`best.pt`): P 0.914 / R 0.853 / **mAP50 0.9152** / mAP50-95 0.604.

No harmful overfitting (train loss falls, val loss flat after ~ep 35, val mAP never drops).

### 3.3 Test Results — weapon-photo test set

> This is the **weapon-image** test split, not UCF-Crime. The UCF-Crime sealed test was
> never opened by any module.

| Metric | mAP50 | mAP50-95 | Precision | Recall |
|---|---|---|---|---|
| TEST (5,343 imgs, 5,886 inst) | **0.9085** | 0.5955 | 0.9123 | 0.8562 |

Per-class AP50: Sword .9729, Cleaver .9608, Axe .9539, Sickle .8950, Gun .8923,
Knife .8468, Pistol .8378. Val→test gaps all within ±0.02 → generalization proven **within
the weapon-photo domain**. `best.pt` = best epoch proven (re-validation diff 0.0001 vs CSV).

### 3.4 Calibration

Isotonic regression fit on VAL, ECE reported on TEST (honest protocol).
Greedy confidence-descending matching (same class, IoU ≥ 0.5); all conf ≥ 0.10 predictions;
unmatched → label 0 (FPs correctly included).

**TEST ECE: 0.1211 → 0.019** (n = 6,550; raw model underconfident mid-range).

### 3.5 CCTV Generalization — honest negative results

The static model was probed on UCF-Crime Shooting CCTV (320×240, night) and **provably does
not transfer**:

- FP shower (bench→Pistol, paper→Knife, railing→Sword, empty hands→Gun);
  512 boxes @0.10 → 25 @0.5 → 0 @0.7.
- Timelines show flat noise / scattered peaks with no event lock; the one "correct"
  detection was overturned on closer inspection.
- SAHI probe (2×2 tiled inference) **FAILED** — smaller boxes but latched onto car parts,
  missed the real gun (black-on-black + motion blur).

<!-- TODO: restore the original path from your assets/ folder. The file is not in this
     bundle because it is a lab screenshot, not a generated figure. -->
![SAHI probe: plain vs 2x2 tiled inference on a CCTV frame — giant boxes and false positives, real gun missed](assets/REPLACE_WITH_YOUR_SAHI_PROBE_IMAGE.png)

**Fig. M1-A** — SAHI probe on CCTV (video 043): plain (left) vs 2×2 tiled (right) inference.
Tiling shrinks boxes but latches onto car parts and background; the real weapon is missed.
Static-only training provably fails on CCTV.

**Root causes (characterized):** texture overfit (shiny→Sword), giant-box localization
collapse, small-object blindness, low-res night blur.

### 3.6 CCTV Domain Adaptation (02b) — closed at v3b

Video-level split (10 train / 5 test videos; peeked videos forced to train), user-scrubbed
VLC event windows, clearly-visible-only annotation protocol (91 labeled train frames /
100 boxes: 85 Gun + 15 Pistol; CCTV GT median width = 12 px),
CCTV-val = held-out scenes 003+043:

| Run | Setup | CCTV-train recall | CCTV-val recall | Verdict |
|---|---|---|---|---|
| v1 | low-LR finetune, 50 ep | 0.623 | 0.000 | scene overfit |
| v2a | frozen backbone + copy-paste | — | 0.000 | frozen backbone can't adapt |
| v3 | + 600 synthetic pastes, early-stop ep 16 | 0.00 | ~0.03 (1 TP) | under-trained (patience trap) |
| v3b | same data, lr 3e-4, 100 ep, patience 0 | 0.928 | 0.000 | **MEMORIZE FINAL** — static 0.828/0.931 (no forgetting) |

**Conclusion:** the model memorizes train scenes perfectly (0.928) but transfers nothing to
new scenes (0.000) — **scene diversity, not capacity, is the bottleneck.** Synthetic pasting
(4 iterations: rotation-clip → sticker → Poisson-dissolve → approved direct-paste 10d)
could not bridge the gap. Poisson blending dissolved 10–30 px pastes into the background
and was rejected.

<!-- TODO: restore the original path from your assets/ folder. -->
![Synthetic paste QC gallery: zoomed verification that pasted guns are visible inside boxes](assets/REPLACE_WITH_YOUR_PASTE_QC_IMAGE.png)

**Fig. M1-B** — Synthetic-paste QC (10d, approved): zoomed verification that pasted
static-crop weapons remain visible inside their boxes on CCTV backgrounds. Poisson blending
(10c) dissolved 10–30 px pastes and was rejected.

**Status change:** the v2b resume plan (10 more scene-diverse videos → v4) was **not
pursued**. Module 1 was frozen with the negative result documented, and its calibrated
scores were exported for Module 3 to test as evidence.

### 3.7 Export to Module 3 — the measured transfer failure

Applied to all 532 development videos: 64 frames/video, batch 16, `raw_conf_min 0.001`,
`max_det 300`, per-class MAX aggregation, `AGG_THRESH 0.10`, `NO_WEAPON = 7`, SEED 42.
Completed in **914.4 s**, 532/532 videos.

| Observation | Value |
|---|---|
| Any-weapon flag set | **532 / 532** — including **all 38 normal videos** |
| Per-class flags constant | 0 / 7 (they do vary) |
| Gun flagged | 502 videos (94.4%) |
| MAX-confidence ROC-AUC vs normal/abnormal | **0.5622**, CI [0.471, 0.653] |
| Best single class (Pistol) | 0.6594 |

The `AGG_THRESH 0.10` policy inflates prevalence. This is a **cross-domain transfer
failure**, not proof that the channel is empty — the per-class scores do vary, and in
Module 3 the real weapon features still beat both noise controls. Saying *"the weapon
channel carries zero information"* is **not** supported and must not be written.

---

## 4. Module 2 — Behavior Recognition ✅ frozen

**Task:** UCF-Crime 14-class event recognition (13 anomaly classes + Normal).
**Status:** audit passed, trained, evaluated, **closed and hash-pinned**.

### 4.1 Dataset & Splits

Extracted 1,000 videos (950 anomaly + 50 normal-event), all 320×240 / 30 fps / H.264
(3 MJPEG).

Official action-recognition splits used — never the anomaly-detection splits, never random
frame splits. Each class has 50 raw videos = **38 development + 12 sealed**, giving
**532 development / 168 sealed test** videos per fold. Verified as a genuine **4-fold**
cross-validation: `532 + 168 = 700` per fold, train/test overlap 0, exactly 12 test videos
per class, test union 672, 28 videos in no test fold, all six pairwise test overlaps 0.

Frozen 1-based → 0-based class mapping preserved from `ClassIDs.txt`: Abuse, Arrest, Arson,
Assault, Burglary, Explosion, Fighting, Normal, RoadAccidents, Robbery, Shooting,
Shoplifting, Stealing, Vandalism.

700 unique official paths; 28 train-only-in-all-folds; 300 raw-only videos outside official
folds (Burglary 50, RoadAccidents 100, Robbery 100, Stealing 50) — excluded.

**Two different fold structures — do not confuse them:**

| Level | Folds | What it is |
|---|---|---|
| **Official UCF-Crime splits** | **4** | each 532 train / 168 sealed test, from `train_00N.txt` / `test_00N.txt` |
| **Our evaluation CV** | **5** | 5 frozen folds **inside** the 532 development videos, sizes 107 / 107 / 106 / 106 / 106 |

All reported out-of-fold metrics come from the **inner 5-fold CV over the 532 development
videos** (38 normal / 494 abnormal). The 168-video sealed test (`test_001.txt`) was **never
opened** by Module 3. Module 3's replication is 5 seeds × 4 arms × **5 folds** = 100 fits.

### 4.2 Leakage Audit — completed

Path-overlap checks alone cannot prove split integrity. Completed gates (all in
`01_dataset_audit.ipynb`, provenance CSVs under `data/ucf_crime/manifests/`):

| Gate | Coverage | Finding |
|---|---|---|
| ffprobe inventory | 1,000/1,000 ✅ | all 320×240; SAR/DAR anomalies quantified; 118 container/stream duration gaps > 0.1 s |
| Full video decode (ffmpeg) | 1,000 ok, 0 errors | video streams readable (audio excluded) |
| Border/padding scan | 4,000 frames, 0 failures | 569 stable top/bottom + 96 left/right padding candidates; SAR metadata is not a padding proxy |
| Motion/background/duration | 1,000 clips | class motion medians 1.91 (Stealing) → 5.65 (Assault) |
| Whole-file SHA-256 | 1,000 files, 24.96 GiB | 1 exact cross-class duplicate: Assault050 ↔ raw-only Robbery138 |
| pHash + exhaustive pairs | 499,500 pairs → 6,278 shortlist | 2,327 could cross train/test in some fold |
| Full-sequence validation | targeted pairs | Arrest009/Shooting015: near-identical re-encode (SSIM median 0.997658, all 1,713 frames) ⚠️ |
| Registered temporal validation | targeted pairs | RoadAccidents005/043: same event after ECC warp (SSIM med ~0.976) ⚠️ |
| Manual triage | 13/2,327 (~0.56%) | 9 pHash false positives + 2 confirmed groups + 2 camera/background candidates |

**Methodological lessons:** pHash distances alone are weak evidence (single-frame minima
mislead); the unthresholded candidate graph connects all 700 official videos, so it cannot
define leakage groups; **2,314 candidates remain unresolved and are explicitly disclosed.**

**Protocol decision:** retain the official folds for benchmark comparability, plus a
confirmed-group sensitivity evaluation.

### 4.3 Architecture & Training

- **Backbone:** `swin3d_t`, 768-D clip features, `grid16` cache (8 draws/video, frozen).
- **Head A:** 14-class, normal-balanced, 5 epochs/fold.
- **Pooling:** classwise top-quarter (`sw_*`).
- **Second branch:** frozen zero-shot CLIP, 14 prompts (`cl_*`).
- **Fusion:** `p = 0.5 × swin_top_quarter + 0.5 × clip_only` (`p_*`).
- **Head B:** logistic regression on video features (binary). ShanghaiTech original-training
  normals were permitted **here only**.
- **Export:** 532 × 53 = 11 meta + `p_*`(14) + `sw_*`(14) + `cl_*`(14). Row sums 1.000000.

### 4.4 Results — target not met

| Metric | Value |
|---|---|
| **Pooled OOF macro-F1 (14 classes)** | **0.282549** |
| 95% CI | [0.2443, 0.3168] |
| Accuracy | 0.295113 (157/532) |
| Fold-mean macro-F1 (*different estimand*) | 0.266176 |
| Target 0.50–0.70 | **NOT MET** |
| Holm correction, 6 comparisons | **0 of 6 survive** |

Weakest classes: Shooting F1 **0.11**, Assault F1 **0.08**.

Binary Head B: ROC-AUC **0.896388**, AP 0.990043 — reported for completeness only, **not a
headline**, and not a multiclass claim.

Sealed A2 (historical, scored once): accuracy 0.202381, macro-F1 0.193714. Never re-scored,
never used for selection.

> **Do not mix** pooled macro-F1 with fold-mean macro-F1 — different estimands. Do not
> compare the binary AUC with the multiclass macro-F1.

---

## 5. Module 3 — Risk Assessment ✅ closed

**Question:** does weapon evidence improve a rule-based risk tier, beyond what behaviour
alone gives? Pre-registered, one outer scoring pass, five frozen folds.

### 5.1 Target — rule-based labels, not ground truth

Fixed *a priori*, frozen before any fitting. A deterministic coarsening of the 14 classes:

| Tier | Classes | Videos |
|---|---|---|
| HIGH | 7 | 266 |
| MEDIUM | 5 | 190 |
| LOW | 2 | 76 |

Because `tier = f(class_name)`, this is **not** an independent risk ground truth. Tier
scores are **not risk-assessment performance** and must never be compared with 0.282549.

### 5.2 Paired features

**532 rows × 66 columns**, one-to-one join on `video_id` bare basenames, versioned contract,
hash-verified.

| Block | Columns |
|---|---|
| `bf` behaviour_fused | 14 |
| `bs` behaviour_swin | 14 |
| `bc` behaviour_clip | 14 |
| `wc` weapon_conf | 7 |
| `wf` weapon_flag | 7 |
| derived | 5 |
| meta | 5 |
| **Total** | **66** |

Weapon features are **out-of-fold-aligned applied detector scores**.

### 5.3 Trained arms

MLP [32, 16], ReLU, dropout 0.2, 3 outputs · AdamW lr 1e-3, wd 1e-4 · `epochs_max 200`,
patience 20 · batch 16 · class weights `cnt.sum()/(3×cnt)` · nested CV
(outer ~425 train → inner-val ~85, inner-train ~340 with only ~48 LOW).

| Arm | Input | Params | 5-seed mean macro-F1 |
|---|---|---|---|
| B0 — behaviour only | 14-D | 1,059 | 0.488585 |
| W1 — behaviour + weapon | 21-D | 1,283 | 0.486566 |

Verified **NONLINEAR**, **NOT DYNAMIC** (no temporal modelling).

### 5.4 Weapon ablation — the gain did not replicate

| Seed | Δ (W1 − B0) |
|---|---|
| **42** | **+0.017968** ← the original, and the **maximum** |
| 43 | −0.003178 |
| 44 | −0.016845 |
| 45 | +0.007737 |
| 46 | −0.015777 |
| **Mean** | **−0.002019** |

- Seed-42 95% bootstrap CI for Δ: **[−0.023398, +0.059039]** (crosses zero)
- Sign test p = **1.000** · McNemar p = **0.3351**
- Positive in **2 of 5** seeds · SD (ddof=1) **0.015042**
- Noise controls: permutation −0.009534, random −0.034326 — real weapon beat both

**Verdict: NOT ROBUST.** The apparent gain was seed noise. Because real weapon features
still beat both noise controls, *"the weapon channel carries zero information"* is **not**
a permitted claim.

### 5.5 The parameter-free baseline — the decisive finding

Zero fitted parameters, zero training runs, **0.02 s** CPU, zero seed variance.

| Rule | Definition | macro-F1 | Accuracy |
|---|---|---|---|
| **RULE 1** (declared **PRIMARY**) | sum within tier → argmax | **0.495637** | 0.543233 (289/532) |
| **RULE 2** (declared **SECONDARY**) | tier of the argmax class | **0.507525** | 0.541353 |
| Best trained run, any arm/seed | — | 0.500289 | — |

- RULE 1 beats B0 in 3/5 seeds and W1 in 3/5 seeds.
- **RULE 2 beats all ten individual trained runs** (+0.007236 over the best trained run,
  +0.020959 over the W1 mean ≈ **+1.39 SD**).
- Verdict: `COMPARABLE_TO_TRAINED_HEAD`.

**Interpretation:** the fusion head was never the bottleneck. The ceiling is set by the
upstream behaviour scores. A 944-parameter taxonomy-aware attention head was designed,
audited, and **deliberately not built** — the baseline showed it could not help.

**RULE 2 stays SECONDARY.** It was declared secondary before the run; promoting it now
because it won would be post-hoc selection.

**Known structural bias:** HIGH sums 7 `bf` columns, MEDIUM 5, LOW 2, so uniform priors give
.500/.357/.143. Also **38/76 = 50% of LOW videos are called HIGH**. These are properties of
the rule, not evidence of risk-assessment skill.

### 5.6 Temporal supervision (UCA) — investigated and rejected

UCA / UCF-Crime Annotation (CVPR 2024) provides human temporal captions for training videos.
Read-only feasibility study on the public `UCFCrime_Train.json`
(1,165 videos, 15,677 intervals, SHA-256 pinned):

| Route | Idea | Result |
|---|---|---|
| A | Drop non-annotated spans as "normal" | removes only **22.8%** of the timeline — captions cover 77.2% |
| B | Keyword-map captions to our classes | **62.0% ambiguous**, 30.8% crime-word, 8.1% innocuous |
| C | Keep only confident matches | **313/576 = 54.3%** of videos, **33.5%** of timeline |

**Rejected.** UCA is dense captioning, not anomaly localisation, and its split differs from
ours. Ambiguous segments would have to be ignored in the loss, never called normal.

**Valuable by-product:** **8 of 31** videos labelled *Shooting* have **no weapon mentioned in
any human caption** — independent evidence that the source labels are noisy, which helps
explain Module 2's low Shooting F1 (0.11).

`UCFCrime_Test.json` was **never downloaded**. No UCA data was used for training.

---

## 6. Environment & Reproducibility

Lab PC: RTX 4080 16 GB (WDDM) · torch 2.14.1+cu126 · ultralytics 8.4.175 · Python 3.12 venv
(shared `.venv`, reused across modules).

- Global seed 42; fixed temporal sampling positions preferred over randomness;
  **video-level splits only** (frame-split = leakage).
- **Batch 32 causes WDDM paging collapse** → batch 16 final.
- ultralytics fitness = 0.1·mAP50 + 0.9·mAP50-95 (verified); `best.pt` epoch `-1` is an
  ultralytics weights-only quirk.
- Test data never touched before final eval; calibration fit-val / report-test; no post-hoc
  drop or reweight of held-out examples.
- Every cell writes to a **new exclusive versioned directory** and refuses to overwrite.
- **Never "Run All"** — one GPU job at a time. Restart the kernel after a failed cell.
- Never `from common import *` in a cell that defines its own paths (caused one recorded
  failure).

**Runtime:** Module 1 export 914.4 s (GPU) · Module 3 fit 21.8 s · audit 35.6 s ·
5-seed replication 256.9 s / 100 fits · parameter-free baseline 0.02 s (all CPU).

See [`REPRODUCE.md`](REPRODUCE.md) for exact commands and ordering.

---

## 7. Key Results at a Glance

| Result | Value |
|---|---|
| Weapon detector TEST mAP50 / mAP50-95 | **0.9085 / 0.5955** |
| Weapon calibration TEST ECE | **0.1211 → 0.019** |
| Static → CCTV transfer | **fails** — flag on 532/532 incl. all 38 normals; AUC 0.5622 |
| CCTV finetune v3b (train / held-out-scene val) | **0.928 / 0.000** (scene-diversity bottleneck) |
| UCF-Crime audit: videos / official refs / raw-only | 1,000 / 700 / 300 |
| Confirmed leakage groups | Arrest009↔Shooting015 (cross-class) · RoadAccidents005↔043 (same-class) · Assault050↔Robbery138 (exact SHA, raw-only) |
| **Behaviour pooled OOF macro-F1** | **0.282549** — target 0.50–0.70 **not met** |
| Behaviour accuracy | 0.295113 (157/532) |
| Behaviour binary Head B ROC-AUC | 0.896388 (*not a headline*) |
| **Weapon fusion gain, 5-seed mean** | **−0.002019** — did not replicate |
| Seed-42 gain / 95% CI | +0.017968 / [−0.023398, +0.059039] |
| **Parameter-free RULE 1 / RULE 2** | **0.495637 / 0.507525** |
| Best trained fusion run | 0.500289 — **beaten by RULE 2** |
| UCA temporal supervision | **rejected** (Route C covers 54.3% of videos) |
| Shooting videos with no weapon in any caption | **8 / 31** |

### Where the behaviour score sits in the literature

On the **same split used here** (38 videos/class train, 168 test), published UCF-Crime
multiclass **accuracies**: C3D **23%**, TCNN **29%**, Motion+TCNN **31%**
(Maqsood et al., arXiv:2101.01073, Table 7); their proposed method **45%**.
Mumtaz et al. **47%**; a 2025 modular framework **58.96%**.

Our accuracy is **29.5%** — in the range of the early baselines, **below** recent work.

> Those are **accuracy** figures. Our headline is a stricter **pooled out-of-fold
> macro-F1**. The two metrics are not interchangeable and must never be compared directly.

The 85–91% AUC figures often quoted for UCF-Crime are **binary anomaly detection**, a
different task from 14-class recognition.

---

## 8. What May Be Claimed

1. A complete, reproducible, hash-pinned three-module pipeline.
2. A pre-registered evaluation protocol with leakage guards and one outer scoring pass.
3. A measured cross-domain detector transfer failure.
4. A demonstration that an apparent fusion gain can be non-robust across seeds.
5. A single-seed risk demonstration — the original seed was the **maximum** of five.
6. A parameter-free baseline that beats the trained head, locating the bottleneck upstream.
7. A quantified feasibility study of temporal supervision, with independent evidence of
   source-label noise.

**What may NOT be claimed:** any safety, deployability, or guaranteed-accuracy statement;
that the weapon channel carries zero information; that the tiers measure real risk; that
RULE 2 is the primary result; that the attention head is novel; any comparison between tier
scores and 0.282549; any result from the sealed test.

Full claim boundaries are in
[`docs/02_THESIS_RESULTS_AND_CLAIMS_v2.md`](docs/02_THESIS_RESULTS_AND_CLAIMS_v2.md).

---

## 9. Roadmap

**Experimental phase: CLOSED.** No further training is planned.

- [x] Module 1 — train, calibrate, CCTV probes, adaptation v1→v3b, export, freeze
- [x] Module 2 — audit, train, evaluate, close out, hash-pin
- [x] Module 3 — pair, pre-register, fit, audit, close out
- [x] Five-seed replication (100 fits)
- [x] Parameter-free baseline check
- [x] UCA temporal-annotation feasibility → rejected
- [x] Architecture figures + Mermaid diagram
- [ ] **Thesis write-up** — foreground the negative results and the parameter-free finding
- [ ] Supervisor review of the write-up

Deliberately **not** done, with reasons recorded: M3-TAN attention head (944 params, baseline
showed it could not help, and the novelty claim did not survive a literature check);
M2 retrain on UCA (feasibility rejected); wider/deeper fusion heads (532 rows cannot support
them); D2MIL / TLMA / CDL (wrong task or unavailable inputs — see `docs/06`).

---

## 10. Data & Licenses

- **Weapon dataset:** `weapon-detection-smvsm` v7 via Roboflow — **CC BY 4.0** (cite the
  source dataset).
- **UCF-Crime:** official academic release (CRCV lab, UCF) — see the project page for terms.
  **Not redistributed here.**
- **UCA annotations:** from `Xuange923/Surveillance-Video-Understanding`. **Not redistributed
  here** — `analysis/UCA_noise_feasibility.py` plus the pinned SHA-256 is shipped instead.
- **Ultralytics YOLO11:** **AGPL-3.0** (copyleft). Read [`LICENSE_NOTE.md`](LICENSE_NOTE.md)
  before making this repository public.

Datasets, checkpoints (`*.pt`), feature caches (`*.npz`) and `runs/` are **not in this repo**
(USB backup). Only code, manifests, configs, docs and figures are versioned. The sealed test
split is not listed or described by member anywhere in this repository.

**Model & data hosting (private):**
- Weapon model / demo — Hugging Face Space `MOUcat/weapon-detection-thesis-model`
- Weapon dataset — Hugging Face Dataset `MOUcat/weapon-detection-thesis-dataset`

---

## Figures

| Figure | Shows |
|---|---|
| [fig01](figures/fig01_system_overview.svg) | Whole pipeline, all three modules |
| [fig02](figures/fig02_module1_weapon.svg) | Module 1 and the domain-transfer failure |
| [fig03](figures/fig03_module2_behaviour.svg) | Module 2: Video Swin + frozen CLIP, 50/50 fusion |
| [fig04](figures/fig04_module3_fusion.svg) | Module 3: trained arms vs parameter-free baseline |
| [fig04b](figures/fig04b_module3_styled.svg) | Module 3, presentation style, identical numbers |
| [fig05](figures/fig05_evaluation_protocol.svg) | Nested cross-validation protocol |

All hand-authored SVG with verified labels; PNG at 2× for slides. An editable Mermaid version
of Figure 1 is in [`figures/mermaid/`](figures/mermaid/). Thesis-ready captions are in
[`figures/README_FIGURES.md`](figures/README_FIGURES.md). Regenerate with
`python analysis/figures/make_figures.py`.

---

**Last updated:** 2026-11-07 · experimental phase complete
**Module handoffs:** `weapon_detection/CONTEXT_HANDOFF.md` ·
`behavior_recognition/CONTEXT_HANDOFF.md` · `docs/internal/HANDOFF_v6.md`
**Full record:** `docs/internal/MASTER_CONTEXT_V7.md` ·
`docs/01_SUPERVISOR_STATUS_REPORT_v3.md`
=======
```bash
# Clone the repository
git clone https://github.com/IsratMou/smart-surveillance-system.git
cd smart-surveillance-system

# Create and activate virtual environment (Windows)
python -m venv .venv
.\.venv\Scripts\activate

# Install dependencies (ensure PyTorch is installed according to your CUDA version first)
pip install torch torchvision numpy pandas scikit-learn opencv-python matplotlib
>>>>>>> c0f4d014a11e01cb84f7301e12a916fb6b9d8b59
