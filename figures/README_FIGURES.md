# Thesis Architecture Figures — Captions and Usage

**Build:** `THESIS-FIG-01-v1` · **Date:** 2026-11-07
**Figures:** 5 · **Formats:** SVG (vector) + PNG (2× raster)
**Generator:** `make_figures.py` — re-run to regenerate both formats identically.

Every label, number and class name in these figures comes from the verified project
record (`HANDOFF_NEW_CHAT_v6`, `THESIS_RESULTS_AND_CLAIMS_v2`,
`THESIS_MASTER_CONTEXT_V7`). Nothing is invented or rounded differently from the record.

---

## Which file to use

| Target | Use | Why |
|---|---|---|
| **LaTeX** (`\includegraphics`) | `.svg` → convert to PDF, or use the PNG | SVG scales without quality loss |
| **Word 2016 / 365** | `.svg` (Insert → Pictures) | stays sharp when resized |
| **Older Word, Google Docs, PowerPoint** | `.png` | 2× resolution, prints cleanly |
| **Editing a label** | edit `make_figures.py`, re-run | keeps all five figures consistent |

PNG sizes: 3400×2300, 3000×1800, 3240×2020, 3320×2160, 3040×1800 pixels.
At 300 dpi these print at roughly 11×7.7 in down to 10×6 in — full page width.

For LaTeX, convert once:

```bash
cairosvg fig01_system_overview.svg -o fig01_system_overview.pdf
```

---

## Figure 1 — System overview

**File:** `fig01_system_overview`

**Suggested caption**

> **Figure 1.** Overall architecture of the three-module surveillance pipeline. A frozen
> weapon detector (Module 1) and a frozen behaviour-recognition model (Module 2) are
> applied to the same 532 UCF-Crime development videos and paired one-to-one on video
> basename. Module 3 evaluates whether the weapon channel improves a rule-based risk-tier
> target, using both a trained fusion head and a parameter-free baseline. Red panels mark
> measured negative findings. The 168-video sealed test set was never opened.

**Where it goes:** start of the Methodology chapter, or the System Overview section.

---

## Figure 2 — Module 1

**File:** `fig02_module1_weapon`

**Suggested caption**

> **Figure 2.** Module 1 weapon detection and its application to surveillance video. The
> YOLO11m detector reaches validation mAP50 of 0.9152 on weapon photographs and is
> calibrated with an isotonic mapping (ECE 0.1211 → 0.019). Applied to 64 sampled frames
> per CCTV video with per-class maximum aggregation, the any-weapon flag is set on all
> 532 videos, including all 38 normal videos, and semantic alignment with the
> normal/abnormal label is near chance (maximum AUC 0.5622). This is a measured
> cross-domain transfer failure.

**Where it goes:** Module 1 section of Methodology, or the Results section on domain shift.

**Note for the text:** the threshold policy (`raw_conf_min` 0.001 with `max_det` 300 over
64 frames) contributes to the inflated prevalence. State this. Do **not** write that the
weapon channel carries no information.

---

## Figure 3 — Module 2

**File:** `fig03_module2_behaviour`

**Suggested caption**

> **Figure 3.** Module 2 behaviour recognition. A Video Swin Transformer (`swin3d_t`,
> 768-D) produces clip-level probabilities for 14 classes, aggregated by classwise
> top-quarter pooling and fused 50/50 with a frozen zero-shot CLIP branch. A separate
> binary Head B produces an abnormal-versus-normal score. The frozen export contains
> 532 rows and 53 columns. Pooled out-of-fold 14-class macro-F1 is 0.282549 against a
> 0.50–0.70 target, so the target was not met.

**Where it goes:** Module 2 section of Methodology.

**Notes for the text:**
- Pooled macro-F1 (0.282549) and fold-mean macro-F1 (0.266176) are **different
  estimands**. Never mix them.
- Head B AP 0.990043 is completeness only, **not a headline**.
- Module 2 is closed; the export and the `grid16` cache are never regenerated.

---

## Figure 4 — Module 3

**File:** `fig04_module3_fusion`

**Suggested caption**

> **Figure 4.** Module 3 risk-tier fusion. The paired feature table (532 × 66) supplies a
> behaviour-only arm B0 (14-D, 1,059 parameters) and a weapon-augmented arm W1 (21-D,
> 1,283 parameters), both using an identical pre-registered recipe. A parameter-free
> baseline derived from the same frozen taxonomy requires no fitting. Rule 1 scored
> 0.495637 and Rule 2 scored 0.507525, the latter exceeding all ten individual trained
> runs, which establishes that the fusion head was not the limiting component. The
> risk tiers are a deterministic coarsening of the 14 behaviour classes and are not
> ground-truth risk labels.

**Where it goes:** Module 3 section of Methodology, and again in Results.

**Notes for the text:**
- **Rule 2 was declared secondary.** It must not be presented as the proposed method.
- The tier macro-F1 values must **never** be compared with 0.282549.
- The correct claim is *no reliable weapon-enabled improvement*, not *no information*.

---

## Figure 5 — Evaluation protocol

**File:** `fig05_evaluation_protocol`

**Suggested caption**

> **Figure 5.** Nested cross-validation protocol. The five folds frozen by Module 2 are
> reused unchanged. Within each outer-training set, a stratified 20% inner-validation
> split selects the stopping epoch only; it never selects features, architecture or
> thresholds. Each held-out fold is scored exactly once and predictions are pooled across
> all 532 videos. Uncertainty is quantified by paired bootstrap, fold stability, a sign
> test and McNemar's test, with two post-hoc noise controls used as diagnostics only.

**Where it goes:** Methodology, immediately after the experimental setup, or in an
"Evaluation Protocol" subsection. This figure is the strongest defence of the work's
rigour, so give it space.

---

## Colour convention (consistent across all five)

| Colour | Meaning |
|---|---|
| Amber | Module 1 — weapon detection |
| Blue | Module 2 — behaviour recognition |
| Green | Module 3 — fusion and evaluation |
| Red | A measured finding, a caution, or a boundary |
| Dashed red | Something deliberately left untouched (the sealed test) |
| Grey | Data, inputs, or neutral explanation |

The figures are readable in greyscale because every panel is also labelled in words.

---

## Honesty guards built into the figures

These are drawn on purpose and should not be removed when editing:

1. The sealed test appears as a **dashed, untouched** panel, never as a scored stage.
2. Module 3's target is labelled **"rule-based tiers (NOT ground-truth risk)"**.
3. Module 2's panel states the target was **NOT MET**.
4. Module 1's panel states the **domain-transfer failure** rather than hiding the channel.
5. Figure 4 states that **Rule 2 must not be promoted** to the proposed method.
6. Figure 4 states that the **zero-information claim is not permitted**.
7. Figure 5 states that results on the repeatedly examined 532 videos are **nominal**.

If a figure is simplified for a slide, keep at least guards 1, 2 and 3.

---

## Regenerating

```bash
cd thesis_figures
pip install cairosvg          # sandbox packages do not persist between sessions
python make_figures.py
```

The script writes both `.svg` and `.png` for all five figures. Edit the text strings in
`make_figures.py` to change any label; box heights auto-centre their text, so a longer
line will not overflow the panel.
