# Video Swin + CLIP: exploratory 5-fold results

Build: `SC5F-24-FINAL-SUMMARY`
Audit SHA-256: `ccfaa90d2b81de7c76c98824f3a30945ca0ce4d7669fd7c62e2f958d78e26035`

## Scope and limitations

- 532 previously developed UCF videos, stratified by video into 5 folds; each video is held out once. This is exploratory development validation, not a fresh test or originally preregistered confirmation.
- Five independently Kinetics-initialized dual-head Swin models trained for two fixed epochs. CLIP ViT-B/32 and prompts were frozen. Fusion weight was fixed at 0.5.
- The sealed test was not opened. Generic-pretraining overlap and near-duplicate/source-level overlap remain unknown.
- Audit recomputed stored predictions and metrics; it did not re-forward models or independently prove every historical input.
- The 70-80% target was not achieved by these macro-F1 results. No claim of generalization, statistical significance, or automatic improvement on a different split is made.

## Primary metric: 14-class video macro-F1

| Method | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Fold 5 | Fold mean | Population SD | Pooled OOF F1 | Pooled accuracy (secondary) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| swin_uniform | 0.244916 | 0.253255 | 0.223502 | 0.231151 | 0.233410 | 0.237247 | 0.010544 | 0.250252 | 0.253759 |
| swin_logit_mean | 0.233028 | 0.276247 | 0.215787 | 0.246952 | 0.236031 | 0.241609 | 0.019999 | 0.253478 | 0.255639 |
| clip_only | 0.187545 | 0.306006 | 0.280138 | 0.211502 | 0.156502 | 0.228339 | 0.056256 | 0.236460 | 0.259398 |
| fixed_50_50_fusion | 0.241588 | 0.300958 | 0.278665 | 0.268088 | 0.247923 | 0.267445 | 0.021443 | 0.275681 | 0.283835 |

Fusion minus Swin logit-mean: fold-average difference **+0.025836**; pooled OOF difference **+0.022203**. Paired fold differences: +0.008560, +0.024711, +0.062878, +0.021136, +0.011892.
These are descriptive results on the same exploratory folds, not evidence of statistical significance.

## Pooled out-of-fold per-class F1

| Class | Support | Swin probability mean | Swin logit mean | CLIP | Fixed fusion |
|---|---:|---:|---:|---:|---:|
| Abuse | 38 | 0.432432 | 0.428571 | 0.474576 | 0.478873 |
| Arrest | 38 | 0.148148 | 0.192771 | 0.222222 | 0.197183 |
| Arson | 38 | 0.173913 | 0.200000 | 0.253968 | 0.202899 |
| Assault | 38 | 0.197531 | 0.197531 | 0.046512 | 0.179104 |
| Burglary | 38 | 0.153846 | 0.151515 | 0.325000 | 0.158730 |
| Explosion | 38 | 0.229508 | 0.222222 | 0.222222 | 0.237288 |
| Fighting | 38 | 0.219178 | 0.189189 | 0.268293 | 0.240000 |
| Normal_Videos_event | 38 | 0.410256 | 0.410256 | 0.121212 | 0.405797 |
| RoadAccidents | 38 | 0.224719 | 0.224719 | 0.369231 | 0.323810 |
| Robbery | 38 | 0.358974 | 0.363636 | 0.310000 | 0.354839 |
| Shooting | 38 | 0.117647 | 0.147059 | 0.139535 | 0.156250 |
| Shoplifting | 38 | 0.344828 | 0.348837 | 0.122449 | 0.361111 |
| Stealing | 38 | 0.305882 | 0.285714 | 0.133333 | 0.317073 |
| Vandalism | 38 | 0.186667 | 0.186667 | 0.301887 | 0.246575 |

## Most frequent fusion confusions

Counts are from pooled OOF videos; rows are true class, columns predicted class.
- Shoplifting -> Robbery: 18
- Explosion -> RoadAccidents: 11
- Burglary -> Arson: 10
- Burglary -> Robbery: 9
- Fighting -> Robbery: 8
- Normal_Videos_event -> RoadAccidents: 8
- Arrest -> RoadAccidents: 7
- Robbery -> Shoplifting: 7
- Vandalism -> Stealing: 7
- Shooting -> Arrest: 6

## Reproducibility

- Frozen protocol SHA-256: `c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311`
- Independent audit SHA-256: `ccfaa90d2b81de7c76c98824f3a30945ca0ce4d7669fd7c62e2f958d78e26035`
- Evaluation source SHA-256: `f7355fa55e1130922d594892f1a9957f7da5f118e25c07c53e302ba9c80fc516`
- Train and evaluation runs are preserved. This summary does not perform any model inference or access test clips.
