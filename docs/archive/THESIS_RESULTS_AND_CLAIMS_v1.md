# Thesis Results & Claim Boundaries — Modules 1–3

**Prepared:** 2026-11-07 · from lab-confirmed outputs only · no new experiments
**Status:** Module 2 CLOSED · Module 3 current scope CLOSED · sealed test untouched

> This is a writing aid. Every number below was produced by a cell that ran on the
> lab and was pasted back. Nothing here is estimated, projected or simulated.

---

## 1. Project status

| Module | What it is | Status |
|---|---|---|
| M1 | Weapon detector, 7 classes (YOLO11m) | Trained; applied to 532 UCF dev videos |
| M2 | Behaviour recognition, 14 classes (Video Swin) | **CLOSED**, frozen, hash-pinned |
| M3 | Risk fusion | Paired features + pre-registered ablation **CLOSED** |

Development set: **532 videos**, 38 per class × 14 classes.
Sealed test `test_001.txt` (168 videos) was **never opened** by any Module 3 cell.

---

## 2. Module 2 — authoritative behaviour results

| Metric | Value |
|---|---|
| Pooled OOF macro-F1 (14 classes) | **0.282549** |
| 95% CI | [0.2443, 0.3168] |
| Accuracy | 0.295113 (157/532) |
| Fold-mean macro-F1 (different estimand) | 0.266176 |
| Target 0.50–0.70 | **NOT MET** |
| Holm correction, 6 comparisons | **0 of 6 survive** |

Binary Head B: ROC-AUC 0.896388, AP 0.990043 — completeness only, **not a headline**,
and not a multiclass claim.

Sealed A2 (historical, scored once): accuracy 0.202381, macro-F1 0.193714.
Never re-scored, never used for selection.

**Do not mix** pooled macro-F1 with fold-mean macro-F1 — they are different estimands.

---

## 3. Module 1 — weapon channel on UCF (domain-transfer finding)

The frozen detector (`runs/full`, md5-12 `e8c1459f78b5`, 39,576 KB) was applied to all
532 dev videos: 64 uniform frames, batch 16, imgsz 640. Export succeeded technically
(532/532, self-audit PASS) but the features are not usable as a risk signal.

### Implausible prevalence

| Weapon | Flagged | Rate |
|---|---|---|
| Gun | 502/532 | 94.4% |
| Pistol | 396/532 | 74.4% |
| Sword | 264/532 | 49.6% |
| Knife | 202/532 | 38.0% |
| Sickle | 162/532 | 30.5% |
| Axe | 80/532 | 15.0% |
| Traditional Cleaver | 54/532 | 10.2% |

- Aggregate any-weapon flag: **532/532 = 100%** (constant → zero information)
- All **38 normal videos** flagged
- Mean 3.12 weapon classes per video; detections in 72.9% of sampled frames

### Near-chance semantic alignment

| Measure | Value | Note |
|---|---|---|
| Max-weapon-conf AUC vs behaviour `y_binary` | 0.5622 | 95% CI ≈ [0.471, 0.653], includes chance |
| Gun AUC, plausible vs implausible classes | 0.5656 | near chance |
| Pistol AUC vs `y_binary` | 0.6594 | above chance, but a **proxy** only |

Gun fires as strongly on Fighting (0.636) and Arson (0.620) as on Shooting (0.612)
and Robbery (0.583). Pistol's strongest class is Stealing (0.449) — semantically
incoherent.

**Interpretation:** consistent with a **domain-transfer failure** — a detector trained
on weapon product photographs does not transfer to CCTV/UCF frames. This is a
legitimate reportable finding, not a hidden failure.

**Caveats:** only 38 normal videos; 8 comparisons inspected without multiplicity
correction; `y_binary` is a behaviour label, not a risk label.

---

## 4. Module 3 — pre-registered fusion ablation

### Target

**Rule-based labels**: LOW / MEDIUM / HIGH, derived deterministically from the 14
behaviour classes by an a-priori taxonomy frozen before any fitting.

| Tier | Classes | Videos |
|---|---|---|
| HIGH | Abuse, Arson, Assault, Explosion, RoadAccidents, Robbery, Shooting | 266 (50.0%) |
| MEDIUM | Arrest, Burglary, Fighting, Stealing, Vandalism | 190 (35.7%) |
| LOW | Normal_Videos_event, Shoplifting | 76 (14.3%) |

