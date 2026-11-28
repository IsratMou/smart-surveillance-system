# Phase 2 -- Second Benchmark (XD-Violence + Sohas)

This folder is the **only** workspace for Phase 2 work. Phase 1 (UCF-Crime)
stays untouched in the parent folder and is treated as a frozen baseline.

## Why this folder exists

Phase 1 proved the architecture works but is starved of data: 38 videos per
class and a photo-to-CCTV domain gap in the weapon detector. Phase 2 keeps the
same pipeline and fixes the two bottlenecks:

1. Module 1 (YOLO) is fine-tuned on real CCTV weapon imagery (Sohas).
2. Module 2 (Swin3D-T + CLIP) is trained on XD-Violence single-label video
   (7 classes, thousands of videos).

## Layout (stages match the thesis narrative)

| Folder | Contents |
|---|---|
| `src/` | All Phase-2 Python scripts |
| `stage1_kaggle_pack/` | Kaggle extractor scripts + the downloaded ~1 GB pack |
| `stage2_m1_yolo/` | Weapon dataset, YOLO runs, calibration outputs |
| `stage3_m2_behavior/` | Feature archive, fold manifests, training runs |
| `stage4_m3_fusion/` | Paired OOF tables, fusion runs, audit results |
| `reports/` | Tables and figures ready for the thesis |
| `logs/` | JSON/TXT run logs |
| `manifests/` | SHA-256 hashes and frozen fold/class manifests |
| `_tmp/` | Scratch only. Safe to delete. |

## Rules

- Never modify, move, or delete anything in the Phase 1 folders.
- Never compare a 7-class macro-F1 against the Phase-1 14-class macro-F1.
- Every run gets a new versioned subfolder (`v1`, `v2`, ...). Never overwrite.
- Label synthetic data `synthetic`. Label rule-derived targets `rule-based`.
- Report the split rule and its hash in every results table.

## Environment

Use the existing venv: `../.venv/Scripts/python.exe`
Do not create a second venv.
