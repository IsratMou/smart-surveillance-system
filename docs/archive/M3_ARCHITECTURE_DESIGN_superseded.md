# Module 3 — Better Architecture: Design Note

**Date:** 2026-11-07
**Question:** can we make the MLP dynamic, non-linear, and genuinely new?
**Short answer:** yes, but not by making it bigger. And there is a parameter-free
baseline we should run **first**, because it may change what the whole comparison means.

---

## 1. The honest constraint

| Quantity | Value |
|---|---|
| Videos | 532 |
| Outer-train rows per fold | ~425 |
| Inner-train rows after the 20% split | ~340 |
| LOW-tier rows in inner-train | **~48** |
| Current model parameters (21-D input) | 1,283 |

The current model already has roughly **one parameter per 0.27 training rows**. Making it
wider makes that worse:

| Hidden layers | Parameters | Inner rows per parameter |
|---|---|---|
| [32, 16] (current) | 1,283 | 0.27 |
| [64, 32] | 3,587 | 0.09 |
| [128, 64] | 11,267 | 0.03 |
| [256, 128] | 38,915 | 0.01 |

**More capacity is the wrong direction.** The useful lever is *inductive bias* — building
knowledge about the problem into the structure, so the model needs less data to learn.

Also note: the five-seed replication just showed the seed-to-seed spread is **0.015**.
Any architecture gain smaller than that is not distinguishable from training noise. That
is the bar a new architecture has to clear.

---

## 2. Run this FIRST — the baseline we missed

`behaviour_fused` is a **14-D probability distribution that sums to 1** (verified in every
cell). The tier label is a **deterministic, a-priori** map from class to tier.

Therefore the tier probabilities can be computed **without training anything**:

```
P(HIGH)   = sum of the 7 HIGH-class probabilities
P(MEDIUM) = sum of the 5 MEDIUM-class probabilities
P(LOW)    = sum of the 2 LOW-class probabilities
predicted tier = argmax of those three sums
```

**Zero parameters. Zero training. Zero GPU.** This is the natural decision rule for the
coarsened task given the behaviour model's own distribution.

```python
def taxonomy_marginalize(behaviour_probs, tier_index):
    p = torch.zeros(behaviour_probs.shape[0], 3)
    for k in range(3):
        p[:, k] = behaviour_probs[:, tier_index == k].sum(dim=1)
    return p, p.argmax(dim=1)
```

### Why this matters more than any architecture

- If it scores **close to 0.48**, the trained MLP was adding almost nothing, and the
  result is confirmed to be a mechanical coarsening.
- If it scores **above 0.48**, then every MLP we trained was *worse than a rule that
  needs no learning*, and the architecture question becomes "why were we training at all?"
- If it scores **well below 0.48**, the MLP is genuinely learning a useful correction,
  and improving it is worth pursuing.

**We do not know which of these is true.** It has never been run. It costs seconds. It
should be the first thing measured, because it decides whether the rest is meaningful.

This is also a clean, publishable diagnostic: it quantifies the confound we have been
describing in words.

---

## 3. Candidate architectures

All are implemented and tested in **`M3_arch_candidates.py`**. Shapes, gradients,
determinism, and initialisation behaviour are verified on synthetic data.

### A. CLR + pre-norm residual MLP — *principled input geometry*

`behaviour_fused` lives on a **simplex** (14 parts summing to 1). A standard MLP treats it
as ordinary Euclidean coordinates, which is geometrically wrong for compositional data:
the components are constrained, so they are negatively correlated by construction.

The standard fix is the **centred log-ratio (CLR)** transform:

```
clr(x) = log(x) − mean(log(x))
```

This maps the simplex into an unconstrained space where distances are meaningful. Then a
small pre-norm residual network with GELU and LayerNorm.

- **Why it is defensible:** compositional data analysis is established statistics, not a
  trick. Applying it to a fused classifier distribution is a sensible, explainable choice.
- **Why it might help:** it makes rare-class evidence linearly separable. A class with
  probability 0.001 vs 0.01 is a 10× difference, invisible in raw space, obvious in log space.
- **Caution:** CLR must **not** be applied to `weapon_conf`. Those are 7 independent
  confidences, not parts of a whole. Only the behaviour block is compositional.

### B. Gated fusion — *dynamic, and interpretable*

This is the "dynamic" idea worth having. Instead of concatenating weapon scores to
behaviour scores, give each channel its own trunk and let the network decide **per video**
how much weapon information to admit:

```
h_beh = W_b · clr(behaviour)
h_wep = W_w · weapon
g     = sigmoid(MLP([behaviour, weapon]))     # one scalar per video, in [0,1]
h     = h_beh + g · h_wep                     # gated residual injection
```

- **Dynamic:** `g` depends on the input, so the fusion rule changes per sample. This is
  what "dynamic architecture" should mean at this data scale.
- **Non-linear:** the gate is a small MLP with GELU, not a fixed weight.
- **Safe:** the weapon enters as a *residual*, so it can never destroy the behaviour path.
  The gate is initialised with bias −2, so it starts at about **0.12** — mostly closed.
  The weapon channel has to earn its way in.
- **Interpretable, and this is the real prize:** the learned gate values are a direct
  measurement of how much the model trusts the weapon channel. If the mean gate collapses
  toward zero, the model itself is telling us the weapon channel is not useful. That is
  independent, model-internal evidence that complements the ablation and the controls.

For a thesis this is a genuinely nice result to report either way: a gate that opens is
evidence of usefulness; a gate that stays shut is evidence of the opposite, obtained
without any post-hoc test.

### C. FiLM fusion — *modulation instead of addition*

