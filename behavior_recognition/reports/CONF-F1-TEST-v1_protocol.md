# CONF-F1-TEST-v1 — A2 Fold-1 Official Action-Recognition Test Protocol

**Status:** Pre-registered before test inference.  
**Approved:** User explicitly approved the fold-1 test target on 2026-11-05.  
**Checkpoint:** `runs/fold1_abl_v1_a2_backbone_lr3e5/best.pt` (349,315,387 B; SHA-256 `95e3cf674571926b2fdef513c681527f9bc6a130b0f0c935f1593e79babf49b2`).  
**Recipe lock:** `A2_recipe_lock_CONF-F234-v1.md` (SHA-256 `55156c4d33e085eb919a1ac87855d29e85ced418ab6f74f15cc1b7111d6fc0bd`).  
**Test status:** not yet scored.

## 1. Test set

Use the **14-class action-recognition** split `metadata/Action_Regnition_splits/test_001.txt`, paired with the fold-1 checkpoint. Expected membership is 168 distinct videos, 12 per class; the scorer must verify these counts and exact set equality against the frozen index and `clips_P2_v1` rows marked `role_f1=test` before reading any clip pixels. The on-disk split-list SHA-256 and membership fingerprint are computed and recorded by the scorer.

Do **not** use `metadata/Anomaly_Detection_splits/Anomaly_Test.txt` or `downloads/Testing_Normal_Videos.zip`: those belong to the separate weakly-supervised binary anomaly-detection task, not this 14-class action-recognition score.

## 2. Inputs and inference

- Frozen evaluation cache: `data/ucf_crime/clips_P2_v1`, policy `eval_P2`; only manifest rows with `role_f1 == "test"` and whose video is in `test_001.txt` may be used.
- Use every fixed eval_P2 clip for each test video exactly once (the frozen policy caps at 8 clips/video; short videos may have fewer).
- Model: strict-load the pinned fold-1 A2 checkpoint into `torchvision` `swin3d_t` with a fresh 14-way head, eval mode, batch 4, bf16 autocast, and the checkpoint's pinned RGB normalization. No training, TTA, thresholds, ensembling, or retuning.
- Video prediction: arithmetic mean of per-clip softmax probabilities, then argmax in the locked sorted 14-class order.

## 3. Reported metrics

Report video-level confusion matrix, accuracy, macro precision/recall/F1, and per-class support/precision/recall/F1. No metric is used to alter the model or the protocol. Preserve per-video probabilities and the exact split/cache/checkpoint hashes.

## 4. Refusal rules and audit

Refuse before tensorizing if any pin, class, count, split/cache membership, or output-path gate fails. The output directory is write-once; never overwrite or rerun to obtain a better score. A separate audit rechecks provenance and independently recomputes the metric tables from saved per-video probabilities; it does not select or modify the checkpoint.
