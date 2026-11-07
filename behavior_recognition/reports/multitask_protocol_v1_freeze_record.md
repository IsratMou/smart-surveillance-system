# Multi-Task Protocol Freeze Record — `CAMP-SHT-MT-v1`

- **Status:** `FROZEN`
- **Frozen local timestamp:** `2026-11-05 23:20:52`
- **Frozen by:** `05_multitask_spec.ipynb` Cell 2 (`MT-SPEC-02`)
- **Protocol JSON:** `data/shanghaitech_v1/manifests/multitask_protocol_v1_frozen.json` (`8,033` B, SHA-256 `094d0f986b1987f2f88d34a53a547caa658afeb9b6d7b76bfb0e6c3e73e7b3dc`)
- **ShanghaiTech Clip Index CSV:** `data/shanghaitech_v1/manifests/shanghaitech_clip_index_v1.csv` (`912,164` B, SHA-256 `ef5e4ee74e7a36b78ff1bb666fba5fb0eb4b0b818f204f880b82ade6d63840bc`)
- **ShanghaiTech Train Manifest CSV:** `data/shanghaitech_v1/manifests/shanghaitech_headB_train_v1.csv` (`77,649` B, SHA-256 `bc4d5db90cc951efc5c296d158f464784221583a37601e442052a660ad98eb7e`)

## Key Frozen Decisions

1. **Primary metric & firewall:** UCF-Crime 14-class Head-A validation video-level macro-F1 (`mean clip softmax -> argmax` on fixed `eval_P2`). Fold-1 `test_001.txt` is permanently sealed (already scored once for A2). ShanghaiTech `testing/` remains unopened and excluded.
2. **ShanghaiTech clip cache contract:** 329 unique `original_training` normal AVIs (`06_011` excluded as exact duplicate of `06_010`), Option-L2 full-video stride-8 lattice (`16` clips/video = `5,264` clips, `21` shards of `<=256`, `11.81 GiB` in `data/shanghaitech_v1/clips_grid16_v1`), `16` consecutive native frames/clip, `cv2.INTER_AREA` -> `(16, 224, 224, 3)` `uint8` BGR via **single-pass `grab()+retrieve()`** (`CAP_PROP_POS_FRAMES` random seek prohibited due to MPEG-1 AVI seek corruption).
3. **Architecture & objective:** `DualHeadSwin3D` (`swin3d_t` `KINETICS400_V1` + `head_a = Linear(768,14)` + `head_b = Linear(768,1)`, `27,862,005` trainable params); AdamW (`backbone_lr=3e-5`, `head_lr=1e-3`, `wd=0.05`), `bf16` autocast, `952` steps/epoch, warmup `3` + cosine `50` epochs, patience `10`, `LAMBDA_B = 0.20`.
4. **Matched 3-arm attribution:**
   - **Arm A:** existing audited single-head A2 runs (`0.246609 / 0.434640 / 0.303571 / 0.325113`).
   - **Arm B:** UCF-only dual-head (`3,808` UCF draws/epoch = `952` batches of `4`).
   - **Arm C:** UCF + `952` stratified ShanghaiTech normal Head-B draws/epoch (`1` per step via 2-microbatch accumulation: `4` UCF then `1` SHT; LayerNorm-exact to 5-clip mixed batch, peak VRAM `<= 4` clips).
5. **Staged gating:** Stage 1 runs Fold-1 Arm B + Arm C (each audited read-only); promotes to Folds 2–4 only if Fold-1 `macro_f1(C) >= macro_f1(A) + 0.010` (`>= 0.256609`). Stage 2 confirmation requires Folds 2–4 mean delta `>= +0.020` and `>= 2/3` fold wins.
