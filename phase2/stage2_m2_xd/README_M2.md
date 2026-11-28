# MODULE 2 — XD-Violence
## Folder guide, and the decision about the Abuse class

**Folder:** `phase2\stage2_m2_xd\`
**Purpose:** everything Module 2 needs lives here and nowhere else. Nothing in
this folder touches Phase 1, Module 1, or the frozen exports.

---

## 1. WHAT LIVES HERE

| File | What it is |
|---|---|
| `m2_cell_20_5fold_v3.py` | **the only Module 2 script.** 5-fold, film-disjoint, 7-class head. Cell 20. |
| `runs_m2_v3/` | created by the script: `m2_5fold_report.json` with every number and setting |
| `README_M2.md` | this file |

Inputs are read-only and live outside this folder:

| Input | Path |
|---|---|
| the combined pack | `phase2\packs\xd_pack_v2.npz` (161.3 MB, 4,463 videos) |
| its manifest | `phase2\packs\pack_v2_manifest.json` |

---

## 2. THE STOPPING RULE — check this before trusting any number

Phase 1 used 5 folds. A fold split is only legitimate if **every class has at
least `n_folds` distinct source films**.

Current counts in the pack:

| Class | clips | films | 5 film-disjoint folds possible? |
|---|---:|---:|---|
| Normal | 2,348 | many | yes |
| Fighting | 484 | many | yes |
| Riot | 473 | many | yes |
| CarAccident | 468 | many | yes |
| Explosion | 358 | many | yes |
| Shooting | 294 | many | yes |
| **Abuse** | **38** | **few** | **NO** |

**Rule:**

```
if every class has >= 5 distinct films   ->  run 5 folds, exactly like Phase 1
else                                     ->  the 5-fold protocol is not valid
```

The script prints this table itself. Read it before reading the F1.

---

## 3. THE ABUSE DECISION

### Why dropping it is defensible

Abuse is **0.85%** of the dataset (38 of 4,463 clips). With that few films it
cannot occupy 5 folds without either leaking a film or leaving a fold with zero
Abuse clips, which makes macro-F1 undefined.

### Why it is also a trap

On the clearly-labelled fixture, dropping Abuse moved macro-F1 from
**0.6096 to 0.7148** — a gain of **0.105** — while every other class stayed
exactly where it was. That is not the model getting better. It is the metric
paying you for deleting the hardest class.

**Therefore:**

| Rule | Consequence |
|---|---|
| Never present 6-class F1 as the primary result | It is a different task, with a different chance baseline (1/6 = 0.1667 vs 1/7 = 0.1429) |
| Always report the class count in the same sentence as the F1 | "macro-F1 0.71 over 6 classes" is honest; "macro-F1 0.71" is not |
| Prefer `--min-class 100` over a hidden drop | The script prints exactly what it removed and writes it into the report |
| Report weighted-F1 too when any class is dropped | It barely moves (0.7793 on the fixture), which proves the change was cosmetic in aggregate terms |

### The recommended protocol

```
Primary   : 7-class, macro-F1, whatever fold count the film census allows.
            If it must be 4 folds, say "4-fold" in the same sentence.
Secondary : 6-class, --min-class 100, clearly labelled "Abuse excluded (n=38)".
Both      : report weighted-F1 alongside macro-F1.
```

Run both. They answer different questions, and having both is stronger than
having either alone.

---

## 4. COMMANDS

```powershell
# the primary run — 7 classes, whatever fold count is legal
%run D:/mou-129/thesis_project/phase2/stage2_m2_xd/m2_cell_20_5fold_v3.py

# the secondary run — Abuse excluded, clearly labelled
%run D:/mou-129/thesis_project/phase2/stage2_m2_xd/m2_cell_20_5fold_v3.py --min-class 100

# smoke test before either (2 minutes)
%run D:/mou-129/thesis_project/phase2/stage2_m2_xd/m2_cell_20_5fold_v3.py --limit 300 --folds 2 --epochs 10
```

Useful flags:

| Flag | Effect |
|---|---|
| `--pool topquarter` | Phase-1 compatible pooling (default) |
| `--pool concat` | 16 rows per video instead of 1 |
| `--folds N` | request N folds; the script lowers it if the film census forbids N |
| `--min-class N` | drop classes with fewer than N clips and log the change |
| `--limit N` | smoke test on N random videos |
| `--quiet` | no per-epoch lines |

---

## 5. WHAT THE SCRIPT GUARANTEES

| Guard | Behaviour |
|---|---|
| **Film leakage** | `StratifiedGroupKFold` on `film_key`; the run **aborts** if any film appears on both sides of a fold |
| **Fold feasibility** | if the smallest class has fewer than N films, N is reduced and logged |
| **Empty fold side** | warned per fold, so a zero-support class is never hidden inside an averaged number |
| **Pooled features** | refused; per-clip rows `(N, 16, 1280)` are mandatory |
| **Unit mixing** | macro-F1 is always reported next to its own chance baseline and its own class count |

---

## 6. HOW TO READ THE RESULT

```
OOF macro-F1        : 0.XXXX
chance (1/7)        : 0.1429
lift over chance    : X.XXx
Phase-1 reference   : 0.282549 (14-class, chance 0.0714, 3.96x)
```

**Never** put the Phase-1 number and this number in the same column. They are
different label sets. The honest comparison is **lift over chance**, and even
that must be stated as such.

---

*This folder is the single home for Module 2. Any future M2 code goes here too.*
