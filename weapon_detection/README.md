# weapon_detection/ — Module 1 (YOLO11)

7 weapon classes + `NoWeapon`-at-inference. Shared config: `common.py` (paths/classes/helpers এক জায়গায় — notebook-এ কপি-পেস্ট না)।

## Run order

| # | Notebook | Input | Output |
|---|---|---|---|
| 00 | `00_env_check.ipynb` | nothing | `artifacts/env_report.json` |
| 01 | `01_dataset_audit.ipynb` | Roboflow / zip | `raw/`, `audit_counts.json`, `audit_dist.png` |
| 02 | `02_preprocessing.ipynb` | `raw/` | `dedup/`, `splits/`, `data.yaml`, `prep_report.json` |
| 03 | `03_training.ipynb` | `splits/data.yaml` | `runs/smoke/`, `runs/full/` (best.pt) |
| 04 | `04_evaluation.ipynb` | best.pt + `splits/` | `runs/eval_*/`, `eval_metrics.json` |
| 05 | `05_calibration.ipynb` | best.pt + val | `calibrator.pkl`, `reliability.png`, `cal_report.json` |
| 06 | `06_video_test.ipynb` | test videos + annotation | `video_weapon_test/`, `video_eval.json` |
| 07 | `07_fusion_export.ipynb` | above artifacts | `artifacts/manifest.json` |

## Terminal (Lab PC)

```bash
cd weapon_detection
jupyter nbconvert --to notebook --execute --inplace 00_env_check.ipynb
jupyter nbconvert --to notebook --execute --inplace 01_dataset_audit.ipynb
# ... same for 02..07, in order
```

Interactive debug: `jupyter lab` → notebook খুলে cell-by-cell চালাও।

## Rules (ভাঙা যাবে না)

1. আগে `cd weapon_detection` — `common.py` import-এর জন্য।
2. Number order-এ চালাও; প্রতিটা notebook rerunnable (disk থেকে পড়ে, disk-এ লেখে — অন্য notebook-এর memory-র উপর নির্ভর করে না)।
3. Path/class বদলাতে হলে শুধু `common.py` বদলাও — notebook-এ না।
4. 03-এর পর best.pt, 05-এর পর calibrator.pkl → USB ব্যাকআপ।

## Debug

- Kernel restart → প্রথম cell (`from common import *`) → rerun।
- 00-তে MISSING → install cell → kernel restart।
- 03-তে OOM → batch 16→8, অথবা `yolo11m.pt`→`yolo11s.pt`।
- 04-তে best.pt not found → 03 শেষ হয়নি।
- 07-তে missing ≠ none → যেটা missing সেটার notebook rerun।
