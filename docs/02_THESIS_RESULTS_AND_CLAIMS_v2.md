# Thesis Results & Claim Boundaries — Modules 1–3

**Prepared:** 2026-11-07 · **Version 2** (supersedes v1 of the same date)
**Status:** Module 2 CLOSED · Module 3 CLOSED · replication COMPLETE · analytic baseline
COMPLETE · UCA feasibility REJECTED · sealed test untouched
**Phase:** **experimental work finished — this document is now for writing only**

> This is a writing aid. Every number below was produced by a cell that ran on the
> lab and was pasted back, or by direct measurement of a public annotation file whose
> SHA-256 is recorded. Nothing here is estimated, projected or simulated.
>
> **New in v2 — three additions, all of which close off further modelling:**
> - **§5** five-seed replication: the single-seed weapon gain **did not replicate**.
> - **§6** a **0-parameter analytic rule beat every trained model** — the fusion head
>   was never the bottleneck, so the proposed M3-TAN head was **not built**.
> - **§7** public **UCA temporal annotations were measured and rejected** as a way to
>   clean the weak labels. **Module 2 was not reopened.**
>
> v1 is kept unchanged as a record. Its §8 item 3 ("multi-seed replication") is now
> **done**, and two earlier statements are **withdrawn** — see §13.

---

## 1. Project status

| Module | What it is | Status |
|---|---|---|
| M1 | Weapon detector, 7 classes (YOLO11m) | Trained; applied to 532 UCF dev videos |
| M2 | Behaviour recognition, 14 classes (Video Swin) | **CLOSED**, frozen, hash-pinned |
| M3 | Risk fusion | Paired features + pre-registered ablation **CLOSED**; 5-seed replication and 0-parameter baseline **COMPLETE** |

**Experimental phase: COMPLETE.** Three independent lines of investigation converged:
a larger fusion head has no headroom (§6), the weapon channel gives no reliable gain
(§5), and public temporal annotations cannot clean the labels well enough (§7).
**No further cell needs to be run.** The next action is writing.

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

## 5. Module 3 — five-seed replication (COMPLETE)

`M3-SEEDREP-PREREG-01-v1` → `M3-SEEDREP-FIT-01-v1`. Both **RAN, SUCCESS**.
Seeds **42–46** declared before running. **100 CPU fits, 256.9 s.** Anchor check on
seed 42 **PASSED**, reproducing the original single-seed result exactly.

| Seed | B0 | W1 | delta (W1 − B0) | perm control | noise control |
|---|---|---|---|---|---|
| 42 | 0.482321 | 0.500289 | **+0.017968** | −0.019019 | −0.045654 |
| 43 | 0.499892 | 0.496714 | −0.003178 | −0.003889 | −0.009321 |
| 44 | 0.474747 | 0.457902 | −0.016845 | −0.007565 | −0.013472 |
| 45 | 0.485903 | 0.493640 | +0.007737 | +0.005886 | −0.064669 |
| 46 | 0.500061 | 0.484284 | −0.015777 | −0.023083 | −0.038512 |
| **mean** | **0.488585** | **0.486566** | **−0.002019** | **−0.009534** | **−0.034326** |

| Quantity | Value |
|---|---|
| SD across seeds (ddof=1) | **0.015042** |
| SD (ddof=0) | 0.013454 |
| Seeds with a positive delta | **2 of 5** |
| Sign stable across seeds | **False** |
| Standard error (descriptive only) | 0.006727 |
| Rank of the original seed 42 | **1st of 5 — the MAXIMUM** |

**The single-seed gain did not replicate.** Both the mean delta and the seed-42 delta
fall inside the original bootstrap CI [−0.023398, +0.059039], so the replication is
consistent with the original audit rather than contradicting it.

**Correct claim:** *no reliable weapon-enabled improvement.*
**Never claim** the weapon channel carries zero information — the real-weapon mean
(−0.002019) sits **above** both control means (−0.009534, −0.034326), i.e. real weapon
scores were *less harmful* than destroying or randomising them.

