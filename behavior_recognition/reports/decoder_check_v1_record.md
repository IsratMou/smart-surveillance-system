# Decoder Check Record v1

**Built at (local):** 2026-11-03T11:08:43+06:00
**Input index:** `clip_index_v1.csv` (1,495,701 B, SHA-256 `53c84499e9d870916fd16e3421038780e3601303eb7268e96d279b6ebcdda596`)
**Frozen spec:** `preprocessing_spec_v2_frozen.json` (44,011 B, SHA-256 `e622591da2f27c0b2e30fb0518f786a4b8e1436902f81097fe55b0dd4af31f53`)
**No frame was written to disk by this cell.**
**Disk at the time of the check:** 594.7 GB free of 1000.2 GB at D:\mou-129\thesis_project\behavior_recognition | P2 uint8 cache + 20 % needs 14.9 GB

## Question 1 — is frame seeking equivalent to sequential decoding?

Sample: 8 videos stratified by `n_full`, capped at 6,000 frames for the
sequential pass. For every sampled video the same frames were decoded twice: once by
sequential `grab()`/`retrieve()`, once by `set(CAP_PROP_POS_FRAMES, start)` + 16 × `read()`.

| Video | Frames compared | Identical | Worst mean abs diff |
|---|---:|---:|---:|
| `Assault/Assault038_x264.mp4` | 16 | 16 | 0.000 |
| `RoadAccidents/RoadAccidents022_x264.mp4` | 48 | 48 | 0.000 |
| `Fighting/Fighting012_x264.mp4` | 80 | 80 | 0.000 |
| `Shooting/Shooting003_x264.mp4` | 128 | 128 | 0.000 |
| `Shoplifting/Shoplifting001_x264.mp4` | 128 | 128 | 0.000 |
| `Normal_Videos_event/Normal_Videos_345_x264.mp4` | 16 | 16 | 0.000 |

**Verdict: seek == sequential on every compared frame**
(frames compared 416, identical 416, worst mean |diff| 0.000)

## Question 2 — speed

- seek + read 16 frames: **71.65 clips/s** (47 clips in 0.66 s)
- sequential decode: **9469 fps** (9,936 frames in 1.05 s)
- official footage: 2,808,829 frames = 26.01 h

| Workload | Clips | seek-based time |
|---|---:|---:|
| P0 smoke | 700 | 0.16 min |
| P2 eval | 5,146 | 1.20 min |
| train grid16 | 8,783 | 2.04 min |

A single sequential pass over all 700 videos costs 4.94 min regardless of workload.

## Question 3 — the cache

Per clip at 224x224 uint8: **2.41 MB**.

| Cache | uint8 | float32 |
|---|---:|---:|
| P2 eval (5,146 clips) | 12.4 GB | 49.6 GB |
| train grid16 (8,783 clips) | 21.2 GB | 84.6 GB |

## Decision

Random-access extraction via CAP_PROP_POS_FRAMES is authorised for Cell 8; a per-video fallback to sequential grab stays in the code.

## What this does not authorise

Writing any cache, training, batch-size commitment, or any change to the frozen clip policy.
