# Module 3 — Multi-Seed Replication: Findings

**Date:** 2026-11-07
**Cells:** `M3-SEEDREP-PREREG-01-v1` → `M3-SEEDREP-FIT-01-v1`
**Data:** the frozen 532-video UCF-Crime paired table. **No new data was added.**
**Status:** complete. Module 3 verdict unchanged. Nothing overwritten.

---

## 1. Headline finding

**The weapon benefit seen with one seed did not replicate.**

The original Module 3 run used a single seed (42) and found a weapon gain of
**+0.017968**. We refitted the identical recipe with five pre-registered seeds.

- Mean effect across the five seeds: **−0.002019** (slightly negative)
- Only **2 of 5** seeds showed a positive effect
- The sign is **not stable**
- **Seed 42 produced the largest gain of all five seeds**

In other words, the original result came from the most favourable seed in the set.
When the recipe is repeated, the average effect is essentially zero.

This makes the earlier `NOT_ROBUST` verdict **stronger and better supported**, not weaker.

---

## 2. What was run

| Item | Value |
|---|---|
| Seeds (declared before running) | 42, 43, 44, 45, 46 |
| Arms | B0 (behaviour), W1 (behaviour + weapon), W1perm, W1rand |
| Outer folds | the 5 frozen Module 2 folds |
| Total model fits | 100 |
| Device | CPU only |
| Runtime | 256.9 s |
| New data | none |
| GPU used | no |
| Module 2 | read only, still closed |

Only the random seed changed. Architecture, optimizer, learning rate, dropout, batch
size, early stopping, class weighting, folds, labels and metric were all identical to
the closed run.

### Anchor gate passed

Before any new seed was interpreted, seed 42 had to reproduce the closed run exactly:

| Quantity | Recorded | Reproduced | Difference |
|---|---|---|---|
| B0 | 0.482321 | 0.482321 | 4.9e−07 |
| W1 | 0.500289 | 0.500289 | 1.4e−07 |
| W1perm | 0.463302 | 0.463302 | 0 |
| W1rand | 0.436668 | 0.436668 | 0 |

This confirms the recipe and environment did not drift. The replication is a fair
comparison.

---

## 3. Full results

Pooled out-of-fold macro-F1 on the rule-based 3-tier target.

| Seed | B0 | W1 | Delta (W1−B0) | Perm control | Rand control |
|---|---|---|---|---|---|
| 42 | 0.482321 | 0.500289 | **+0.017968** | −0.019019 | −0.045654 |
| 43 | 0.499892 | 0.496714 | −0.003178 | −0.003889 | −0.009321 |
| 44 | 0.474747 | 0.457902 | −0.016845 | −0.007565 | −0.013472 |
| 45 | 0.485903 | 0.493640 | +0.007737 | +0.005886 | −0.064669 |
| 46 | 0.500061 | 0.484284 | −0.015777 | −0.023083 | −0.038512 |
| **Mean** | **0.488585** | **0.486566** | **−0.002019** | **−0.009534** | **−0.034326** |

Summary of the five deltas:

- Mean: **−0.002019**
- Standard deviation (ddof=1): **0.015042**
- Range: **−0.016845** to **+0.017968**
- Positive in **2/5** seeds
- Sign stable: **no**
- Range covers zero: **yes**

### Ranking the seeds

| Rank | Seed | Delta |
|---|---|---|
| 1 | **42** | **+0.017968** |
| 2 | 45 | +0.007737 |
| 3 | 43 | −0.003178 |
| 4 | 46 | −0.015777 |
| 5 | 44 | −0.016845 |

The seed used in the original closed run sits at the top of this list. That is the
central observation of this replication.

---

## 4. What this means

### 4.1 The single-seed estimate was not reliable

A gain of +0.018 looked small but positive. Across five seeds the same recipe gives a
mean of −0.002 with a spread of 0.015. The original number was inside the noise of the
training process, at its favourable edge.