Do **not** add more seeds. Five were declared in advance and all five were reported;
extending the set after seeing results would not be pre-registered.

---

## 6. Module 3 — a 0-parameter rule beat every trained model (COMPLETE)

`M3-TAN-DIAG-01-v1`. **RAN, SUCCESS, 0.02 s, CPU, 0 parameters fitted, 0 training runs.**
This is the decisive Module 3 result and the strongest single diagnostic in the thesis.

### What was computed

Because the taxonomy is a fixed a-priori coarsening, a tier score needs **no learning**.
Two rules were declared in the cell **before** scoring:

- **RULE 1 — declared PRIMARY:** sum the 14 behaviour probabilities within each tier,
  take the argmax tier.
- **RULE 2 — declared SECONDARY:** take the argmax behaviour class, use its tier.

Both have **zero fitted parameters**, no randomness, and **zero seed variance**.

### Result

| Method | Params | Pooled OOF macro-F1 | Accuracy |
|---|---|---|---|
| **RULE 1** (primary) | **0** | **0.495637** | 0.543233 (289/532) |
| **RULE 2** (secondary) | **0** | **0.507525** | 0.541353 |
| B0 trained, seed 42 | 1,059 | 0.482321 | — |
| W1 trained, seed 42 | 1,283 | 0.500289 | — |
| B0 five-seed mean | 1,059 | 0.488585 | — |
| W1 five-seed mean | 1,283 | 0.486566 | — |

**RULE 1** beats B0 3/5 and W1 3/5. **RULE 2 beats B0 5/5 and W1 5/5 → all ten trained
runs.** Best trained score anywhere = 0.500289; RULE 2 leads by **+0.007236**.
Scaled by the seed SD 0.015042: RULE 2 − B0 mean **+0.018940 (+1.26 SD)**;
RULE 2 − W1 mean **+0.020959 (+1.39 SD)**.
Agreement: R1↔R2 473/532; R1↔B0 299/532 (56.2%); R1↔W1 302/532 (56.8%).
Cell verdict **`COMPARABLE_TO_TRAINED_HEAD`**.

### Per-fold

| Fold | R1 | R2 | B0 | W1 |
|---|---|---|---|---|
| 1 | 0.495990 | 0.493557 | 0.450599 | 0.443846 |
| 2 | 0.419166 | 0.453318 | 0.425730 | 0.443009 |
| 3 | 0.560263 | 0.536737 | 0.550251 | 0.631430 |
| 4 | 0.492618 | 0.512698 | 0.486070 | 0.391319 |
| 5 | 0.481838 | 0.516737 | 0.460337 | 0.471989 |

### RULE 1 confusion (rows = true LOW/MEDIUM/HIGH)

```
[ 26, 12,  38]
[  8, 76, 106]
[ 15, 64, 187]
```

Per-tier P/R/F1: LOW .5306/.3421/.4160 (n=76); MEDIUM .5000/.4000/.4444 (n=190);
HIGH .5650/.7030/.6265 (n=266). **38/76 = 50% of LOW videos are called HIGH.**

### Structural bias — hypothesis, NOT tested

HIGH sums **7** columns, MEDIUM **5**, LOW **2**. Under a uniform behaviour distribution
the sums give HIGH .500 / MEDIUM .357 / LOW .143 **before any evidence**, which plausibly
explains the low LOW recall. A **mean-normalised** variant (divide by tier size) was noted
but **not pre-declared** → on these 532 it is **exploratory only, never confirmatory**.

### What to write

> A parameter-free baseline derived from the declared taxonomy matched or exceeded every
> trained fusion variant, including the best of ten individual runs. This establishes
> that the fusion head was not the limiting component and that the ceiling is set by the
> quality of the upstream behaviour scores.

This also sharpens the negative weapon finding: the +0.018 "gain" was a difference between
two models **each worse than a free rule**.

### Boundaries

- **NOT risk performance.** Deterministic coarsening of the same 14 classes.
  **Never compare with 0.282549.**
