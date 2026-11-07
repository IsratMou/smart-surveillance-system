# Module 2 - Video Swin Behaviour Recognition: Closeout v2 (final)

**Status:** CLOSED for this thesis version - exploratory research baseline.  
**Date:** 2026-11-06 (Asia/Dhaka).  
**Decision:** stop Module 2 experimentation, freeze and hash all artifacts, hand a fixed prediction table to Module 3.  
**Sealed test:** `test_001.txt` was not opened, scored, re-audited or compared by this closeout.

> Supersedes `behavior_recognition_closeout_v1` (2026-11-06, earlier). This version adds a statistical ladder with paired bootstrap CIs, baseline controls, a Head-B operating-point sweep, and a hashed fusion-ready export.


## 1. Headline result

| item | value |
|---|---|
| Reference variant | nb5ep/fusion_top_quarter |
| Pooled OOF video macro-F1 | **0.282549** |
| 95% bootstrap CI | [0.244259, 0.316792] |
| Mean of 5 fold macro-F1 | 0.266176 (sd 0.028807) |
| Video accuracy | 0.295113 |
| Development videos | 532 (38 per class, 5 video-level folds) |
| 14-class target 0.50-0.70 | **NOT MET** |
| Binary Head B pooled ROC-AUC | 0.896388 |
| Binary Head B average precision | 0.990043 |

## 2. What this evidence does and does not support

4 of 6 deltas have an uncorrected 95% CI excluding zero, but only 0 of 6 survive Holm correction across all six comparisons.

Consequence: such deltas are nominal / suggestive exploratory evidence, not confirmed improvements. With 532 videos and six correlated comparisons this is the expected outcome, and it is stated rather than hidden.

| comparison | delta | 95% CI | p (Holm) | supported |
|---|---:|---|---:|---|
| +CLIP  vs  no CLIP | +0.0295 | [+0.0055, +0.0548] | 0.1020 | **no** |
| top-quarter  vs  logit-mean | +0.0104 | [+0.0011, +0.0205] | 0.1100 | **no** |
| top-quarter  vs  mean-prob aggregation | +0.0218 | [+0.0015, +0.0432] | 0.1120 | **no** |
| Swin+CLIP  vs  CLIP alone | +0.0461 | [+0.0043, +0.0887] | 0.1120 | **no** |
| 5-epoch  vs  2-epoch | -0.0150 | [-0.0514, +0.0210] | 0.8360 | **no** |
| normal-balanced  vs  unweighted | +0.0033 | [-0.0313, +0.0362] | 0.8360 | **no** |

Notable negative results, which must be stated rather than hidden:

- **normal-balanced weighting is not distinguishable from unweighted** (+0.0033, CI -0.0313 to +0.0362). The reference is not 'best because of balancing'.
- **more epochs is not distinguishable from fewer** (-0.0150, CI -0.0514 to +0.0210).
- Pooled and fold-mean rank variants differently; always name which estimand is quoted.


## 3. Ladder (pooled OOF, 532 videos)

| variant | pooled | fold mean | fold sd | acc |
|---|---:|---:|---:|---:|
| A  Swin(NB,5ep) top-quarter + CLIP 50/50 | 0.282549 | 0.266176 | 0.028807 | 0.295113 |
| B  Swin(NB,5ep) mean-prob   + CLIP 50/50 | 0.260716 | 0.250011 | 0.021094 | 0.272556 |
| C  Swin(NB,5ep) top-quarter (no CLIP) | 0.253077 | 0.242486 | 0.024160 | 0.265038 |
| D  Swin(NB,5ep) logit-mean  (no CLIP) | 0.242638 | 0.229196 | 0.008099 | 0.251880 |
| E  Swin(NB,5ep) mean-prob   (no CLIP) | 0.243642 | 0.229798 | 0.015279 | 0.253759 |
| F  CLIP zero-shot only | 0.236460 | 0.228339 | 0.062896 | 0.259398 |
| G  Swin(unw,5ep) top-quarter + CLIP 50/50 | 0.279215 | 0.270489 | 0.021013 | 0.289474 |
| H  Swin(unw,5ep) mean-prob   + CLIP 50/50 | 0.264397 | 0.254656 | 0.018750 | 0.270677 |
| I  Swin(unw,5ep) logit-mean  (no CLIP) | 0.255459 | 0.240373 | 0.024203 | 0.257519 |
| J  Swin(2ep) mean-prob      + CLIP 50/50 | 0.275681 | 0.267445 | 0.023975 | 0.283835 |
| K  Swin(2ep) logit-mean     (no CLIP) | 0.253478 | 0.241609 | 0.022360 | 0.255639 |

## 4. Baselines and controls

| baseline | macro-F1 | note |
|---|---:|---|
| all-Normal predictor | 0.009524 | one class only |
| class-prior-argmax constant | 0.009524 | same, degenerate |
| label-permutation null (mean / 95th pct) | 0.066167 / 0.085415 | better-than-chance test only |
| random-prediction null (mean / 95th pct) | 0.071057 / 0.088993 | not a generalisation test |
| Head-B gate + Swin argmax over 13 abnormal | 0.253104 | Head A adds ~+0.03 |

**Careful with chance numbers.** 1/14 = 0.071429 is chance *accuracy*. It is not chance macro-F1. The two must not be interchanged in the thesis.


## 5. Binary Head B operating points (Cell 31, frozen SHT/UCF logistic head)

