# P0 smoke record - v1

**Written:** 2026-11-03 11:46:41 (Asia/Dhaka)
**Cell:** 7 of `02_preprocessing_spec.ipynb`, build `7-v4 (P0 smoke: two passes with a cache-state verdict, VRAM, static diagnosis)`
**Verdict:** P0 SMOKE PASSED - 700 centre clips decoded end to end, 8/8 checks.

## What this record is for

Cell 6 proved that random-access seeking returns exactly the sequential frames, and
priced **decoding alone** (68.04 clips/s dry, 71.65 clips/s consent run). That number
never resized a frame. This cell decodes the complete P0 workload **end to end** -
seek, 16 frames, anisotropic resize to 224x224, uint8 - and measures the rate a
real epoch will see, plus the data-side GPU footprint of one whole P0 set.

**No model was loaded, no forward or backward pass was run, no frame was written.**

## Frozen inputs

| artefact | size | sha256 |
|---|---:|---|
| `preprocessing_spec_v2_frozen.json` | 44,011 B | `e622591da2f27c0b2e30fb0518f786a4b8e1436902f81097fe55b0dd4af31f53` |
| `clip_index_v1.csv` | 1,495,701 B | `53c84499e9d870916fd16e3421038780e3601303eb7268e96d279b6ebcdda596` |
| `ffprobe_metadata_v1.csv` | 552,654 B | `de8d64112d37a5797abd77891a8508fd0f89303560352505c6341d86110e1f75` |

The frozen spec's recorded split-manifest hash matches the file on disk
(`69e29743126b8369...`). Clip-count rule `dur_exact_128over30_floor` - `clips_per_video = min(cap, max(1, floor(duration_seconds * 30 / 128)))` -
16 frames/clip, stride 8, spatial option **A**
(`anisotropic resize, full field of view kept`, [320, 240] -> [224, 224],
distortion 25.0 %).

**Interpolation kernel: `INTER_AREA`.** The frozen spec names the spatial option but not
a kernel. This cell fixes `INTER_AREA` for every later cell; Cell 8 must use the same
kernel or the cache will not match this measurement.

## The P0 plan

- One centre clip per official video: **700 clips over 700 official
  videos**, 14 classes, 50-50 clips per
  class (the frozen spec says 50-50).
- Centre index = `picks(n_full, 1)`; the same convention Cell 5 shipped
  (`[n // 2]`, and `[0]` when `n_full == 1`).
- Distinct centre start frames: 69 (min 0, max 4,432);
  10 videos have `n_full == 1` and start at frame 0.
- Path resolution, in the order Cell 6 validated: `RAW/<split_relative_path>` first
  (50 clips), ffprobe `absolute_path` second
  (650 clips), 0 unresolved.
- **n_full cross-check:** the ffprobe-derived `n_full` agrees with the frozen index on
  **700 of 700** videos.
- **Lattice cross-check:** for the 163 videos with
  `n_full <= 8`, `eval_P2` covers the whole lattice, so the centre clip must appear among
  that video's `eval_P2` start frames in the frozen index. It does, for all of them.
  This validates the lattice arithmetic; it cannot single out the centre index itself,
  because the whole lattice is present in that subset.

## Measurements

| quantity | measured |
|---|---|
| wall time, pass 1 (as found) | 29.40 s |
| wall time, pass 2 (warm cache) | 29.48 s |
| **end-to-end rate, pass 1** | **23.81 clips/s** - the number the projections use |
| **end-to-end rate, pass 2** | **23.75 clips/s** (-0.3 % vs pass 1) |
| per-clip time | 42.0 ms |
| open + seek | 12.66 s total |
| frame read | 7.00 s total (0.62 ms/frame) |
| resize + store | 6.72 s total |
| clips with 16 identical stored frames | 1 (1 proved a static source, 0 an extractor collapse) |
| in-memory P0 array | (700, 16, 224, 224, 3) uint8 = 1.57 GiB |

| workload | clips | minutes @ pass 1 | minutes @ pass 2 |
|---|---:|---:|---:|
| P0 smoke | 700 | 0.49 | 0.49 |
| P2 eval | 5,146 | 3.60 | 3.61 |
| train grid16 | 8,783 | 6.15 | 6.16 |

## Two passes, because the file cache moves the answer

The first two runs of this cell on the lab (builds `7-v1` and `7-v2`, 2026-11-03) were
much slower on open+seek than each other for the same 700 files - 33.19 s vs 12.68 s,
giving 13.87 vs 23.81 clips/s - with no code path changed between them. That is the OS
file cache, not a measurement error. So this cell measures **both** passes instead of
picking one:

