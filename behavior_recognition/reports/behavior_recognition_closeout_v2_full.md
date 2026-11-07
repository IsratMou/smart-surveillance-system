# Module 2 - Video Swin Behaviour Recognition: Complete Report

**Status:** CLOSED for this thesis version. Exploratory research baseline, frozen.

**Date:** 2026-11-06 (Asia/Dhaka).  **Videos:** 532 (38 per class, 5 video-level folds).

**Sealed test:** `test_001.txt` was not opened, scored, re-audited or compared by this report or by the closeout that produced it.

---

## 1. Headline result

| item | value |
|---|---|
| Reference configuration | `nb5ep/fusion_top_quarter` |
| **Pooled OOF video macro-F1** | **0.282549** |
| 95% bootstrap CI | [0.244259, 0.316792] |
| Fold mean (sd) | 0.266176 (0.028807) |
| Video accuracy | 0.295113 |
| Pre-declared target 0.50-0.70 | **NOT MET** |
| Binary Head B ROC-AUC | 0.896388 |
| Binary Head B average precision | 0.990043 |

The reference configuration is Video Swin (normal-balanced, 5-epoch) with classwise top-quarter clip-probability pooling, fused 50/50 with a frozen zero-shot CLIP branch.

> **Read this first.** 0 of 6 paired comparisons survive Holm correction - that is none. Every comparative statement below is therefore *nominal / suggestive exploratory evidence*, never a confirmed improvement.

![per-class F1](runs/mod2_vis_v1/fig01_per_class_f1.png)

---

## 2. Scope and what this evidence is

| property | value |
|---|---|
| Development videos | 532 |
| Videos per class | 38 |
| Folds (video-level) | 5, sizes [107, 107, 106, 106, 106] |
| Binary split | 38 normal / 494 abnormal |
| Is this a test set? | **no** - `not_a_test_set = True` |
| Folds repeatedly inspected | True |
| Source disjointness established | False |

These are out-of-fold predictions on development folds that were inspected many times during exploratory work. They are not an untouched test estimate, and source/camera/near-duplicate separation between splits has not been established.

---

## 3. Ablation ladder

| variant | pooled macro-F1 | fold mean | fold sd | accuracy |
|---|---:|---:|---:|---:|
| A. Swin(NB,5ep) top-quarter + CLIP 50/50 | 0.282549 | 0.266176 | 0.028807 | 0.295113 |
| B. Swin(NB,5ep) mean-prob   + CLIP 50/50 | 0.260716 | 0.250011 | 0.021094 | 0.272556 |
| C. Swin(NB,5ep) top-quarter (no CLIP) | 0.253077 | 0.242486 | 0.024160 | 0.265038 |
| D. Swin(NB,5ep) logit-mean  (no CLIP) | 0.242638 | 0.229196 | 0.008099 | 0.251880 |
| E. Swin(NB,5ep) mean-prob   (no CLIP) | 0.243642 | 0.229798 | 0.015279 | 0.253759 |
| F. CLIP zero-shot only | 0.236460 | 0.228339 | 0.062896 | 0.259398 |
| G. Swin(unw,5ep) top-quarter + CLIP 50/50 | 0.279215 | 0.270489 | 0.021013 | 0.289474 |
| H. Swin(unw,5ep) mean-prob   + CLIP 50/50 | 0.264397 | 0.254656 | 0.018750 | 0.270677 |
| I. Swin(unw,5ep) logit-mean  (no CLIP) | 0.255459 | 0.240373 | 0.024203 | 0.257519 |
| J. Swin(2ep) mean-prob      + CLIP 50/50 | 0.275681 | 0.267445 | 0.023975 | 0.283835 |
| K. Swin(2ep) logit-mean     (no CLIP) | 0.253478 | 0.241609 | 0.022360 | 0.255639 |

![ladder](runs/mod2_vis_v1/fig04_ladder_pooled_with_ci.png)

---

## 4. Statistical separability - the honest headline

4 of 6 deltas have an uncorrected 95% CI excluding zero, but only **0 of 6** survive Holm correction across all six comparisons.

