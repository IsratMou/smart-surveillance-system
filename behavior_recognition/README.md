# behavior_recognition/ (Module 2 — planned)

Video Swin Transformer (mmaction2) on UCF-Crime + ShanghaiTech → `(Ac, Aconf)` per clip.
15-class Unified Activity Taxonomy (methodology §4).

## Planned notebooks (weapon_detection/ pattern মেনে)

- `00_env_check.ipynb` — torch + mmaction2 + GPU check
- `01_dataset_audit.ipynb` — UCF/ShanghaiTech inspect, mapping-table verify
- `02_preprocessing.ipynb` — clip lists, motion sampler (K high-motion + K uniform), label-noise audit
- `03_training.ipynb` — Video Swin-T finetune
- `04_evaluation.ipynb` — Acc / macro-F1 / binary AUC-EER, leave-scene-out
- `05_calibration.ipynb` — temperature scaling + ECE
- `06_fusion_export.ipynb` — `artifacts/manifest.json` (checkpoint + mapping + metrics)

Contract: `weapon_detection/` থেকে কিছু পড়ে না; `artifacts/manifest.json` লেখে fusion-এর জন্য।