This is a concrete, measured example of why a single-seed ablation on a small dataset
can mislead. It is a useful methodological point for the thesis.

### 4.2 The weapon channel is not pure noise either

There is one nuance that must be stated fairly. On average:

- Real weapon scores changed macro-F1 by **−0.002019**
- Permuted weapon scores changed it by **−0.009534**
- Pure Gaussian noise changed it by **−0.034326**

The real weapon channel is **less harmful than either control**. So it is not correct to
say the weapon features carry no information at all. What is correct is that they do not
produce a reliable improvement.

### 4.3 Consistent with the earlier uncertainty analysis

The original video-level bootstrap interval was **[−0.023398, +0.059039]**. Both the
seed-42 delta and the new five-seed mean fall inside it. The replication agrees with the
earlier conclusion that the effect was not distinguishable from zero.

The two uncertainties remain different things:

| Type | What it measures | Value |
|---|---|---|
| Seed spread | training randomness, same 532 videos | SD 0.015042 |
| Video bootstrap | sampling of videos, seed fixed | 95% CI [−0.023398, +0.059039] |

They must be reported separately. Neither is a p-value for the other.

---

## 5. Two wording corrections to the generated report

The lab report `M3_SEEDREP_REPORT_v1.md` was written automatically. Two phrases need
correcting. The numbers are all correct; only the wording is affected. The report file
has **not** been edited, because nothing may be overwritten. This section is the
correction of record.

### 5.1 The word "gain" in the control sentence

The report says:

> "Noise did not reproduce the gain, but this remains a post-hoc diagnostic and does not
> establish weapon usefulness."

The branch logic is correct, but the word **"gain"** does not apply here, because the
mean delta is negative (−0.002019). There is no average gain to reproduce.

**Corrected wording:**

> "Averaged across the five seeds, the real weapon channel produced no improvement
> (mean delta −0.002019). Both negative controls produced larger decreases (permuted
> −0.009534, noise −0.034326), so the real weapon scores were less harmful than noise.
> This is a post-hoc diagnostic. It does not establish weapon usefulness, and it does not
> establish that the weapon channel is uninformative."

### 5.2 The standard deviation label

The pre-registration listed "population std" among the secondary descriptives. The cell
computed the **sample** standard deviation (ddof=1). Both are given here so there is no
ambiguity:

- Sample SD (ddof=1), as reported: **0.015042**
- Population SD (ddof=0): **0.013454**

The reported value is the sample SD. The pre-registration label was imprecise. This does
not affect any conclusion.

---

## 6. What has NOT changed

- Module 3 verdict: **NOT_ROBUST**, scope **CLOSED_FOR_CURRENT_MODULE3_SCOPE**
- No arm was selected or promoted. No significance threshold was declared.
- No seeds were added or dropped after seeing results.
- `tier = f(class_name)` is a deterministic coarsening of the 14 behaviour classes. The
  3-tier task is **not** independent risk assessment. Replication does not remove this
  confound.
- No tier macro-F1 here may be compared to Module 2's **0.282549**.
- Tier macro-F1 is **not** risk performance.
- Weapon channels are **out-of-fold-aligned applied detector scores**, not "OOF weapon
  features". M1-image to UCF-source disjointness remains **UNVERIFIED**.
- Targets are **rule-based labels**, never ground truth.
- No safety or deployability claim is made.
- The sealed test split was never touched.

---

## 7. Thesis-ready wording

Suggested paragraph for the results or discussion chapter:

> The weapon-fusion ablation was initially evaluated with a single random seed, which
> produced a pooled out-of-fold macro-F1 improvement of +0.0180 over the behaviour-only
> baseline. To test whether this improvement was stable, the identical pre-registered
> recipe was repeated across five declared seeds (42–46), with the original seed
> reproducing its recorded result exactly as an anchor check. The mean effect across
> seeds was −0.0020 (sample SD 0.0150), with a positive effect in only two of five seeds,
> and the original seed produced the largest of the five deltas. The apparent single-seed
> benefit therefore did not replicate and is best explained by training stochasticity.
> Negative controls remained below the real channel on average (permuted −0.0095,
> Gaussian noise −0.0343), indicating that the applied weapon scores were less harmful
> than noise, but no reliable weapon-enabled improvement is supported. We therefore
> retain the behaviour-only model as primary and report the weapon channel as a
> non-robust negative finding.