| comparison | delta | 95% CI | p (Holm) | supported |
|---|---:|---|---:|---|
| +CLIP vs no CLIP | +0.0295 | [+0.0055, +0.0548] | 0.1020 | **no** |
| top-quarter vs logit-mean | +0.0104 | [+0.0011, +0.0205] | 0.1100 | **no** |
| top-quarter vs mean-prob aggregation | +0.0218 | [+0.0015, +0.0432] | 0.1120 | **no** |
| Swin+CLIP vs CLIP alone | +0.0461 | [+0.0043, +0.0887] | 0.1120 | **no** |
| 5-epoch vs 2-epoch | -0.0150 | [-0.0514, +0.0210] | 0.8360 | **no** |
| normal-balanced vs unweighted | +0.0033 | [-0.0313, +0.0362] | 0.8360 | **no** |

![deltas](runs/mod2_vis_v1/fig06_delta_forest_holm.png)

### Negative results that must be reported, not hidden

| claim | status |
|---|---|
| That the 0.50-0.70 macro-F1 target was met (it was not). | **not supported** |
| That normal-balanced class weighting helps: delta +0.0033, 95% CI -0.0313 to +0.0362 includes zero. | **not supported** |
| That more epochs help: 5-epoch minus 2-epoch = -0.0150, CI -0.0514 to +0.0210, includes zero. | **not supported** |
| That any variant is a confirmed improvement: 0 of 6 deltas survive Holm correction across all six comparisons, so every delta is nominal / suggestive exploratory evidence only. | **not supported** |
| That any variant is a confirmed improvement rather than an exploratory observation on repeatedly-inspected development folds. | **not supported** |
| That the model generalises: no independent source-disjoint held-out set exists. | **not supported** |
| That a specific binary threshold guarantees <=2%% abnormal miss rate. | **not supported** |
| That ROC-AUC ~0.90 equals 90%% accuracy or 90%% normal recall. | **not supported** |
| That the five-fold models form a validated ensemble or a full-data refit. | **not supported** |
| Any performance number for a hypothetical Module 3 fusion system. | **not supported** |

---

## 5. Baseline controls

| baseline | macro-F1 | note |
|---|---:|---|
| all-Normal predictor | 0.009524 | one class only, degenerate |
| class-prior-argmax constant | 0.009524 | same, degenerate |
| Head-B gate + argmax over 13 abnormal | 0.253104 | Head A adds the rest |

Chance *accuracy* for 14 balanced classes is 0.071429. That is not chance *macro-F1*; the two must not be interchanged.

![permutation null](runs/mod2_vis_v1/fig08_permutation_null.png)

---

## 6. Binary Head B operating points

38 normal versus 494 abnormal development videos. Accuracy alone is misleading, so the full trade-off is reported.

| threshold | normal correct | abnormal missed | normal recall | abnormal miss rate |
|---|---:|---:|---:|---:|
| 0.00 | 0/38 | 0/494 | 0.0000 | 0.0000 |
| 0.10 | 1/38 | 2/494 | 0.0263 | 0.0040 |
| 0.20 | 5/38 | 4/494 | 0.1316 | 0.0081 |
| 0.30 **(post hoc)** | 9/38 | 9/494 | 0.2368 | 0.0182 |
| 0.40 | 11/38 | 11/494 | 0.2895 | 0.0223 |
| 0.50 | 13/38 | 11/494 | 0.3421 | 0.0223 |
| 0.60 | 14/38 | 16/494 | 0.3684 | 0.0324 |
| 0.70 | 20/38 | 22/494 | 0.5263 | 0.0445 |
| 0.80 | 23/38 | 29/494 | 0.6053 | 0.0587 |
| 0.90 | 27/38 | 46/494 | 0.7105 | 0.0931 |

![headb operating](runs/mod2_vis_v1/fig10_headb_threshold_curve.png)

`0.30` was selected **post hoc** on these same development folds. No threshold here is independently calibrated and none guarantees a 2%% abnormal-miss rate on new data. A ROC-AUC near 0.90 is not 90%% accuracy, not 90%% normal recall and not a safety guarantee.

---

## 7. Per-class results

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

![fold x class](runs/mod2_vis_v1/fig13_fold_class_f1.png)

---

## 8. Figures

### 1. Per-class behaviour

**Per-class F1 of the reference configuration** *(`fig01_per_class_f1.png`)*

