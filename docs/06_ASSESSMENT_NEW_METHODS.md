# Assessment: Proposed Improvements vs. This Project's Actual Code

**Date:** 2026-11-07
**Question asked:** which of the proposed methods are applicable to our code?
**Short answer:** the papers are real, but **all three target a different task than ours**.
One idea is cheaply adaptable. Most are not applicable. And adopting any of them would
reopen Module 2 and invalidate the whole Module 3 chain.

---

## 1. The papers are genuine — verified

| Paper | Venue | Verified |
|---|---|---|
| D2MIL — *Learning from Noisy Supervision: A Denoising-Debiasing Framework for WSVAD* | CVPR 2026 | Yes [1](https://en.papernotes.org/CVPR2026/video_understanding/learning_from_noisy_supervision_a_denoising-debiasing_framework_for_weakly_super/) |
| TLMA — *Mitigating the Impact of Weakly Labeled Information for VAD* | CVPR 2026 | Yes [5](https://cvpr.thecvf.com/virtual/2026/poster/38505) |
| CDL — *Cross-Domain Learning for VAD with Limited Supervision* | ECCV 2024 | Yes [3](https://mlanthology.org/eccv/2024/jain2024eccv-crossdomain/) |

The proposal did not invent these. Credit where it is due.

---

## 2. The decisive problem: they solve a different task

**All three papers do BINARY anomaly detection, scored with frame-level AUC.**

- D2MIL: "WS-VAD aims to locate frame-level anomalies using only video-level **binary**
  labels (normal/abnormal)". Primary metric: frame-level AUC. [1](https://en.papernotes.org/CVPR2026/video_understanding/learning_from_noisy_supervision_a_denoising-debiasing_framework_for_weakly_super/)
- TLMA: same binary formulation, frame-level localisation. [5](https://cvpr.thecvf.com/virtual/2026/poster/38505)
- CDL: binary, cross-domain AUC / AP. [3](https://mlanthology.org/eccv/2024/jain2024eccv-crossdomain/)

**Our Head A is 14-class classification, scored with video-level macro-F1.**

These are not interchangeable. Binary AUC asks "is this frame abnormal?".
14-class macro-F1 asks "which of 14 crime types is this video?". Denoising helps the
first question. It does not create the between-class information needed for the second.

### The actual reported gains

D2MIL on UCF-Crime, frame-level AUC:

| Baseline | Gain |
|---|---|
| Sultani et al. | +1.90 |
| RTFM | +1.16 |
| TEVAD | +0.22 |
| MGFN | +0.40 |
| UR-DMU | +1.61 |

Range: **+0.22 to +1.90 AUC points**. [1](https://en.papernotes.org/CVPR2026/video_understanding/learning_from_noisy_supervision_a_denoising-debiasing_framework_for_weakly_super/)

The proposal promised **"+2–5 points"** on our macro-F1. **No paper here supports that.**
It is an extrapolation across a task change, presented as if it were a measured result.

### And the cheap part is the useful part

D2MIL's own ablation:

| Baseline | Denoise only | VLM debiasing adds |
|---|---|---|
| Sultani | +1.43 | +0.47 |
| RTFM | +0.82 | +0.34 |
| UR-DMU | +1.34 | +0.37 |

Most of the benefit comes from simple loss-based dropping. The frozen-VLM stage — the
expensive, novel part — adds only about +0.4. [1](https://en.papernotes.org/CVPR2026/video_understanding/learning_from_noisy_supervision_a_denoising-debiasing_framework_for_weakly_super/)

So if we adapt anything, it should be the cheap denoising idea, and we should say
plainly that it is **our adaptation**, not D2MIL.

---

## 3. Corrections to the proposal's claims about our code

### 3.1 "Train F1 0.99 vs heldout 0.23 — this is your baseline"

Not quite. Those numbers belong to **Cell54**, an exploratory BiGRU arm
(train-grid in-sample 0.993466, heldout temporal 0.225659). That arm was **not promoted**.

Our frozen reference variant is different: `0.5*swin_top_quarter + 0.5*clip_only`,
pooled OOF macro-F1 **0.282549**. The proposal attaches a failed arm's overfitting gap
to the frozen baseline. The gap is real, but it is not the reference's gap.

### 3.2 "You are using video-level labels as clip-level labels"

Probably not for the reference variant. The reference already uses **top-quarter
pooling** — that *is* a MIL-style aggregation, not naive per-clip labelling. Some
exploratory arms may have differed, but the frozen one does not do what is claimed.

This matters, because the proposal's main diagnosis rests on it.

### 3.3 "Add top-k pooling (Priority 2)"

**Already present.** Top-quarter pooling is top-k. And explicit sparse-bag MIL was
already tried:

| Variant | Pooled macro-F1 |
|---|---|
| Frozen top-quarter + CLIP | **0.282549** |
| Sparse bag MIL + CLIP (Cell50/51) | 0.267463 |

MIL was tried and scored **worse**. The proposal acknowledges this, then suggests trying
it again with denoising. That is a reasonable hypothesis, but it is a hypothesis, not
an expected gain.

### 3.4 "The 0.50–0.70 target"

The proposal's own ceiling estimate is 32–35%. Even if that were achieved, **the target
is still not met**. And 32–35% is itself a projection with no measurement behind it.

---

## 4. Item-by-item applicability

| Proposed item | Applicable to our code? | Why |
|---|---|---|
| **Loss-based denoising (drop high-loss instances)** | **Partly — as an adaptation** | The idea transfers, but D2MIL filters *normal/abnormal snippet pairs* in a *hinge contrastive* loss. Our Head A uses 14-class softmax cross-entropy. There are no such pairs. We would have to design a new per-clip weighting scheme and call it ours. |
| **VLM debiasing stage** | Not worth it | Adds only ~+0.4 AUC in the paper, needs a frozen VLM and frame access. High cost, small measured benefit. |
| **TLMA triplet loss** | **No** | Its motion-aware module uses Sobel edge differences on raw frames / VideoMAEv2 tokens. We use cached clip features. Not implementable without fresh decode, and the frozen `grid16` cache must not be rebuilt. |
| **Top-k pooling MIL** | **Already done** | Top-quarter pooling is in the reference. Explicit sparse-bag MIL scored worse (0.267 vs 0.283). |
| **Spatial augmentation (flip/rotate/zoom)** | Only with a new cache | Requires fresh video decode. Our features are cached. A new cache is allowed as a new version but costs significant GPU time, and the frozen one must stay untouched. |
| **CDL external unlabeled data** | **No** | Needs HACS-scale external video (~11,000), two backbones (CLIP + I3D), and ~40 iterative refinement steps. Also binary, and cross-domain — not our setting. [4](https://en.papernotes.org/ECCV2024/llm_pretraining/cross-domain_learning_for_video_anomaly_detection_with_limited_supervision/) |
| **The "19.6% improvement" figure** | Not transferable | That is **cross-domain binary AUC**, XD-Violence → UCF-Crime, against unsupervised baselines. It is not a 14-class macro-F1 gain. [3](https://mlanthology.org/eccv/2024/jain2024eccv-crossdomain/) |
| **Official UCF temporal annotations** | **No — correctly excluded** | They exist only for the test split. Using them would be leakage. The proposal is right to reject this. |
| **`didpurwanto/ucf_crime_annotation`** | No | Unofficial, unknown coverage, unverifiable quality. Cannot be used as ground truth. |
| **FS-UCF-Crime** | Not available | Reported as unreleased. Not actionable. |
| **Pseudo-temporal self-labels** | Not recommended | Circular: a 28%-F1 model generates the labels it then trains on. The proposal itself notes performance can drop. High risk of reinforcing the existing errors. |

**Score: 1 partly applicable, 1 already done, 8 not applicable or not advisable.**

---

## 5. The hidden cost nobody mentioned

This is the most important practical point.

**Module 2 is closed and hash-pinned. Module 3 is built on top of that frozen export.**

The dependency chain is:

```
M2 frozen export (mod2_oof_predictions_v1.csv)
   └── M3 paired features (hash 99de247bf71d146e / c5f96770479b1bfd)
         └── M3 pre-registration + rule-based labels
               └── M3 fit (B0 0.482321, W1 0.500289)
                     └── M3 audit (bootstrap, McNemar, controls)
                           └── M3 closeout
```

If Module 2 is retrained, **every layer below it becomes invalid**. We would need to redo:

1. New M2 training (5 folds, GPU)
2. New M2 OOF export + closeout
3. New paired feature table (new version)
4. New pre-registration
5. New fit
6. New audit with bootstrap and controls
7. New closeout

That is roughly **7 new cells and a full GPU training cycle**, to chase a gain that the
source papers do not demonstrate for our task, and that would still leave the target unmet.

Nothing may be overwritten, so all of it goes into new versioned directories alongside
the existing closed ones.

---

## 6. A methodological problem with the suggested plan

The proposal says: *"Step 1: test on Fold-1 only. Step 2: if fold-1 shows a gain, add top-k."*

That is **sequential selection on data we have already inspected many times**. Fold 1 in
particular has been examined repeatedly across this project. Choosing what to try next
based on fold-1 results, then reporting the outcome, produces another **nominal** result
unless it is pre-registered.

Our standing rule requires: declared recipe, inner-CV selection only, a single outer
scoring pass, one primary metric, reported whatever the outcome. The suggested
"try it and see" loop violates that.

If we do this at all, the recipe must be frozen **before** the first run, exactly as we
did for Module 3.

---

## 7. What I recommend

### Primary recommendation: do not reopen Module 2 for this

Reasons:

1. The papers measure a different task. Their gains do not transfer as claimed.
2. The one cheap idea is an adaptation we would have to design and validate ourselves,
   with unknown benefit.
3. Even the proposal's optimistic ceiling (32–35%) misses the 50–70% target.
4. It invalidates the entire verified Module 3 chain.
5. The binding constraint is **38 independent videos per class**. No loss function
   creates new scenes. The proposal agrees with this in its own section 6.

The supervisor report already frames the work honestly. Adding an unvalidated method
chase would weaken it, not strengthen it.

### If you and the supervisor still want to try

Then do it properly, and do the cheap part only:

- **Scope:** loss-based instance weighting for 14-class Head A, described as *our
  adaptation of the denoising idea*, not as D2MIL.
- **No VLM stage, no TLMA, no CDL, no pseudo-labels, no new cache.**
- **Pre-register first:** one drop-rate schedule fixed in advance, all 5 folds, one
  outer pass, primary metric pooled OOF macro-F1, report whatever happens.
- **New version everywhere.** M2 stays frozen; the new arm lives beside it.
- **Accept in advance** that a null result is a publishable outcome and will be written
  up as such.

Expected outcome, stated honestly: **unknown**. Not +2–5 points.

### A genuinely useful alternative

If the goal is a stronger thesis rather than a higher number, the cheapest real
improvement is **multi-seed replication of the existing Module 3 ablation**. We already
know the weapon delta is +0.018 with a CI spanning zero, from a single seed. Running the
same frozen recipe with 5 seeds would tell us whether that interval is stable. That is
CPU-only, takes minutes, needs no new data, and directly strengthens the finding we
already have.

---

## 8. One thing the proposal got exactly right

Its section 6 is the most valuable part:

> MIL's published 85–88% AUC is **binary** anomaly detection. For 14-class classification,
> MIL typically stalls around 25–35% F1, because fine-grained distinction between 14
> classes needs independent scenes.

This matches our measured 0.2825 independently. It is a good citation to include in the
thesis discussion, because it shows our result is **consistent with the literature**,
not a failure of implementation.

That single insight is worth more to the thesis than any of the proposed code changes.

---

## 9. Summary table

| Question | Answer |
|---|---|
| Are the papers real? | Yes, all three verified |
| Do they solve our task? | No — binary AUC, not 14-class macro-F1 |
| Is the promised +2–5 points supported? | No |
| Is top-k MIL new for us? | No, already in the reference; sparse-bag variant scored worse |
| Is TLMA implementable on cached features? | No, needs raw-frame motion |
| Is CDL feasible here? | No, needs external corpus + 2 backbones + 40 steps |
| Can we use official temporal annotations? | No, test-only, would be leakage |
| What is cheaply adaptable? | Loss-based instance weighting, as our own adaptation |
| What would it cost? | Reopens M2, invalidates all of M3, ~7 new cells + GPU cycle |
| Would it reach the target? | No, even the optimistic ceiling misses it |
| My recommendation | Do not reopen. Consider multi-seed replication of M3 instead |

---

*All paper claims above were checked against the published sources. All project numbers
come from our own verified lab outputs.*
