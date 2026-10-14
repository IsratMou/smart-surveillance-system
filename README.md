# Multi-Stage Crime Detection from Surveillance Video

**Thesis project** — a three-module pipeline that fuses **weapon detection (YOLO)** with **behavior recognition (Video Swin Transformer)** through a learned **MLP risk assessor** to classify surveillance footage as **Low / Medium / High risk**.

| Module | Folder | Status |
|---|---|---|
| 1 — Weapon Detection | `weapon_detection/` | ✅ Static detector complete & calibrated · CCTV adaptation parked (v3b closed) |
| 2 — Behavior Recognition | `behavior_recognition/` | 🔬 Deep dataset/leakage audit in progress · no training yet |
| 3 — Risk Assessment (fusion) | `risk_assessment/` | 📋 Planned |

---

## 1. Pipeline Overview

```mermaid
flowchart LR
    V[CCTV clip] --> Y[YOLO11m weapon detector]
    V --> S[Video Swin action branch]
    Y --> F[MLP fusion]
    S --> F
    F --> R{Risk: Low / Medium / High}
```

- **Module 1** outputs calibrated weapon detections per frame (`Gun, Pistol, Knife, Sword, Axe, Sickle, Traditional Cleaver`, plus `NoWeapon`).
- **Module 2** outputs a 14-class event prediction per clip (13 UCF-Crime anomaly classes + Normal).
- **Module 3** learns the fusion (MLP trained on fused features — it must *learn* the risk mapping, not memorize hand-written rules).

**Module contract:** modules communicate only through `artifacts/manifest.json` files — no module reads another module's notebooks or variables. Heavy artifacts (`runs/`, `*.pt`, raw data) are never committed to git (USB backup instead).

---

## 2. Repository Structure

```
thesis_project/
├── README.md                  # ← this file
├── requirements.txt
├── revised_methodology.md     # full thesis methodology (workspace root)
├── assets/                    # README figures
├── weapon_detection/          # Module 1
│   ├── common.py              # paths / classes / seed (SEED=42)
│   ├── README.md
│   ├── CONTEXT_HANDOFF.md     # full session context (chat recovery)
│   ├── 00_env_check.ipynb
│   ├── 01_dataset_audit.ipynb
│   ├── 02_preprocessing.ipynb
│   ├── 03_training.ipynb
│   ├── 04_evaluation.ipynb
│   ├── 05_calibration.ipynb
│   ├── 06_video_eval.ipynb
│   └── 02b_cctv_adapt.ipynb   # CCTV domain adaptation (parked)
├── behavior_recognition/      # Module 2
│   ├── common.py
│   ├── README.md
│   ├── CONTEXT_HANDOFF.md
│   ├── 00_env_check.ipynb
│   └── 01_dataset_audit.ipynb # leakage-audit home (active)
└── risk_assessment/           # Module 3 (planned)
    └── README.md
```

Convention: one folder per module, many small numbered notebooks (MLOps-style, terminal-friendly), `common.py` owns all paths/classes/seeds.

---

## 3. Module 1 — Weapon Detection ✅

**Model:** YOLO11m, imgsz 640, AdamW (lr 1e-3, cosine), batch 16 · **Seed:** 42

### 3.1 Dataset

- `weapon-detection-smvsm` v7 (Roboflow, **CC BY 4.0**): 35,555 images / 39,509 boxes / 13,240 image groups (~3× `.rf` augments, 150×150 px).
- Deep audit (cells A–G) verdict **USABLE**: 141 native cross-split leaking groups regrouped; 0 coordinate issues; sharp (Laplacian median 1868–2450); 0 EXIF-rotated.
- Indonesian → English class map (7/7 gallery-verified): `Senapan→Gun, Pistol→Pistol, Pisau→Knife, Pedang→Sword, Kapak→Axe, Celurit→Sickle, Golok→Traditional Cleaver`.
- Final: **35,543 images** (12 md5 dupes dropped), **grouped 70/15/15 split** (24,881 / 5,319 / 5,343 images), zero leakage.
- Preprocessing rulings: no offline resize/CLAHE/offline-augmentation; lighting handled via HSV augmentation.