All 14 classes over 532 out-of-fold videos. Dashed line = pooled macro-F1 (0.283); dotted line = pre-declared target floor 0.50. No class reaches the target alone.

![Per-class F1 of the reference configuration](runs/mod2_vis_v1/fig01_per_class_f1.png)

### 2. Confusion structure

**Confusion matrix - absolute counts** *(`fig02_confusion_counts.png`)*

14x14 counts. The diagonal holds the 157 correct decisions.

![Confusion matrix - absolute counts](runs/mod2_vis_v1/fig02_confusion_counts.png)

**Confusion matrix - row normalised** *(`fig03_confusion_row_normalised.png`)*

Per-class recall structure. Errors are not random: probability mass leaks toward a few neighbouring classes, producing low and fairly uniform recall across all 14 classes.

![Confusion matrix - row normalised](runs/mod2_vis_v1/fig03_confusion_row_normalised.png)

### 3. The ablation ladder

**Ablation ladder with bootstrap intervals** *(`fig04_ladder_pooled_with_ci.png`)*

All eleven evaluated variants with 2.5-97.5 percentile intervals. The reference holds the highest point estimate, but its interval overlaps every other variant's interval.

![Ablation ladder with bootstrap intervals](runs/mod2_vis_v1/fig04_ladder_pooled_with_ci.png)

**Ladder - fold-wise stability** *(`fig05_ladder_foldwise.png`)*

Per-fold macro-F1 for every variant, reference in bold. Fold-to-fold spread is comparable to between-variant spread, which is why no delta survives correction.

![Ladder - fold-wise stability](runs/mod2_vis_v1/fig05_ladder_foldwise.png)

### 4. Statistical honesty

**Paired deltas with Holm correction - the honesty figure** *(`fig06_delta_forest_holm.png`)*

Six paired bootstrap deltas. Orange intervals exclude zero before correction (nominal only). No comparison reaches the survives-Holm state. Every comparative statement in the thesis must cite this figure.

![Paired deltas with Holm correction - the honesty figure](runs/mod2_vis_v1/fig06_delta_forest_holm.png)

**Bootstrap distribution of the headline metric** *(`fig07_bootstrap_reference.png`)*

95% CI [0.2443, 0.3168]. The 0.50 target floor lies far outside the interval.

![Bootstrap distribution of the headline metric](runs/mod2_vis_v1/fig07_bootstrap_reference.png)

**Permutation null - better-than-chance test** *(`fig08_permutation_null.png`)*

Observed metric against the label-permutation null. Establishes above-chance performance only; it is not a generalisation test.

![Permutation null - better-than-chance test](runs/mod2_vis_v1/fig08_permutation_null.png)

### 5. Binary Head B

**Binary Head B - ROC and precision-recall** *(`fig09_headb_roc_pr.png`)*

ROC-AUC 0.896388, average precision 0.990043. The PR curve is inflated by the 38:494 normal-to-abnormal ratio and must not be read as accuracy.

![Binary Head B - ROC and precision-recall](runs/mod2_vis_v1/fig09_headb_roc_pr.png)

**Binary Head B threshold trade-off - priority figure** *(`fig10_headb_threshold_curve.png`)*

Normal recall versus abnormal miss rate across all thresholds, post hoc 0.30 marked. At 0.30 the head misses 9 of 494 abnormal videos but releases only 9 of 38 normal videos.

![Binary Head B threshold trade-off - priority figure](runs/mod2_vis_v1/fig10_headb_threshold_curve.png)

**Head B score distribution by true label** *(`fig11_headb_score_histogram.png`)*

Normal and abnormal scores overlap heavily; most normal videos sit inside the abnormal score range. This is the direct cause of poor normal recall.

![Head B score distribution by true label](runs/mod2_vis_v1/fig11_headb_score_histogram.png)

### 6. Diagnostics

**Mean fused probability per true class** *(`fig12_probability_profile.png`)*

Where the fused probability mass is actually assigned, which explains why classes collapse toward a small set of common neighbours.

![Mean fused probability per true class](runs/mod2_vis_v1/fig12_probability_profile.png)

**Per-fold per-class F1 heatmap** *(`fig13_fold_class_f1.png`)*

