# Clip Index Record v1

**Built at (local):** 2026-11-03T10:59:26+06:00
**Index:** `data/ucf_crime/manifests/clip_index_v1.csv` (1,495,701 bytes, SHA-256 `53c84499e9d870916fd16e3421038780e3601303eb7268e96d279b6ebcdda596`)
**Rows:** 13,929 = 5,146 eval_P2 + 8,783 grid16
**No frame was decoded by this cell.**

## Frozen inputs it depends on

| Artefact | Size | SHA-256 |
|---|---:|---|
| `preprocessing_spec_v2_frozen.json` | 44,011 B | `e622591da2f27c0b2e30fb0518f786a4b8e1436902f81097fe55b0dd4af31f53` |
| `split_proposal_confirmed_groups_v2_frozen.json` | 203,098 B | `69e29743126b8369bf3d78f6d0e12131802a64a9c89bc4b292102dffec30e4b4` |
| `ffprobe_metadata_v1.csv` | 552,654 B | `de8d64112d37a5797abd77891a8508fd0f89303560352505c6341d86110e1f75` |

## The grid, stated exactly

- Uncapped count per video: `n_full = max(1, floor(duration_seconds * 30 / 128))` — the frozen rule `dur_exact_128over30_floor`.
- Clip starts sit on the dense stride lattice: `start_frame = 8 * k`, `k = 0 .. n_full-1`; each clip is 16 frames.
- `eval_P2` takes `min(8, n_full)` evenly spaced lattice indices; `grid16` takes `min(16, n_full)`.
- Evenly spaced means index `round(i * (n_full-1) / (m-1))`; the first clip starts at frame 0 and the last clip ends at the last full window.
- The grid depends only on `(nb_frames, duration_seconds)` — **never on the fold**. The same video has the same clips whichever fold it trains in.

## Verified before writing

- every clip lies inside its video, indices are strictly increasing, they span the lattice (frame 0 to the last full window)
- per-class `eval_P2` counts equal the frozen spec's `official_P2.per_class_clips`, all 14 classes
- per-class `grid16` counts equal the frozen spec's `official_train_grid_16.per_class_clips`, all 14 classes
- `eval_P2` total 5,146 and `grid16` total 8,783 equal the frozen totals
- the grid is deterministic and fold-independent (rebuilt from scratch and compared)
- no duplicate `(video, policy, clip_idx)`
- train, val and test are pairwise disjoint in every fold and sum to the official 700
- validation is 4 videos per class per fold and is fold-specific (pairwise overlap measured)
- **26/26 checks passed**

## What this does not authorise

Decoding frames into a cache, training, batch-size commitment, or any change to the frozen clip policy. Cell 6 checks the decoder; Cell 7 runs the P0 smoke; Cell 8 builds the P2 cache.
