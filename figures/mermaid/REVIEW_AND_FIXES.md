# Mermaid Diagram Review — what was wrong and what changed

**Date:** 2026-11-07 · **Build:** `THESIS-MMD-01-v1`
**Method:** validated with the real `mermaid.parse()` and `mermaid.render()` (Mermaid v11,
Node 20, jsdom). Not eyeballed.

---

## Short answer

**The syntax is fine. The wiring is not.**

Your diagram parses and renders cleanly — I confirmed both. But four edges describe a
pipeline that is not the one you built. Two of them would be picked up immediately in a
viva, because they contradict the text of the boxes they connect.

---

## What passed

| Check | Result |
|---|---|
| `mermaid.parse()` | **OK**, diagram type `flowchart-v2` |
| `mermaid.render()` | **OK**, 6 clusters emitted |
| `subgraph X [ ]` empty title | accepted |
| `sealed_test[/"…"/]` parallelogram | accepted |
| HTML `<b>`, `<br/>`, `<i>` in labels | accepted |
| `style` statements inside subgraphs | accepted |
| `direction LR` in the nested subgraphs | **honoured** in your version |
| Orphan `sealed_test` node | renders as a floating panel — correct, it is meant to be disconnected |

So nothing there needs changing for its own sake.

---

## The four real problems

### 1. Feature arrows start from the *finding* boxes

```
m1_outcome -- "weapon_conf[7]" --> trained
m2_outcome -- "behaviour_fused[14]" --> paired
```

`m1_outcome` is the box that says *"domain-transfer failure"*. `m2_outcome` is the box
that says *"macro-F1 = 0.282549"*. Those are **measurements about** the pipeline, not
stages **in** it.

As drawn, the diagram says the failure produces the weapon features, and the F1 score
produces the behaviour features. That is backwards.

**Fix:** take the features from the stages that actually produce them.

```
cctv   -- "weapon_conf[7]"      --> paired
fusion -- "behaviour_fused[14]" --> paired
```

### 2. The weapon path bypasses the pairing step

This is the most serious one. In your version:

- behaviour goes → `paired`
- weapon goes → `trained` **directly**

But `paired` is labelled *"one-to-one join on video_id bare basename"*. The entire point
of that table is that **both** modalities are joined there. Your diagram shows one
modality skipping the join, which contradicts the box's own caption and undermines the
hash-verified pairing claim.

**Fix:** both arrows terminate at `paired`. Verified in the corrected file: the only
sources feeding `paired` are `cctv` and `fusion`.

### 3. The target arrow points the wrong way

```
M3_boxes --> m3_target
```

This says the models produce the target. They do not. The taxonomy was **fixed a priori,
before any fitting**, and it defines what the models are trained to predict. Drawing it
as an output makes the rule-based target look like a model prediction, which is exactly
the confusion the whole pre-registration was designed to avoid.

**Fix:** reverse it, and make it dotted so it reads as a definition rather than data flow.

```
m3_target -. "defines the target" .-> trained
m3_target -. "defines the target" .-> baseline
```

### 4. The decisive finding is missing

Your Module 3 ends at the target box. There is no result node, so the single most
important outcome of the whole project — that a **0-parameter rule beat every trained
model** — does not appear anywhere.

**Fix:** added `m3_result` carrying the actual numbers:

- RULE 1 = 0.495637, RULE 2 = 0.507525
- best trained run = 0.500289, RULE 2 beats all ten
- weapon gain +0.017968 at seed 42 → five-seed mean −0.002019

---

## Two smaller improvements

**Finding boxes are now attached with dotted `measured` links.** Solid arrows mean data
flow; dotted arrows mean "this is an observation about that stage". A reader can then
tell the pipeline from the commentary at a glance.

```
cctv   -. "measured" .-> m1_outcome
fusion -. "measured" .-> m2_outcome
```

**The `[FROZEN - CLOSED]` badge was inside the CLIP box.** That implies only CLIP is
frozen while Video Swin is not. Both are frozen. Moved into the Module 2 subgraph title:
`MODULE 2 — BEHAVIOUR RECOGNITION (frozen, closed)`.

---

## One Mermaid trap worth knowing

Your original nested the boxes in an extra subgraph and linked to the **subgraph**
(`dev_set --> M1_boxes`). That is why your `direction LR` worked.

When I first corrected the wiring by linking to the **inner nodes** (`dev_set --> yolo`),
Mermaid **silently ignored** `direction LR` in Module 1 while still honouring it in
Module 2. I measured it:

| Version | M1 inner layout | M2 inner layout |
|---|---|---|
| Your draft | LR, dx=722 dy=0 | LR, dx=673 dy=0 |
| First correction | **TB, dx=0 dy=70** | LR, dx=1112 dy=0 |

This is a documented Mermaid limitation: an edge crossing a subgraph boundary at an inner
node causes the `direction` statement to be dropped.

**Fix:** removed the `direction` overrides entirely and let the whole graph flow `TD`.
Now both modules run downward consistently, and the two branches sit at the same height
(`cctv` and `fusion` both at y=183) feeding `paired` at y=303. Symmetric and predictable.

If you want the side-by-side look back, keep the extra nesting **and** link only to the
subgraph — but then you cannot also draw a precise arrow out of an inner node. For a
thesis figure, correct wiring matters more than horizontal packing.

---

## Files

| File | What it is |
|---|---|
| `thesis_figures/mermaid/fig01_system_overview.mmd` | **corrected, validated — use this** |
| `thesis_figures/mermaid/_original_draft_superseded.mmd` | your draft, kept for comparison |

Render it at **https://mermaid.live**, or paste into a GitHub / Notion / Obsidian markdown
code block tagged `mermaid`.

**Note on my validation:** I rendered headlessly with jsdom, which has no real text
measurement, so my box sizes were approximated. The **syntax and graph structure are
verified**; the visual spacing will be computed properly by a real renderer. Always
preview in mermaid.live before putting it in the thesis.

---

## Which version to use where

| Purpose | Use |
|---|---|
| Thesis PDF / Word, printed | `thesis_figures/fig01_system_overview.svg` or `.png` — precise typography, controlled layout |
| GitHub README, Notion, live editing | `thesis_figures/mermaid/fig01_system_overview.mmd` |
| Slides | the PNG, or the Mermaid render exported to SVG |

The hand-authored SVG and the corrected Mermaid now describe **the same pipeline**. Keep
them in sync: if you change one, change the other.