| pass | wall | rate | open + seek | read | resize + store |
|---|---:|---:|---:|---:|---:|
| 1 (cache state as found) | 29.40 s | 23.81 clips/s | 12.66 s (43 %) | 7.00 s | 6.72 s |
| 2 (warm by construction) | 29.48 s | 23.75 clips/s | 12.93 s | 7.01 s | 6.51 s |
| cold reference (7-v1, a different run) | 50.47 s | 13.87 clips/s | 33.19 s | - | - |

**Cache state of THIS run: the cache was ALREADY WARM when the cell started**
(pass 1 vs pass 2 differ by -0.3 %, verdict threshold ±10 %). So the two passes here measure warm-vs-warm stability, **not** the cold cost: the first-touch figure on record is 13.87 clips/s from `7-v1` (2026-11-03) and it is the only cold observation that exists.
All observations across every run so far span **13.87 - 23.81 clips/s**; none of them replaces another.

**Reporting rule:** projections use **pass 1 (23.81 clips/s)**, the conservative
figure for a first `clips_P2_v1` build. Pass 2 (23.75 clips/s) is the cost any
*repeated* pass pays, and it is what a cache-backed epoch avoids.

**Where the time goes:** open + seek 12.66 s of 29.40 s
(43 %) - opening the container dominates, not decoding - and it
is exactly the term the file cache removes (12.93 s on pass 2). A per-video
open is unavoidable when one clip is one video (P0); a P2 cache removes it for every later
epoch, which is the whole argument for Cell 8.

Single-threaded (per DataLoader worker): **23.35 clips/s**, measured on
100 clips after `cv2.setNumThreads(1)`. **Caveat:** this subset ran *after* both
full passes, so the OS file cache was warm - treat it as an **upper bound**. A 4-worker loader would project
0.92 min/epoch - to be used **only** if Cell 9 shows the GPU
starving. Decoder remains OpenCV-only; `decord` is not authorised.

## Data-side GPU footprint

1.57 GiB peak for the P0 set as uint8 on the GPU,
7.85 GiB as float32. Extrapolated uint8 for a whole set:

| set | clips | uint8 GiB | resident on this card? |
|---|---:|---:|---|
| P0 smoke | 700 | 1.57 | yes |
| P2 eval | 5,146 | 11.54 | no - Cell 8 must chunk |
| train grid16 | 8,783 | 19.70 | no - Cell 8 must chunk |

**This is data-side only.** The model's own activation memory is Cell 9's measurement, and
**the batch size stays unlocked until Cell 9**.

## Static source windows (diagnosed, not assumed)

A clip of 16 identical frames is **not** a failure by itself - a static CCTV window is
real data. Each such clip was re-decoded by two independent routes (frame seek, and
`grab()` sequentially from frame 0) and the **raw** frames compared before any resize:

- `Shooting/Shooting047_x264.mp4` - start_frame 256, nb_frames 8,287, 276.2 s: raw frames identical on BOTH decode routes (True), 1 distinct of 16, max|diff| 0.000 -> **SOURCE STATIC**

**No clip was dropped.** The frozen long-video rule is a sampling rule only, so removing
clips is not authorised by any artefact on the lab.

## Disk

`D:\mou-129\thesis_project\behavior_recognition` - free 594.7 GB of 1000.2 GB; the P2 uint8 cache plus
20 % headroom needs 14.9 GB. This cell wrote nothing: **`clips_P0_smoke` was not created.**

## Checks (8/8)

- PASS - every official video has exactly one P0 clip (700 clips for 700 official videos)
- PASS - every P0 clip decoded 16 of 16 frames (0 short clips)
- PASS - every P0 clip is 224x224x3 uint8 ((700, 16, 224, 224, 3) uint8)
- PASS - ffprobe-derived n_full agrees with the frozen index (0 disagreements)
- PASS - P0 total equals the frozen spec total (700 vs 700)
- PASS - P0 per-class counts equal the frozen spec (14/14 classes exact)
- PASS - the centre clip lies on the frozen eval_P2 lattice (n_full <= 8 subset) (163 videos checked)
- PASS - no clip was collapsed by the extractor (0 collapses; 1 stored-static clips are static sources)

## Not authorised by this record

- No batch size is implied by anything here.
- No model, no training, no cache: Cell 8 builds `clips_P2_v1` and re-checks disk first.
- No claim about accuracy, only about throughput.