- **RULE 2 stays SECONDARY.** It scored best; promoting it to "our method" after seeing
  results is post-hoc selection.
- Does not mean the system works.

### Consequence — M3-TAN was NOT built

An externally proposed 944-parameter taxonomy-aware attention head was audited and
**recommended against**: a 0-parameter rule already beats every trained variant, so added
capacity has no headroom. Defects found: **944 params, not 928**; a Stage-F scale mismatch
(`log_z` std ≈0.75 vs `attn_logit` std ≈0.33, output collapses to sum-argmax); the claim
"never worse than linear in the limit" is false (true only at initialisation).
Its **novelty claim is unsupported** — label-embedding-as-query attention over a taxonomy
is established prior work (Peng et al. 2019, arXiv:1906.04898; HJCL 2024; LSAN 2019;
HiMatch 2021; Set Transformer 2019 is the correct ancestor to cite). If ever described,
write "a taxonomy-aware attention head **adapted to** multimodal rule-based tier fusion",
never "novel" or "unpublished".

---

## 7. UCA temporal annotation — feasibility study, REJECTED (no training)

**No lab run. No GPU. No training. Module 2 was NOT reopened.**

### Correction of record

The earlier statement **"UCF-Crime training videos have no temporal annotation"** is
**WITHDRAWN**. It holds only for the **official** file, which is test-split only.
**UCA (UCF-Crime Annotation, CVPR 2024; Yuan et al., arXiv:2309.13925)** manually
re-annotated **1,854 of 1,900** videos **including training**, at **0.1 s** precision.
Coverage per abnormal class is 96–100%; training normals 764/800.

Official repo `Xuange923/Surveillance-Video-Understanding`, folder `UCF Annotation/json/`.
**Only `UCFCrime_Train.json` was downloaded; `UCFCrime_Test.json` was NEVER downloaded.**
**FS-UCF-Crime** (interval-level training labels) is real but **still unreleased** —
Zenodo 21336651 is a placeholder.

### What the file contains — measured

| Property | Value |
|---|---|
| Bytes | 3,091,246 |
| SHA-256 | `0df6a6e5e1e1b17b87e229edb865c9dea3e23505fd29256a894660687ff4eba2` |
| Videos | 1,165 (576 abnormal / 589 normal) |
| Intervals | 15,677; mean 13.5/video, median 6, max 1,179 |
| Interval length | mean 16.92 s, median 10.90 s; 0 non-positive |
| Keys | bare basenames, **no `.mp4` suffix** |
| Overlap | 316/576 abnormal videos, mean 1.21x (all: 606/1,165, 1.24x) |
| **Union coverage, abnormal timeline** | **77.2%** (normal 75.0%) |

**UCA is dense captioning, not anomaly localisation.** Annotators described *all* events,
so intervals cover most of the video. Any consumer **must take a union** of intervals.

### Three routes measured (keyword lists CRUDE, declared as such)

| Route | Idea | Result |
|---|---|---|
| **A** | Any interval → crime | timeline still 77.2% → noise removed only **22.8%** |
| **B** | Only clearly innocuous → NOT-crime | removes **8.1%**; **62.0% ambiguous** |
| **C** | Only intervals naming the class | timeline → **33.5%**, matches only **313/576 (54.3%)** |

Route B's ambiguous 62.0% must be **ignored in the loss, never labelled normal**.
Route C leaves **263 videos with no positive label at all**.

Route C match rate: Arson 100%, Arrest 95%, Robbery 82%, Assault 76%, Fighting 59%,
Shoplifting 57%, Burglary 55%, Abuse 53%, RoadAccidents 44%, Shooting 42%, Vandalism 30%,
Explosion 29%, **Stealing 5% (3/66)**.

> **Do not quote 18.2% as noise reduction.** That is Route C averaged over *all* abnormal
> videos with unmatched scored as zero — it mixes "correctly narrowed" with "no label
> produced". The honest pair is **54.3% coverage** and **33.5% timeline on that part**.

### Why intent-defined classes fail — structural

