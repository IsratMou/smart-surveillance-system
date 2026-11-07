# Batch probe v1 - record

Build `9-v2`, written 2026-11-03 15:21:16 by the lab run. Model `swin3d_t` (`weights=None`), head `Linear(768 -> 14)`, 27,861,236 parameters.

## Frozen inputs (hash-pinned)

- `preprocessing_spec_v2_frozen.json` 44,011 B, sha256 `e622591da2f27c0b2e30fb0518f786a4b8e1436902f81097fe55b0dd4af31f53`
- `clip_index_v1.csv` 1,495,701 B, sha256 `53c84499e9d870916fd16e3421038780e3601303eb7268e96d279b6ebcdda596`
- `clips_P2_v1\state.json` build `8-v1`, 21 shards, 5,146 clips, 12,393,876,096 B, sha256 of the manifest `4f4d402cc09ce3e78e58e840c368060e2c9021c07e6cd84be514d7e25a1bae75`
- every shard re-hashed against `state.json`: 21 / 21 match
- 12 sampled train clips: shard bytes identical to the manifest sha256 12 / 12

## Fold 1

- clips: train 3,480, val 415, test 1,251; videos: train 476, val 56, test 168
- **no test clip is read, indexed or scored by this cell**; the probe pool is train-only and the held-out test set is untouched

## VRAM matrix (measured, one real forward + backward + AdamW step)

| batch | amp | ckpt | s/step +- sd | clips/s | peak alloc GiB | peak reserved GiB | headroom GiB | status |
|---|---|---|---|---|---|---|---|---|
| 1 | fp32 | no | 0.058 +- 0.001 | 17.39 | 1.68 | 1.85 | 12.77 | OK |
| 2 | fp32 | no | 0.079 +- 0.001 | 25.26 | 2.96 | 3.85 | 10.77 | OK |
| 4 | fp32 | no | 0.156 +- 0.003 | 25.72 | 5.55 | 7.91 | 6.71 | OK |
| 8 | fp32 | no | 0.342 +- 0.004 | 23.37 | 10.73 | 15.04 | -0.42 | OK |
| 16 | fp32 | no | 11.866 +- 0.192 | n/a | 21.08 | 30.41 | -15.79 | PAGED |
| 1 | bf16 | no | 0.069 +- 0.004 | 14.59 | 1.67 | 2.09 | 12.53 | OK |
| 2 | bf16 | no | 0.083 +- 0.007 | 24.18 | 2.92 | 3.63 | 10.99 | OK |
| 4 | bf16 | no | 0.117 +- 0.000 | 34.33 | 5.40 | 6.95 | 7.67 | OK |
| 8 | bf16 | no | 0.231 +- 0.001 | 34.57 | 10.37 | 14.06 | 0.56 | OK |
| 16 | bf16 | no | 6.647 +- 0.007 | n/a | 20.30 | 27.83 | -13.21 | PAGED |

**PAGED rows are not results.** Their peak reserved memory exceeds the 15.99 GiB the card physically has, so the Windows driver spilled to system RAM instead of raising `OutOfMemoryError`; their step times are paging artefacts. Same failure mode as Module 1 at batch 32.

bf16 vs fp32 peak allocated, measured: batch 1 1.68 -> 1.67 GiB, batch 2 2.96 -> 2.92 GiB, batch 4 5.55 -> 5.40 GiB, batch 8 10.73 -> 10.37 GiB.

`headroom` = GPU free memory at the start of the config minus peak reserved. A config is feasible only if headroom >= 2.0 GiB. Rows with `ckpt = yes` exist only for the smallest batch that went OOM and compete on throughput like any other row (gradient checkpointing trades compute for memory).

## Locked budget

- **train batch 4, bf16, gradient checkpointing off, AdamW, no accumulation**
- measured 0.117 s/step, 34.33 clips/s, peak allocated 5.40 GiB, peak reserved 6.95 GiB
- selection rule (fixed before the run): highest-throughput band within 97 % of the best clips/s, smallest batch inside it, `fp32` preferred on a tie
- cost: 870 steps/epoch over 3,480 train clips -> 1.7 min per epoch (forward + backward only); 100 epochs = 2.82 h
- validation: 104 forward-only passes per epoch over 415 val clips (measured cost ~0.45x a training step)

## Not measured - do not claim

- no accuracy, no loss curve, no convergence claim: this cell selects a **batch size**, not a model
- `weights=None`: the Kinetics-pretrained choice is still open; VRAM and step time do not depend on it
- multi-worker DataLoader throughput; TF32 and fp16 are not in the matrix
- the reserve of 2.0 GiB is a planning heuristic, not a measurement

## Environment

- `NVIDIA GeForce RTX 4080`, 14.62 GiB free of 15.99 GiB at the start of the probe; torch 2.14.1+cu126, torchvision 0.29.1+cu126
- cache stores **uint8**; the step does `x.float().div_(255)` in place, so the `/255.0` copy is never paid
