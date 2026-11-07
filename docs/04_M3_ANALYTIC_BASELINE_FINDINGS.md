# Module 3 — Analytic Baseline: Findings

**Date:** 2026-11-07
**Cell:** `M3-TAN-DIAG-01-v1` (read-only; **0 parameters fitted, 0 training runs**)
**Artifacts:** `risk_assessment\runs\m3_tan_diag_v1\`

---

## 1. Direct answer

**Yes. A rule that learns nothing matches or beats every model we trained.**

| Rule | Parameters | Pooled OOF macro-F1 |
|---|---|---|
| RULE 1 — marginalise the class distribution through the taxonomy | **0** | **0.495637** |
| RULE 2 — take the tier of the single most probable class | **0** | **0.507525** |
| B0 — trained MLP, seed 42 | 1,059 | 0.482321 |
| W1 — trained MLP, seed 42 | 1,283 | 0.500289 |
| B0 — five-seed mean | 1,059 | 0.488585 |
| W1 — five-seed mean | 1,283 | 0.486566 |

---

## 2. The decisive comparison — per seed, not per mean

The rules are **deterministic**. They have **zero seed variance**. So we can ask a sharper
question than "is it above the average?": **how many individual trained runs does it beat?**

| Seed | B0 | W1 | RULE 1 > B0 | RULE 1 > W1 | RULE 2 > B0 | RULE 2 > W1 |
|---|---|---|---|---|---|---|
| 42 | 0.482321 | 0.500289 | yes | no | **yes** | **yes** |
| 43 | 0.499892 | 0.496714 | no | no | **yes** | **yes** |
| 44 | 0.474747 | 0.457902 | yes | yes | **yes** | **yes** |
| 45 | 0.485903 | 0.493640 | yes | yes | **yes** | **yes** |
| 46 | 0.500061 | 0.484284 | no | yes | **yes** | **yes** |

- **RULE 1** beats B0 in 3/5 seeds and W1 in 3/5 seeds.
- **RULE 2 beats all ten trained runs** — every seed, both arms.
- The best trained run anywhere was **0.500289**. RULE 2 is **0.507525**, i.e. **+0.007236**
  above the single best of ten.

Scaled by the measured seed spread (SD 0.015042):

| Comparison | Difference | In seed-SD units |
|---|---|---|
| RULE 1 − B0 five-seed mean | +0.007052 | +0.47 |
| RULE 1 − W1 five-seed mean | +0.009071 | +0.60 |
| RULE 2 − B0 five-seed mean | +0.018940 | **+1.26** |
| RULE 2 − W1 five-seed mean | +0.020959 | **+1.39** |

RULE 1's advantage is inside the seed noise. RULE 2's is somewhat larger than the seed
noise, and more importantly it wins **every single head-to-head**, which a mean comparison
hides.

### A note on which rule was primary

RULE 1 was declared the **primary analytic baseline** before running; RULE 2 was declared
**secondary, descriptive only**. Both were declared in advance and both are reported here.
RULE 2 turning out stronger does **not** make it a selected model — nothing was fitted and
nothing was chosen. We must not now promote RULE 2 to "our method"; that would be selection
after seeing results.

---

## 3. What this means

### 3.1 The fusion head was never the bottleneck

Every part of Module 3 — the pre-registration, the fit, the audit, the negative controls,
the five-seed replication — compared two trained heads that **both lose to a rule requiring
no learning**.

The +0.018 weapon "gain" was a difference between two models that are each worse than a
one-line arithmetic rule. The five-seed replication showed that difference was noise. This
diagnostic shows the comparison itself was between two unnecessary models.

### 3.2 It quantifies the confound we had only described in words

We have been saying `tier = f(class_name)` is a deterministic coarsening. Now there is a
number attached: the coarsening can be performed **analytically**, with zero parameters,
at **0.4956–0.5075** macro-F1. Training a head added nothing measurable.

### 3.3 The ceiling is set by Module 2, not by the head

The errors are Module 2's errors, passed through:

| True tier | n | Correct | Recall |
|---|---|---|---|
| LOW | 76 | 26 | **0.342** |
| MEDIUM | 190 | 76 | 0.400 |
| HIGH | 266 | 187 | 0.703 |

**Half of all LOW videos (38 of 76) are called HIGH.** No fusion head can repair that;
the information is already lost in the behaviour predictions.

### 3.4 A structural bias worth recording

The sum rule favours tiers with more member classes. HIGH sums **7** columns, MEDIUM **5**,
LOW **2**. Under a uniform behaviour distribution the rule would output
HIGH 0.500, MEDIUM 0.357, LOW 0.143 — before seeing any evidence at all.

This plausibly explains the low LOW recall. A size-normalised variant (mean instead of sum)
is an obvious hypothesis. **But it was not declared in advance**, so testing it on these
same 532 videos would be **exploratory only** and could not be reported as a confirmatory
result. It is recorded here as a hypothesis for a future pre-registered protocol, not as a
next step to run now.

---

## 4. What this does NOT mean

- **It does not mean the system works.** 0.5075 on a three-level deterministic coarsening,
  with half the normal videos labelled HIGH, is not a usable risk system.
- **It is still not risk performance.** The target is rule-based, derived from the class.
- **It must not be compared to Module 2's 0.282549.** Different tasks.
- **It does not vindicate the weapon channel.** RULE 2 uses no weapon information at all
  and still beats every weapon-enabled run.
- **It does not make RULE 2 a selected model.** Nothing was fitted or chosen.
- Targets remain **rule-based labels**, never ground truth. The sealed test split was never
  touched. Nothing was overwritten.

---

## 5. Recommendation on the proposed attention network

**Do not build it.**

The proposed taxonomy-aware attention network has ~944 parameters and would need to beat a
**0-parameter** rule that already outperforms all ten trained runs. The evidence now says
the head is not where the loss is. Spending effort on a richer head is very unlikely to
help, and the five-seed protocol would probably show a null result — as it did for the
weapon channel.

There is also a novelty problem: label-embeddings-as-attention-queries over a label
hierarchy is published work (HJCL 2024; Label-Oriented Hierarchical Attention 2022;
Hierarchical Taxonomy-Aware Attentional Graph Capsule RCNNs 2019). Claiming it as new in a
defence would be risky.

**What to do instead:** write this up. It is a stronger and cheaper contribution than a new
architecture would have been.

---

## 6. Thesis-ready wording

> Because the risk tier is a deterministic coarsening of the fourteen behaviour classes,
> the tier distribution can be obtained analytically by marginalising the behaviour
> model's class distribution through the fixed taxonomy, without fitting any parameters.
> We evaluated this analytic baseline against the pre-registered trained heads. The
> marginalisation rule achieved a pooled out-of-fold macro-F1 of 0.4956, and the simpler
> rule that maps the single most probable class to its tier achieved 0.5075. The latter
> exceeded every one of the ten trained runs (five seeds × two arms), whose best value was
> 0.5003. Neither analytic rule uses weapon information. We therefore conclude that the
> fusion head was not the limiting component: the attainable performance on this target is
> determined by the quality of the behaviour predictions, and the apparent benefit of the
> weapon channel was a difference between two models that are each outperformed by a
> parameter-free rule. This also quantifies the extent to which the three-tier target is a
> coarsening of the behaviour task rather than an independent risk-assessment problem.

Short version:

> A parameter-free taxonomy rule (macro-F1 0.5075) outperformed all ten trained fusion
> models (best 0.5003), showing that the fusion head was not the bottleneck and that the
> three-tier target is analytically derivable from the behaviour predictions.

---

## 7. Verified numbers

| Quantity | Value |
|---|---|
| RULE 1 macro-F1 / accuracy | 0.495637 / 0.543233 (289/532) |
| RULE 2 macro-F1 / accuracy | 0.507525 / 0.541353 |
| RULE 1 vs RULE 2 agreement | 473/532 |
| RULE 1 vs B0 agreement | 299/532 (56.2%) |
| RULE 1 vs W1 agreement | 302/532 (56.8%) |
| Best of ten trained runs | 0.500289 |
| RULE 2 margin over that | +0.007236 |
| Seed SD (reference) | 0.015042 |
| LOW recall under RULE 1 | 0.3421 (26/76) |
| LOW videos called HIGH | 38/76 (50.0%) |
| Parameters fitted | **0** |
| Runtime | 0.02 s |

**Per-fold (RULE 1 / RULE 2 / B0 / W1):**

| Fold | n | RULE 1 | RULE 2 | B0 | W1 |
|---|---|---|---|---|---|
| 1 | 107 | 0.495990 | 0.493557 | 0.450599 | 0.443846 |
| 2 | 107 | 0.419166 | 0.453318 | 0.425730 | 0.443009 |
| 3 | 106 | 0.560263 | 0.536737 | 0.550251 | 0.631430 |
| 4 | 106 | 0.492618 | 0.512698 | 0.486070 | 0.391319 |
| 5 | 106 | 0.481838 | 0.516737 | 0.460337 | 0.471989 |

## 8. Artifacts

`risk_assessment\runs\m3_tan_diag_v1\`

| File | sha256-16 | Bytes |
|---|---|---|
| `M3_ANALYTIC_BASELINE_v1.json` | `2b1ca4fc211a660b` | 4,976 |
| `m3_analytic_baseline_predictions_v1.csv` | `11e3ad0ce56d9e76` | 50,481 |
| `M3_ANALYTIC_BASELINE_v1.md` | `3adbd0e02a568a89` | 2,778 |
| `M3_ANALYTIC_BASELINE_MANIFEST_v1.json` | `2cc8bc3c13dc0109` | 859 |

NPZ hash-verified against the pairing contract (`c5f96770479b1bfd`). Column order taken
from `contract.blocks.behaviour_fused.columns` and cross-checked against the paired CSV
header. B0 and W1 recomputed from the OOF CSV and matched the record exactly.

---

*Nothing fitted, nothing selected, nothing overwritten, no GPU, sealed test never touched.*