38 normal vs 494 abnormal development videos. Rows are threshold -> (normal correct, abnormal missed).

| threshold | normal correct | abnormal missed | normal recall | abnormal miss rate |
|---|---:|---:|---:|---:|
| 0.00 | 0/38 | 0/494 | 0.0000 | 0.0000 |
| 0.10 | 1/38 | 2/494 | 0.0263 | 0.0040 |
| 0.20 | 5/38 | 4/494 | 0.1316 | 0.0081 |
| 0.30 | 9/38 | 9/494 | 0.2368 | 0.0182 |
| 0.40 | 11/38 | 11/494 | 0.2895 | 0.0223 |
| 0.50 | 13/38 | 11/494 | 0.3421 | 0.0223 |
| 0.60 | 14/38 | 16/494 | 0.3684 | 0.0324 |
| 0.70 | 20/38 | 22/494 | 0.5263 | 0.0445 |
| 0.80 | 23/38 | 29/494 | 0.6053 | 0.0587 |
| 0.90 | 27/38 | 46/494 | 0.7105 | 0.0931 |

`0.30` was selected **post hoc** after inspecting development results. No threshold here is independently calibrated, and none guarantees a <=2% abnormal miss rate on new data. An AUC near 0.90 is not 90% accuracy, not 90% normal recall, and not a safety guarantee.


## 6. Per-class behaviour of the reference

| class | n | F1 |
|---|---:|---:|
| Abuse | 38 | 0.4789 |
| Arrest | 38 | 0.2529 |
| Arson | 38 | 0.2683 |
| Assault | 38 | 0.0800 |
| Burglary | 38 | 0.2258 |
| Explosion | 38 | 0.3279 |
| Fighting | 38 | 0.2609 |
| Normal_Videos_event | 38 | 0.3871 |
| RoadAccidents | 38 | 0.3273 |
| Robbery | 38 | 0.3636 |
| Shooting | 38 | 0.1132 |
| Shoplifting | 38 | 0.3421 |
| Stealing | 38 | 0.3056 |
| Vandalism | 38 | 0.2222 |
| **macro** | 532 | **0.2825** |

Weakest classes are informative for the discussion: Assault 0.080, Shooting 0.113, Vandalism 0.222, Burglary 0.226.


## 7. Limitations (must travel with every quoted number)

1. All five folds had already been inspected during exploratory work; these are development figures, not an untouched test estimate.
2. Fold membership is video-ID disjoint only. Source/camera/near-duplicate separation is NOT established.
3. 38 normal videos versus 494 abnormal videos; binary normal recall is estimated from very few positive (normal) examples.
4. A consistently large train-to-heldout gap was observed across experiments. The cause is not uniquely identified (backbone, head, sampling, weak labels, small n).
5. Top-quarter pooling is a heuristic, not temporal localisation.
6. The CLIP branch is frozen zero-shot with one fixed prompt per class; prompts were not tuned.
7. SHT original-training normals were permitted for Head B only; the SHT cross-domain arm (Arm C) was NOT promoted (below its pre-declared gate).
8. The 773 provisional UCF normal candidates were never used for training; source/test separation is unresolved.

## 8. Sealed test statement

`metadata/Action_Regnition_splits/test_001.txt` (168 videos, 12 per class) was scored **once** for the pinned fold-1 A2 checkpoint and independently audited: accuracy 0.202381, macro-F1 0.193714, macro precision 0.228119, macro recall 0.202381.

That number belongs **only** to that pinned checkpoint and that one protocol. It is not the performance of the Swin+CLIP configuration in this report, and not of any Module 3 system. The split is sealed: no re-scoring, no additional checkpoints on it, no tuning from it.

Permitted historical confirmation claim: *A2 met the pre-declared CONF-F234-v1 rule on validation.*


## 9. Module 3 handoff

Frozen inputs:

```text
npz:      runs/mod2_closeout_v1/mod2_oof_predictions_v1.npz
csv:      runs/mod2_closeout_v1/mod2_oof_predictions_v1.csv
manifest: runs/mod2_closeout_v1/mod2_predictions_manifest_v1.json
```

Join key: `video` / `video_id` (the video file) - **not** the class folder.

Requirements the Module 1 side must satisfy before any fusion MLP is trained:

- One row per the SAME underlying UCF video; class-folder matching is not a join.
- Detector output must be out-of-fold with respect to the same 5 folds, or the fusion MLP will train on a detector that already saw the video.
- Risk labels do not exist. Any rule-derived risk target must be named a rule-based label and must not be reported against human ground truth.
- Module 1 was never run on UCF-Crime videos; that pairing is NOT produced by Module 2 and must not be assumed.

Versioning: if Swin weights, aggregation, or the CLIP checkpoint change, the probability distributions change even though the tensor shape is identical. The downstream MLP must be retrained and re-evaluated; this artifact set is retained for rollback.


## 10. Artifacts and hashes

| file | sha256 |
|---|---|
| `mod2_oof_predictions_v1.csv` | `c334060a5683ba92931ea1a0d29ba1d881edce79654a807ac8aef8b7be6eb2da` |
| `mod2_oof_predictions_v1.npz` | `b636141bdd368f8f8c0ad77c5ec1b6794377ea0488852e401a2f09047242093a` |
| `mod2_predictions_manifest_v1.json` | `294c2a00e267fc042b6806cd670e37b5bdd2f0f6ab32a35f9b5b47004cc8506a` |