A shorter version for the abstract or conclusion:

> A single-seed weapon-fusion gain of +0.018 did not replicate across five pre-registered
> seeds (mean −0.002, SD 0.015; positive in 2/5), and the original seed was the most
> favourable of the five. We report no reliable weapon-enabled improvement.

---

## 8. What to tell the supervisor

This strengthens the report already prepared. Suggested update to the Module 3 section:

> We ran an extra robustness check. The original weapon result used one random seed. We
> repeated the same recipe with five seeds, without adding any new data. The original
> seed turned out to be the best of the five. On average the weapon channel gave no
> improvement. This confirms our earlier conclusion that the weapon channel is not
> reliable, and it gives us stronger evidence for that statement.

Recommended action remains **Option A + D** from the status report: write up the
domain-shift failure and the non-robust fusion result as the contribution, and keep the
behaviour model as primary. This replication makes that write-up more defensible.

No further runs are needed for this finding. Five seeds were declared in advance and all
five were reported. Adding more seeds now, after seeing the result, would not be a
pre-registered analysis.

---

## Appendix A — Verified numbers

| Quantity | Value |
|---|---|
| Seeds | 42, 43, 44, 45, 46 |
| Fits | 100 (5 seeds × 4 arms × 5 folds) |
| Mean delta | −0.002019 |
| Sample SD (ddof=1) | 0.015042 |
| Population SD (ddof=0) | 0.013454 |
| Min / max delta | −0.016845 / +0.017968 |
| Positive seeds | 2/5 |
| Mean B0 | 0.488585 |
| Mean W1 | 0.486566 |
| Mean W1perm | 0.479051 |
| Mean W1rand | 0.454259 |
| Mean perm delta | −0.009534 |
| Mean rand delta | −0.034326 |
| Original bootstrap CI | [−0.023398, +0.059039] |
| Runtime | 256.9 s |

All values recomputed independently from the per-seed table and matched.

## Appendix B — Artifacts

Written to `risk_assessment\runs\m3_seedrep_v1\`:

| File | sha256-16 | Bytes |
|---|---|---|
| `M3_SEEDREP_PREREGISTRATION_v1.json` | `cc9a236a6e93445a` | 4,999 |
| `M3_SEEDREP_INPUT_MANIFEST_v1.json` | `21513efead20c954` | 2,334 |
| `M3_SEEDREP_RESULTS_v1.json` | `758a103258d0ea86` | 14,143 |
| `m3_seedrep_per_fold_v1.csv` | `9737ce1273c629e8` | 7,878 |
| `m3_seedrep_oof_v1.csv` | `71df043d937dd035` | 1,423,210 |
| `M3_SEEDREP_REPORT_v1.md` | `4af03f2ac34d8b79` | 4,381 |
| `M3_SEEDREP_MANIFEST_v1.json` | `9ef8158ef447b702` | 1,166 |

Input hashes were re-verified against the pre-registration manifest before fitting and
all matched, including the paired CSV `99de247bf71d146e` and NPZ `c5f96770479b1bfd`.

## Appendix C — Environment

| Item | Value |
|---|---|
| torch | 2.14.1+cu126 |
| Device used | CPU |
| Threads | 8 |
| CUDA used | no |
| Videos | 532 |
| Tier counts (LOW/MEDIUM/HIGH) | 76 / 190 / 266 |
| Fold sizes | 107 / 107 / 106 / 106 / 106 |

---

*No new data, no GPU, no selection, no threshold, nothing overwritten, sealed test never
touched.*
