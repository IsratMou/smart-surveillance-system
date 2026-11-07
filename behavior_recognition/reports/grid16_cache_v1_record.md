# grid16 cache v1 - record

Build `12-v1`, 2026-11-03 21:40:13. Written by the lab run.

## Inputs (hash-pinned)

- `clip_index_v1.csv` 1,495,701 B, sha256 `53c84499e9d870916fd16e3421038780e3601303eb7268e96d279b6ebcdda596`
- `preprocessing_spec_v2_frozen.json` 44,011 B, sha256 `e622591da2f27c0b2e30fb0518f786a4b8e1436902f81097fe55b0dd4af31f53`
- policy `grid16`, 8,783 clips, 700 videos, 14 classes

## Cache

- `clips_grid16_v1\` = **35 shards** x <=256 clips of `(16, 224, 224, 3)` uint8
- 2,408,448 B per clip, **19.70 GiB total**
- interpolation `INTER_AREA`, fixed in Cell 7 because the frozen spec names none
- `state.json`: per-shard sha256, atomic write; a resumed run reuses only hash-matching shards
- `clips_grid16_v1_manifest.csv`: 8,783 rows, per-clip sha256 + `role_f1..f4`, opened mode `"x"`

## Gate

- PASS - every grid16 row has end_frame - start_frame == 16 (8783 rows)
- PASS - (video, clip_idx) is unique (8783 unique of 8783)
- PASS - start >= 0 and end <= nb_frames (max end_frame 8,872)
- PASS - n_full == max(1, floor(dur*30/128)) via duration_sec or nb_frames (0 disagree | duration_sec route 8783, nb_frames route 8767)
- PASS - clips per video == min(8, n_full) (0 videos disagree)
- PASS - clips_in_policy agrees with the row count (700 videos)
- PASS - all 14 classes present (14 classes)
- PASS - role_f1..f4 are train/val/test (4 folds x 8783 rows)
- PASS - every video path resolved and on disk (700 / 700)
- PASS - disk has >= 25.5 GB free (580.5 GB free)
- PASS - manifest does not already exist (mode 'x' would refuse) (clips_grid16_v1_manifest.csv)

## Verification

- long-video alignment probe: 112 probes (6 mid-video, start frame > 0), **0 DIFFERENT**
- every shard reloaded with `mmap_mode="r"`; shapes and dtype asserted
- 12-clip re-decode from source across all shards: **12 / 12 byte-identical**
- short clips **0**, stored-static clips **29** (static windows are real data and are kept)

## Deliberately NOT done

- `eval_P2` remains in its separate existing cache; this cache contains the grid16 training candidates (8,783 clips)
- no normalisation in the cache - it stores uint8; the loader must use `x.div_(255)` so the float32 copy is never paid
- no frame is filtered, dropped or deduplicated