### 3.2 Training

- Smoke (3 ep): mAP50 .184 → .503 → .718 (small classes Pistol/Knife lag — audit-predicted).
- **Full run:** 100 ep max / patience 15 → stopped ep 66, **best ep 51** (trainer log = fitness argmax = CSV = re-validation, all four agree), 4.80 h, 8.35 GB VRAM stable.
- Validation (best.pt): **P 0.914 / R 0.853 / mAP50 0.915 / mAP50-95 0.604**.
- No harmful overfitting (train loss falls, val loss flat after ~ep 35, val mAP never drops).

### 3.3 Test Results (official baseline)

| Metric | mAP50 | mAP50-95 | Precision | Recall |
|---|---|---|---|---|
| **TEST** (5,343 imgs, 5,886 inst) | **0.9085** | 0.5955 | 0.9123 | 0.8562 |

Per-class AP50: Sword .9729, Cleaver .9608, Axe .9539, Sickle .8950, Gun .8923, Knife .8468, Pistol .8378.
Val→test gaps all within ±0.02 → generalization proven. best.pt = best epoch **proven** (re-validation diff 0.0001 vs CSV).

### 3.4 Calibration

- Isotonic regression **fit on VAL, ECE reported on TEST** (honest protocol).
- Greedy confidence-descending matching (same class, IoU ≥ 0.5); all conf ≥ 0.10 predictions; unmatched → label 0 (FPs correctly included).
- **TEST ECE: 0.1211 → 0.019** (n = 6,550; raw model underconfident mid-range).

### 3.5 CCTV Generalization — honest negative results

The static model was probed on UCF-Crime `Shooting` CCTV (320×240, night) and **provably does not transfer**:

- FP shower (bench→Pistol, paper→Knife, railing→Sword, empty hands→Gun); 512 boxes @0.10 → 25 @0.5 → **0 @0.7**.
- Timelines show flat noise / scattered peaks with no event lock; the one "correct" detection was overturned on closer inspection.
- **SAHI probe (2×2 tiled inference) FAILED** — smaller boxes but latched onto car parts, missed the real gun (black-on-black + motion blur).

<p align="center">
  <img src="assets/sahi_probe_plain_vs_tiled.png" width="800" alt="SAHI probe: plain vs 2x2 tiled inference on CCTV frame — giant boxes and false positives, real gun missed">
  <br><em>Fig. 1 — SAHI probe on CCTV (video 043): plain (left) vs 2×2 tiled (right) inference. Tiling shrinks boxes but latches onto car parts and background; the real weapon is missed. Static-only training provably fails on CCTV.</em>
</p>

Root causes (characterized): texture overfit (shiny→Sword), giant-box localization collapse, small-object blindness, low-res night blur.

### 3.6 CCTV Domain Adaptation (02b — parked)

Video-level split (10 train / 5 test videos; peeked videos forced to train), user-scrubbed VLC event windows, `clearly-visible-only` annotation protocol (91 labeled train frames / 100 boxes: 85 Gun + 15 Pistol; CCTV GT median width = **12 px**), CCTV-val = held-out scenes 003+043:

| Run | Setup | CCTV-train recall | CCTV-val recall | Verdict |
|---|---|---|---|---|
| v1 | low-LR finetune, 50 ep | 0.623 | 0.000 | scene overfit |
| v2a | frozen backbone + copy-paste | — | 0.000 | frozen backbone can't adapt |
| v3 | + 600 synthetic pastes, early-stop ep 16 | 0.00 | ~0.03 (1 TP) | under-trained (patience trap) |
| **v3b** | same data, lr 3e-4, 100 ep, patience 0 | **0.928** | **0.000** | **MEMORIZE FINAL** — static 0.828/0.931 (no forgetting) |