`Stealing002_x264` captions: *"the man in green ... squatted down and put his hand over the
tire"*, *"the man in black ... touched the trunk lid"*. Nobody wrote "steal".
**The class name encodes an intention; the caption encodes a visible motion.** Stealing,
Shoplifting and Burglary are intent-defined; Fighting and Explosion are motion-defined and
match far better. Better keywords cannot fix this.

### Side finding — independent evidence of source-label noise

Of **31** videos labelled `Shooting`, **8** have no caption mentioning any weapon (broad
list including the bare word "gun"). `Shooting002_x264` is described as *"Three men hugging
each other"* and *"Five people fighting with each other"*. The dataset calls it Shooting;
human annotators describe a fight. **A narrower list gave 18/31 — WITHDRAWN; use 8/31.**

This is evidence from **outside our pipeline** that some UCF-Crime labels are wrong, and
helps explain the low per-class F1 for Shooting (0.11) and Assault (0.08).

### Decision

**Do not retrain M2 on UCA intervals.** (1) The simple route removes only 22.8%;
(2) the better route covers 54.3%, so 263 videos would be dropped or special-cased,
breaking the paired comparison; (3) a sentence→class mapper adds **new, unmeasured** label
noise; (4) temporal labels add **no new independent scenes** — 38 videos/class stays binding.

### Boundaries

**No number in §7 is a performance metric.** All are properties of an annotation file and
must **never** be compared with 0.282549. No sealed test data was read; `test_001` untouched.
No frozen artifact modified.

---

## 8. Claim boundaries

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
- Post-hoc noise controls did not reproduce the point estimate.
- A **five-seed replication** showed the gain does not replicate: mean delta −0.002019,
  positive in 2/5 seeds, and the original seed was the **maximum** of the five.
- A **parameter-free rule** matched or exceeded every trained fusion variant (0.495637 /
  0.507525 vs best trained 0.500289), establishing that the fusion head was not the
  limiting component.
- A **measured feasibility study** of public temporal annotation quantified how little
  weak-label noise it removes (22.8% naive; 54.3% coverage for the better route), and
  identified **intent-vs-motion** as the reason some classes cannot be labelled from captions.
- **Independent evidence of source-dataset label noise**: 8/31 `Shooting` videos have no
  weapon mention in any human caption.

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
- Head-B AP 0.990 as a headline.
- That **RULE 2 is "our method"** — declared secondary; promoting it after seeing results
  is post-hoc selection.
- That the mean-normalised tier rule was pre-registered — it was **not**; exploratory only.
- That the analytic-rule scores are risk performance, or any comparison with 0.282549.
- That **M3-TAN is novel or unpublished** — the mechanism is established prior work.
- That UCA temporal annotation was adopted, or that Module 2 was reopened. Neither happened.
- That UCA proves the weapon or behaviour channel carries no information.

---

## 9. Suggested contribution framing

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
5. A **single-seed risk demonstration**: across five pre-declared seeds the gain vanished
   (mean −0.002019) and the original seed proved to be the **maximum** of the five. This is
   a concrete, reproducible warning about single-seed ablations on small datasets.
6. A **parameter-free baseline that beats the trained head**, locating the bottleneck in
   upstream feature quality rather than fusion capacity. This is a stronger diagnostic
   than reporting a failed gain alone, and it justified *not* building a more complex head.
7. A **quantified feasibility study of temporal supervision**, including the
   intent-vs-motion limitation and independent evidence of source-label noise.

This is a stronger and more defensible thesis than an unsupported accuracy claim.
**Seven findings, all verified, none requiring new experiments.**

---

## 10. Limitations to state explicitly

- No human risk labels exist; the target is rule-based and deterministic in the
  behaviour class.
- Only 38 normal videos; proportions on that subset are unstable.
- M1-training-image ↔ UCF source-video disjointness is **UNVERIFIED**.
- The original ablation used a single seed per arm; its bootstrap resampled videos with
  predictions fixed and so did not capture fitting variability. **This was addressed** by
  the five-seed replication (§5), which measured seed SD 0.015042 — larger than the effect
  being estimated. Any future gain must exceed that SD to be meaningful.