Several classes swing by more than 0.4 across folds with only 7-8 videos per class per fold, so per-class conclusions are unstable. The instability is shown, not hidden.

![Per-fold per-class F1 heatmap](runs/mod2_vis_v1/fig13_fold_class_f1.png)

**Top-20 off-diagonal confusions** *(`fig14_top_confusions.png`)*

The twenty largest true-to-predicted confusions, named explicitly.

![Top-20 off-diagonal confusions](runs/mod2_vis_v1/fig14_top_confusions.png)

### 7. Summary board

**Overview contact sheet** *(`fig15_overview_contact_sheet.png`)*

Six-panel summary board for a title slide or the viva.

![Overview contact sheet](runs/mod2_vis_v1/fig15_overview_contact_sheet.png)

---

## 9. Limitations (must travel with every quoted number)

1. All five folds had already been inspected during exploratory work; these are development figures, not an untouched test estimate.
2. Fold membership is video-ID disjoint only. Source/camera/near-duplicate separation is NOT established.
3. 38 normal videos versus 494 abnormal videos; binary normal recall is estimated from very few positive (normal) examples.
4. A consistently large train-to-heldout gap was observed across experiments. The cause is not uniquely identified (backbone, head, sampling, weak labels, small n).
5. Top-quarter pooling is a heuristic, not temporal localisation.
6. The CLIP branch is frozen zero-shot with one fixed prompt per class; prompts were not tuned.
7. SHT original-training normals were permitted for Head B only; the SHT cross-domain arm (Arm C) was NOT promoted (below its pre-declared gate).
8. The 773 provisional UCF normal candidates were never used for training; source/test separation is unresolved.

---

## 10. Sealed test statement

`metadata/Action_Regnition_splits/test_001.txt` (168 videos, 1251 clips) was scored **once** for the pinned fold-1 A2 checkpoint and independently audited: accuracy 0.202381, macro-F1 0.193714, macro precision 0.228119, macro recall 0.202381.

That figure belongs only to that checkpoint and that one protocol. It is not the performance of the configuration in this report and not of any Module 3 system. Permitted historical claim: *A2 met the pre-declared CONF-F234-v1 rule on validation.*

Forbidden, and not done here:
- re-scoring test_001
- comparing any other checkpoint on test_001
- tuning on test_001 results
- describing the A2 test figure as performance of the Swin+CLIP or Module 3 system
- substituting Anomaly_Test.txt or Testing_Normal_Videos.zip for this split

---

## 11. Module 3 handoff

```text
npz:      runs/mod2_closeout_v1/mod2_oof_predictions_v1.npz
csv:      runs/mod2_closeout_v1/mod2_oof_predictions_v1.csv
manifest: runs/mod2_closeout_v1/mod2_predictions_manifest_v1.json
```

**Join key:** video (relative path) / video_id - NOT the class folder

**Probability blocks:** {"p_*": "fused reference", "sw_*": "Swin top-quarter", "cl_*": "CLIP zero-shot"}

**Requirements the Module 1 side must satisfy before any fusion MLP is trained:**

- One row per the SAME underlying UCF video; class-folder matching is not a join.
- Detector output must be out-of-fold with respect to the same 5 folds, or the fusion MLP will train on a detector that already saw the video.
- Risk labels do not exist. Any rule-derived risk target must be named a rule-based label and must not be reported against human ground truth.
- Module 1 was never run on UCF-Crime videos; that pairing is NOT produced by Module 2 and must not be assumed.

**Versioning:** If the Swin weights, aggregation or CLIP checkpoint change, the probability distributions change even though the shape is unchanged; the downstream MLP must be retrained and re-evaluated. Keep this artifact set for rollback.

Note: the export contains **zero weapon columns**. Module 1 was never run on UCF-Crime videos; that pairing is a separate, still-open piece of work and must not be assumed.

---

## 12. Artifact hashes

### Frozen Module 2 export

| file | sha256 |
|---|---|
| `mod2_oof_predictions_v1.csv` | `c334060a5683ba92931ea1a0d29ba1d881edce79654a807ac8aef8b7be6eb2da` |
| `mod2_oof_predictions_v1.npz` | `b636141bdd368f8f8c0ad77c5ec1b6794377ea0488852e401a2f09047242093a` |
| `mod2_predictions_manifest_v1.json` | `294c2a00e267fc042b6806cd670e37b5bdd2f0f6ab32a35f9b5b47004cc8506a` |