> **Critical confound.** `tier = f(class_name)` is deterministic. A 3-tier model is a
> **coarsening** of the 14-class behaviour problem, not an independent risk
> assessment. Its macro-F1 is mechanically higher and **must never be compared**
> with Module 2's 0.282549.

### Recipe (frozen before fitting)

MLP 32→16, ReLU, dropout 0.2, AdamW lr 1e-3, wd 1e-4, batch 16, seed 42, max 200
epochs, early stopping on inner-validation macro-F1 (patience 20). 5 frozen M2 folds,
**one** outer scoring pass. Inner split selects the epoch only. No sweeps.

Leakage guard: `class_name`, `class_idx`, `y_binary`, `fold` never enter the model.

### Primary result

| Arm | Inputs | Pooled OOF macro-F1 |
|---|---|---|
| **B0** (primary) | behaviour_fused[14] | **0.482321** |
| **W1** (weapon ablation) | behaviour_fused[14] + weapon_conf[7] | **0.500289** |
| delta (W1 − B0) | | **+0.017968** |

Accuracy (not macro-F1): B0 0.484962, W1 0.509398.

### Uncertainty — why the gain is not robust

| Check | Result |
|---|---|
| Paired bootstrap 95% CI (10,000 resamples) | **[−0.023398, +0.059039]** — includes 0 |
| Bootstrap P(delta > 0) | 0.8046 |
| Sign test across folds | **p = 1.0000** (W1 wins 3/5) |
| McNemar exact, per-video correctness | **p = 0.3351** |
| Mean of per-fold delta | **+0.001721** |
| Std of per-fold delta | 0.063310 |

Per-fold deltas: −0.0068, +0.0173, **+0.0812**, **−0.0948**, +0.0117.
One fold's gain is nearly cancelled by another's loss.

### Post-hoc negative controls

Identical recipe, identical seeds, weapon block replaced:

| Control | Pooled macro-F1 | delta vs B0 |
|---|---|---|
| `W1perm` — weapon rows permuted | 0.463302 | **−0.019019** |
| `W1rand` — 7-D Gaussian noise | 0.436668 | **−0.045654** |

Both controls stayed **below** the real weapon delta. So the positive point estimate
was **not** reproduced by destroying the video↔weapon pairing or by pure noise.

**Balanced conclusion:** there is a small positive point estimate that noise controls
did not reproduce — but the confidence interval spans zero, the fold pattern is
unstable, and neither significance check supports a benefit. The result is
**NOT ROBUST**. Neither "weapon works" nor "weapon carries zero signal" is warranted.

Controls are post-hoc, single-seed, and were not used to re-select any model.

---

## 5. Claim boundaries

### You can write

- A behaviour-primary multimodal fusion pipeline was designed, pre-registered,
  implemented and audited on 532 development videos.
- Module 1 and Module 2 outputs were paired one-to-one on video basename with a
  versioned feature contract and hash-verified self-audits.
- The 25-D vs 13-D feature-dimension conflict was resolved explicitly: the 15th
  behaviour slot was dropped (M2 has exactly 14 classes); no class was invented.
- The applied weapon detector exhibits implausible prevalence and near-chance
  semantic alignment on UCF, indicating a domain-transfer limitation.
- A pre-registered weapon ablation produced a small positive pooled point estimate
  that was **not robust** under bootstrap, fold-stability and McNemar checks.
- Post-hoc noise controls did not reproduce the point estimate, but this is
  single-seed and does not establish significance.

### You must not write

- That the system measures real-world risk.
- That the weapon channel robustly improves risk prediction.
- Any comparison between the 3-tier macro-F1 (0.4823 / 0.5003) and the 14-class
  macro-F1 (0.282549).
- That rule-based tiers are ground-truth risk labels.
- "OOF weapon features" — one frozen detector was used, so the correct term is
  **out-of-fold-aligned applied detector scores**.
- Any safety, deployability, zero-overfit, ≤2%-miss or guaranteed-accuracy claim.
- Any new result derived from the sealed test.

---

## 6. Suggested contribution framing

The defensible contribution is **methodological and diagnostic**, not a performance
claim:

1. A reproducible, hash-pinned pipeline for pairing a frozen detector with a frozen
   behaviour model under an explicit feature contract.
2. A pre-registered evaluation protocol with leakage guards, a single outer scoring
   pass, and a declared primary estimand.
3. An honest quantification of **cross-domain detector transfer failure** on
   surveillance video.
4. A demonstration that an apparent fusion gain can be **non-robust**, established
   with paired bootstrap, fold-stability, McNemar and post-hoc noise controls.

This is a stronger and more defensible thesis than an unsupported accuracy claim.

---

## 7. Limitations to state explicitly

- No human risk labels exist; the target is rule-based and deterministic in the
  behaviour class.
- Only 38 normal videos; proportions on that subset are unstable.
- M1-training-image ↔ UCF source-video disjointness is **UNVERIFIED**.
- Single seed per arm; bootstrap resamples videos with predictions fixed, so it does
  not capture training/seed variability.
- Development set of 532 videos has been inspected repeatedly; results are nominal.
- Weapon calibration was isotonic on the weapon-dataset validation split; applying it
  to CCTV frames is out of domain.

---

## 8. Future work (each needs a new approved protocol)

1. Human LOW/MEDIUM/HIGH risk annotation on source-separated heldout video.
2. A CCTV-domain weapon detector, or weapon training data from surveillance footage.
3. Multi-seed replication of the ablation to separate signal from fitting noise.
4. Temporal fusion using `.npz` / `swin_clip_logits` under a separate sequence
   contract (no `.npy` clip features exist).
5. A balanced, independently labelled test set — currently impossible: nine classes
   have exactly 50 raw videos (38 dev + 12 sealed), leaving zero surplus.

---

## 9. Artifact inventory (lab paths)

Root: `D:\mou-129\thesis_project`

| Path | Contents |
|---|---|
| `weapon_detection\runs\wexp_ucf532_applied_v1\` | Applied weapon CSV + NPZ + manifest |
| `behavior_recognition\runs\mod2_closeout_v1\` | Frozen M2 export (do not regenerate) |
| `risk_assessment\runs\m3_paired_features_v1\` | Paired table, contract, audit, addendum |
| `risk_assessment\runs\m3_plan_v1\` | Execution plan, draft pre-reg, readiness |
| `risk_assessment\runs\m3_prereg_v1\` | Frozen pre-reg, rule-based labels, delegation |
| `risk_assessment\runs\m3_fit_prereg_v1\` | OOF predictions, results, manifest |
| `risk_assessment\runs\m3_fit_audit_v1\` | Uncertainty, negative controls, audit report |
| `risk_assessment\runs\m3_closeout_v1\` | Final summary, report, manifest |
| `risk_assessment\reports\M3_SUPERVISOR_BRIEFING_v1.md` | Supervisor briefing |

### Verified hashes (sha256, first 16)

| Artifact | Hash |
|---|---|
| Paired features CSV | `99de247bf71d146e` |
| Paired features NPZ | `c5f96770479b1bfd` |
| Feature contract | `528b0976d5f617bb` |
| Fit OOF predictions | `ecff75a80ed0048c` |
| Fit results JSON | `745e497ddb4bf66c` |

The closeout recomputed B0/W1 macro-F1 from the OOF CSV and both control scores from
the control OOF CSV, reproducing the fit and audit JSON exactly.

---

## 10. Corrections issued during this work

Recorded so the thesis does not inherit an earlier mistake:

1. **Wildcard import bug** (`WEXP-GPU-01-v1`): `from common import *` clobbered path
   variables; fixed by isolated `importlib` load in `01b`. No lab data was affected.
2. **Flag-constancy wording**: per-class weapon flags are **not** constant (0/7);
   the *aggregate* any-weapon flag is. Exclusion from modelling stands, but on
   grounds of implausible prevalence and failed semantic alignment.
3. **"4/4 hashes match" overstatement**: only CSV/NPZ were hash-verified against the
   contract at that step; contract/audit were loaded and recorded.
4. **"weapon channel IMPROVED" retracted**: the fit cell used a `delta > 0.005`
   cutoff that was never pre-registered. Corrected in the audit and closeout.

---

*No metric in this document was estimated, simulated or projected. All values trace
to a lab run whose output was pasted back and verified.*