The weapon channel produces a per-feature scale and shift applied to the behaviour
representation:

```
gamma, beta = MLP(weapon)
h = h_beh · (1 + gamma) + beta
```

Initialised with **zero weights and zero bias** on the last layer, so it starts as an
**exact identity** — the model begins as behaviour-only and can only deviate if the data
supports it. Slightly richer than the gate, slightly more parameters.

### D. What I do NOT recommend

| Idea | Why not |
|---|---|
| Wider / deeper MLP | 340 training rows. Guaranteed to overfit harder. |
| Mixture-of-experts with routing | Routing needs data to learn the split. At this scale the experts collapse. |
| Hypernetwork generating weights | Very high parameter count for the conditioning network. Wrong scale. |
| Self-attention over 14 class tokens | Attention has weak inductive bias and is data-hungry. 532 rows is far too few. |
| Learned per-class embeddings | The class identity is the label rule. This risks encoding the answer. |

These are all reasonable ideas at ImageNet scale. At 532 rows they add variance, not signal.

---

## 4. Parameter budget — keep it fair

| Model | width 32 | width 16 | width 12 |
|---|---|---|---|
| Frozen MLP (21-D), current | 1,283 | — | — |
| CLR + residual | 2,819 | 899 | 579 |
| Gated fusion | 3,812 | 1,396 | 952 |
| FiLM fusion | 5,187 | 1,571 | 987 |

At width 32 the candidates are 2–4× the current model, which would confound "better
architecture" with "more parameters". **Width must be selected by inner CV**, not chosen
after looking at outer results. Width 16 keeps gated fusion at 1,396 parameters, close to
the current 1,283 — that is the fair comparison.

---

## 5. Also worth including: is an MLP even the right model?

For 532 rows of tabular data, a **regularised multinomial logistic regression** on CLR
features often beats a neural network. It costs seconds to fit. If it wins, that is an
honest and useful finding, not an embarrassment.

Recommended cheap baselines: logistic regression (L2, strength chosen by inner CV) on
raw and on CLR features. Two fits, a few seconds.

---

## 6. How to do this without producing another nominal result

This is the part that decides whether the work counts.

The 532-video development set has been inspected many times. Trying six architectures and
reporting the best one on the outer folds is **selection on the test data**, and the
result would be nominal — exactly the problem the standing rules forbid.

The correct protocol:

1. **Pre-register** the candidate list, the hyperparameter grids, the seed list, and the
   single primary metric — before fitting anything.
2. **All selection happens inside the inner split only.** Architecture, width, dropout,
   weight decay, early-stopping epoch: all chosen on inner validation.
3. **One outer scoring pass.** The selected configuration is refit on the full outer-train
   and scored once on the outer fold. Never re-selected afterwards.
4. **Same 5 frozen folds, same rule-based labels, same leakage guards.** `class_name`,
   `class_idx`, `y_binary`, `fold` never enter the model.
5. **Multiple seeds**, because we now know the seed spread is 0.015. A single-seed
   architecture comparison would repeat the exact mistake we just documented.
6. **Report whatever happens**, including "the new architecture did not help".
7. **New exclusive directory.** Nothing in `m3_fit_prereg_v1`, `m3_fit_audit_v1`,
   `m3_closeout_v1` or `m3_seedrep_v1` may be touched.

This does **not** reopen Module 2. The features stay frozen; only the small head is
refitted. CPU only, minutes of compute.

---

## 7. What I recommend, in order

| Step | What | Cost | Why |
|---|---|---|---|
| **1** | Taxonomy marginalisation baseline | seconds, 0 params | Decides whether training helps at all. Must come first. |
| **2** | Logistic regression on raw and CLR | seconds | Checks whether an MLP is the right model class. |
| **3** | Pre-registered comparison: frozen MLP vs CLR-residual vs gated fusion, width and seed selected inside inner CV | a few minutes CPU | The actual architecture question, done properly. |
| **4** | Report the learned gate values | free, from step 3 | Model-internal evidence about the weapon channel. |

Step 1 alone may be the most valuable single number in the whole module.

---

## 8. Expected outcome — stated honestly

- I do **not** expect any architecture to reach the 0.50–0.70 target. The binding
  constraint is 38 independent videos per class, and no head architecture changes that.
- A gain of roughly **0.01–0.03** is plausible for CLR if the compositional geometry is
  currently hurting. That is around the seed noise, so it needs multiple seeds to mean
  anything.
- The **gated fusion gate values** are likely to be informative regardless of whether
  accuracy improves.
- The **marginalisation baseline** could be the most surprising result, in either direction.

A null result here is still reportable, and the gate analysis gives the chapter something
concrete to say either way.

---

## 9. Boundaries that do not change

- `tier = f(class_name)` is still a deterministic coarsening. **No architecture fixes
  this.** Any score here is still **not risk performance**.
- No tier macro-F1 may be compared to Module 2's **0.282549**.
- Targets remain **rule-based labels**, never ground truth.
- Weapon channels remain **out-of-fold-aligned applied detector scores**.
- M1-image ↔ UCF-source disjointness remains **UNVERIFIED**.
- The sealed test split stays sealed.
- No safety or deployability claim.

---

## 10. Files

- **`M3_arch_candidates.py`** — all four models plus the marginalisation function.
  Tested: shapes, finite gradients, deterministic initialisation, gate starts closed,
  FiLM starts as exact identity, CLR survives exact zeros.
  **The self-test uses random data and produces no results.**

Next step, if you want it: a pre-registration cell that declares the candidate list and
the inner-CV selection protocol, then a fit cell that runs it. Same pattern as the seed
replication — one cell at a time, nothing overwritten.