### Report and figure artifacts

| file | sha256 |
|---|---|
| `reports/behavior_recognition_closeout_v2.json` | `f1f129b16e29ab3ad7b3fba103f29139615c6373ff71a04e0f3bea774627d5ae` |
| `reports/behavior_recognition_closeout_v2.md` | `53ba530141c859cef8da4afa4be0fa93443a47eafed1d8cc969d31be4e3b6c3b` |
| `runs/mod2_vis_v1/fig01_per_class_f1.png` | `4ef267b2b522589517eb64f48e5ba7771c4609c7706e22e9cc7cda345b8bba50` |
| `runs/mod2_vis_v1/fig02_confusion_counts.png` | `e22a7b914b84bba363f64e77f4869c33dce17476a57aa61e8ab8f20993ad9133` |
| `runs/mod2_vis_v1/fig03_confusion_row_normalised.png` | `39b9af1f528ca491712052b0a12172d7debf706a90b516ca449aa540e1d66dd0` |
| `runs/mod2_vis_v1/fig04_ladder_pooled_with_ci.png` | `3643a7c36d81f586508a8509188a8a22699163baf0ff64d47571e7404ff8811a` |
| `runs/mod2_vis_v1/fig05_ladder_foldwise.png` | `70f080571cf0cb086221eec4b871217d0824d5b4c6c05cee7b1eeb45615fa1d4` |
| `runs/mod2_vis_v1/fig06_delta_forest_holm.png` | `d1e9c23e6c3c0537e515f55b4fbf0dadc0f41da36003d62560cf0014a981619b` |
| `runs/mod2_vis_v1/fig07_bootstrap_reference.png` | `e2a255f5cdb1d16fc37ed11f3a46ca666199c66f405d4f95aa3e25234a178dd0` |
| `runs/mod2_vis_v1/fig08_permutation_null.png` | `018824ceeef388fadda51eb16c73ffde7d0e425cd5188dd754f121ce6c184665` |
| `runs/mod2_vis_v1/fig09_headb_roc_pr.png` | `221fa4e8666066d9852d929ecdd7ff0a98f6d406818955afeea2a66d9dad1b23` |
| `runs/mod2_vis_v1/fig10_headb_threshold_curve.png` | `9346b6643e7f370d89637ccc9cbdd5f530c696a0de50c9011b8ae243d7f2ee92` |
| `runs/mod2_vis_v1/fig11_headb_score_histogram.png` | `c0ed88e6efc07a48b46b9eca7cc4c63eebd5b1d2df869a83cfa495ce9e192a88` |
| `runs/mod2_vis_v1/fig12_probability_profile.png` | `9901eeaf61e4e254977f29a53bde1c8d2e5d814a4d8ffedaec3900c4a19368de` |
| `runs/mod2_vis_v1/fig13_fold_class_f1.png` | `12c4d5a5bd885dcff67a51c908389626f21aa4e2b55c9ce548340410f13700f3` |
| `runs/mod2_vis_v1/fig14_top_confusions.png` | `afc14a19a59fd8836227638be47920a33286716907c6f2bedea956752e4a7730` |
| `runs/mod2_vis_v1/fig15_overview_contact_sheet.png` | `b9799d125813561c71f20702f781ec1ac9d95521a949d14440f32308ec42a662` |

---

## 13. Reproduction

```text
MOD2-CLOSE-02b-v1  loader + integrity gates        (no writes)
MOD2-CLOSE-03-v1   ladder + bootstrap + deltas     (no writes)
MOD2-CLOSE-04-v1   fused export npz/csv/manifest   runs/mod2_closeout_v1/
MOD2-CLOSE-05c-v1  closeout json + md + sidecar    reports/
MOD2-VIS-01-v1     15 figures + vis manifest       runs/mod2_vis_v1/
MOD2-REPORT-01-v1  this report                     reports/
```

_Generated by MOD2-REPORT-01-v1. Every number above is read from the frozen closeout JSON; none is retyped. test_001 was never opened._