**Conclusion:** the model memorizes train scenes perfectly (0.928) but transfers nothing to new scenes (0.000) — scene diversity, not capacity, is the bottleneck. Synthetic pasting (4 iterations: rotation-clip → sticker → Poisson-dissolve → approved direct-paste 10d) could not bridge the gap.

<p align="center">
  <img src="assets/synth_10d_qc_gallery.png" width="800" alt="Synthetic paste QC gallery: zoomed verification that pasted guns are visible inside boxes">
  <br><em>Fig. 2 — Synthetic-paste QC (10d, approved): zoomed verification that pasted static-crop weapons remain visible inside their boxes on CCTV backgrounds. Poisson blending (10c) dissolved 10–30 px pastes into the background and was rejected.</em>
</p>

**Resume plan:** v2b — purposively sample 10 more Shooting videos for gun visibility + scene diversity (day/night, indoor/outdoor), extract ~300–400 frames, annotate, train v4. Test-332 annotation + static-forgetting evals also queued.

---

## 4. Module 2 — Behavior Recognition 🔬

**Task:** UCF-Crime **14-class event recognition** (13 anomaly classes + Normal) with a Video Swin Transformer.
**Status:** deep dataset + leakage audit in progress. **No training yet** — the split freezes only after the audit gates pass.

### 4.1 Dataset & Official Splits