- Even a perfect temporal label would add **no new independent scenes**; 38 videos per
  class is the binding constraint (§7).
- The analytic-rule scores are a coarsening of the behaviour task, not risk assessment (§6).
- Development set of 532 videos has been inspected repeatedly; results are nominal.
- Weapon calibration was isotonic on the weapon-dataset validation split; applying it
  to CCTV frames is out of domain.

---

## 11. Future work (each needs a new approved protocol)

1. Human LOW/MEDIUM/HIGH risk annotation on source-separated heldout video.
2. A CCTV-domain weapon detector, or weapon training data from surveillance footage.
3. ~~Multi-seed replication of the ablation~~ — **DONE**, see §5. Do not re-propose.
4. Temporal fusion using `.npz` / `swin_clip_logits` under a separate sequence
   contract (no `.npy` clip features exist).
5. A balanced, independently labelled test set — currently impossible: nine classes
   have exactly 50 raw videos (38 dev + 12 sealed), leaving zero surplus.
6. A **semantic** interval-to-class mapper for UCA captions (language model or sentence
   embeddings), hand-validated on a sample **before** any training, with ambiguous segments
   **ignored in the loss**. Keyword routes were measured and rejected (§7); only a semantic
   mapper is worth revisiting, and it needs supervisor approval plus a new protocol.
7. A size-normalised tier rule (mean instead of sum) — **exploratory only**, never
   confirmatory on these 532, because it was not pre-declared (§6).

**Already investigated and closed — do not re-propose:** larger or attention-based fusion
heads including M3-TAN (§6), more seeds (§5), keyword-based UCA relabelling (§7), and
D2MIL / TLMA / CDL / pseudo-temporal labels (`ASSESSMENT_NEW_METHODS_2026-11-07.md`).

Only two resources would justify new experiments, and neither is currently available:
**CCTV-domain weapon images**, or **human risk annotators**.

---

## 12. Artifact inventory (lab paths)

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

## 13. Corrections issued during this work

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
5. **Generated-report wording (replication)**: the control sentence said "the gain"
   although the mean effect was negative, and the pre-registration said "population std"
   while the cell computed the sample value (ddof=1). Numbers were correct; wording was
   corrected in the findings note rather than by editing the saved report.
6. **"UCF-Crime training videos have no temporal annotation" WITHDRAWN**: true only of the
   official test-only file. UCA (CVPR 2024) covers training videos (§7).
7. **Shooting keyword count corrected**: a narrow list gave 18/31 videos with no shooting
   word; it omitted the bare word "gun". The corrected figure is **8/31**. The larger
   figure is withdrawn and must not be quoted.
8. **M3-TAN parameter count corrected**: the proposal said 928; the actual count is **944**.
   It also listed 1,059 for both arms, but the 21-D weapon arm is **1,283**.
9. **Two chat-only wording slips** (never written into an artifact): "max 20 epochs" was
   said where the frozen recipe is **epochs_max 200, patience 20**; and "50 training runs"
   was said where the recorded replication is **100 fits**. Corrected here so the thesis
   does not inherit them.

---

*No metric in this document was estimated, simulated or projected. All values trace to a
lab run whose output was pasted back and verified, or to a direct measurement of a public
annotation file whose SHA-256 is recorded in §7.*

*End of v2. Companion documents: `SUPERVISOR_STATUS_REPORT_v3_2026-11-07.md` (teacher-facing,
easy English), `HANDOFF_NEW_CHAT_v5_2026-11-07.md`, `THESIS_MASTER_CONTEXT_V7_2026-11-07.md`,
`M3_ANALYTIC_BASELINE_FINDINGS_2026-11-07.md`, `M3_SEED_REPLICATION_FINDINGS_2026-11-07.md`,
`UCA_TEMPORAL_FEASIBILITY_FINDINGS_2026-11-07.md`.*
