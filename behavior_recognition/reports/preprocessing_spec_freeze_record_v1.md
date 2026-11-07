# Preprocessing Spec Freeze Record v1

    **Freeze status:** FROZEN

    **Frozen at (local):** 2026-11-03T10:25:45+06:00

    **Frozen spec:** `data/ucf_crime/manifests/preprocessing_spec_v2_frozen.json` (44,011 bytes, SHA-256 `e622591da2f27c0b2e30fb0518f786a4b8e1436902f81097fe55b0dd4af31f53`)

    **Supersedes:** `preprocessing_spec_v1.json` (41,757 bytes, SHA-256 `f640193b418710743aa716fa6410725cbe70bc9712ff723c400cd35bfe44b0af`), retained unmodified as provenance.

    **Source dependencies**

    | Artefact | Status | Size | SHA-256 |
    |---|---|---:|---|
    | `split_proposal_confirmed_groups_v2_frozen.json` (split) | **FROZEN** | 203,098 B | `69e29743126b8369bf3d78f6d0e12131802a64a9c89bc4b292102dffec30e4b4` |
    | `ffprobe_metadata_v1.csv` (metadata) | source of all duration facts | 552,654 B | `de8d64112d37a5797abd77891a8508fd0f89303560352505c6341d86110e1f75` |
    | `split_proposal_confirmed_groups_v1.json` (draft split) | superseded, retained | 206,563 B | `6f08d7e15d662c1ae4f7deb552b1d8530df2c11a610289ad47464870a2e316bc` |

    ## What is frozen

    - **Clip policy P2:** 16 frames per clip, stride 8 frames (4.2667 s window at 30 fps), uniform grid over the full video, **cap 8 clips per video** for evaluation; **train grid of 16** clips per training video with a seeded random 8 of 16 drawn each epoch; **evaluation always uses the fixed deterministic grid** (no randomness at evaluation).
    - **Clip-count rule (recovered and stated explicitly here for the first time):** `clips_per_video = min(cap, max(1, floor(duration_seconds * 30 / 128)))` (parameters: base `dur_exact_128over30_floor`, window `4.266666666666667` s, floor `1`, found by `named candidate`). Recovered by testing 23 named candidate rules and a continuous window search (1-15 s, refined to 20 us) against the draft's recorded per-class counts; it reproduces **all 14 classes exactly** at cap 8 and at cap 16. Totals: P2 **5,146** clips on the official 700, train grid **8,783**, P0 smoke **700**, sensitivity train per fold **[3471, 3465, 3504, 3520]** (sum 13,960).
    - **Spatial rule A:** anisotropic resize [320, 240] -> [224, 224], full field of view, 25.0 % aspect distortion, no padding, no cropping. Planned **A-vs-C ablation on validation only**; no superiority claim before it is measured. The Kinetics-400 domain gap is disclosed.
    - **Long-video rule:** sampling only - never a filter, never a trim, never a relocation. Applies identically to every split. 52 videos longer than 300 s carry 39.0 % of the footage; the longest is 4,730 s with 0.72 % coverage at P2. Per-video coverage must be reported alongside accuracy.
    - **Loss weighting:** per-video equal weight is primary; per-class inverse frequency is an ablation only.
    - **Label protocol:** 14-class UCF-Crime event recognition (not binary anomaly detection); clip labels inherited from video-level labels; `Normal_Videos_` is class 14.

    ## Re-derivation performed immediately before freezing

    | Policy | Clips (draft) | Clips (re-derived from ffprobe) |
    |---|---:|---:|
    | P0 smoke (cap 1) | 700 | 700 |
    | P2 evaluation (cap 8) | 5,146 | 5,146 |
    | train grid 16 | 8,783 | 8,783 |

    Per-class agreement at cap 8 (draft vs re-derived):

    | Class | Draft | Re-derived |
    |---|---:|---:|
    | Abuse | 386 | 386 |
| Arrest | 399 | 399 |
| Arson | 378 | 378 |
| Assault | 339 | 339 |
| Burglary | 392 | 392 |
| Explosion | 344 | 344 |
| Fighting | 396 | 396 |
| Normal_Videos_event | 329 | 329 |
| RoadAccidents | 281 | 281 |
| Robbery | 383 | 383 |
| Shooting | 365 | 365 |
| Shoplifting | 386 | 386 |
| Stealing | 393 | 393 |
| Vandalism | 375 | 375 |

    Plus 27 internal arithmetic checks of the draft (per-class sums, min/max, balance ratios, coverage percentages, covered+uncovered hours, sensitivity totals, 52-row coverage report, decision ids) - **all passed**.

    ## Measured environment recorded at freeze

    | Item | Value |
    |---|---|
    | Python | 3.12.0 |
    | Platform | Windows-11-10.0.26300-SP0 |
    | torch | 2.14.1+cu126 |
    | torchvision | 0.29.1+cu126 |
    | CUDA available | True |
    | GPU | NVIDIA GeForce RTX 4080, 610.88, 16376 MiB, 15375 MiB |
    | Backbone | torchvision.models.video.swin3d_t (weights=None, random init) |
    | Parameters (measured) | 28,158,070 |
    | Pretrained weights on disk | False |

    ## What this freeze does not authorise

    Building or writing any clip/frame cache, any model training, fine-tuning or evaluation, any batch-size or VRAM commitment, downloading pretrained Video Swin weights, ShanghaiTech acquisition or multi-task wiring, and any change to any official test fold. **The batch size is still unlocked** - it is decided by a measured training step, not by an estimate.

    ## Change policy

    Clip policy, spatial rule, long-video rule, loss weighting and label protocol are fixed from this point. Any change requires a new spec version, a new freeze record and a fresh re-derivation pass. Frozen files are never edited in place.
    