- Official sources: [project page](https://www.crcv.ucf.edu/projects/real-world/) · [Dropbox folder](https://www.dropbox.com/sh/75v5ehq4cdg5g5g/AABvnJSwZI7zXb8_myBA0CLHa?dl=0)
- Extracted **1,000 videos** (950 anomaly + 50 normal-event), all 320×240/30 fps/H.264 (3 MJPEG).
- Official **action-recognition** folds (never the anomaly-detection splits, never random frame splits): each fold = **532 train / 168 test** (38/12 per class × 14 classes).
- Frozen 1-based → 0-based class mapping preserved from `ClassIDs.txt`: Abuse, Arrest, Arson, Assault, Burglary, Explosion, Fighting, Normal, RoadAccidents, Robbery, Shooting, Shoplifting, Stealing, Vandalism.
- 700 unique official paths; **28 train-only-in-all-folds** (2/class, fixed subset); **300 raw-only** videos outside official folds (Burglary 50, RoadAccidents 100, Robbery 100, Stealing 50) — excluded unless a protocol decision says otherwise.

### 4.2 Leakage Audit (the core of this module so far)

Path-overlap checks alone cannot prove split integrity. Completed gates (all in `01_dataset_audit.ipynb`, provenance CSVs under `data/ucf_crime/manifests/`):

| Gate | Coverage | Finding |
|---|---|---|
| ffprobe inventory | 1,000/1,000 ✅ | all 320×240; SAR/DAR anomalies quantified; 118 container/stream duration gaps > 0.1 s |
| Full video decode (ffmpeg) | 1,000 ok, 0 errors | video streams readable (audio excluded) |
| Border/padding scan (4 positions) | 4,000 frames, 0 failures | 569 stable top/bottom + 96 left/right padding candidates; SAR metadata is **not** a padding proxy |
| Motion/background/duration diagnostics | 1,000 clips | class motion medians 1.91 (Stealing) → 5.65 (Assault); fold×class train/test gaps quantified (v2, corrected) |
| Whole-file SHA-256 | 1,000 files, 24.96 GiB | **1 exact cross-class duplicate group**: official `Assault050` ↔ raw-only `Robbery138` (no same-fold official overlap) |
| pHash inventory + exhaustive pairs | 499,500 pairs → 6,278 shortlist | 2,327 could cross train/test in some fold (2,123 cross-class) |
| Full-sequence validation | targeted pairs | **Arrest009/Shooting015**: near-identical re-encode (SSIM med 0.9977, all 1,713 frames), cross-class, folds 1&2 ⚠️ |
| Registered temporal validation | targeted pairs | **RoadAccidents005/043**: same event/sequence after ECC warp (SSIM med ~0.976), folds 1&4 ⚠️ |
| Manual triage | 13/2,327 (~0.56%) | 9 pHash false positives + 2 confirmed groups + 2 camera/background candidates in a 14-row evidence ledger |

Key methodological lessons: pHash distances alone are weak evidence (single-frame minima mislead); the unthresholded candidate graph connects all 700 official videos, so it **cannot** define leakage groups; 2,314 candidates remain unresolved and will be explicitly disclosed.

### 4.3 Protocol Decision & Next Steps

- **Report both:** retain all four official folds for benchmark comparability **plus** a confirmed-group sensitivity evaluation.
- Manual one-by-one previews **paused** per user request (13/2,327 done).
- Next: English audit-report draft → design (not freeze) sensitivity folds → clip-sampling policy → pretrained Video Swin selection + 16 GB smoke test → training.

---

## 5. Module 3 — Risk Assessment 📋 (planned)

- Deterministic rule baseline + **MLP fusion head** (Low/Medium/High) trained on fused weapon + behavior features.
- Pool A/B evaluation, latency report. Starts after Modules 1–2 export their manifests.

---

## 6. Environment & Reproducibility

- **Lab PC:** RTX 4080 16 GB (WDDM) · torch 2.14.1+cu126 · ultralytics 8.4.175 · Python 3.12 venv (shared `.venv`, reused across modules).
- **Global seed 42**; fixed temporal sampling positions preferred over randomness; video-level splits only (frame-split = leakage).
- Empirical notes: batch 32 causes WDDM paging collapse (batch 16 final); ultralytics fitness = `0.1·mAP50 + 0.9·mAP50-95` (verified); `best.pt` epoch `-1` is an ultralytics weights-only quirk.
- Test data is never touched before final eval (methodology §2.4); calibration fit-val/report-test; no post-hoc drop/reweight of held-out examples.

---

## 7. Key Results at a Glance

| Result | Value |
|---|---|
| Weapon detector TEST mAP50 / mAP50-95 | **0.9085** / 0.5955 |
| Weapon calibration TEST ECE | **0.1211 → 0.019** |
| Static → CCTV transfer | **0 (proven)** — FP shower, SAHI-insufficient |
| CCTV finetune v3b (train / held-out-scene val) | 0.928 / **0.000** (scene-diversity bottleneck) |
| UCF-Crime audit: videos / official refs / raw-only | 1,000 / 700 / 300 |
| Confirmed leakage groups | Arrest009↔Shooting015 (cross-class) · RoadAccidents005↔043 (same-class) · Assault050↔Robbery138 (exact SHA, raw-only) |

---

## 8. Roadmap

1. Module 2: audit-report draft → sensitivity folds → Video Swin training → calibration → manifest export.
2. Module 1 (resume): v2b scene-diverse CCTV data → v4 → test-332 annotation → dual eval → fusion export (`manifest.json`) → Module 1 freeze.
3. Module 3: rule baseline + MLP fusion → Pool A/B eval → latency report.
4. Thesis write-up with full negative-result characterization (static→CCTV failure, patience trap, pHash limits).

---

## 9. Data & Licenses

- Weapon dataset: `weapon-detection-smvsm` v7 via Roboflow — **CC BY 4.0** (cite the source dataset).
- UCF-Crime: official academic release (CRC V lab, UCF) — see the [project page](https://www.crcv.ucf.edu/projects/real-world/) for terms.
- Datasets, checkpoints (`*.pt`), and `runs/` are **not** in this repo (USB backup). Only code, manifests, configs, and figures are versioned.

---

*Last updated: 2026-10-14 · Module 1 handoff: `weapon_detection/CONTEXT_HANDOFF.md` · Module 2 handoff: `behavior_recognition/CONTEXT_HANDOFF.md`*
