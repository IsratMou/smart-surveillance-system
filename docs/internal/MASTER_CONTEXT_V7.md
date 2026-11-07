# CURRENT STATE — 2026-11-07 (final) — EXPERIMENTAL PHASE COMPLETE; WRITE-UP PHASE

> **This block is authoritative.** Everything below the first `# HISTORICAL RECORDS`
> marker is a superseded snapshot, including the V6, V5 and V3 CURRENT STATE blocks.
> Where they conflict, **this block wins**.
>
> Every number here traces either to a cell that ran on the Windows lab whose output was
> pasted back and arithmetically cross-checked, or to a direct measurement of a public
> annotation file whose SHA-256 is recorded. Nothing is estimated, simulated or projected.

---

## Version note

- **V7** (this file) = new CURRENT STATE + the **entire V6 body preserved byte-identical**.
- **V6** = post-replication CURRENT STATE + entire V5 body byte-identical.
- **V5** = post-closeout CURRENT STATE + entire V3 body byte-identical.
- **V4 was never uploaded.** `INDEX_UPDATED_CONTEXT_2026-11-06.md` references
  `THESIS_MASTER_CONTEXT_V4_updated.md`, never provided and never read. Numbering skips
  it deliberately. If V4 ever surfaces, merge only its unique content into a V8.
- Chain of preservation: **V3 ⊂ V5 ⊂ V6 ⊂ V7**. Nothing has been deleted at any step.

---

## 1. Immediate state — nothing is pending, and nothing should be run

**No code is pending. No lab run is unfinished. No experiment is authorised.**

The experimental phase is **closed**. Three independent lines of investigation have now
converged on the same conclusion, and the remaining work is **writing**.

| Idea investigated | Outcome | Reference |
|---|---|---|
| A larger / attention-based fusion head (M3-TAN) | **No headroom** — a 0-parameter rule already beats every trained variant | §2 below |
| Adding the weapon channel to behaviour | **No reliable gain** across 5 pre-declared seeds | V6 §2–3 |
| Cleaning weak labels with public UCA temporal annotation | Removes only **22.8%**; best route covers **54.3%** of videos | §3 below |

**If the user asks "what next?" or "which cell do I run?" the answer is: none.**
The single next action is to take **`SUPERVISOR_STATUS_REPORT_v3_2026-11-07.md`** to the
supervisor and obtain agreement to write up as **Option A + D**. Do not offer a menu of
new experiments. Do not re-propose anything in the table above.

Completed since the V6 CURRENT STATE:

1. **`M3-TAN-DIAG-01-v1` RAN on the lab, SUCCESS, 0.02 s, CPU, 0 params fitted, 0 training
   runs.** A parameter-free analytic rule matched or beat every trained model. See §2.
2. An external **M3-TAN v1** architecture proposal was audited and **recommended against**
   on evidence. Parameter count corrected (944, not 928), a Stage-F scale mismatch was
   demonstrated, and the novelty claim was found **unsupported** by prior work. See §2.6.
3. **UCA temporal annotation was investigated and rejected.** The real public
   `UCFCrime_Train.json` was downloaded and measured directly. **Module 2 was NOT
   reopened.** See §3.
4. Three documents were written as **new versions**, nothing overwritten:
   supervisor report **v3**, handoff **v5**, and this master context **V7**.

---

## 2. The decisive Module 3 result — a 0-parameter rule beat every trained model

`M3-TAN-DIAG-01-v1` · workspace cell `M3_tan_diag.py` · lab dir `m3_tan_diag_v1\` (4 files)
**RAN, SUCCESS. Do not re-run.**

### 2.1 What was computed

The 3-tier taxonomy is a fixed a-priori coarsening of the 14 behaviour classes, so a tier
score can be produced with **no learning at all**. Two rules were declared in the cell
**before** scoring:

- **RULE 1 — declared PRIMARY:** sum the 14 behaviour probabilities within each tier,
  take the argmax tier.
- **RULE 2 — declared SECONDARY:** take the argmax behaviour class, use its tier.

Both have **zero fitted parameters**, no randomness, and therefore **zero seed variance**.

### 2.2 Result

| Method | Params | Pooled OOF macro-F1 | Accuracy |
|---|---|---|---|
| **RULE 1** (primary) | **0** | **0.495637** | 0.543233 (289/532) |
| **RULE 2** (secondary) | **0** | **0.507525** | 0.541353 |
| B0 trained MLP, seed 42 | 1,059 | 0.482321 | — |
| W1 trained MLP, seed 42 | 1,283 | 0.500289 | — |
| B0 five-seed mean | 1,059 | 0.488585 | — |
| W1 five-seed mean | 1,283 | 0.486566 | — |

- **RULE 1** beats B0 **3/5** seeds and W1 **3/5** seeds.
- **RULE 2** beats B0 **5/5** and W1 **5/5** → **beats all ten trained runs.**
- Best trained score anywhere = **0.500289**; RULE 2 leads it by **+0.007236**.
- Scaled by the measured seed SD **0.015042**: RULE 2 − B0 mean **+0.018940 (+1.26 SD)**;
  RULE 2 − W1 mean **+0.020959 (+1.39 SD)**.
- Agreement: R1↔R2 **473/532**; R1↔B0 **299/532 (56.2%)**; R1↔W1 **302/532 (56.8%)**.
- Cell verdict: **`COMPARABLE_TO_TRAINED_HEAD`**.

### 2.3 Per-fold and confusion

| Fold | R1 | R2 | B0 | W1 |
|---|---|---|---|---|
| 1 | 0.495990 | 0.493557 | 0.450599 | 0.443846 |
| 2 | 0.419166 | 0.453318 | 0.425730 | 0.443009 |
| 3 | 0.560263 | 0.536737 | 0.550251 | 0.631430 |
| 4 | 0.492618 | 0.512698 | 0.486070 | 0.391319 |
| 5 | 0.481838 | 0.516737 | 0.460337 | 0.471989 |

RULE 1 confusion, rows = true LOW/MEDIUM/HIGH:

```
[ 26, 12,  38]
[  8, 76, 106]
[ 15, 64, 187]
```

Per-tier P/R/F1: LOW .5306/.3421/.4160 (n=76); MEDIUM .5000/.4000/.4444 (n=190);
HIGH .5650/.7030/.6265 (n=266). **38/76 = 50% of LOW videos are called HIGH.**

### 2.4 Structural bias — recorded hypothesis, NOT tested

HIGH sums **7** columns, MEDIUM **5**, LOW **2**. Under a uniform behaviour distribution
the sums give HIGH .500 / MEDIUM .357 / LOW .143 **before any evidence**. This plausibly
explains the low LOW recall. A **mean-normalised** variant (divide by tier size) was noted
but **NOT pre-declared** → on these 532 it is **exploratory only, never confirmatory**.

### 2.5 Interpretation and hard boundaries

**The fusion head was never the bottleneck.** The earlier +0.018 weapon "gain" was a
difference between two models **each worse than a free rule**. The ceiling is **M2's
behaviour-score quality**, not the combiner.

Boundaries that must survive into every document:

- These are **NOT risk performance**. The tiers are a deterministic coarsening of the
  same 14 classes. **Never compare with 0.282549.**
- **RULE 2 stays SECONDARY.** It scored best; promoting it to "our method" after seeing
  results is post-hoc selection, exactly what pre-registration exists to prevent.
- This does **not** mean the system works.
- **Never** say the weapon channel carries zero information: the real-weapon mean
  (−0.002019) was **above** both noise controls (−0.009534, −0.034326).

### 2.6 M3-TAN was NOT built — recommended against on evidence

Defects found in the imported proposal:

- **944 parameters, not 928.** FFN 8→16→8 is 280, not 296; attention biases 4×8=32 were
  omitted. It also lists 1,059 for both arms, but W1 (21-D) is **1,283**.
- **Stage-F scale mismatch:** `log_z` std ≈0.75 vs `attn_logit` std ≈0.33. At gate 0.047
  **and** 0.5 the output matches sum-argmax 100% of the time; only at 0.95 does it drop to
  50%. Would need standardised `log_z` or a learned temperature.
- **"Never worse than linear in the limit" is FALSE** — true only at initialisation.
  Correct wording: "initialised at the analytic baseline".
- "Structurally 10× more sophisticated" is unsupported.
- **Novelty claim UNSUPPORTED.** Taxonomy-aware attention with label embeddings as queries
  is established prior work: Peng et al. 2019 (arXiv:1906.04898); HJCL 2024 (GAT-enhanced
  label embeddings used as queries over input representations); Label-Oriented
  Hierarchical Attention 2022 (DOI 10.25236/ajets.2022.050111); HiMatch 2021; LSAN 2019;
  also HiAGM, AttentionXML, HTrans, HTCInfoMax. **Set Transformer (Lee et al. 2019)** is
  the correct architectural ancestor to cite.
- Safe wording if ever described: "a taxonomy-aware attention head **adapted to**
  multimodal rule-based tier fusion" — never "novel" or "unpublished".
- **Not leakage** (analysed and cleared): using the frozen a-priori taxonomy as a
  structural prior, and embeddings indexed by the *public* `bf` column order.

`M3_arch_candidates.py` (Gated / FiLM / CLRResMLP defs, synthetic self-tests ALL PASS)
was **never run on lab data and produces no results**. Superseded — do not run.

Artifacts `m3_tan_diag_v1\`: JSON `2b1ca4fc211a660b` (4,976 B), CSV `11e3ad0ce56d9e76`
(50,481 B), MD `3adbd0e02a568a89` (2,778 B), MANIFEST `2cc8bc3c13dc0109` (859 B).
Analysis: **`M3_ANALYTIC_BASELINE_FINDINGS_2026-11-07.md`** (8 sections, thesis-ready prose).

---

## 3. UCA temporal annotation — investigated and REJECTED

**No lab run. No GPU. No training. Module 2 was NOT reopened.**

### 3.1 Correction of record — an earlier claim is WITHDRAWN

The statement **"UCF-Crime training videos have no temporal annotation"** is **withdrawn**.
It is true only of the **official** annotation file, which covers the test split only.
**UCA (UCF-Crime Annotation, CVPR 2024)** manually re-annotated **1,854 of 1,900** videos
**including the training split**, with event start/end times at **0.1 s** precision.

- Official repo: **`Xuange923/Surveillance-Video-Understanding`**, folder
  `UCF Annotation/json/`. (The paper also links `UCA-dataset`; the project page above is
  the one verified.)
- Files present there: `UCFCrime_Train.json`, `UCFCrime_Val.json`, `UCFCrime_Test.json`,
  `revised_en_UCFCrime_Train.json`.
- **Only `UCFCrime_Train.json` was downloaded. `UCFCrime_Test.json` was NEVER downloaded**
  and is absent from the workspace (verified).
- Corpus coverage per abnormal class is 96–100%; training normals 764/800.
- Reference: Yuan et al., *Towards Surveillance Video-and-Language Understanding*,
  CVPR 2024, arXiv:2309.13925.
- **FS-UCF-Crime** (interval-level training annotations) is real but **still unreleased**
  — Zenodo record 21336651 is a placeholder. Not usable.

### 3.2 What the file actually contains — measured

| Property | Value |
|---|---|
| File bytes | 3,091,246 |
| SHA-256 | `0df6a6e5e1e1b17b87e229edb865c9dea3e23505fd29256a894660687ff4eba2` |
| Videos | 1,165 (576 abnormal / 589 normal) |
| Intervals | 15,677; mean 13.5/video, median 6, max 1,179 |
| Interval length | mean 16.92 s, median 10.90 s, min 0.20 s; **0** non-positive |
| Intervals past video duration | **0** |
| Key format | bare basenames, **no `.mp4` suffix** (e.g. `Abuse001_x264`) |
| Overlap | **316/576** abnormal videos, mean **1.21x** (all videos 606/1,165, 1.24x) |
| **Union coverage, abnormal timeline** | **77.2%** (normal 75.0%) |

**UCA is dense captioning, not anomaly localisation.** Annotators described *all* events,
so intervals cover most of the video. **Any consumer must take a union** of intervals or
it will double-count overlapping seconds.

Worked example — `Robbery001_x264`, 33.0 s, 9 intervals: the knife/robbery is ≈15.6–23.1 s,
but UCA also marks *"the man looked around and scratched his arm"* and *"the counter is
empty"*. UCA says **what is happening**, not **which part is the crime**.

### 3.3 Three routes measured (keyword lists CRUDE, declared as such)

| Route | Idea | Result |
|---|---|---|
| **A** | Any interval → crime | timeline still **77.2%** → noise removed only **22.8%** |
| **B** | Only clearly innocuous → NOT-crime | removes **8.1%**; crime-ish 30.8%; **62.0% ambiguous** |
| **C** | Only intervals naming the class | timeline → **33.5%**, matches only **313/576 (54.3%)** |

Route B's **62.0% ambiguous segments must be IGNORED in the loss — never labelled normal.**
Route C leaves **263 videos with no positive label at all**.

Route C per-class match rate: Arson 100%, Arrest 95%, Robbery 82%, Assault 76%,
Fighting 59%, Shoplifting 57%, Burglary 55%, Abuse 53%, RoadAccidents 44%, Shooting 42%,
Vandalism 30%, Explosion 29%, **Stealing 5% (3/66)**.

> **Do not misquote 18.2%.** That is Route C averaged over *all* abnormal videos with
> unmatched scored as zero. It is **NOT** a noise-reduction figure — it mixes "correctly
> narrowed" with "no label produced". The honest pair is **54.3% coverage** and
> **33.5% timeline on the covered part**.

### 3.4 Why intent-defined classes fail — structural, not a keyword bug

`Stealing002_x264` captions: *"the man in green ... squatted down and put his hand over
the tire"*, *"the man in black ... touched the trunk lid"*. Nobody wrote "steal".

**The class name encodes an intention; the caption encodes a visible motion.** Stealing,
Shoplifting and Burglary are intent-defined and cannot be recovered by keyword matching.
Fighting / Explosion are motion-defined and match far better. This is a structural limit
and a plausible reason those classes are hard for an appearance-feature video model.

### 3.5 Side finding — independent evidence of UCF-Crime label noise

Of **31** videos labelled `Shooting`, **8** have no caption mentioning any weapon (broad
list including the bare word "gun"). `Shooting002_x264` in full is described as
*"Three men hugging each other"*, *"Five people talking to each other"*,
*"Five people fighting with each other"*. The dataset calls it **Shooting**; two human
annotators describe a **fight**.

**A narrower keyword list gave 18/31 — that number is WITHDRAWN. Use 8/31.**

This is evidence from **outside our own pipeline** that some UCF-Crime video-level labels
are wrong, and it helps explain the low per-class F1 for Shooting (.11) and Assault (.08).

### 3.6 Decision and reasoning

**Do not retrain Module 2 on UCA intervals.**

1. The simple route removes only **22.8%** — does not justify a full retrain plus a new
   evaluation chain.
2. The better route covers **54.3%**; 263 videos would be dropped or special-cased, which
   **breaks the paired comparison** against the frozen baseline.
3. A sentence→class mapper introduces **new, unmeasured** label noise — replacing one
   noise source with another.
4. Temporal labels add **no new independent scenes**. **38 videos/class remains binding.**

If ever revisited, the only defensible version: a **semantic** mapper (LM or sentence
embeddings), hand-validated on a sample **before** any training, ambiguous segments
**ignored in the loss**, pre-registered, same 5 folds, multiple seeds, one primary metric,
new exclusive directory, M2 export still frozen as reference. Estimated cost if pursued:
~10–15 h if cached clip timing is recoverable, ~20–30 h plus 10–20 h GPU if re-decoding is
needed. **These are estimates, not measurements.**

### 3.7 Scope and safety

No GPU, no training, no video decode. No sealed test data read; **`test_001` untouched**.
`UCFCrime_Test.json` never downloaded. No frozen artifact modified. **Module 2 remains
CLOSED and hash-pinned**; the existing M3 chain remains a valid record of that baseline.

**No number in §3 is a performance metric.** All are properties of an annotation file and
must **never** be compared with 0.282549.

Workspace: `UCA_noise_feasibility.py` (reproducible, all three routes),
`UCA_feasibility_output.txt`, `uca_source/UCFCrime_Train.json`,
**`UCA_TEMPORAL_FEASIBILITY_FINDINGS_2026-11-07.md`** (10 sections, thesis-ready prose).
`M2_uca_feasibility.py` (lab-side overlap + cache-timing check) was delivered but **never
run** and is now **optional** — full overlap would not change the verdict, because the
limitation is in *what* UCA annotates, not *how many* of our videos it covers.

---

## 4. Standing constraints — additions in V7 (all earlier constraints still active)

Everything in the V6 constraint list remains in force. **New, explicit:**

- **Do not build M3-TAN** or any wider/deeper fusion head. §2 shows a 0-parameter rule
  already beats every trained variant, so added capacity has no headroom.
- **Do not promote RULE 2** to "our method". Declared secondary; promoting it after seeing
  results is post-hoc selection.
- **Do not treat the mean-normalised tier rule as confirmatory.** Not pre-declared →
  exploratory only on these 532.
- **Do not retrain M2 on UCA intervals.** Measured and rejected (§3).
- **Do not download `UCFCrime_Test.json`.** Only the TRAIN annotation file was obtained.
- **Do not re-propose** multi-seed replication (done), M3-TAN (rejected), keyword-based UCA
  relabelling (rejected), or D2MIL / TLMA / CDL / pseudo-labels (assessed, not applicable).
- **Only two resources would justify new experiments**, neither currently available:
  **CCTV-domain weapon images**, or **human risk annotators**.
- **If the user is unsure what to do, give one action, not a menu:** show supervisor
  report v3 and ask for agreement to move to writing.

---

## 5. Current document set (all newer versions; nothing overwritten)

| File | Role |
|---|---|
| `SUPERVISOR_STATUS_REPORT_v3_2026-11-07.md` | **Teacher-facing, easy English, 17 sections — the one to show the supervisor.** New §16 (analytic rule) and §17 (UCA) |
| `HANDOFF_NEW_CHAT_v5_2026-11-07.md` | Chat handoff. New §6.9 (analytic rule), §6.10 (UCA); §0.4 rewritten to "write, don't run" |
| `THESIS_MASTER_CONTEXT_V7_2026-11-07.md` | **this file** |
| `M3_ANALYTIC_BASELINE_FINDINGS_2026-11-07.md` | Analytic-rule findings, per-seed head-to-head, thesis-ready prose |
| `UCA_TEMPORAL_FEASIBILITY_FINDINGS_2026-11-07.md` | UCA feasibility, 3 routes, intent-vs-motion, label-noise evidence |
| `M3_SEED_REPLICATION_FINDINGS_2026-11-07.md` | Five-seed findings + 2 wording corrections |
| `ASSESSMENT_NEW_METHODS_2026-11-07.md` | Why D2MIL / TLMA / CDL do not apply to this 14-class task |
| `M3_ARCHITECTURE_DESIGN_2026-11-07.md` | Architecture note — **superseded by §2, do not act on** |

Superseded but retained as records: supervisor v1/v2, handoff v3/v4, master context
V3/V5/V6, `THESIS_RESULTS_AND_CLAIMS_v1.md`.

**Still not refreshed with §2–3:** `THESIS_RESULTS_AND_CLAIMS_v1.md` (pre-replication).
If thesis writing begins, write a **v2** rather than editing v1.

---

## 6. Thesis contribution — seven claimable findings

The performance target was **not met**. This is a **target-not-met plus valid negative
findings** outcome, **not** "the project failed". Claimable:

1. A complete, reproducible, hash-pinned three-module pipeline.
2. A pre-registered evaluation protocol with leakage guards, one outer scoring pass, one
   declared primary metric.
3. A measured **cross-domain detector transfer failure** (mAP50 .915 on weapon photos →
   100% any-weapon flag on CCTV, near-chance semantic alignment).
4. A demonstration that an apparent fusion gain can be **non-robust** (bootstrap,
   fold-stability, McNemar, two noise controls).
5. A **single-seed risk demonstration**: across 5 pre-declared seeds the gain vanished
   (mean −0.002019) and the original seed was the **maximum** of the five.
6. A **parameter-free baseline that beats the trained head**, establishing the bottleneck
   as upstream feature quality rather than fusion capacity.
7. A **quantified feasibility study of temporal supervision**, including the
   intent-vs-motion limitation and independent evidence of source-label noise (8/31).

**Forbidden phrasings** (unchanged plus new): real-world risk measurement; robust weapon
benefit; any 3-tier vs 14-class comparison with 0.282549; rule-based tiers as ground-truth
risk labels; "OOF weapon features" (use **out-of-fold-aligned applied detector scores**);
safety / deployability / zero-overfit / guaranteed-accuracy claims; any result from the
sealed test; Head-B AP .990 as a headline; **RULE 2 as "our method"**; the mean-normalised
rule as pre-registered; **M3-TAN as novel**; **UCA as adopted or M2 as reopened**.

Hash wording remains: **"CSV/NPZ hash-verified against contract; contract/audit/addendum
loaded and cross-checked"** — never "4/4 hashes match". M1-image ↔ UCF-source
disjointness remains **UNVERIFIED**. Join on `video_id` bare basenames. Rule-derived
targets are **rule-based labels**, never ground truth.

---

## 7. One-paragraph summary

Module 2 is closed at 14-class pooled OOF macro-F1 **0.282549** (target 0.50–0.70 **not
met**). The applied weapon detector fails to transfer to UCF. Module 3's pre-registered
weapon ablation gave **+0.017968** at seed 42, which a five-seed replication showed **does
not replicate** (mean **−0.002019**, positive 2/5, seed 42 the maximum). A final
**0-parameter analytic rule** then scored **0.495637 / 0.507525**, **beating all ten
trained runs** and proving the fusion head was never the bottleneck — so the proposed
M3-TAN attention head was **not built**. A separate measured feasibility study found that
public **UCA temporal annotations remove only 22.8%** of weak-label noise (best route
covers **54.3%** of videos), because UCA is a captioning dataset whose intervals already
cover **77.2%** of abnormal video; **Module 2 was therefore not reopened**. That study also
produced independent evidence of source-label noise: **8 of 31** `Shooting` videos have no
weapon mention in any human caption. All artifacts are hash-verified, the sealed test is
untouched, and **the experimental phase is complete**. The defensible contribution is
methodological and diagnostic, and the next action is **writing**.

---

# HISTORICAL RECORDS — everything below this line is a superseded snapshot

> Includes the V6 CURRENT STATE (post-replication), the V5 CURRENT STATE
> (post-closeout) and the V3 body. All are preserved byte-identical below.
> Where they conflict with the block above, **the block above wins**.

---

# CURRENT STATE — 2026-11-07 (late) — MODULE 2 CLOSED; MODULE 3 CLOSED; SEED REPLICATION COMPLETE

> **This block is authoritative.** Everything below the `# HISTORICAL RECORDS` marker is
> a superseded snapshot, including the earlier 2026-11-07 CURRENT STATE from V5. Where
> they conflict, **this block wins**.
>
> Every number here traces to a cell that ran on the Windows lab whose output was pasted
> back and arithmetically cross-checked. Nothing is estimated, simulated or projected.

---

## Version note (important)

- **V6** (this file) = new CURRENT STATE + the **entire V5 body preserved byte-identical**.
- **V5** = the 2026-11-07 CURRENT STATE written after Module 3 closeout, plus the entire
  V3 body preserved byte-identical.
- **V4 was never uploaded.** `INDEX_UPDATED_CONTEXT_2026-11-06.md` references
  `THESIS_MASTER_CONTEXT_V4_updated.md`, which was never provided and never read. The
  numbering skips it deliberately rather than inventing a conflicting "V4". If V4 ever
  surfaces, merge only its unique content into a V7.
- Chain of preservation: **V3 ⊂ V5 ⊂ V6**. Nothing has been deleted at any step.

---

## 1. Immediate state — nothing is pending

**No code is pending. No lab run is unfinished. No step is half-done.**

Completed since the V5 CURRENT STATE:

1. An external proposal (D2MIL / TLMA / CDL / pseudo-labels / augmentation) was assessed
   against this project's actual code. Verdict: the papers are real but solve **binary
   frame-level AUC**, not our **14-class macro-F1**. One idea partly adaptable, one
   already implemented, eight not applicable. Recorded in
   `ASSESSMENT_NEW_METHODS_2026-11-07.md`. **Module 2 was NOT reopened.**
2. A **five-seed replication** of the Module 3 ablation was pre-registered and executed:
   `M3-SEEDREP-PREREG-01-v1` → `M3-SEEDREP-FIT-01-v1`. Both **RAN, SUCCESS**.
3. Three documents were refreshed as **new versions** (nothing overwritten):
   handoff **v4**, supervisor report **v2**, and this master context **V6**.

**The next session must not re-run anything marked RUN.** The replication is finished;
do not add seeds to it.

---

## 2. THE HEADLINE NEW RESULT — the single-seed gain did not replicate

The closed Module 3 ablation used one seed (42) and reported a weapon delta of
**+0.017968**. The identical frozen recipe was repeated across five declared seeds.

| Seed | B0 | W1 | delta (W1−B0) | perm control | rand control |
|---|---|---|---|---|---|
| **42** | 0.482321 | 0.500289 | **+0.017968** | −0.019019 | −0.045654 |
| 43 | 0.499892 | 0.496714 | −0.003178 | −0.003889 | −0.009321 |
| 44 | 0.474747 | 0.457902 | −0.016845 | −0.007565 | −0.013472 |
| 45 | 0.485903 | 0.493640 | +0.007737 | +0.005886 | −0.064669 |
| 46 | 0.500061 | 0.484284 | −0.015777 | −0.023083 | −0.038512 |
| **mean** | **0.488585** | **0.486566** | **−0.002019** | **−0.009534** | **−0.034326** |

- Mean delta **−0.002019** (essentially zero, slightly negative)
- Sample SD (ddof=1) **0.015042**; population SD (ddof=0) **0.013454**
- Range **−0.016845 … +0.017968**
- Positive in **2/5** seeds; sign **not stable**; range covers zero

**CRITICAL OBSERVATION: seed 42 is the MAXIMUM of the five deltas.**
Ranking: 42 (+0.017968) > 45 (+0.007737) > 43 (−0.003178) > 46 (−0.015777) > 44 (−0.016845).
The originally reported gain came from the **most favourable seed in the set**. The
seed spread (0.015) is comparable to the gain itself (0.018).

**Balanced wording — mandatory.** The real weapon mean (−0.002019) sits **above both
controls** (perm −0.009534, rand −0.034326), so real weapon scores were **less harmful
than noise**. "Weapon carries zero information" is still too strong. The supported
statement is:

> **No reliable weapon-enabled improvement. The single-seed gain did not replicate
> across five pre-registered seeds, and the original seed was the most favourable of
> the five.**

**Verdict UNCHANGED:** `NOT_ROBUST`, `CLOSED_FOR_CURRENT_MODULE3_SCOPE`. The replication
**strengthens** it; it does not reopen anything.

---

## 3. Replication protocol (as executed, for the record)

- **Data:** the frozen 532-video UCF-Crime paired table only. **No new data.**
  No ShanghaiTech, no external corpus, no new decode, no new labels. Module 2 read-only.
- **Seeds:** `[42, 43, 44, 45, 46]`, declared **before** any fit. All five reported.
- **Arms:** B0 (14-D), W1 (21-D), W1perm (21-D), W1rand (21-D).
- **Fits:** 5 seeds × 4 arms × 5 frozen folds = **100**, CPU only, **256.9 s**.
- **Only the seed varies.** Seed formulas identical to the frozen cells:
  `inner = seed*1000 + fold`, `refit = seed*2000 + fold`,
  perm RNG `default_rng(seed+777)`, noise RNG `default_rng(seed+888)`.
- **Recipe (unchanged):** MLP [32,16] ReLU dropout 0.2 out 3; AdamW lr 0.001 wd 1e-4;
  epochs_max 200; early stop on inner-val macro-F1 patience 20; batch 16; inverse
  inner-train tier-frequency weights; inner stratified 20% for epoch selection only,
  then refit on full outer-train for that count; score outer-val once.
- **Primary estimand:** mean across seeds of the per-seed **pooled OOF macro-F1** delta.
- **No significance threshold declared. No selection. No promotion.**
- **Leakage guards:** `class_name`, `class_idx`, `y_binary`, `fold` never enter X.

### Anchor gate — PASSED

Seed 42 had to reproduce the closed run before any new seed was interpreted:

| Quantity | Recorded | Reproduced | Diff |
|---|---|---|---|
| B0 | 0.482321 | 0.482321 | 4.9e−07 |
| W1 | 0.500289 | 0.500289 | 1.4e−07 |
| W1perm | 0.463302 | 0.463302 | 0 |
| W1rand | 0.436668 | 0.436668 | 0 |

All eight input hashes were re-verified against the pre-registration manifest before
fitting and matched, including paired CSV `99de247bf71d146e` and NPZ `c5f96770479b1bfd`.

### Two uncertainties — never merge

| Type | Measures | Value |
|---|---|---|
| Seed spread | training stochasticity, fixed 532 videos | SD 0.015042 |
| Video bootstrap | sampling of videos, seed fixed | 95% CI [−0.023398, +0.059039] |

Both the seed-42 delta and the five-seed mean fall inside the bootstrap CI. Neither is a
p-value for the other. They answer different questions and must be reported separately.

---

## 4. Module 2 — authoritative, frozen, do not touch (unchanged)

- Export `mod2_oof_predictions_v1.csv`, **532 × 53**; folds **107/107/106/106/106**;
  38 normal / 494 abnormal.
- `reference_variant` = `nb5ep / fusion_top_quarter` =
  `0.5*swin_top_quarter + 0.5*clip_only`. Head A 14 classes alphabetical. `swin3d_t` 768-D.
- **Pooled OOF macro-F1 0.282549**, CI [0.2443, 0.3168]; fold mean 0.266176;
  accuracy 0.295113 (157/532). Target 0.50–0.70 **NOT MET**. Holm **0/6**.
  Zero-F1 classes 0/14.
- Head B ROC-AUC 0.896388 / AP 0.990043 — **AP must not be a headline**.
- Sealed A2 (168): accuracy 0.202381, macro-F1 0.193714 — **historical only**.
- Frozen manifest sha256
  `c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311`.
- Nine classes have exactly 50 raw videos → **0 surplus**. Balanced expansion or a fresh
  balanced test set is impossible.
- **Module 2 remains CLOSED.** The replication did not retrain it. Its own seed
  sensitivity is still unmeasured (single seed).

---

## 5. Module 1 — the transfer failure (unchanged)

- Checkpoint `runs/full/weights/best.pt`, 40,526,060 B, md5-12 `e8c1459f78b5`,
  sha16 `3a2598674b7a979b`; val mAP50 0.9152 / mAP50-95 0.6045.
- Isotonic calibration ECE 0.1211 → 0.019. `common.py`: NO_WEAPON=7, AGG_THRESH=0.1, SEED=42.
- `class_map` [Celurit, Golok, Kapak, Pedang, Pisau, Pistol, Senapan] →
  [Gun, Pistol, Knife, Sword, Axe, Sickle, Traditional Cleaver].
- Export `WEXP-GPU-01b-v1`: 532/532, 914.4 s, 64 frames/video, imgsz 640, batch 16,
  35,543 boxes → `wexp_ucf532_applied_v1\`.
- **Saturation:** any-weapon flag **532/532** including all 38 normals; mean 3.120
  classes/video; per-class 0/7 constant; detections in 72.9% of frames.
  Gun 502 (94.4%), Pistol 396, Sword 264, Knife 202, Sickle 162, Axe 80, Cleaver 54.
- **Semantic misalignment:** AUC vs `y_binary` (494/38, a **proxy, not risk**):
  Pistol 0.6594 (strongest class Stealing — incoherent), MAX 0.5622 CI [0.471, 0.653],
  Gun plausible-vs-implausible 0.5656, others ≈0.50; 8 uncorrected comparisons.
- Cause (assistant's own policy error, on record): `raw_conf_min=0.001` + `max_det=300`
  × 64 frames ≈ 19,200 boxes/video, then per-class MAX → clears AGG_THRESH=0.1 almost
  always. **Re-export not needed** — DIAG-02 showed no signal to recover.

---

## 6. Module 3 — the original closed result (unchanged, still the primary record)

- Paired table **532 × 66** = 5 meta + 42 behaviour + 14 weapon + 5 derived;
  532/532 paired; flag sum 1660; constant 0/7.
- Rule-based taxonomy (a-priori, frozen): HIGH(7) Abuse, Arson, Assault, Explosion,
  RoadAccidents, Robbery, Shooting → **266**; MEDIUM(5) Arrest, Burglary, Fighting,
  Stealing, Vandalism → **190**; LOW(2) Normal_Videos_event, Shoplifting → **76**.
- Single-seed result: **B0 0.482321**, **W1 0.500289**, delta **+0.017968**.
  Mean-of-per-fold B0 0.474597 / W1 0.476319 (different estimand).
  Accuracy B0 0.484962 / W1 0.509398 (≠ macro-F1).
- Per-fold deltas −0.006753, +0.017278, **+0.081179**, **−0.094751**, +0.011652 →
  W1 wins 3/5, mean +0.001721, SD 0.063310.
- Bootstrap 10,000 seed 42: 95% CI **[−0.023398, +0.059039]**, spans 0;
  P(delta>0) 0.8046 (**not a p-value**). Sign **p = 1.0000**;
  McNemar exact **p = 0.3351** (187 both-correct, 190 both-wrong, 71 B0-only, 84 W1-only).
- Post-hoc controls (same recipe/seed): W1perm 0.463302 (delta −0.019019);
  W1rand 0.436668 (delta −0.045654). `control_reaches_half_real_delta = False`.
- Verdict **NOT_ROBUST**, status `CLOSED_FOR_CURRENT_MODULE3_SCOPE`.

### CRITICAL CONFOUND — survives every report

`tier = f(class_name)` is **deterministic**. The 3-tier task is a **coarsening** of the
14-class behaviour problem, not independent risk assessment. Its macro-F1 is mechanically
higher than 0.282549 and **MUST NEVER be compared to it**, nor called risk performance.
Replication does not remove this confound.

---

## 7. Cell inventory — RUN vs never-run

### RUN on the lab (16 builds — do NOT re-run)

| # | Build | File | Result |
|---|---|---|---|
| 1 | M2 export INSPECT | `M2_fusion_export_inspect.py` | export present, OK |
| 2 | `WEXP-01c-v1` | `M1_weapon_export_discovery.py` | 0/532 resolved (superseded) |
| 3 | `WEXP-02-v1` | `M1_weapon_export_discovery2.py` | 532/532 READY |
| 4 | `WEXP-GPU-01-v1` | (older build) | **FAILED**, wildcard import, no writes |
| 5 | `WEXP-GPU-01b-v1` | `M1_weapon_export_gpu.py` | SUCCESS 532/532, 914.4 s |
| 6 | `WEXP-DIAG-01-v1` | `M1_export_diagnostic.py` | saturation confirmed |
| 7 | `WEXP-DIAG-02-v1` | `M1_semantic_alignment_check.py` | no usable semantic signal |
| 8 | `M3-FEAT-01-v1` | `M3_paired_features.py` | 532/532, 66 cols |
| 9 | `M3-VERIFY-01-v1` | `M3_verify_and_brief.py` | hashes OK, addendum + briefing |
| 10 | `M3-PLAN-01-v1` | `M3_plan_prereg.py` | plan + draft pre-reg |
| 11 | `M3-PREREG-01-v1` | `M3_prereg_freeze.py` | taxonomy + labels + frozen recipe |
| 12 | `M3-FIT-01-v1` | `M3_fit_prereg.py` | B0 0.482321, W1 0.500289 |
| 13 | `M3-AUDIT-01-v1` | `M3_fit_audit.py` | NOT ROBUST + controls |
| 14 | `M3-CLOSEOUT-01-v1` | `M3_closeout.py` | chain verified, scope CLOSED |
| 15 | `M3-SEEDREP-PREREG-01-v1` | `M3_seedrep_prereg.py` | 5 seeds declared, read-back PASS |
| 16 | `M3-SEEDREP-FIT-01-v1` | `M3_seedrep_fit.py` | 100 fits, anchor PASS, mean −0.002019 |

### Never run — superseded (do NOT run)

`M3_fusion_design_contract.py`, `M3_cell01_pairing_gate.py`,
`M3_phaseA_readonly_preflight.py`. The v1 preflight violated standing constraints
(recursive `rglob`, forbidden-inventory hashing, notebook-output reads) and was retracted.
`M3-DESIGN-01-v1` would create a redundant `m3_design_v1/`; that dir was never created.

### Optional, never run

M2 closeout cells 7 `MOD2-VIS-02-v1` and 8 `MOD2-REPORT-01-v1`.

---

## 8. Standing user requirements (unchanged, never bypass)

- Bangla/English chat; **direct actionable code, minimal back-and-forth**; batch safe work.
- **One cell at a time**; user runs it and pastes output before the next step. User does
  not follow internals and expects the assistant to read context and decide.
- **Teacher-facing documents in EASY ENGLISH**, professional tone, covering context /
  what was done / what was found / what remains.
- User framed the project as "overall project fail korse"; the assistant reframed to
  **target not met + valid negative findings** and said so openly. Keep this framing.
- **Supervisor delegation** — "supervisor said do whats working best" — is **method
  choice only**. It does not authorize risk claims, ground-truth framing of rule-based
  tiers, unsealing `test_001`, reopening Module 2, comparison to 0.282549, or
  safety/deployability claims.
- **No further Module 2 experiments.** Closed, frozen, hash-pinned.
- **Never Run All.** One GPU job at a time; **batch 16** (batch-32 WDDM paging collapse on
  record); trust `nvidia-smi` Memory-Usage only. Restart kernel after a failed cell that
  polluted globals.
- **Never overwrite, delete or rename** existing files/runs/checkpoints/features. New
  exclusive versioned paths, manifests, seeds, hashes. Never rebuild the frozen `grid16` cache.
- **`test_001.txt` sealed** (168 videos, 12/class): no rescoring, re-audit, membership or
  media inspection, checkpoint comparison or tuning. `Anomaly_Test.txt` is not a substitute.
- User **refused** the all-corpus stored-SHA inventory; no bypass via its rows or test
  metadata. The 773 provisional mirror normals were never used and remain unapproved.
- No ShanghaiTech test data, temporal/pixel annotations or pseudo-labels; SHT
  original-training normals for **Head B only**.
- No 15th recognition class, no merged category schema, no hard-gating Head A with the
  uncalibrated binary head.
- **Any new decision rule fitted on the same 532 folds is nominal** unless pre-registered:
  declared recipe, inner-CV selection only, single outer scoring pass, one primary metric,
  reported whatever the outcome.
- **No fusion-alpha sweep** off `best_val_predictions.json`. `sc5f_matched_p2_regularized_headb_v1`
  and `sc5f_sht_ucf_frozen_headb_v1` are **binary Head-B only**.
- **No `.npy` clip-feature files exist**; temporal work must use `.npz` / `swin_clip_logits`.
- Notebook conventions: snake_case, zero-padded serials, never `from common import *` in
  cells defining their own paths, print a `CELL_BUILD` stamp, check the live lab directory
  before choosing a serial, `raise RuntimeError` not `SystemExit`.
- **Honest results only.** No fabricated data/labels/metrics, no test-based selection.
  Synthetic data labelled `synthetic`. Rule-derived targets called **rule-based labels**.
- Do not conflate AUC/accuracy/F1/sensitivity/specificity. No safety, deployability,
  zero-overfit, ≤2%-miss or 90% guarantees. AP 0.990 must not be a headline.
- User has **no additional labeled source-separated data**.

---

## 9. Claim boundaries (updated for the replication)

**Allowed:**
- A complete, reproducible, hash-verified two-module pipeline.
- A pre-registered evaluation with leakage guards, one outer pass, one primary metric.
- A measured **domain-shift failure**: mAP50 0.915 on weapon photos → saturated,
  semantically unaligned on CCTV.
- A **non-robust fusion finding**, now supported by bootstrap CI, fold instability,
  McNemar, two negative controls, **and a five-seed replication**.
- A **measured demonstration of single-seed risk**: the original seed was the maximum of
  five; the mean effect across seeds was −0.002019.

**Forbidden:**
- Any claim that the weapon channel improves risk assessment.
- Any claim that the weapon channel carries **zero** information (controls were worse).
- Comparing any tier macro-F1 to Module 2's **0.282549**.
- Calling tier macro-F1 **risk performance**.
- Calling rule-based tiers **ground truth**.
- Merging seed spread and video bootstrap into one interval or p-value.
- Treating the seed spread as a significance test.
- Adding seeds to the completed replication.
- Any safety, deployability or accuracy guarantee.
- "OOF weapon features" — say **out-of-fold-aligned applied detector scores**.
- "4/4 hashes match" — say **CSV/NPZ hash-verified against contract; contract/audit/
  addendum loaded and cross-checked**.
- M1-image ↔ UCF-source disjointness is **UNVERIFIED** and must stay stated as such.

---

## 10. Corrections issued — do not re-introduce

1. **v1 preflight** violated standing constraints → retracted, never run.
2. **Wildcard import** `from common import *` clobbered paths → `WEXP-GPU-01-v1` failed;
   fixed with isolated `importlib` + path re-pin.
3. **Weapon-flag reasoning:** "0/7 constant → no information" was wrong. The real reason
  is implausible prevalence + failed semantic alignment.
4. **Hash overclaim:** "4/4 hashes match" → only CSV/NPZ were verified against the contract.
5. **`delta > 0.005` → "IMPROVED"** printed by `M3_fit_prereg.py` was **never
   pre-registered**. Retracted in chat, audit, closeout and all documents. Never invent
   significance thresholds post hoc.
6. **Hardcoded-prose bug class:** a hardcoded `resolved=532/532 … folders=14` print and
   hardcoded closeout control prose. Fixed to computed values and conditional branches,
   tested in both branches. **Rule: never hardcode a count or a data-dependent verdict.**
7. **NEW — replication report wording:** the auto-generated control sentence says
   "the gain", inapt because the five-seed mean is negative. Branch logic correct; only
   the word is wrong. Corrected wording is recorded in
   `M3_SEED_REPLICATION_FINDINGS_2026-11-07.md`. The saved report was **not** edited.
8. **NEW — SD label:** the replication pre-registration listed "population std" among
   secondary descriptives, but the cell computed **sample** SD (ddof=1). Both are now
   reported: sample **0.015042**, population **0.013454**. No conclusion affected.

Also on record: two assistant-side mock-fidelity errors were caught and fixed during
replication testing — the mock controls JSON lacked the real `controls` nesting, and the
mock fold assignment was block-wise ( putting only HIGH in fold 1) instead of stratified.
**Mocks must reproduce the real structure, not the assistant's assumptions.**

---

## 11. Technical pitfalls for the next session

- `read_file` cannot open uploaded `.md` (octet-stream) → use `bash` with ranged `sed -n`
  or targeted `grep`; `cat` truncates large docs.
- **Sandbox:** files under `/home/user` persist; **pip packages and `/tmp` do not**.
  Keep harnesses in the workspace; reinstall torch when needed. Static checks ≠ a lab run.
- **Windows-path mocking:** replace the **full module path** via Python
  `.replace(r'D:\mou-129\thesis_project', str(root))`; `sed` on backslashes silently tests
  the MISSING branch.
- **Frozen JSON key names (verified, do not guess):**
  contract file is **`m3_feature_contract_v1.json`** (lowercase);
  recipe lives at **`prereg["model"]`** (not `model_params`), and `early_stopping` is
  **inside** it; `prereg["cv_protocol"]["outer_passes"]`; `prereg["arms"]` is a **list**
  keyed by `arm_id`; `prereg["target"]["taxonomy"]` is `{tier: [classes]}`;
  `fitres["arms"][arm]["pooled_oof_macro_f1"]`;
  `unc["paired_bootstrap"]["delta_ci95"]` is a **2-element list**;
  `ctrl["controls"][name]["pooled_oof_macro_f1"]`.
  Labels come from the **CSV** (`rule_based_risk_idx`), **not** from the NPZ.
  The NPZ holds string arrays → load with `allow_pickle=True`.
- **M2 `video`/`video_id` are bare basenames**; map `class_name` → class folder for media.
- **`build_F` / `aggregate_clip` / `cal_conf` live in `07_fusion_export.ipynb` code cell 0**,
  not `common.py`.
- **Do not enumerate `raw/` or any class folder** — fixed candidate list only.
- `raise SystemExit` in a notebook cell can kill the kernel → use `raise RuntimeError`.
- **Synthetic mock numbers are NOT results.** `_test_m3_mock.py`, `_test_seedrep_mock.py`
  and `_test_seedrep_e2e.py` use random features.
- **Do not regenerate** the frozen M2 export, the `grid16` cache, or any written artifact dir.

---

## 12. Limitations and future work

**Limitations to state in the thesis:**
- No human risk labels; the target is rule-based and deterministic in the behaviour class.
- Only 38 normal videos; proportions on that subset are unstable.
- M1-training-image ↔ UCF-source disjointness **UNVERIFIED**.
- The 532-video development set has been inspected repeatedly; results are nominal.
- Weapon calibration was isotonic on the weapon-dataset validation split; applying it to
  CCTV is out of domain.
- Nine behaviour classes have zero surplus videos.
- Module 3 seed sensitivity is now **measured** (SD 0.015042, sign unstable).
  **Module 2 itself was trained with one seed; its seed sensitivity is unmeasured.**
- Five seeds bound the seed distribution only coarsely; the mean's descriptive standard
  error is 0.006727, which is **not** a pre-registered test and must not be used as one.

**Future work — each needs a NEW approved protocol in a NEW exclusive directory:**
1. Human LOW/MEDIUM/HIGH annotation on source-separated heldout video.
2. A CCTV-domain weapon detector, or weapon training data from surveillance footage.
3. Temporal fusion using `.npz` / `swin_clip_logits` under a separate sequence contract.
4. A balanced, independently labelled test set — currently impossible.
5. Thesis figures: confusion matrices, per-fold delta plot, control comparison,
   **per-seed delta plot** (new, and the most persuasive single figure now available).

**Multi-seed replication is DONE — it is no longer future work.**

**Rejected approach (assessed 2026-11-07):** D2MIL, TLMA, CDL, pseudo-temporal labels and
spatial augmentation were examined and found inapplicable or inadvisable for this
14-class task. All three papers are genuine but measure **binary frame-level AUC**, not
14-class macro-F1; D2MIL's reported gains are +0.22…+1.90 AUC, not +2–5 F1. TLMA needs
raw-frame Sobel motion (unavailable from cached features). CDL needs an external corpus,
two backbones and ~40 refinement steps. Top-k pooling is **already** in the reference
variant, and explicit sparse-bag MIL already scored **worse** (0.267463 vs 0.282549).
Official UCF temporal annotations exist only for the test split → leakage. Adopting any
of them would reopen Module 2 and invalidate the entire Module 3 chain. Full reasoning in
`ASSESSMENT_NEW_METHODS_2026-11-07.md`.

---

## 13. Lab environment and artifact map

**Lab (Windows, not accessible from the assistant sandbox):**
root `D:\mou-129\thesis_project`; subdirs `weapon_detection`, `behavior_recognition`,
`risk_assessment`, `.venv`. UCF raw → `Anomaly-Videos-Part-1..4` + `Normal_Videos_event`.
RTX 4080 16376 MiB; lab torch **2.14.1+cu126**; all M3 fit/audit/replication `device=cpu`
(8 threads for the replication). Notebooks: M3 **`00_m3_paired_features.ipynb`** (all M3
cells including both replication cells), M1 `08_ucf_weapon_export.ipynb`, M2 00–09.

**Immutable lab artifact dirs:**

| Path | Contents |
|---|---|
| `weapon_detection\runs\wexp_ucf532_applied_v1\` | applied weapon scores (3 files) |
| `risk_assessment\runs\m3_paired_features_v1\` | paired table, contract, audit, addendum (5) |
| `risk_assessment\reports\M3_SUPERVISOR_BRIEFING_v1.md` | supervisor briefing |
| `risk_assessment\runs\m3_plan_v1\` | plan, draft pre-reg, readiness (3) |
| `risk_assessment\runs\m3_prereg_v1\` | frozen pre-reg, labels, delegation (4) |
| `risk_assessment\runs\m3_fit_prereg_v1\` | OOF predictions, results, manifest (3) |
| `risk_assessment\runs\m3_fit_audit_v1\` | uncertainty, controls, report (4) |
| `risk_assessment\runs\m3_closeout_v1\` | final summary, report, manifest (3) |
| **`risk_assessment\runs\m3_seedrep_v1\`** | **replication: pre-reg, manifests, results, per-fold CSV, OOF CSV, report (7)** |

`m3_design_v1` was never created.

**Replication artifact hashes (sha256-16):**

| File | Hash | Bytes |
|---|---|---|
| `M3_SEEDREP_PREREGISTRATION_v1.json` | `cc9a236a6e93445a` | 4,999 |
| `M3_SEEDREP_INPUT_MANIFEST_v1.json` | `21513efead20c954` | 2,334 |
| `M3_SEEDREP_RESULTS_v1.json` | `758a103258d0ea86` | 14,143 |
| `m3_seedrep_per_fold_v1.csv` | `9737ce1273c629e8` | 7,878 |
| `m3_seedrep_oof_v1.csv` | `71df043d937dd035` | 1,423,210 |
| `M3_SEEDREP_REPORT_v1.md` | `4af03f2ac34d8b79` | 4,381 |
| `M3_SEEDREP_MANIFEST_v1.json` | `9ef8158ef447b702` | 1,166 |

**Core hashes (unchanged):** paired CSV `99de247bf71d146e`, NPZ `c5f96770479b1bfd`,
contract `528b0976d5f617bb`, prereg `467f3a68154efaf8`, labels `dbb855e2aaf44b4f`,
fit results `745e497ddb4bf66c`, uncertainty `a80404bb10ce1223`, controls `c3ba83afa7629fdd`,
fit OOF `ecff75a80ed0048c`.

**Assistant-side documents (current versions in bold):**

| File | Purpose |
|---|---|
| **`HANDOFF_NEW_CHAT_v4_2026-11-07.md`** | operational handoff, 16 sections + §6.8 replication |
| **`SUPERVISOR_STATUS_REPORT_v2_2026-11-07.md`** | teacher-facing, easy English, 19 sections |
| **`THESIS_MASTER_CONTEXT_V6_2026-11-07.md`** | this file |
| **`M3_SEED_REPLICATION_FINDINGS_2026-11-07.md`** | replication findings, thesis-ready wording, 2 corrections |
| `ASSESSMENT_NEW_METHODS_2026-11-07.md` | why D2MIL/TLMA/CDL do not apply |
| `HANDOFF_NEW_CHAT_v3_2026-11-07.md` | prior handoff, kept |
| `SUPERVISOR_STATUS_REPORT_2026-11-07.md` | report v1, kept |
| `THESIS_MASTER_CONTEXT_V5_2026-11-07.md` | prior master, kept |
| `THESIS_RESULTS_AND_CLAIMS_v1.md` | thesis aid, pre-replication numbers |

---

## 14. Thesis-ready wording (use this)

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

Short version:

> A single-seed weapon-fusion gain of +0.018 did not replicate across five pre-registered
> seeds (mean −0.002, SD 0.015; positive in 2/5), and the original seed was the most
> favourable of the five. We report no reliable weapon-enabled improvement.

---

## 15. One-line summary

> Module 2 is closed at 14-class pooled OOF macro-F1 **0.282549** (target not met). The
> applied weapon detector fails to transfer to UCF (100% any-weapon flag, near-chance
> semantic alignment). Module 3 pre-registered a behaviour-primary ablation and found the
> weapon gain (+0.017968) **not robust**; a **five-seed replication** then showed the gain
> **does not replicate** (mean **−0.002019**, positive in **2/5**, and seed 42 was the
> **maximum** of the five). All artifacts are hash-verified, both scopes are closed, and
> the defensible thesis contribution is **methodological and diagnostic**, not a
> performance claim.

---

---

# HISTORICAL RECORDS — everything below this line is a superseded snapshot

> The block above (V6 CURRENT STATE, 2026-11-07 late) overrides every conflicting
> statement below. Immediately below is the **entire V5 file, byte-identical**,
> which itself contains the entire V3 file byte-identical. Chain: V3 ⊂ V5 ⊂ V6.
> Nothing has been deleted. Do not treat older "LATEST" or "NOT RUN" markers
> as current.

---

# CURRENT STATE — 2026-11-07 — MODULE 2 CLOSED; MODULE 3 CURRENT SCOPE CLOSED

> **This section is the current source of truth.** Everything below the
> `# HISTORICAL RECORDS` marker — including the previous CURRENT STATE dated
> 2026-11-06 and every older section titled "LATEST", "NOT RUN", "PENDING" or
> "test still untouched" — is a **historical snapshot** and is superseded by this
> section. Do not restart completed experiments, audits, exports or previously
> scored tests. Do not re-run any cell listed as RUN in §7 below.

## Version note (important)

This is **V5**, built from `THESIS_MASTER_CONTEXT_V3_updated.md` (580,196 bytes,
4,066 lines) plus the full 2026-11-07 session. The context index referenced a
`THESIS_MASTER_CONTEXT_V4_updated.md`, but **that file was never uploaded and has
never been read**. It is therefore *not* incorporated here. If V4 ever surfaces,
merge any unique content from it into a V6 — do not assume V5 contains it. The
entire V3 body is preserved verbatim below the historical marker.

Companion documents written in the same session:
- `HANDOFF_NEW_CHAT_v3_2026-11-07.md` — operational handoff, 16 sections, cell inventory
- `THESIS_RESULTS_AND_CLAIMS_v1.md` — thesis writing aid, verified numbers + claim boundaries

---

## 1. Immediate state — nothing is pending

Both active modules are closed. There is **no unfinished cell, no pending lab run,
and no blocked step**. The last executed cell was `M3-CLOSEOUT-01-v1`, which
verified the entire artifact chain and wrote the final closeout.

| Module | Status |
|---|---|
| M1 — weapon detection (7 classes, YOLO11m) | Trained; applied to all 532 dev videos; **domain-transfer failure documented** |
| M2 — behaviour recognition (14 classes, Video Swin) | **CLOSED**, frozen, hash-pinned |
| M3 — risk fusion | Paired features + pre-registered ablation + audit + closeout: **CLOSED** |

The user asked for the master context to be updated; that is what this document is.
If the user asks "what next?", the honest answer is that nothing is required.
Optional work exists but each item needs a **new approved protocol** (§12).

### Supervisor position

On 2026-11-07 the user reported verbatim: **"supervisor said do whats working best"**.
This was recorded in `M3_SUPERVISOR_DELEGATION_v1.json` as a **delegation of method
choice only**. It explicitly does **not** authorize: any real-world risk claim;
presenting rule-based tiers as ground truth; unsealing `test_001`; reopening Module 2;
comparing 3-tier macro-F1 with the 14-class 0.282549; or any safety/deployability claim.

The chosen method was **option B**: behaviour-primary Module 3 with the weapon channel
kept only as a pre-declared ablation.

---

## 2. What changed since the 2026-11-06 CURRENT STATE

The previous current state said Module 3 was about to begin, that M1↔M2 video pairing
was unknown, that the 25-D vs 13-D conflict was unresolved, and that the export
manifest's existence was unestablished. **All of those are now resolved:**

1. **Pairing established.** All 532 development videos resolve to real files
   (38/class, 14/14 class folders) and pair one-to-one with Module 2 on the bare
   `video_id` basename. Zero unmatched.
2. **25-D vs 13-D reconciled explicitly.** The 15th behaviour slot was dropped
   (M2 has exactly 14 classes); no 15th class was invented; the outline's 13-D TCML
   input is superseded by a written feature contract.
3. **Checkpoint provenance established.** `runs/full/weights/best.pt` is authoritative,
   gated on `training_record.json` md5-12 `e8c1459f78b5` and 39,576 KB.
4. **Calibrator confirmed present** and applied (isotonic, ECE 0.1211 → 0.019).
5. **Weapon export executed** on the lab GPU (914.4 s, 532/532, self-audit PASS).
6. **Weapon channel diagnosed** as saturated and semantically unaligned on UCF.
7. **Module 3 built, pre-registered, fitted, audited and closed.**

---

## 3. Module 2 — authoritative, frozen, do not touch

Frozen export `behavior_recognition\runs\mod2_closeout_v1\`:
CSV 369,308 B · NPZ 165,374 B · manifest 3,281 B.
**532 rows × 53 columns** = 11 meta (`video, video_id, class_name, class_idx, fold,
y_binary, n_clips, abn_prob_headb, abn_prob_joint, abn_flag_thr030, abn_flag_thr050`)
plus `p_`×14, `sw_`×14, `cl_`×14. Row-sums 1.000000. Folds 107/107/106/106/106.
`y_binary` 38 normal / 494 abnormal. **No weapon columns.**
`reference_variant` = `nb5ep / fusion_top_quarter` = `0.5*swin_top_quarter + 0.5*clip_only`.
**`video` and `video_id` are BARE BASENAMES** (e.g. `Abuse013_x264.mp4`) — joining on
`DATA_ROOT/video` resolves 0/532; the class folder must be mapped first.

| Metric | Value |
|---|---|
| Pooled OOF macro-F1 (14 classes) | **0.282549**, 95% CI [0.2443, 0.3168] |
| Accuracy | **0.295113** (157/532) |
| Fold-mean macro-F1 (**different estimand**) | 0.266176 |
| Target 0.50–0.70 | **NOT MET** |
| Holm across 6 comparisons | **0 of 6 survive** |
| Pooled zero-F1 classes | 0/14 |

Per-class F1: Abuse .4789, Normal .3871, Robbery .3636, Shoplifting .3421,
Explosion .3279, RoadAccidents .3273, Stealing .3056, Arson .2683, Fighting .2609,
Arrest .2529, Burglary .2258, Vandalism .2222, Shooting .1132, Assault .0800.

Binary Head B: ROC-AUC .896388, AP .990043 — completeness only, **not a headline**,
not a multiclass claim. thr .30 → 9/38 normals correct, 9/494 missed;
thr .50 → 13/38, 11/494 (post hoc, uncalibrated).

Sealed A2 (168 videos, 12/class, scored once): accuracy .202381, macro-F1 .193714.
**Historical only.** Never re-scored, never used for selection.

Head A class order (14): Abuse, Arrest, Arson, Assault, Burglary, Explosion, Fighting,
Normal_Videos_event, RoadAccidents, Robbery, Shooting, Shoplifting, Stealing, Vandalism.
Backbone `swin3d_t`, 768-D.

Pinned hashes: closeout `.json` 19,291 B
`f1f129b16e29ab3ad7b3fba103f29139615c6373ff71a04e0f3bea774627d5ae`;
closeout `.md` 9,070 B
`53ba530141c859cef8da4afa4be0fa93443a47eafed1d8cc969d31be4e3b6c3b`;
`mod2_predictions_manifest_v1.json.sha256` 101 B
`28a6a04ea11f365bb26ac8b45ac193d2bde88dce86cf12f610d6d74056be995b`;
frozen 5-fold manifest
`data/ucf_crime/manifests/swin_clip_exploratory_5fold_v1_frozen.json` 6,769 B
`c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311`.

M2 closeout cells 1–6 RAN/PASS. Cell 7 `MOD2-VIS-02-v1` and cell 8
`MOD2-REPORT-01-v1` were **never run** and remain optional.

Carried-forward verdict corrections: bottom-four lift **.3175** (not .333); surplus
**250** videos (not ~300); nine classes have exactly 50 raw (38 dev + 12 sealed) →
**0 surplus**, including Burglary; surplus only RoadAccidents +100, Robbery +100,
Stealing +50 (+50.6% of the 494 abnormal dev). Balanced 14-class expansion and a fresh
balanced test set are **both impossible**. Balanced accuracy .677 is **not
reproducible** (.609@.30, .660@.50, .668@.60).

---

## 4. Module 1 — checkpoint, mapping, and the transfer failure

Authoritative checkpoint `weapon_detection\runs\full\weights\best.pt`:
40,526,060 B = 39,576 KB, md5-12 **`e8c1459f78b5`**, sha256-16 `3a2598674b7a979b`.
`training_record.json`: yolo11m, imgsz 640, batch 16, AdamW lr0 .001 cosine, seed 42,
epochs_logged 66, best_ep 51, val mAP50 .9152, val mAP50-95 .6045.
Other checkpoints NOT used: `finetune_cctv` `4bf9bc8161e820e8`, `_v2`
`75d3c104ebbc0021`, `_v3` `36d316d3f6bc84e4`, `_v3b` `2ac25bda3c196a28`.

Class map: `[Celurit, Golok, Kapak, Pedang, Pisau, Pistol, Senapan]` →
`[Gun, Pistol, Knife, Sword, Axe, Sickle, Traditional Cleaver]`,
remap `{0:5,1:6,2:4,3:3,4:2,5:1,6:0}`, kept 35,543, exact_dupes 12.
Boxes: Gun 6168, Pistol 5595, Knife 5239, Sword 5417, Axe 5471, Sickle 5554, Cleaver 6053.
**No fire/smoke/person class.** At export `model.names` matched `our_classes` exactly.

Calibration: `artifacts/calibrator.pkl` isotonic; `cal_report.json` ECE .1211 → **.019**,
n_val 6530, n_test 6550. `common.py` constants: **NO_WEAPON=7, AGG_THRESH=0.1, SEED=42**.

`build_F` / `aggregate_clip` / `cal_conf` are **NOT in `common.py`** — they live in
`07_fusion_export.ipynb` code cell 0. `aggregate_clip` keeps only the single highest
calibrated conf ≥ AGG_THRESH else `(NO_WEAPON, 0.0)` → **loses concurrent weapons**.
`build_F` → **25-D**: `F[Wc]=1; F[8]=Wconf; F[9+Ac]=1; F[24]=Aconf`
(behaviour slots 9–23 = **15 slots for 14 classes**).

### Export executed — `WEXP-GPU-01b-v1`

Policy: 64 uniform frames/video, batch 16, imgsz 640, raw conf .001, iou .7,
flags at AGG_THRESH .1. Output
`weapon_detection\runs\wexp_ucf532_applied_v1\` (CSV 532×27 + NPZ + manifest).
Runtime **914.4 s**, sequential_fallback 0, frames_processed 64 for all,
SELF-AUDIT PASS, `video_id` matches Module 2. GPU: RTX 4080, free 15,243 MiB.

### Finding 1 — saturation

Gun 502/532 (94.4%), Pistol 396 (74.4%), Sword 264 (49.6%), Knife 202 (38.0%),
Sickle 162 (30.5%), Axe 80 (15.0%), Cleaver 54 (10.2%).
**any-weapon flag = 532/532 = 100% → constant → zero information.**
All 38 normal videos flagged. Mean **3.120** weapon classes/video.
det_frame_count min 2 / median 52 / max 64; detections in **72.9%** of sampled frames;
406/532 videos >50%. Every behaviour class 38/38 flagged @.10.

Root cause is **policy, not lab data**: `raw_conf_min=.001` with `max_det=300` × 64
frames ≈ 19,200 boxes/video; a per-class MAX over that many near-zero boxes clears .1
almost always. AGG_THRESH .1 was designed for single-best-detection aggregation.

Threshold sweep (any/532, normal/38): .10 → 532,38 · .30 → 518,36 · .50 → 439,28 ·
.70 → 250,15 · .90 → 126,8 · .95 → 58,3 · .99 → 12,1. Normal and abnormal rates track
each other at every threshold (max gap 11.5 pp; **−0.4 pp at .99**).

### Finding 2 — semantic misalignment

Max-weapon-conf AUC vs `y_binary` **0.5622** (95% CI ≈ [0.471, 0.653], includes chance).
Gun plausible-vs-implausible AUC **0.5656**. Pistol vs `y_binary` 0.6594
(CI ≈ [0.579, 0.740]). Gun .5311, Knife .4978, Sword .4673, Axe .5120, Sickle .5500,
Cleaver .5183.

Mean Gun conf: Arrest .640, Fighting .636, Arson .620, Shooting .612, Robbery .583,
Normal .540, Stealing .464. Grouped plausible .6120 vs implausible .5469 (+.0651).
Pistol's strongest class is **Stealing (.449)** — semantically incoherent.

**Interpretation: domain-transfer failure.** A detector trained on weapon product
photographs does not transfer to CCTV/UCF frames. This is a legitimate reportable
finding. Caveats: only 38 normals; 8 comparisons without multiplicity correction;
`y_binary` is a behaviour label, not risk; CIs are Hanley–McNeil approximations.

**Decision:** legacy flags are never modelled. Continuous `weapon_conf[7]` is the only
weapon channel, and only as a pre-declared ablation.

---

## 5. Module 3 — what was built

### Paired feature table (`M3-FEAT-01-v1`)

`risk_assessment\runs\m3_paired_features_v1\` — CSV **532 × 66**, NPZ, feature contract,
pairing audit, and a later addendum. Join on bare `video_id`, row order = frozen M2
order. 532/532 paired, 0 unmatched, metadata cross-check passed, read-back audit passed.

66 columns = 5 meta + 42 behaviour + 14 weapon + 5 derived:
`bf_*` behaviour_fused[14] (M2 `p_*`), `bs_*` behaviour_swin[14] (`sw_*`),
`bc_*` behaviour_clip[14] (`cl_*`), `wc_*` weapon_conf[7],
`wf_*` weapon_flag[7] (**provenance only**), and derived
`weapon_det_frac, weapon_max_conf, behaviour_fused_max, behaviour_fused_argmax,
behaviour_fused_entropy`.

**Dimension reconciliation:** legacy 25-D `build_F` had 15 behaviour slots for 14
classes → the **15th slot is DROPPED**, no class invented. Weapon one-hot @.10 measured
saturated → continuous `weapon_conf[7]` is primary. The outline's **13-D TCML input is
superseded** by this written contract. TCML params on record: 781 (10→32→13), 1210 (FiLM 26).

### Plan and pre-registration

`m3_plan_v1\` holds the execution plan, draft pre-reg and readiness audit.
`m3_prereg_v1\` holds the **frozen** pre-registration, rule-based labels, the supervisor
delegation record, and a pre-reg audit. The never-run `M3-DESIGN-01-v1` was folded into
the pre-registration; **no `m3_design_v1` directory exists**.

**Rule-based taxonomy** (a priori, frozen before any fitting, 14/14 classes exactly once):

| Tier | Classes | Videos |
|---|---|---|
| HIGH | Abuse, Arson, Assault, Explosion, RoadAccidents, Robbery, Shooting | 266 (50.0%) |
| MEDIUM | Arrest, Burglary, Fighting, Stealing, Vandalism | 190 (35.7%) |
| LOW | Normal_Videos_event, Shoplifting | 76 (14.3%) |

Per-fold tiers: f1 15/38/54, f2 15/37/55, f3 15/37/54, f4 16/39/51, f5 15/39/52.

> **CRITICAL CONFOUND.** `rule_based_risk_tier = f(class_name)` is **deterministic**.
> A 3-tier model is a **coarsening** of the 14-class behaviour problem, not an
> independent risk assessment. Its macro-F1 is mechanically higher than 0.282549 and
> **must never be compared to it** or presented as risk performance.

**Frozen recipe:** arms `B0_behaviour_fused` (14-D, PRIMARY) and
`W1_behaviour_fused_plus_weapon_conf` (21-D, ablation). MLP 32→16, ReLU, dropout .2,
output 3; AdamW lr .001, wd .0001; max 200 epochs, early stop on inner-val macro-F1
patience 20; class weights = inverse inner-train tier frequency; batch 16; seed 42;
5 frozen M2 folds, **one** outer pass; inner seeded stratified 20% for epoch selection
only; primary metric **pooled OOF macro-F1** over 3 tiers; **CPU only**.

**Leakage guard:** `class_name`, `class_idx`, `y_binary`, `fold` are **never** model
inputs — the label is a function of `class_name`.
**Excluded:** weapon_flag, any_weapon_flag, weapon_det_frac, weapon_max_conf as primary,
behaviour_swin/clip as primary.
**Implementation note fixed before any result:** after early stopping picks epoch E on
the inner split, refit on the FULL outer-train for exactly E epochs, then score once.

---

## 6. Module 3 — results and the honest verdict

### Primary result (`M3-FIT-01-v1`, 21.8 s CPU)

| Arm | Pooled OOF macro-F1 | Mean of per-fold | Accuracy |
|---|---|---|---|
| **B0** behaviour only | **0.482321** | 0.474597 | 0.484962 |
| **W1** + weapon_conf | **0.500289** | 0.476319 | 0.509398 |
| delta (W1 − B0) | **+0.017968** | +0.001721 | +0.024436 |

Per-fold B0 / W1 / delta: f1 .4506/.4438/−.006753 · f2 .4257/.4430/+.017278 ·
f3 .5503/.6314/**+.081179** · f4 .4861/.3913/**−.094751** · f5 .4603/.4720/+.011652.
B0 best epochs 24,23,18,35,30; W1 best epochs 38,10,80,9,12 (far less stable).

Confusion matrices (rows true LOW/MEDIUM/HIGH):
B0 `[53,14,9] [36,99,55] [62,98,106]`; W1 `[54,11,11] [36,80,74] [55,74,137]`.
Per-tier F1 — B0: .4670/.4938/.4862; W1: .4887/.4507/.5615.

### Audit (`M3-AUDIT-01-v1`)

| Check | Result |
|---|---|
| Paired bootstrap 10,000 resamples, seed 42 | 95% CI **[−0.023398, +0.059039]** — includes 0 |
| Bootstrap P(delta > 0) | 0.8046 |
| Sign test across folds | **p = 1.0000** (W1 wins 3/5) |
| McNemar exact, per-video | **p = 0.3351** |
| Mean of per-fold delta | **+0.001721** |
| Std of per-fold delta | 0.063310 |

McNemar cells: both correct 187, both wrong 190, B0-only 71, W1-only 84,
discordant 155 (187+190+155 = 532).
Bootstrap limitation: resamples videos with predictions **fixed** — captures metric
sampling variability only, **not** training/seed variability.

**Post-hoc negative controls** (identical recipe, identical seeds):
`W1perm` weapon rows permuted → 0.463302, delta **−0.019019**, CI [−0.0521, +0.0154];
`W1rand` 7-D Gaussian noise → 0.436668, delta **−0.045654**, CI [−0.0916, −0.0034].
Both stayed **below** the real delta → `control_reaches_half_real_delta = False`.

### Verdict: **NOT ROBUST**

Balanced reading, which must be preserved: the positive point estimate was **not**
reproduced by destroying the video↔weapon pairing or by pure noise, so **"zero signal"
is too strong**. But the CI spans zero, the fold pattern is unstable, and neither
significance check supports a benefit, so **"weapon works" is also unsupported**.
Controls are post-hoc, single-seed, and were **not** used to re-select any model.

### Closeout (`M3-CLOSEOUT-01-v1`)

Loaded 16 artifacts, verified the hash chain, **recomputed** B0/W1 macro-F1 from the OOF
CSV and both control scores from the control OOF CSV, reproducing the fit and audit JSON
exactly, and matched per-fold deltas. Status `CLOSED_FOR_CURRENT_MODULE3_SCOPE`,
verdict `NOT_ROBUST`. No training, no new labels, no sealed-test access, nothing overwritten.

### Verified hashes (sha256 first 16)

| Artifact | Hash |
|---|---|
| Paired features CSV | `99de247bf71d146e` |
| Paired features NPZ | `c5f96770479b1bfd` |
| Feature contract | `528b0976d5f617bb` |
| Fit OOF predictions CSV | `ecff75a80ed0048c` |
| Fit results JSON | `745e497ddb4bf66c` |

Correct wording: **"CSV/NPZ hash-verified against contract; contract/audit/addendum
loaded and cross-checked."** Do not overstate as "all artifacts hash-matched".

---

## 7. Cell inventory — RUN vs never-run

**RUN on the lab (do NOT re-run):**

| Build | Workspace file | Outcome |
|---|---|---|
| M2 export INSPECT | `M2_fusion_export_inspect.py` | export present, OK |
| `WEXP-01c-v1` | `M1_weapon_export_discovery.py` | constants/hashes; 0/532 resolved (superseded) |
| `WEXP-02-v1` | `M1_weapon_export_discovery2.py` | **532/532 resolved**, READY True |
| `WEXP-GPU-01-v1` | (older build of the GPU file) | **FAILED** at step [1]; no writes |
| `WEXP-GPU-01b-v1` | `M1_weapon_export_gpu.py` | **SUCCESS** 532/532, 914.4 s |
| `WEXP-DIAG-01-v1` | `M1_export_diagnostic.py` | saturation confirmed |
| `WEXP-DIAG-02-v1` | `M1_semantic_alignment_check.py` | no usable semantic signal |
| `M3-FEAT-01-v1` | `M3_paired_features.py` | paired 532/532, 66 cols |
| `M3-VERIFY-01-v1` | `M3_verify_and_brief.py` | hashes OK, addendum + briefing |
| `M3-PLAN-01-v1` | `M3_plan_prereg.py` | plan + draft pre-reg + readiness |
| `M3-PREREG-01-v1` | `M3_prereg_freeze.py` | taxonomy + labels + frozen recipe |
| `M3-FIT-01-v1` | `M3_fit_prereg.py` | B0 .482321, W1 .500289 |
| `M3-AUDIT-01-v1` | `M3_fit_audit.py` | NOT ROBUST + controls |
| `M3-CLOSEOUT-01-v1` | `M3_closeout.py` | chain verified, scope CLOSED |

**Delivered but NEVER run — superseded, do not run:**
`M3-DESIGN-01-v1` (`M3_fusion_design_contract.py`, folded into PREREG);
`M3_phaseA_readonly_preflight.py` (v1 retracted, SAFE v2 also unrun);
`M3_cell01_pairing_gate.py` (superseded by FEAT);
M2 closeout cells 7 `MOD2-VIS-02-v1` and 8 `MOD2-REPORT-01-v1`.

**Assistant-side only:** `_test_m3_mock.py` — synthetic random harness. Its outputs are
**never** results.

---

## 8. Standing user requirements (unchanged, never bypass)

- Bangla/English; **direct actionable code, minimal back-and-forth**; batch safe work.
- **One cell at a time**; user runs it and pastes output before the next step. User has
  said they do not follow internals and expects the assistant to read context and decide.
- **Never Run All.** One GPU job at a time; **batch 16** (batch-32 WDDM paging collapse is
  on record); trust `nvidia-smi` Memory-Usage only; inspect partial writes before rerun.
- Assistant workspace `/home/user` is **not** the Windows lab; no local CUDA. Static
  checks and mocks are **not** a lab run.
- **Never overwrite, delete or rename** existing files/runs/checkpoints/features. New
  exclusive versioned paths, manifests, seeds, hashes. Never rebuild the frozen `grid16` cache.
- **`test_001.txt` sealed** (168 videos, 12/class): no rescoring, re-audit, membership or
  media inspection, checkpoint comparison or tuning. `Anomaly_Test.txt` / testing normals
  are not substitutes.
- User **refused** the all-corpus stored-SHA inventory; no bypass via its rows or test
  metadata. The **773 provisional mirror normals were never used** and remain unapproved.
- No ShanghaiTech test data, temporal/pixel annotations or pseudo-labels; SHT
  original-training normals for **Head B only**.
- No 15th recognition class, no merged category schema, no hard-gating Head A with the
  uncalibrated binary head.
- Any new decision rule fitted on the same 532 folds is **nominal** unless pre-registered:
  declared recipe, inner-CV selection only, single outer scoring pass, one primary metric,
  reported whatever the outcome.
- **No fusion-alpha sweep** off `best_val_predictions.json` in `fold1_abl_v1_*`,
  `fold2_conf_v1_*`, `*_d2_v1`. `sc5f_matched_p2_regularized_headb_v1` and
  `sc5f_sht_ucf_frozen_headb_v1` are **binary Head-B only**.
- **No `.npy` clip-feature files exist**; temporal work must use `.npz` / `swin_clip_logits`.
- Rule-derived targets must be named **rule-based labels**, never ground truth.
- Do not conflate AUC/accuracy/F1/sensitivity/specificity. No safety, deployability,
  zero-overfit, ≤2%-miss or 90% guarantees. Head-B AP .990 must not be a headline.
- Notebook conventions: snake_case, zero-padded serials, `from common import *` where
  appropriate, print `CELL_BUILD`, check the live directory before choosing a serial.
- Do not enumerate `raw/` or any class folder — fixed candidate lists only.

### Wording rules

- One frozen detector → **"out-of-fold-aligned applied detector scores"**, never
  "OOF weapon features".
- M2 `fold` copied through only for downstream CV alignment.
- M1-training-image ↔ UCF source-video disjointness is **UNVERIFIED**.
- Join on `video`/`video_id` bare basenames, never on class-folder name.

---

## 9. Claim boundaries

**Allowed:** a behaviour-primary fusion pipeline was designed, pre-registered,
implemented and audited on 532 dev videos; M1+M2 paired one-to-one under a versioned
feature contract with hash-verified self-audits; the 25-D/13-D conflict was resolved
explicitly with the 15th slot dropped; the applied weapon detector shows implausible
prevalence and near-chance semantic alignment on UCF (domain-transfer limitation); the
pre-registered weapon ablation gave a small positive pooled point estimate that was
**not robust**; post-hoc noise controls did not reproduce it but are single-seed and do
not establish significance.

**Forbidden:** that the system measures real-world risk; that the weapon channel robustly
improves risk prediction; **any comparison between the 3-tier macro-F1 (0.4823/0.5003)
and the 14-class macro-F1 (0.282549)**; that rule-based tiers are ground truth;
"OOF weapon features"; any safety/deployability/zero-overfit/guaranteed-accuracy claim;
any new result derived from the sealed test; Head-B AP .990 as a headline.

**Suggested contribution framing** — methodological and diagnostic, not a performance
claim: (1) a reproducible hash-pinned pipeline pairing a frozen detector with a frozen
behaviour model under an explicit feature contract; (2) a pre-registered evaluation
protocol with leakage guards, a single outer pass and a declared estimand; (3) honest
quantification of cross-domain detector transfer failure; (4) a demonstration that an
apparent fusion gain can be non-robust, established with paired bootstrap, fold-stability,
McNemar and post-hoc noise controls.

---

## 10. Corrections issued — do not re-introduce

1. **Wildcard-import bug (`WEXP-GPU-01-v1`).** `from common import *` overwrote the cell's
   `ROOT`/`RAW`/`M1`/`M2` with `common.py`'s names → `Could not locate all 14 class
   folders: {}`. Failed **before any write/decode/mkdir** → lab unchanged. Fixed in `01b`
   with an isolated `importlib.util` load as `_m1c` (reading only AGG_THRESH/NO_WEAPON/SEED
   via getattr), full path re-pin, `[PATHS]` prints and `require()` assertions; verified
   against a deliberately hostile `common.py`. **Rule: never wildcard-import `common` in a
   cell that defines its own path variables.**
2. **Flag-constancy wording.** Per-class flags are **not** constant (0/7 columns); the
   **aggregate** any-weapon flag is. Exclusion from modelling stands, but because of
   implausible prevalence and failed semantic alignment. Recorded in
   `m3_contract_addendum_v1.json`; the original contract was not modified.
3. **"4/4 hashes match" overstatement.** At the VERIFY step only CSV/NPZ were
   hash-verified against the contract; contract/audit were loaded and recorded.
4. **"weapon channel IMPROVED" — retracted.** The fit cell used a hardcoded
   `delta > 0.005` cutoff that was **never pre-registered**. Correct wording: *"The weapon
   ablation produced a small positive pooled point estimate, but the improvement was not
   robust under the declared uncertainty checks. No claim of weapon-enabled risk
   improvement is supported."*
5. **Hardcoded counts and prose.** A hardcoded `resolved=532/532 … class folders=14` print
   and a hardcoded negative-control interpretation were both caught in testing and made
   data-driven; the closeout prose was tested in **both** control branches.
6. **Older retracted work.** v1 Phase A preflight violated constraints (recursive `rglob`,
   hashing forbidden inventories, reading notebook outputs) → retracted; the
   `splits/data.yaml` probe was removed because "splits" trips the forbidden-token filter.

---

## 11. Technical pitfalls for the next session

- `read_file` **fails** on uploaded `.md` files (`application/octet-stream`) — use `bash`
  (`cat`, ranged `sed -n`, targeted `grep`); `bash cat` truncates large documents.
- Windows-path mocking: `sed` fails on backslashes; replacing only the root leaves a
  literal `\behavior_recognition` on Linux and silently tests the MISSING branch. Replace
  the **full module path**.
- `raise SystemExit` in a notebook cell can kill the kernel — use `raise RuntimeError`.
- Sandbox persistence: workspace files under `/home/user` persist; **installed pip
  packages (e.g. torch) and `/tmp` do not** persist between bash calls. Keep harnesses in
  the workspace.
- Mock stubs: `YOLO.predict` must accept `source=` as a keyword; stub boxes must expose
  `.detach().cpu().numpy()` (real ultralytics returns tensors).
- Verification practice that caught real bugs: `py_compile`, full mock chain, prove every
  guard rejects with no partial write, determinism across two directories, cross-check
  custom metrics against a reference (the pure-numpy macro-F1 was verified against
  `sklearn.f1_score(average="macro", zero_division=0)` on 3,000 random + degenerate cases),
  grep reports for unexpanded f-string placeholders, and test conditional prose in both
  branches.

---

## 12. Limitations and future work

**Limitations to state in the thesis:** no human risk labels exist (target is rule-based
and deterministic in the behaviour class); only 38 normal videos; M1-training-image ↔ UCF
source-video disjointness **UNVERIFIED**; single seed per arm; the bootstrap resamples
videos with predictions fixed so it does not capture training/seed variability; the
532-video dev set has been inspected repeatedly so results are nominal; weapon calibration
was isotonic on the weapon-dataset validation split and is out of domain on CCTV; nine
behaviour classes have zero surplus so a balanced expansion or fresh balanced test set is
impossible.

**Future work — each needs a NEW approved protocol and a NEW exclusive directory:**
(1) human LOW/MEDIUM/HIGH annotation on source-separated heldout video; (2) a CCTV-domain
weapon detector or surveillance weapon training data; (3) multi-seed replication of the
ablation; (4) temporal fusion via `.npz` / `swin_clip_logits` under a separate sequence
contract; (5) a balanced independently labelled test set (currently impossible);
(6) optional thesis figures — confusion matrices, per-fold delta plot, control comparison.

---

## 13. Lab environment and artifact map

Root `D:\mou-129\thesis_project`; dirs `.venv`, `weapon_detection` (M1),
`behavior_recognition` (M2), `risk_assessment` (M3). GPU RTX 4080, 16,376 MiB total,
15,243 MiB free at export; lab torch `2.14.1+cu126`.
UCF raw: `behavior_recognition\data\ucf_crime\raw\` → `Anomaly-Videos-Part-1..4` plus
`Normal_Videos_event`. Folder map: Part-1 Abuse/Arrest/Arson/Assault; Part-2
Burglary/Explosion/Fighting; Part-3 RoadAccidents/Robbery/Shooting; Part-4
Shoplifting/Stealing/Vandalism; `Normal_Videos_event` direct (50 = 38 dev + 12 sealed).
M1 notebooks `00_env_check`…`07_fusion_export` plus `08_ucf_weapon_export.ipynb`.
M3 began with 0 notebooks; `00_m3_paired_features.ipynb` was created and all M3 cells ran there.

| Path | Contents |
|---|---|
| `weapon_detection\runs\full\weights\best.pt` | authoritative M1 checkpoint |
| `weapon_detection\artifacts\calibrator.pkl` | isotonic calibrator |
| `weapon_detection\runs\wexp_ucf532_applied_v1\` | applied weapon CSV + NPZ + manifest |
| `behavior_recognition\runs\mod2_closeout_v1\` | frozen M2 export (do not regenerate) |
| `behavior_recognition\data\ucf_crime\manifests\` | frozen 5-fold manifest |
| `risk_assessment\runs\m3_paired_features_v1\` | paired table, contract, audit, addendum |
| `risk_assessment\runs\m3_plan_v1\` | plan, draft pre-reg, readiness |
| `risk_assessment\runs\m3_prereg_v1\` | frozen pre-reg, rule-based labels, delegation |
| `risk_assessment\runs\m3_fit_prereg_v1\` | OOF predictions, results, manifest |
| `risk_assessment\runs\m3_fit_audit_v1\` | uncertainty, controls, audit report |
| `risk_assessment\runs\m3_closeout_v1\` | final summary, report, manifest |
| `risk_assessment\reports\M3_SUPERVISOR_BRIEFING_v1.md` | supervisor briefing |

**Not created:** `m3_design_v1` (the design cell was superseded before it ever ran).

---

## 14. One-line summary

> Module 2 is closed at 14-class pooled OOF macro-F1 0.282549 (target not met). The applied
> weapon detector fails to transfer to UCF (100% any-weapon flag, near-chance semantic
> alignment). Module 3 paired both modules, pre-registered a behaviour-primary ablation,
> and found the weapon gain (+0.017968) **not robust** (bootstrap CI [−0.0234, +0.0590],
> sign p = 1.000, McNemar p = 0.335), while noise controls stayed below it. All artifacts
> are hash-verified and the scope is closed. The defensible thesis contribution is
> methodological and diagnostic, not a performance claim.

---


---

# HISTORICAL RECORDS — everything below is a superseded snapshot

> The CURRENT STATE dated 2026-11-07 above overrides every conflicting statement
> below. The block that follows is the complete, unmodified body of
> `THESIS_MASTER_CONTEXT_V3_updated.md` (580,196 bytes, 4,066 lines), including its
> own older CURRENT STATE dated 2026-11-06 and all earlier "LATEST" sections.
> They are retained verbatim for provenance. Do not act on them.

---

# CURRENT STATE — 2026-11-06 — MODULE 2 FINISHED EXPLORATORY; BEGIN MODULE 3

> This section is the current source of truth. The long dated records following it are retained for completeness, including old sections called “LATEST” and past plans such as “NOT RUN” or “test still untouched”; those are historical snapshots and are superseded by this section. Do not restart completed experiments, audits or previously scored tests.

## Immediate task and user's working style

User (Bangla/English; wants direct actionable code and minimal back-and-forth) has been working on a multimodal surveillance thesis. They were exhausted, originally wanted Module 2 closed within ~2 hours, and explicitly decided after the last fresh training to stop Module 2 experiments and move to **Module 3: YOLO weapon detection + Video Swin behavior features, fusion and MLP**. They may revisit/fine-tune Video Swin next week if supervisor suggests an idea. Keep old component, feature and fusion versions intact; new component version may change score distributions so fusion must be re-trained/re-evaluated using appropriate out-of-fold data. Do not overwrite/delete/rename old runs.

The immediate next step is **not** another Module 2 trainer or a fabricated fusion score. User has just provided live Module 1 inventory and the content of its actual fusion-export code, summarized in detail below. Need reconcile existing **25-dimensional** Module 1 handoff with thesis outline's **13-dimensional** TCML concept, identify actual class mapping/checkpoint and determine availability of labels and paired real-video detector+behavior outputs, then create a Module 3 notebook in `D:\mou-129\thesis_project\risk_assessment` using the actual next free serial and the module's existing naming/import convention. User ran `glob('*.ipynb')` there and got no notebook names, but other files, scripts and directory conventions are **unknown**. Module 1+2 outputs are not yet known to refer to matching videos or matching time windows. Do not invent paired data, train on unaligned examples, invent labels, or pretend synthetic shape smoke tests are real performance. Module 3 cannot be claimed validated until appropriately labeled source-separated heldout paired data is available. Design and implement the useful architecture and interfaces now where possible, with a clear data/label availability gate; do not force more expensive Module 2 jobs.

## Lab layout and Module 1 — newest findings from user's actual lab

Project root: `D:\mou-129\thesis_project`; directories `.venv`, `behavior_recognition`, `weapon_detection`, `risk_assessment` (among others). Module 1 path: `D:\mou-129\thesis_project\weapon_detection`. Assistant workspace is NOT the Windows lab; the user runs pasted notebook cells. The actual live Module 1 file-list cell found notebooks `00_env_check.ipynb`, `01_dataset_audit.ipynb`, `02_preprocessing.ipynb`, `03_training.ipynb`, `04_evaluation.ipynb`, `05_calibration.ipynb`, `07_fusion_export.ipynb` plus checkpoints. `risk_assessment` notebook glob printed no notebooks; this does not prove the folder is empty.

File inventory shows: `runs\full\weights\best.pt` 40,526,060 bytes; `runs\finetune_cctv\weights\best.pt` 40,509,484; `runs\finetune_cctv_v2\weights\best.pt` 40,509,484; `runs\finetune_cctv_v3\weights\best.pt` 40,506,540; `runs\finetune_cctv_v3b\weights\best.pt` 40,517,292; corresponding last checkpoints; `weights\yolo26n.pt`; `yolo11m.pt`. Artifact files include `artifacts\class_map.json`, `training_record.json`, `cal_report.json`, `eval_metrics.json`, `prep_report.json`, `frame_manifest.csv`, and `cctv_split.json`. The presence of files does NOT establish model selection quality, evaluation comparability, trained-model SHA or independent fusion data. Do not read test data/test memberships or infer that the named checkpoint is actually best based solely on filename. Full live listing supplied in previous conversation; record essential facts here.

Actual Module 1 `07_fusion_export.ipynb` inspected code—not necessarily executed, so the existence and contents of its output manifest have not been established. It imports `from common import *`, `joblib`, NumPy and `set_seed()`. It conditionally loads `ART / 'calibrator.pkl'` with joblib **only if it exists**; `cal_conf(c)` uses `_iso.predict([c])[0]` or returns raw confidence if missing. Therefore **do not claim calibrated output** without checking actual artifact and contract. `aggregate_clip(dets_per_frame)` iterates `(class, confidence)` detections over frames, applies calibration, keeps **only the single highest confidence detection** passing `AGG_THRESH` and returns `(NO_WEAPON,0.0)` if none. This loses concurrent weapon identities and is incompatible without an explicit revision with the conceptual thesis plan's independent binary indicators per hazard; avoid silent semantic changes.

Actual `build_F(Wc,Wconf,Ac,Aconf)` returns a `np.zeros(25,dtype=np.float32)` vector: `F[Wc]=1.0`, `F[8]=float(Wconf)`, `F[9+Ac]=1.0`, `F[24]=float(Aconf)`. Intended layout appears to be weapon slots 0–7, weapon confidence 8, behavior slots 9–23, behavior confidence 24. Valid ranges and **exact 15 behavior meanings, reserved class, NO_WEAPON index, threshold, and actual per-output semantics must be established from lab `common.py` and authoritative exports**, not inferred. Module 2 currently has 14 recognition classes and a separate binary head; do not introduce a 15th recognition class, or let `Ac` overwrite index24. Demo used detection `(2,.35)` then `(2,.62)` and passed behavior index6 confidence. Export notebook builds manifest with `model: 'yolo11m'`, `imgsz:640`, `agg_thresh: AGG_THRESH`, `no_weapon_index: NO_WEAPON`, `seed: SEED`; `best_pt` points to `(RUNS/'full'/'weights'/'best.pt').resolve()`, plus `ART/'calibrator.pkl'` and `SPLITS/'data.yaml'`, metrics JSONs. Its code says to print missing artifact check; user provided code but did not provide actual output/manifest/sha, so run state is unknown.

Actual `artifacts/class_map.json` lists dataset names `[Celurit, Golok, Kapak, Pedang, Pisau, Pistol, Senapan]`; mapped project classes `[Gun, Pistol, Knife, Sword, Axe, Sickle, Traditional Cleaver]`, mapping dataset indices `0→5, 1→6, 2→4, 3→3, 4→2, 5→1, 6→0`; `kept:35543`, `exact_dupes:12`, annotation boxes per project class Gun 6168, Pistol 5595, Knife 5239, Sword 5417, Axe 5471, Sickle 5554, Traditional Cleaver 6053. These are counts in the data artifact, not proof of detection performance. Current **class map does not list fire or smoke**; don't fabricate fire/smoke detection. Thesis outline mentions `[pistol, rifle, knife, machete, axe, sword, sickle, fire, smoke]` and 13-D TCML; these labels are not identical to live 7-class Module 1. No automatic Gun↔rifle or Traditional Cleaver↔machete mapping without approved explicit semantics. Treat outline as conceptual roadmap, not implemented system.

Module 2 existing OOF prediction files `behavior_recognition\runs\sc5f_normalbal_v1_oof_eval\fold1_predictions.json` through `fold5_predictions.json` exist (user verified presence), and binary heads/predictions in `runs\sc5f_sht_ucf_frozen_headb_v1`. Their source/test overlap with weapon train and their pairing with weapon outputs is **unknown**. No per-video detector outputs or manually labeled risk data are yet demonstrated. Do not assume detector OOF predictions exist or that the YOLO model did not see UCF videos during training. Group/split by true source video/scene when known, use aligned actual predictions, train downstream classifiers with OOF base predictions so a train-video-specific model is not scored on itself; reserve separate labeled data for calibration/evaluation. If only synthetic or rule-based risk labels are available, clearly mark them and do not call them independent ground truth or deployable performance. Pseudo-label restrictions for ShanghaiTech remain; no unauthorized ShanghaiTech test/temporal annotations or pseudo-labels.

## Standing user requirements and safety decisions (never bypass)

- Honest results only; primary Module 2 metric is UCF video-level 14-class macro-F1, target revised to **50–70%** (not achieved). Binary normal vs abnormal is separate; prioritize abnormal miss ≤2% as a goal while maximizing normal recall; user also said around 90% binary could be acceptable if it generalizes. Do not conflate AUC, accuracy, F1, sensitivity or specificity; don't guarantee safety or zero overfitting. All-abnormal accuracy on 494 abnormal/38 normal development videos is already 92.86%.
- Module 2 must retain Video Swin as core contribution. 14-class Head A trained only with UCF recognition labels under the current agreed protocol; Head B binary. SHT may provide original-training normal examples only for Head B; no 15th recognition class or merged category schema. CLIP complements recognition. No hard-gating away recognition based on an uncalibrated binary head. Dataset scope change requires a new separately approved protocol.
- **Fold-1 action-recognition `test_001.txt` was scored once and independently audited. It is sealed: do not rescore, re-audit, inspect its membership/media, compare further checkpoints on it or tune against it.** Existing A2 historical final test macro-F1 0.193714 and accuracy .202381 are already documented in `CONF_F1_TEST_final_report.md` and may only be described as that historical one-time result, never reused for model selection. Allowed historical confirmation claim: “A2 met the pre-declared CONF-F234-v1 rule on validation”; do not present validation as new test or proof of generalization. Do not substitute `Anomaly_Test.txt`/testing normals for this test.
- User supplied and authorized exploratory use of 800 normal videos under `D:\mou-129\thesis_project\behavior_recognition\data\ucf_crime_training_normals_v1\videos\Training_Normal_Videos_Anomaly`, third-party HuggingFace mirror, not proven official or supervisor approved. The user explicitly **declined using the pre-existing whole-corpus stored SHA inventory** because it may contain sealed-test hashes. Never read inventory data rows for matching, test metadata, membership or media to bypass that decision. 800 candidates have 789 unique SHA; 11 duplicate groups and five exact matches with allowed dev videos; 27 flagged, leaving **773 provisional** under conservative exact-byte filtering. 773 are **not approved/established safe to train** until an allowed method establishes source/test separation. Exact hashes do not rule out re-encodings or source/camera near-duplicates. User said no other independently source-separated labeled dataset is currently available. Do not imply the mirror 800 were used to train; they were not.
- Never Run All; do not run more than one GPU job concurrently, do not rerun completed trainers/audits/summaries or rebuild existing frozen grid16 cache. Use exclusive outputs/new run paths and inspect partial failure before rerun. Preserve snake_case, zero-padded notebook names under each module and check live directory before picking serial; `from common import *` where appropriate. Workspace lacks PyTorch/CUDA, so code here can be parsed/synthetically reasoned but no claim of actual lab training or GPU verification. Provide code inline where practical; use lab paths only the user supplied or code-derived.
- User intends to continue now with Module 3; do not start new Video Swin experiments unless user or supervisor explicitly requests later. Provide useful code in one coherent batch where safe, rather than endless separate audits; no accuracy claims without evidence.

## Module 2 architecture, data and best exploratory results

Shared Video Swin produces 14-class recognition (Normal_Videos_event is one of the 14) and separate abnormal-vs-normal score; CLIP contributes independently to video-class fusion. All recognition primary scores are **video macro-F1**, not binary AUC. Original allowed development set 532 videos = 38/class × 14; five video-level stratified folds have ~425 train, ~107 heldout. Fold membership is video-disjoint but source/near-duplicate disjointness is NOT established. Each fold's backbone originally started independently from generic Kinetics, not a UCF model trained on that fold's heldout videos. Folds repeatedly inspected, not independent final evidence; upstream pretrained-data overlap unknown.

Best pooled exploratory 14-class **normal-balanced Video Swin top-quarter probability fusion with frozen CLIP**: pooled `.282549`, fold mean `.266176`. These are OOF predictions, not an evaluated five-checkpoint ensemble or final full-data refit. Cell31 binary same-fold backbone + UCF/SHT train-only logistic head: pooled ROC-AUC `.896388`, AP `.990043`; at `.30` (selected post-hoc) normal correct 9/38, abnormal missed 9/494; at `.50` normal correct 13/38, abnormal missed 11/494. Neither threshold independently calibrated or guaranteed; normal performance poor.

Cell54 tuned Swin + weak temporal BiGRU: pooled/mean fusion `.274996/.267892` vs previous topquarter `.282549/.266176`, conflicting metrics, no clear pooled gain. Train-grid head in-sample mean `.993466` vs heldout temporal mean `.225659`, with different clip sampling; serious gap but no proven singular cause. Binary AUC `.881579`; .30 normal correct 23/38, abnormal misses 45/494; .50 normal 31/38, misses 126/494. Normal recall improves at expense of misses; only two thresholds shown, cannot assert no better threshold exists. Not independently audited, not promoted.

Fresh Cell55 fixed3 Kinetics + weak MIL fold1 completed once: train-grid F1 `.628194`, heldout Swin `.174523`, fresh+CLIP `.200729` vs prior top-quarter+CLIP `.231319`; B .30 normal 1/7 and misses 14/100, .50 normal 4/7 and misses 17/100; AUC `.792857`. Source SHA `2873b1165a406b12deffc6759aa64eb12d6d32d6088571e5357a73a7b488283a`; protocol SHA `584fdfc25dc7812db86278372bf16a6e79d920db7d10d5a4e73556b072174833`. No early stop; no old UCF weights; no test/mirror; do not rerun.

Fresh Cell55B early-stop completed once: 340 UCF inner-fit, 85 inner val, 107 outer heldout, SHT 329 train normals; generic Kinetics, no old UCF-trained weights. Inner F1 by epoch `.094813/.128015/.245090/.239254`; selected epoch 3 from inner validation. Train-grid in-sample `.665472` (different sampling); heldout Swin `.204227`, +CLIP `.194195` vs old fold1 topquarter `.231319`. Binary .30 normal 0/7, misses 5/100 vs old 1/7,3/100; .50 normal 1/7, misses11/100 vs old 1/7,4/100; AUC `.775714`. Fold1 repeatedly inspected and only 7 normal; no reliable safety conclusion. Source SHA `bfd2f9bdadd556773fbdb0634e04a18f9387b8f31fd7056484b86c23c593a196`, protocol SHA `912371153333952a833f175732602e7e6eab8dad6361fb6448807178526cf050`; completed at `runs/sc5f_fresh_weak_mil_earlystop_v1`, not independently audited/promoted; do not rerun. Full record `/home/user/SC5F_cell55b_lab_result.md`.

Cell50/51 sparse classwise bag MIL audit PASS, pooled bag+CLIP `.267463` vs top-quarter `.282549`; Cell48/49 regularized head audit PASS fusion pooled `.275734`. Cell52 generic Kinetics frozen backbone fusion `.255903` and Cell53 generic Kinetics BiGRU fusion `.249931`, neither promoted. No claim of exact cause; 50–70% remains unmet.

## Closeout and notebook state

User created actual `behavior_recognition\09_behavior_recognition_closeout.ipynb` (live names 00–09 established, plus CONF runbook). First cell verified saved pins/checkpoints and Cell54 summary, not independent audit; second wrote `reports\behavior_recognition_closeout_v1.json` SHA `5d6cdfef9ff526a951028010213635b62ea671708c913f332167a21fbd964947` and `.md` SHA `08f3b521900281346eb08a70bbc52619cdbe09bffe3a02dfa1b76e3446cd1105`. It is an honest historical research closeout, not an automatically updated record of later fresh Cell55/55B. Optional demo definition was executed but no video opened/GPU used; its five-checkpoint ensemble and raw decoder were never independently evaluated and must not inherit OOF metrics or be treated as a safety system. `SC5F_closeout_lab_result.md` records.

## Sources / earlier research

User provided Vosta & Yow (2022), DOI `https://doi.org/10.3390/app12031021`, ResNet50 adjacent-frame differences + ConvLSTM; paper binary AUC 81.71% is not 14-class macro-F1, and its reported 14-class F1 23.60% lacks clearly specified averaging/split comparability. Our GRU on pooled Video Swin clip features is inspired by temporal modelling, not paper's ConvLSTM or an exact reproduction. Sultani UCF official `https://www.crcv.ucf.edu/projects/real-world/`: weak video-level multiple-instance bags; one should not assign class/anomaly/normal labels to every clip in a positive video. XD-Violence covers selected violence/accident/explosion categories, not all 13 UCF crimes and contains non-CCTV domains; may be useful for binary under a separately approved protocol but is not a replacement for all recognition data. UCF Crime2Local is a UCF-derived subset, not independent fresh videos. No external dataset can be assumed split/duplicate-free or capable of 14-way target; inspect license/provenance without opening sealed test. Additional sources and complete experiment logs remain below and in workspace.

## Key workspace artifacts to carry forward

- `/home/user/HANDOFF_NEW_CHAT_updated.md` and `/home/user/THESIS_MASTER_CONTEXT_V3_updated.md`: updated detailed handoff/context, original history preserved below; user is moving sites and explicitly requested both.
- `/home/user/SC5F_cell55b_lab_result.md`, `SC5F_cell55_lab_result.md`, `SC5F_cell54_lab_result.md`, `SC5F_closeout_lab_result.md`: newest precise outcomes.
- `/home/user/09_behavior_recognition_closeout.ipynb`: workspace copy; lab notebook was separately pasted/executed; after initial execution it was updated locally with optional 55B source, so do not assume identical file bytes to lab. `/home/user/CLOSEOUT_cell05b_fresh_weak_mil_earlystop.py`: completed Cell55B source; don't rerun.
- `/home/user/08_swin_clip_five_fold.ipynb`: workspace notebook with Cells31–54; lab is separate. Completed experiment scripts/results in `/home/user/SWIN_CLIP_cell*.py` and `/home/user/SC5F_cell*_lab_result.md`.
- `/home/user/behavior_recognition_closeout_report.md`: portable explanatory historical report; live report hashes above.
- `/home/user/thesis_outline_extracted.txt`, `/home/user/uploads/thesis_outline_final.pdf`, `/home/user/paper_ucf_extracted.txt`, `/home/user/uploads/paper_ucf.pdf`, `/home/user/PAPER_VOSTA_YOW_2022_relevance.md`: conceptual architecture and source reference.
- `/home/user/CONF_F1_TEST_final_report.md`: historical final A2; test is sealed and must never be repeated.


---

# HISTORICAL RECORDS — newer current state above overrides conflicting old snapshots

# LATEST — Cell55B complete; user wants Module3; Module1 location supplied, contents not inspected

User posted full result `SC5F_cell55b_lab_result.md`: fresh Swin+BiGRU inner-early-stop best epoch3, outer fold1 Swin+CLIP macro F1 .194195 vs prior top-quarter .231319, HeadB .30 normal 0/7, missed 5/100 vs old 1/7, 3/100; .50 normal 1/7, misses11/100 vs old 1/7 4/100, AUC .775714. In-sample train .665472, sampled differently, outer only 107 and just 7 normals. No old UCF weights; no test/mirror. Source SHA `bfd2f9bdadd556773fbdb0634e04a18f9387b8f31fd7056484b86c23c593a196`, protocol SHA `912371153333952a833f175732602e7e6eab8dad6361fb6448807178526cf050`. Do not rerun/promote; user explicitly wants move to Module3 after run, no more Module2 jobs.

User gave Module1 path `D:\mou-129\thesis_project\weapon_detection`. Actual lab directory inaccessible to assistant. Thesis outline conceptual Module3 YOLO weapon/fire detector + Video Swin, 13-D risk feature, TCML threat-conditioned modulation + fusion MLP; do not assume plan implemented or artificially align unrelated labelled datasets. Need find Module1 checkpoint and paired predictions on videos with Module2 outputs, and provenance source-group split; no sealed test/train on test, user rejected all-corpus SHA. Next deliver minimal read-only lab metadata inventory or ask for outputs, then construct Module3 notebook under correct convention/available serial. Module2 5fold audited OOF is best working exploratory class fusion .282549 F1, HeadB Cell31 .896388 AUC .30 normal9/38 missed9/494. Cell55B only fold1 fresh output unfit for cross-fold OOF. 09 closeout report completed. User exhausted and wants finish in 2h, combine as much as responsibly possible, no more Module2 audits/train.

---

# LATEST — User explicitly wants five-step fresh paper-inspired model including inner early stopping. Revised Cell5b delivered, NOT RUN.

Supersedes `CLOSEOUT_cell05_fresh_weak_mil_fold1.py` / SC5F-55 (user did not report running old one). New `CLOSEOUT_cell05b_fresh_weak_mil_earlystop.py`, normalized SHA `bfd2f9bdadd556773fbdb0634e04a18f9387b8f31fd7056484b86c23c593a196`, replaces last optional Cell5 in local 09 notebook (lab is separate, user should paste new code in a new code cell, do not run old 55; if old is already running don't start concurrently). One serial GPU job, single exploratory outer fold. Uses pinned generic Kinetics Video Swin, no old UCF weights or optimizer, epoch1 freeze backbone and then only final stage/norm low lr, BiGRU / weak video bag 14way UCF Head A + binary Head B, SHT 329 original-training normals B only; known UCF normal and SHT normal total weighted separately; four sampled chronological train clips, P2 evaluation; fixed frozen CLIP fusion of stored heldout probabilities, not binary hard routing. Vosta & Yow actual paper ResNet50 frame difference + ConvLSTM, BiGRU here is inspired not reproduction; Sultani MIL supports bag video-level weak labels.

Outer fold1 425 train/107 heldout from previously inspected dev. Inner `StratifiedShuffleSplit` on outer train creates 340 fit/85 inner val, per class >=24/6; CPU metadata only, not source-group verified, SHT source/near duplication unknown, no sealed test. Max four epochs, min 2, patience1 and .001 F1 increase; inner video macro-F1 only drives selection, binary inner metrics observed not calibrated, save best state and score outer once. Outer 107 includes just 7 normal/100 abnormal; no 2% safety, 90% binary, F1 50–70 or no-overfit guarantee. In-sample train metric different clips than eval, diagnostic only. Heldout unchanged once but earlier inspected so not independent. Model fit uses fewer UCF videos than previous 425 because inner validation, tradeoff and performance may decline. It cannot use all videos and maintain heldout independent evaluation. 800/773 mirror not used, source/test overlap unresolved, user forbade reading whole inventory; no video/split from sealed test. Prior 09 closeout report remains historical and does not describe this new model. One GPU job, runtime unmeasured may exceed two hours. AST/name-binding, synthetic sklearn split counts, chronology/dedup and class-balanced weight tests passed locally, no PyTorch available so GPU training not locally run, embedded synthetic temporal smoke; if failure inspect partial results before rerun. Exclusive new artifacts `runs/sc5f_fresh_weak_mil_earlystop_v1` and related source/protocol. User requested best step and does not want back/forth.

09 closeout notebook first two cells completed user side, report JSON SHA `5d6cdfef9ff526a951028010213635b62ea671708c913f332167a21fbd964947`, markdown SHA `08f3b521900281346eb08a70bbc52619cdbe09bffe3a02dfa1b76e3446cd1105`; optional Cell3 demo definition only run, no video/GPU. See `SC5F_closeout_lab_result.md`. Cell54 results temporal+CLIP pooled .274996 vs baseline .282549, in-sample .993466 vs heldout .225659, B .30 normal 23/38 but missed 45/494.

---

# LATEST — Fresh model Cell5 for notebook09 delivered; NOT RUN

User after closeout asks start fresh with no old trained weights, use all video possible, new structure, apply anti-overfit safeguards. User previously wants finish within 2 hours, no Run All, one GPU job serial, no sealed test, previously refused reading all-corpus SHA, no verified separation for 773 mirror candidates; no additional source-separated data. Can't claim no overfitting, 90% binary, 2% missed or 50–70% multiclass guarantee. Explain 800 candidates not used; 107 dev videos heldout (can't both train all and validate).

Created `/home/user/CLOSEOUT_cell05_fresh_weak_mil_fold1.py`, appended notebook09 Cell5 locally, user lab notebook separate and should paste this code in a NEW cell after previous, once. Normalized source SHA `2873b1165a406b12deffc6759aa64eb12d6d32d6088571e5357a73a7b488283a`. Not run. Generic Kinetics pretrained pinned Swin only, no prior UCF trained checkpoint or optimizer. 425 fold1 train UCF, 329 SHT training normals (Head B only), 107 fold1 UCF heldout scored once after 3 fixed epochs; no new 800 normals/test. 4 nonrepeated chronological selected train clips per video, SHT 4, full P2 val (max8), shared BiGRU hidden32 each direction, dropout .30, A14 and B bag-level sparse top quarter weak labels, positive sparsity and smoothness, CE only UCF, balanced B UCF normal/SHT/abnormal. Epoch1 frozen trunk; epochs2–3 unfreeze final generic Swin block/norm at 3e-5 while BiGRU/head 3e-4, fixed AdamW wd.1 and gradient clip1; 2 video bags per batch single GPU. Fold1 was repeatedly inspected, only 7 normals/100 abnormal; independent generalization/2% miss cannot be established; train-grid diagnostic resampled, heldout P2 policy different. Reference old fold1 Swin+CLIP from audited saved predictions, class 14 pooled top-k (new logits vs old probabilities differ) so compare overall exploratory. Binary metrics at .30/.50 with .30 posthoc; no deployment claim. Check prerequisites pinned, cache checks, synthetic mask/grad, GPU guards, exclusive source/protocol and output, no previous paths overwritten. Complete run outputs new checkpoint plus summary. Runtime unmeasured, could exceed remaining deadline. Syntax/symbol scoping and NumPy chronology/weights smoke passed locally; workspace lacks torch so no PyTorch/GPU run, lab smoke precedes training. If failure inspect before rerun. One GPU job serial. Source and report output under `runs/sc5f_fresh_weak_mil_fold1_v1`; no independent selection; decide after one fold before 5.

09 notebook Cells1–2 completed user side, report `reports/behavior_recognition_closeout_v1.json` SHA `5d6cdfef9ff526a951028010213635b62ea671708c913f332167a21fbd964947`; markdown SHA `08f3b521900281346eb08a70bbc52619cdbe09bffe3a02dfa1b76e3446cd1105`; optional Cell3 demo function defined, no video opened, Cell4 not run. Demo ensemble/raw-video decoder not independently evaluated; no safety guarantee. `SC5F_closeout_lab_result.md` records. Cell54 completed, train F1 .993466 vs heldout .225659, new fusion pooled .274996 vs baseline .282549, .30 normal 23/38 but missed 45/494, .50 normal 31/38 but missed 126/494.

---

# LATEST — Cell54 run complete; no new UCF data available, normal recall improved but missed abnormalities increased

`SC5F_cell54_lab_result.md` captures full output. Source SHA `59b69d398f5cc553cce94c224528cd9fe4e6f287eb74f7df209486ab4e97a390`, protocol SHA `cc1035ff1e6f0707ca8902da1097e5824f04fe596c14bfdabb80c27f717a9db1`; 5 CPU folds completed once, smoke passed, not independently audited. Pooled/fold-mean 14class macro F1 temporal+CLIP .274996/.267892 vs audited prior topquarter .282549/.266176; pooled -.007553, fold mean +.001716, no clear meaningful overall improvement, observed folds. train grid temporal .993466 vs heldout temporal mean .225659, severe in-sample gap, training backbone saw training vids, train/val sampling differs. Binary new AUC .881579 vs Cell31 .896388. Threshold .30 normal 23/38=60.526% vs 9/38=23.684%, misses 45/494=9.109% vs 9/494=1.822%; .50 normal 31/38=81.579% vs 13/38=34.211%, misses 126/494=25.506% vs 11/494=2.227%. High normal recall at expense of abnormalities, violates original <=2% goal at both thresholds, 90% both not established. Only two thresholds shown; no evidence no other tradeoff exists, exploratory thresholds no guarantee and no deployment. No independent data (user explicitly selected no) and no expansion UCF training, 773 mirror unsafe as long as unestablished separation from sealed test and user denied stored hashes. No standalone audit done, user dislikes continued audit/experiment churn.

---

# LATEST — User says no additional labelled source-separated data; Cell54 prepared/delivered NOT RUN

User selected “না, আর data নেই” when asked if extra source-separated UCF/independent data existed. Wants do all possible at once: improve normal and 14 classes, train temporal on weak video labels, retain Video Swin, avoid endless experiments. No additional UCF training data can be honestly claimed; 800 mirror normals authorized for exploration but 773 unsafe pending allowed test/source separation, and user refused reading prior whole-corpus SHA inventory; never use them or open sealed action test. Existing 532 dev videos and 329 SHT original-training normals are available, not independently source-disjoint by proof.

`SWIN_CLIP_cell54_tuned_swin_temporal_mil.py`, normalized SHA `59b69d398f5cc553cce94c224528cd9fe4e6f287eb74f7df209486ab4e97a390`, appended notebook 08 Cell54, delivered NOT RUN. A single CPU-only run reuses Cell50 audited per-fold Swin clip features and Cell31 audited one-clip SHT normal features; no GPU and no raw clips. Reconstruct deterministic 8 UCF grid train draws and sort by start_frame, remove repeated starts; heldout uses original P2 features with correct chronology, both have only a few clips so miss events. Same-fold UCF-trained frozen backbone; one layer bidirectional GRU 32 each way, bag-level class and binary logits top quarter, two heads, UCF 14class only, SHT Head B normal only, gradient shared; 8 epochs, mild smoothing/sparsity, dropout .25, weight decay .1. Fixed binary loss mass 50% positives, 25% UCF normals, 25% SHT normals to avoid SHT swamping UCF; not guaranteed to improve normal. Compare frozen CLIP 50/50 and audited top-quarter fusion on same P2 heldout clips plus old Cell31 B at .30/.50, no threshold calibration/routing. Five serial folds only, saved checkpoints/outputs, no auto-promotion. 14class no additional UCF videos; UCF-train-finetuned backbone has seen those training videos; train/heldout clip policy differs and folds repeatedly inspected, so large overfitting risk and no independent generalization or safety guarantee. Possible thresholds .30 post-hoc, normal prevalence tiny, 90% all-abnormal accuracy invalid. Previous Cell53 generic BiGRU .249931 vs previous top-quarter .282549 and B AUC .758630, no guarantee new head helps.

AST and variable scope and NumPy binary-weight smoke passed locally, but no PyTorch locally; GRU/mask/gradient smoke built into cell and runs on user lab CPU before training. No CPU training run claimed. No separate audit per user; evaluate completion/output after one run. No rerun if error without inspection. Source/protocol exclusive. Runtime unmeasured.

---

# LATEST — Cell53 temporal MIL implemented and delivered; NOT RUN

User requests direct work without repeated audit/experiment back-and-forth. Created `/home/user/SWIN_CLIP_cell53_temporal_mil_dualhead.py`, appended notebook 08 as Cell53. Normalized source SHA `a8f20d56c7b2fef4d4237a55d69d5718d8604ee4e9ea351de38d683a882e5059`. One serial GPU job with integrated guards and metrics, no separate audit step scheduled unless final promoted candidate. Frozen Kinetics generic Video Swin, extracts all unique chronological grid16 clip starts for 532 UCF development videos and 329 ShanghaiTech training-only normals (<=13776 clips) once; validates start_frame and clip_idx ordering, removes duplicate starts, sha-checks clip contents. Training and evaluation same grid policy. Head is 1-layer BiGRU hidden32 each way, 14class A and binary B, top-quarter pooled per-class/binary logits, weak video-level labels only; SHT normal Head B only, no temporal/pseudo labels or mirror/test. Train-only UCF clip scaler per fold, dropout .25, 8 fixed epochs AdamW 0.0003 wd .1, gradient clip1, UCF A CE label_smoothing .1, normal-balanced B BCE, tiny positive-bag sparsity + temporal smoothness, five folds serial. Fixed 50/50 frozen old P2 CLIP fusion; compare old audited P2 baseline and Cell31 binary, but both backbone/head and sampling differ. Reports F1, binary AUC/AP and thresholds .3/.5, .3 post-hoc, no binary gating/safety claim; train/grid vs heldout gap is in-sample vs heldout. Small data can still overfit; timeline might miss events, generic Kinetics overlap unknown. Audits themselves insufficient to prove generalization, independent labelled source-group-disjoint test/calibration required, user forbids sealed action test rerun or reading whole-corpus SHA rows. Prior user 2% abnormal miss target persists alongside new around 90% binary acceptance but no guarantee. Pooled accuracy alone misleading.

AST, variable-binding and NumPy mask/pool checks passed locally; no local PyTorch, actual GRU synthetic smoke is built into notebook before GPU guard, no local GPU training. User must paste and run exactly once, not Run All or alongside another GPU job. Source/protocol exclusive writes after preflight; if error inspect before rerunning. User output pending, no run claimed. Cell52 audit was not independently run and not needed for Cell53; Cell52 worse than older best .255903 vs .282549 macro-F1, binary .30 2/38 normal and 3/494 misses. Paper Vosta & Yow ResNet+ConvLSTM inspires BiGRU, not same architecture.

---

# LATEST — Cell52 completed; user asks consolidate experiments and build paper-inspired temporal weak supervision

User now asks improve generalization as much as possible, tolerate around 90% binary if genuinely generalizing (metric unspecified), retain Video Swin core, classify 14 classes and normals, use user Vosta & Yow paper and add LSTM if appropriate. User wants less repeated audit/back-and-forth, delegates best step; retain previous low abnormal miss ≤2% as objective until expressly revised, not guarantee. Avoid misleading accuracy in 494-abnormal/38-normal dev; all-abnormal accuracy 92.86%. Can't guarantee zero overfitting, 90% binary or 50–70% macro-F1.

Cell52 generic-Kinetics-frozen shared Swin dual-head completed, no independent audit yet, not promoted. `SC5F_cell52_lab_result.md`: new fusion pooled F1 .255903 vs previous top-quarter .282549; new A train-P2 .611075 vs heldout .236322 mean, sampling differs. Binary .30 2/38 normal correctly classified, 3/494 missed abnormalities vs old 9/38 normal, 9/494 missed; .50 new 8/38 normal and 15/494 missed vs old 13/38, 11/494; new AUC .836725 vs Cell31 .896388. Threshold .30 post-hoc; no deployment decision. Source SHA `18a56140c75d9dcc3cdb822b2bd7771132cf596bf67bf138fcff846b71c33ed7`, protocol `cea2564a65b3e643df6dfe48f2da4989badd1f1fb844d43f5ebf37dc80421ec8`. No rerun.

Created draft `SC5F_temporal_mil_next_protocol_draft.md`, not implementation and not frozen. Proposed chronologically ordered Swin clips + lightweight BiGRU, shared representation, separate video-bag-level 14class and binary heads, use MIL rather than treating all abnormal-video clips as abnormal; recognized normal UCF/SHT train bags for normal loss, no pseudo-labels and no labels for uncertain segments; 14class head UCF only, CLIP frozen complementary, no hard binary gating unless independent calibration. Sultani official weak MIL https://www.crcv.ucf.edu/research/real-world-anomaly-detection-in-surveillance-videos/. User's Vosta & Yow https://doi.org/10.3390/app12031021 paper uses ResNet50 frame differences + ConvLSTM; our BiGRU on pooled Swin vectors is inspired, not ConvLSTM/reproduction; paper 81.71% is binary AUC, not 14class F1. Original training-grid cache has up to 16 clips, check time order metadata/short bags; choose same train and eval sampling; no rebuilding old frozen cache. Comparison prior P2 sampling vs new grid confounded unless evaluate old baseline on matched clips. Generic backbone can underperform; fixed regularization, fold/inner training-only calibration, heldout once, final one consolidated audit, independent source-group-disjoint normal+abnormal+14class data still needed for valid generalization; no test/mirror/inventory rows. Draft not yet implemented. Implement carefully with preflight+synthetic checks integrated to reduce handoffs, no result promised.

---

# LATEST — Cell51 audit PASS; Cell52 generic Kinetics shared dual-head experiment delivered, NOT RUN

Cell51 `SC5F-51-SPARSE-BAG-AUDIT-v1` independently refit saved clip features / 20 epochs / metrics all 5 folds PASS; report `reports/sc5f_sparse_bag_multiclass_v1_audit.json` 20222 B SHA `605a2ae7f0364975011ad7743d32a518d983ab57d449f78a52e9d063f8313c43`, GPU=0, test=0, mirror=0; no backbone/CLIP reforward. Sparse bag+CLIP pooled F1 .267463 vs old topquarter fusion .282549 and Cell48 logistic fusion .275734, not promoted; bag head train .997641 vs heldout .239923; sampling differs and backbone saw training vids. `SC5F_cell51_lab_result.md`. User seeks 14class .50-.70, 2% anomaly miss, anti-overfit; previous dev folds repeatedly seen so no independent confirmation.

Cell52 `SWIN_CLIP_cell52_kinetics_frozen_dualhead.py`, normalized source SHA `18a56140c75d9dcc3cdb822b2bd7771132cf596bf67bf138fcff846b71c33ed7`, delivered NOT RUN. New post-hoc exploratory protocol: use generic Kinetics pretrained Video Swin frozen (SHA `7615ae035996b65eb38dad437ae533d2dfcd36f9f89d28c0f0fa7bfb8e6b3130`) rather than same-fold UCF-tuned memorizing backbone; extract once on GPU 6,352 allowed cached clips (532 UCF dev *4 train grid, 3895 UCF dev P2, 329 unique SHT original-train normal *1), with fixed deterministic RNG and hashes, UCF generic P2 features extracted independent of labels. Save video features. Five serial CPU fold heads share generic backbone: 14way C=.001 train-only UCF fold videos; binary C=.01 balanced train UCF normals+abnormals plus 329 SHT training normals, no SHT recognition labels. Separate scaler trained per head on its training set, folded into linear weights; both output same generic shared backbone, CLIP frozen zero-shot complementary. Evaluate same UCF heldout folds, fixed old CLIP .5 fusion, primary multiclass F1 pooled/fold mean vs audited older normalbalanced and top-quarter; binary AUC/AP, .3/.5 miss & normal recall vs Cell31, train-P2 vs heldout F1. .30 posthoc and uncalibrated; cannot guarantee <2% miss. Train clip selection differs from previous Cell48 so not a clean one-factor causal backbone comparison, generic pretraining overlap unknown. No mirror/whole-corpus SHA/test/test split/SHT test, only pinned approved cache rows. Protocol/source freeze before inference; one GPU job serial extraction then CPU fitting; may take appreciable time, no measured runtime. Saves scores/video features and independent weights for later audit. AST/symtable and synthetic sklearn 768-d 14way+binary folding tests pass; GPU extraction not tested locally. Does NOT touch prior artifacts; don't rerun on failure without inspection. User declined reading prior whole-corpus stored SHA including test, so mirror remains excluded; independent validation/calibration requiring abnormal and 14class labels still outstanding; 50–70% not guaranteed.

---

# LATEST — Cell50 sparse bag multiclass done, Cell51 independent saved-feature audit delivered NOT RUN

Cell50 source SHA `2a1dc7cc608a6c4cff89441f7dc46fd1fdc866ae86a4aa11e6d7ee5b2c856fbe`, protocol SHA `192909c3082aec0cff2df38abf281592e563e864e47c2d4016fac40630bcc722`; completed serial five folds, 20919 clips, no sealed test/SHT test/mirror. New sparse bag pooled 14class macro-F1 .247587, bag+CLIP .267463; prior unweighted fixed fusion from normalbalanced head .260716, top-quarter fusion .282549; Cell48 regularized fusion .275734. Bag+CLIP vs old top-quarter lower by .015086 pooled, vs Cell48 new fusion lower by .008271 pooled; fold mean bag fusion .262794 vs old topquarter .266176 and Cell48 .269999. No overall improvement or target 50–70, do not promote. Train grid bag mean .997641 vs heldout bag mean .239923, large in-sample gap; train vs heldout clip policy differs and trained backbone has seen train videos, so not proof literal memorization or isolated cause. Sparse classwise clip-logit pool ignores temporal order; not MTFL reproduction. Existing binary Head B unchanged and NOT reevaluated, no safety claim. `SC5F_cell50_lab_result.md` contains.

Cell51 `SWIN_CLIP_cell51_audit_sparse_bag.py`, normalized source SHA `afe62cf609e5c9af8d1c1b687c4970aac68baeee69ff9703bc1de3f389aac6b3`, delivered NOT RUN. CPU-only audit pins Cell50 source/protocol, audits30/32/49, checks 20,919 saved feature membership/deterministic draws, refits same 20-epoch CPU torch bag head using seeded dropout+AdamW and scaler, validates weight/loss/probabilities/CLIP/fold and pooled F1. Does not re-forward Swin/CLIP, read video or test, or use mirror. Writes exclusive `reports/sc5f_sparse_bag_multiclass_v1_audit.json`; no blind rerun on failure. AST/scope and numpy synthetic pooling/F1 passed, local PyTorch not available, no claimed CPU torch lab test. Same CPU library/version/thread environment needed for near-exact seeded refit; if mismatch inspect without weakening or rerunning unchanged. Sealed test never open/re-use, user explicitly declined reading full-corpus stored SHA rows. Mirror 773 remain unapproved for training due unknown sealed duplicates and provenance. Do not represent binary safety or 50–70% as achieved.

---

# LATEST — Cell49 audit PASS; new exploratory sparse video-bag multiclass Cell50 delivered, not run

Cell49 `SC5F-49-MULTICLASS-REGULARIZED-AUDIT-v1` PASS 5 folds, saved feature 14way logistic refit + CLIP/fold scores; report `reports/sc5f_multiclass_regularized_head_v1_audit.json`, 19425 B SHA `da2836b859772079d5a617de33c8e156eddd007d37d17476b54be2dd4ac43a16`. Pooled new fixed fusion .275734 vs old fixed .260716 but old top-quarter fusion .282549; fold mean .269999 vs .250011 and .266176. Exploratory, mixed not clear overall gain; ~28% << user 50–70%. Mean in-sample matched-P2 train F1 .993480 vs new head heldout .265615, big generalization gap, not proof of literal memorization. Binary head unchanged not evaluated; no 2% safety guarantee. Audit saved features only, not independent model re-forward; no test/mirror. `SC5F_cell49_lab_result.md`.

Research: official UCF dataset's weakly-supervised MIL premise is that untrimmed abnormal video has only video-level label and not all segments anomalous (https://www.crcv.ucf.edu/projects/real-world/). MTFL applies Video Swin with multi-timescale features to abnormality and classification (https://arxiv.org/pdf/2410.05900); reported 89.78% binary AUC not comparable to our 14-class macro-F1. Its VADD/UCF recognition checkpoints were selected on UCF test (https://huggingface.co/erkutt/MTFL_UCF_Crime), so DO NOT use them: test/fold contamination. No pseudo-labels or test frame annotations.

Cell50 `SWIN_CLIP_cell50_sparse_bag_multiclass_train.py` delivered, NOT RUN, normalized source SHA `2a1dc7cc608a6c4cff89441f7dc46fd1fdc866ae86a4aa11e6d7ee5b2c856fbe`. New post-hoc exploratory one GPU job, five folds serial, 20,919 cached clips (~47 GiB uncompressed I/O) and CPU 14way head training; GPU runtime unknown, maybe significant. Checks A30/A32/A49 audit pins, environment, 5 matching fold checkpoints and train/dev split, both grid16/P2 manifests. Freezes separate source/protocol before GPU work; frozen same-fold UCF normalbalanced backbone and existing Head B (no new binary test), 8 deterministic UCF grid16 train clips/video and P2 heldout, clip feature extraction bf16; train-only scaler over train clip vectors and CPU linear 14class head, per-class top-quarter clip logits averaged, video-label CE + smoothing .1, dropout .2, AdamW .0005 wd .1, 20 fixed epochs, seed, no early stop, 50/50 existing frozen CLIP comparison; report OOF video macro-F1 vs old Swin, fixed fusion, top-quarter. This is sparse MIL-style clip selection, NOT a temporal sequence model (pooling ignores order), no segment labels/pseudo-labels, not MTFL reproduction. Save train/heldout clip features (roughly 60+MB) and head for later audit. No mirror, SHT or test access; candidate 800 denied sealed-hash check, do not use. All folds repeatedly inspected; independent unseen source-disjoint validation required, safety and 50–70% not guaranteed. Source AST/symtable + numpy topk synthetic only tested locally; NO CPU torch/GPU local testing, lab guard runs synthetic torch-gradient test pre-inference. Do not rerun/overwrite on partial; check logs.

---

# LATEST — Cell48 14-way regularized head completed; Cell49 audit delivered, not run

Cell48 source SHA `9e9eee737fd0fe1f9f64dfed2b2b8d2e43fe64f9766a7aac9cac540c38af42fd`, protocol SHA `7490a33ef9ec820fca92f75a3f377aea0fc7cf2d53874669b21bb9f2c773fd9f`, completed five CPU folds on same-fold UCF in-train features, no GPU, test, extra mirror. New C=.001 14-way head fixed backbone plus optional fixed CLIP fusion: pooled macro F1 new head .275510, new fusion .275734, old normalbalanced Swin logit .242638, old fixed fusion .260716, old top-quarter fusion .282549; fold means .265615, .269999, .229196, .250011, .266176. New fusion vs old fixed +.015018 pooled and +.019988 fold mean, descriptive only; vs old top-quarter -.006815 pooled but +.003823 fold mean, mixed/no clear overall gain, far below 0.50–0.70 goal. Matched-P2 in-sample train mean .993480 vs heldout new linear fold mean .265615, very large generalization gap, no proof literal memorization or cause; same train videos fed backbone/head. 14way results only; binary head frozen not evaluated, no new anomaly safety claim. Repeated development folds, not independently confirmed. `SC5F_cell48_lab_result.md`.

Cell49 `SWIN_CLIP_cell49_audit_multiclass_regularized.py` delivered NOT RUN, normalized SHA `5bf7df7c9c3942e8b099a10a5b1f5bdb54e34178742c36a27ad0c5afc5f36741`: CPU audit pins prior audits/features/CLIP and new source/protocol, independently fits 14-way head on saved in-fold train features, validates fitted weights, train P2 and heldout probabilities and CLIP fusion, multiclass F1 (fold and pooled), exclusive report `reports/sc5f_multiclass_regularized_head_v1_audit.json`. Cannot independently reforward backbone/CLIP or inspect historical inputs; no test/GPU/extra mirror/binary routing. AST/scope/14-way F1 synthetic test passed; no blind reruns after failure.

Important: user explicitly declined using prior whole-corpus SHA inventory including sealed test hashes; do NOT read those rows or test membership/media. Extra 800 candidates include exact duplicates of 5 previously used dev normals despite IDs/names different, leaving potential sealed-test duplication unknown; no candidate automatically safe for training. User's broad authorization for exploratory mirror does not prove official provenance or grant permission for declined metadata. Need new data and independently sourced calibration/confirmation including abnormal & 14class labels for claims.

---

# LATEST — User explicitly declined whole-corpus stored-hash check; Cell48 14-class experiment delivered, not run

Cell47 r1 header-only discovery completed; report `reports/sc5f_existing_audit_hash_headers_r1.json`, 8073 B SHA `302bd9cbe3f481bc91ae1822817a6e1d4f0144b5a2e4b23e41151b7f31a1957d`. `sha256_inventory_v1.csv` contains hashes and train/test role metadata for all 1000 raw videos; assistant asked permission to use only hash column as blanket matching/exclusion without test media/split/membership; user expressly chose NO. Do NOT read whole-corpus hash rows or other test-related metadata for this purpose, do not open test media/split or use old A2 test again. User earlier generally authorized mirror, but given 5 exact dev duplicates with different filenames, no reliable evidence 773 unmatched candidates do not duplicate sealed test/source groups; without permitted exclusion/provenance method do not use 800 mirror training or evaluation. No label/claim clean just by random splitting. Need independently sourced approved 14-class and anomaly validation data and group-disjointness for credible final results; 800 normals cannot evaluate abnormal recall or 14-class macro F1. Original 14class target now 50–70%, not guaranteed.

To advance target while respecting decline, authored `SWIN_CLIP_cell48_multiclass_regularized_head.py`, appended notebook, NOT RUN. New separate post-hoc exploratory CPU experiment: same matching-fold previously trained frozen Swin backbone (and unchanged prior binary Head B); only UCF training features (425/426 per fold from Cell31, SHT and 800 excluded), fit training-only StandardScaler and fresh 14-way multinomial logistic regression C=.001 / lbfgs; fold scaler into linear weights. Same audited per-fold heldout P2 mean features, eval new head and fixed 50/50 fusion with previously audited frozen CLIP probabilities; report pooled and mean-fold video macro F1 vs prior normalbalanced Swin logit, fusion and top-quarter fusion, retain 14 classes. Train in-sample P2 from Cell39 and heldout P2 give overfit diagnostic but train videos were seen by both backbone/head. Source + protocol freeze before train and exclusive outputs, no GPU/video/test/test metadata/new data, no binary rerun and no 2% safety result. C/head/fusion new, not clean one-factor comparison to original 14way Head A, test fixed before compute after dev repeatedly seen; exploratory not independent validation or guaranteed improvement. Normal/abnormal head output is unchanged mathematically if combined with same backbone, but no downstream routing validation. Audits Cell30/32/40 pins. CPU synthetic 768-d 14-class logistic fit, raw folding, metrics passed; no lab run yet. Normalized source SHA `9e9eee737fd0fe1f9f64dfed2b2b8d2e43fe64f9766a7aac9cac540c38af42fd`. On error never rerun without inspect; if complete follow-up CPU saved-feature refit audit. `SC5F_cell47_r1_lab_result.md`.

---

# LATEST — Cell47 r0 failed on incorrectly transcribed Cell46 SHA; corrected r1 delivered NOT RUN

Cell47 r0 stopped at `RuntimeError: duplicate audit pin mismatch` in initial guard; assistant pin typo: used `cfcea86758e563c18f1cd2c6024a5c21fd5bf218a48f9e7cd3e14b23cb3cbf56` instead of user-reported Cell46 SHA `cfcea86758e563c18f1cd2c6024a5c21fd5bf218a48f9e7cd3e14b23ab3cbf56` (one differing character). Initial report-exists guard passed; no output writes, video or test, CSV schema inspection or GPU. Apologize, don't rerun r0 or Cell46. Corrected `/home/user/SWIN_CLIP_cell47_existing_hash_metadata_headers_r1.py`, BUILD `SC5F-47-EXISTING-AUDIT-HEADERS-r1`, normalized source SHA `2114e3a51bbceede8dfd138b5bb10f644ffb91ea95803dbb36236e1cfd3785d6`, fresh report `reports/sc5f_existing_audit_hash_headers_r1.json`; pin was rechecked exactly vs Cell46 lab result, 64 chars. Only CSV headers in narrow metadata folder, no CSV data rows, no test splits/videos, no training/GPU. Pending lab execution, record `SC5F_cell47_r0_lab_error.md`. All handoff context had erroneous hash strings replaced with actual Cell46 SHA. If corrected guard still fails, inspect file existence/size/hash without weakening pin.

---

# LATEST — Cell46 exact duplicate result audit PASS; Cell47 prior audit schema discovery delivered, not run

Cell46 `SC5F-46-EXACT-HASH-RESULT-AUDIT-v1` PASS, report `reports/sc5f_extra_ucf_normal_exact_byte_audit_check_v1.json`, 1015 B SHA `cfcea86758e563c18f1cd2c6024a5c21fd5bf218a48f9e7cd3e14b23ab3cbf56`. 11 candidate internal duplicate groups; 5 exact overlap groups with previously used 532 dev, ALL five dev videos normal (`Normal_Videos_event`), zero abnormal-label cross matches; zero SHT exact overlaps; 27 candidate files flagged union, provisional 773 remain after excluding every flagged file. Exact matches despite different names/IDs highlight risk: 773 are not proven independent, near duplicates and sealed test exact copies not compared; cannot assume any candidate eligible for training/confirmation. Metadata audit only, no SHA file re-hash, cannot independently verify dev-byte hash historical assertions, no GPU/test. `SC5F_cell46_lab_result.md`.

Prior project dataset audit had decoded/hashed all 1000 raw videos before test sealing; historical outputs may include a saved whole-corpus SHA metadata file, unknown. Cell47 `SWIN_CLIP_cell47_existing_hash_metadata_headers.py`, normalized source SHA `183b515077df6803e69f743a83fea4260d08a1f41be2372f06dc6387c0f16ecc`, delivered NOT RUN: checks Cell46 audit pin; scans only narrowly named dataset manifest CSV *headers* for SHA columns, no CSV data rows, video bytes, test splits/membership, GPU or training; exclusive report `reports/sc5f_existing_audit_hash_headers_v1.json`. Could help find existing hash metadata for a future non-scoring conservative exclusion without reopening known sealed video paths, but reading any later whole-corpus hash rows may include sealed-video metadata; explicitly scope/disclose first, do not identify test members or score/tune. This discovery cannot itself prove such hashes exist or source independence. No rerun if failure/partial. Third-party mirror exploratory user-authorized but supervisor official-only policy unresolved; need near-duplicate/source group and independent normal+abnormal/class-labelled calibration/confirmation before safety claims. 14-class F1 target .5-.7 remains not achieved.

---

# LATEST — Cell45 exact byte audit found duplicates; Cell46 metadata audit delivered NOT RUN

Cell45 SHA-hashed 800 candidate mirror files (68.31GiB) and exactly 532 allowed UCF development files (14.70GiB), 457.5s, no known sealed-test file/split, GPU or training; hashes vs pinned 330 SHT training manifest rows. 789 unique candidate hashes /800; 11 internal exact-duplicate groups, 5 distinct SHA groups exactly matching known UCF development, zero matching SHT train; 27 candidate files flagged in union. At most 773 remain after conservative exclusion of ALL files in internal duplicate groups plus all dev/SHT exact matches. This definitively shows filename/normalized-ID zero overlaps from Cells42–44 were not enough: five candidate byte-identical groups overlap dev despite zero names/IDs. Dev-match class(es) unknown until saved report analyzed; abnormal-vs-normal overlap would require label investigation. Report `reports/sc5f_extra_ucf_normal_exact_byte_audit_v1.json` 163048 B SHA `55e93798be01eddaded9ffb81c0aa9e8566f4fe72a754669b35273d7e0f25df0`. Never rerun Cell45. SHA checks exclude exact matches against 532 dev and SHT only; unknown near duplicates, scene/source-group and sealed-test content possible, so do not claim independent or test disjoint; no actual known test path opened. Third-party mirror user authorizes exploratory use, supervisor official-only policy still unresolved for main thesis. `SC5F_cell45_lab_result.md`.

Cell46 `SWIN_CLIP_cell46_audit_duplicate_findings.py` delivered NOT RUN, normalized SHA `857440c6ab0230bcf1352684cfebacbd9b91d8806d20f8e3bfa1047aef0de7dc`. CPU saved-report metadata check (no video/file rehash/GPU/test) pins Cell45 report and pinned 532 dev label CSVs/SHT train manifest, reconstructs internal groups and SHT matches, checks dev-match group links and classes, counts union flagged=27/remainder=773, detects abnormal class matches to investigate. It cannot independently prove the historic UCF dev SHA assertions since full dev digests not saved; cannot prove source/near-duplicate/test disjointness or approve 773 automatically. Writes exclusive `reports/sc5f_extra_ucf_normal_exact_byte_audit_check_v1.json`. Do not rerun on failure/output. Source AST/scope PASS. Next need address source provenance, group/near-duplicate independence, binary and 14class independent validation with unseen abnormal as well as normal, not simply random split of 773 and claim independence.

---

# LATEST — Cell44 metadata-only all 50 ID match zero; Cell45 byte-hash preflight delivered, NOT RUN

Cell44 user reports 50 original UCF event-normal filenames, 800 mirror candidate filenames, zero normalized numeric ID matches to any of 50, incl zero to known 38 dev; report `reports/sc5f_extra_ucf_normal_group_exclusion_v1.json`, 1168 B SHA `90c3468c4b7453a37dcc4ec7120e77263315236607f8d14e2bfa3f2252eca837`. Metadata for all 50 names, but no test-membership identification, media, GPU, training or test-split access. ID exclusion only, no proof scene/near-duplicate/test disjointness. User authorized mirror exploratory use 'use kor. problem nai'; not evidence supervisor approved third-party provenance for official-only thesis training. Mirror must be disclosed and supervisor policy verified before final main claim. `SC5F_cell44_lab_result.md`.

Cell45 `SWIN_CLIP_cell45_candidate_exact_byte_audit.py`, normalized SHA `ef1fe31a5a982fb4189f40d2a018f25a3b53df1518015331f2ce52828aaaf5a8` delivered NOT RUN, CPU data read, may take several minutes. Name-ID gate rechecks all 50 event filenames without determining which are test; hashes the 800 candidate video bytes and ONLY the 532 known-permitted UCF development video files (no known sealed test file/split), compares SHA within candidates and against dev, plus pre-pinned 330 ShanghaiTech original-train hashes (329 unique). Uses 50-100+GiB data reads, no decoder/GPU/training/writes except exclusive report `reports/sc5f_extra_ucf_normal_exact_byte_audit_v1.json`. Explicit critical uncertainty: even if it never opens known test paths, candidate file bytes could be unrecognized exact/near-duplicates of sealed test; this was not checked and cannot claim no sealed content overlap. SHA excludes exact byte copies against inspected development/SHT training sets only, not reencoding/near duplicates or source-group independence; candidate files flagged if collision, no candidate automatically approved. Previously pinned metadata and SRC SHA checks; hashes include candidate filename/hash list in report, tests synthetic file sha/AST passed. Don't rerun on error until inspected. Need define training/calibration/confirmation from source-group isolated verified allowed data, and separately unseen abnormal/14class validation; normal candidates alone not adequate.

---

# LATEST — Cell43 IDs no match vs 38 dev; user authorizes exploratory mirror use; Cell44 metadata exclusion delivered, not run

Cell43 reports all 800 candidate and 38 dev normal names parsed, zero candidate duplicate numeric IDs and zero numeric ID matches to 38 dev; report `reports/sc5f_extra_ucf_normal_source_id_check_v1.json` 1175 B SHA `d331921aaf79a62ea593871d8c79debfd7a565196b64db3dfab46d952b691887`. Numeric ID only, not evidence of content/source disjointness, 12 other event normals were not checked. Official CRCV page describes separate normal folders for action recognition vs anomaly detection; original CVPR 2018 paper says activity-recognition 50 videos per event drawn from dataset containing anomaly split 800 training /150 testing normals; group separation does not prove source-disjointness. Sources https://www.crcv.ucf.edu/projects/real-world/ and https://openaccess.thecvf.com/content_cvpr_2018/papers/Sultani_Real-World_Anomaly_Detection_CVPR_2018_paper.pdf . User answered `use kor. problem nai` when asked for official provenance or mirror approval: interpret as user authorizes *exploratory* use, not evidence of supervisor approval or official CRCV provenance. Main thesis policy still official-only unless supervisor verifies/approves, clearly disclose mirror. Additional validation must include unseen abnormal/14class videos; 800 normals alone cannot establish anomaly miss or multiclass F1. No test content or membership list should be read or tuned. `SC5F_cell43_lab_result.md` stores.

Cell44 `SWIN_CLIP_cell44_normal_group_exclusion_metadata.py` prepared/delivered NOT RUN; source normalized SHA `3a9bae34a2d3e7157f903f64fe3ad9f1f515974cdf721f434c37ac35d95cf516`. Conservative filename metadata scan for ALL 50 raw `Normal_Videos_event` files (including names of 12 sealed test members but does not identify which 12, prints/saves no event names or IDs), and all 800 candidates. Normalize ID, report aggregate number candidates sharing any 50 IDs to exclude, check 38 dev consistency. Reads no video bytes, no test membership/split, no GPU/training, writes new exclusive `reports/sc5f_extra_ucf_normal_group_exclusion_v1.json`. Exact label this appropriately: directory filenames for all 50 are read as metadata, not test split or test media opened. Namespaces may not correspond; excluding potential matches prudent, no proof of video/source/group disjointness or no test overlap, and no candidate approved automatically based on ID. AST/naming tests pass. Inspect output, no rerun on partial. Future dataset protocol must set aside group-disjoint training/calibration/confirmation before training, assess source authenticity, near duplicate and cross-task leakage without opening sealed test; if leakage cannot be ruled out, disclose/block, don't claim test untouched content. Do not use 800 normals alone for metrics on abnormal miss or 14class.

---

# LATEST — Cell42 found 800; candidate vs development names differ by underscore; Cell43 delivered, not run

Cell42 `SC5F-42-EXTRA-UCF-NORMAL-INVENTORY-v1` at user-corrected module-relative folder found 800 .mp4, 0 zero-byte, 0 symlink, stage state present and 2 ZIPs; literal filename/stem matches vs 532 dev 0. Candidate sample `Normal_Videos001_x264.mp4`, dev normal sample `Normal_Videos_317_x264.mp4`: very important naming difference (underscore before digits) makes zero literal matches meaningless for identity! Numeric IDs may coincide despite literal difference, and could also represent unrelated sources; not proof either way. Report `reports/sc5f_extra_ucf_normal_inventory_v2.json` 2741 B SHA `32379f742b686c1439a821df28c325a47650b399894fe06f6000afe41ba226c3`, no video/test/GPU/training. User supplied corrected path and delegated careful approach, no approval to violate supervisor official-only data rule (third-party mirror). Source provenance and independent test overlap remain unresolved. Cell42 output captured `SC5F_cell42_lab_result.md`.

Cell43 `SWIN_CLIP_cell43_normal_source_id_check.py` delivered NOT RUN, source normalized SHA `566c251671022b5e2673dd2b0a3b334a769476f29aa885ef0a14a8cbbc117c2f`: metadata-only compares normalized numeric IDs in 800 candidates against the 38 development normals, handles underscore variant, reports potential source overlaps/duplicates/unparsed names; no video opening/hash, no test membership/GPU/train. Exclusive report `reports/sc5f_extra_ucf_normal_source_id_check_v1.json`. Numeric ID match is only candidate overlap, not proof of actual identity; no match not proof of absence of other overlaps. Cannot establish safe independent calibration or no test overlaps and cannot grant source permission. AST/scope/naming synthetic test passed. Don't rerun Cell42/43 if outputs/failures exist.

---

# LATEST — user corrected extra UCF normal path; Cell42 corrected inventory delivered, not run

User states 800 videos at `D:\mou-129\thesis_project\behavior_recognition\data\ucf_crime_training_normals_v1\videos\Training_Normal_Videos_Anomaly`. Cell41 looked incorrectly under project root (`...\thesis_project\data\...`), not module root; previous zero count was assistant's path mistake, not missing data. Apologize and do not rerun/overwrite Cell41. Corrected `SWIN_CLIP_cell42_ucf_normal_inventory_corrected.py` source normalized SHA `639b2a30044c01516e6f3aace468fb24f385c452cd714a09d69d5ab1da3b630b`, delivered, NOT RUN: same metadata-only procedure using `ROOT/data/ucf_crime_training_normals_v1`, exclusive report `reports/sc5f_extra_ucf_normal_inventory_v2.json`. No video reads, test/GPU/train. Source is historical HuggingFace third-party mirror, supervisor official-only policy; must verify provenance/authorization before training, check duplicates, split and heldout overlap; candidate filenames/stems vs 532 dev not proof of no near-duplicates or sealed-test independence, and cannot open sealed test. User new target 14class video macro F1 50–70%, additional binary target <=2% abnormal misses while maximizing normal recall, guard overfit, need independent calibration/confirmation. Do not promise results.

---

# LATEST — Cell41 inventory complete; user asks remaining Module 2 work

Cell41 metadata inventory at `D:\mou-129\thesis_project\data\ucf_crime_training_normals_v1\videos\Training_Normal_Videos_Anomaly` found 0 video candidates, 0 zips, state absent, so name matches zero are vacuous; 800 staged historically but no evidence at this location now, not proof deleted. Report `reports/sc5f_extra_ucf_normal_inventory_v1.json`, 1830 B sha `e52cbdd846f1628c6f630d7e8e4cb02038d4aaf0d60f86f610a4c770fade4a`. No video reads, GPU/test/training. If user supplies alternate location, new read-only check; do not rerun completed cell or assume source permission. Do not train third-party mirror without official provenance/supervisor policy and leakage gates; don't open sealed test. `SC5F_cell41_lab_result.md` has output.

User asks how much Module2 remains. Answer honestly: infrastructure/caches, Video Swin dual heads, frozen CLIP complementary predictions, 5fold exploratory validation/audits implemented; initial A2 one-off test completed but never rerun/rescore/repurpose. Primary 14-class macro-F1 roughly .282549 pooled top-quarter fusion and .266176 mean 5fold (normalbalanced), vs user target 0.70–0.80; binary posthoc 0.3 9/38 normal and 9/494 anomalies missed, stronger L2 6/38 and 6/494, neither independent <=2% guarantee, binary is separate from 14class. Binary overfit gap observed. Remaining: source-provenance/independence and separate untouched calibration/confirmation, more in-domain normal data subject to approval, genuinely effective multiclass video model improvement while maintaining abnormal safety (no promised 70–80%), frozen evaluation/audit and final integration/report if required. No reliable percent-complete or completion time; results-driven. End-to-end deployment not established. Sealed A2 test_001 never rescore.

---

# LATEST — Cell40 audit PASS; user delegates safe anti-overfitting plan; Cell41 inventory delivered, not run

Cell40 SC5F-40-MATCHED-P2-REGULARIZED-AUDIT-v1 PASS, report `reports/sc5f_matched_p2_regularized_headb_v1_audit.json` 6498 B SHA `f23e8bdd1ed3940ace2adef67e04283e9766b6713623606e50c2ba6dba28af9b`. Hard same head mean fold train grid=1.0, matched train P2=1.0, heldout P2=.89614059: generalization/overfit indication remains despite sampling match, no proof of literal memorization. At post-hoc .30 regularized C=.001 changes six individual decisions: loses 3 correct normals, gains 3 abnormal, conf [[9,29],[9,485]] -> [[6,32],[6,488]], normal 23.68 -> 15.79%, miss 1.82 ->1.21%; no across-board gain. At .50 normal gains/losses 1 each; anomaly lost 2, conf [[13,25],[11,483]] -> [[13,25],[13,481]] miss 2.23 ->2.63%. AUC .896388 -> .891487. Neither .30 empirical number independently guarantees user's <=2% target, multiclass unchanged, no test. User explicitly delegated 'do whats correct and not overfitting' when offered extra mirror read-only inventory vs current 50, so this authorizes conservative inventory, NOT blanket permission to train on the third-party mirror contrary to supervisor official-only data policy. Need avoid another cycle of post-hoc threshold tuning on repeatedly inspected OOF folds. Need more in-domain data and independent calibration/confirmation with group isolation, provenance and duplicate checks; none exists yet. Historical 800 normals staged from HuggingFace mirror, not official CRCV, ZIP hashes are mirror identity not proof of equivalence; user supervisor policy remains official-only unless approved. Overlap with UCF heldout and sealed test unknown; don't open sealed tests.

Cell41 `SWIN_CLIP_cell41_ucf_normal_inventory.py` prepared, NOT RUN, normalized SHA `444f89ce1d68a5c80531834315aa9ba9d1535a94e180d61ea52087f720399b86`. Minimal metadata-only: scans `<project>/data/ucf_crime_training_normals_v1/videos/Training_Normal_Videos_Anomaly`, counts filenames/sizes/extensions/symlinks, reads optional stage state metadata and zip metadata, compares candidate filenames/stems to 532 pinned development labels only; no video opening/hashing, no sealed test, no training/GPU; exclusive report `reports/sc5f_extra_ucf_normal_inventory_v1.json`. Findings cannot prove duplicate/source-group disjointness, official provenance, eligibility, absent sealed-test overlap, or approval. If no staged folder, diagnostic reports 0 and stops no training; don't overwrite or rerun after output/failure. Need inspect result and settle official source/permission and safe disjoint calibration before any use. AST/scope synthetic pass. `SC5F_cell40_lab_result.md` logs Cell40.

---

# LATEST — Cell39 complete; Cell40 audit delivered, not run

Cell39 source SHA `553e5613216988ebfe342bc9912fa9d6721583624df33a8b669c056db857e16b`, protocol SHA `902d4eba50e5949a1c27e5dfed592f7864d94ccc3896110a05af486465b0364a`, 5 serial folds / 15580 train-only P2 clips, no test or SHT test. Hard head train grid and train matched P2 AUC 1.0 in all folds vs mean heldout P2 AUC .89614059; P2 match shows strong generalization gap persists, but train videos seen during model training and sampling match does not prove literal memorization or isolate backbone vs head. Unweighted baseline C=.01 .30 AUC .896388 confusion [[9,29],[9,485]]; hard C=.01 AUC .896122 same; stronger C=.001 AUC .891487 confusion [[6,32],[6,488]] => normal 6/38=15.79%, abnormal misses 6/494=1.21% vs baseline 9/38 and 9/494. Different safety tradeoff, not across-the-board improvement or proof actual 2% generalization; same dev heldouts seen and .30 post-hoc; 14-class Head A unchanged/not evaluated. `SC5F_cell39_lab_result.md` stores. Do not rerun Cell39.

Cell40 `SWIN_CLIP_cell40_audit_matched_p2_regularized.py`, normalized source SHA `1ffaa43a5921008239506ae0ef5c3ebb02075541c1b5d87cbe5194c806d6702b`, delivered NOT RUN: CPU only validates audit/artifact/protocol hashes and train P2 clip index membership, refits C=.001 head on saved train grid features, validates saved train-P2/heldout probabilities and metrics, recomputes pooled/fold, identifies changed decisions vs baseline. Cannot verify GPU re-forward or underlying pixels/historical inputs. Pins source/protocol, audit32/37, no test access, report exclusive `reports/sc5f_matched_p2_regularized_headb_v1_audit.json`. CPU synthetic metrics/sigmoid/AST pass; inspect failures, do not rerun.

---

# LATEST — Cell39 matched-P2 + stronger-regularization experiment delivered, not run

User approved assistant's proposal to reduce sampling mismatch in in-sample vs heldout gap and test stronger binary-head regularization. Authored `SWIN_CLIP_cell39_matched_sampling_regularized_head.py` (normalized SHA `553e5613216988ebfe342bc9912fa9d6721583624df33a8b669c056db857e16b`), appended notebook; not executed in lab. One job, five GPU folds serial, freeze separate source/protocol, pin Cell32/37 audits, Cell38 result, feature files, checkpoint hashes, environment and P2 manifest; re-forward same-fold frozen Swin backbone on all P2 clips of in-fold UCF train videos only. 15,580 clips total (3895 dev clips appear in four training folds); about 35 GiB uncompressed byte reads plus overhead; may take substantial time, no measured lab runtime. Compare same Cell36 hard-weighted head train-grid vs train-P2 vs heldout-P2 per fold; train P2 now matches heldout sampling policy but videos remain in-sample, so not clean proof of literal memorization or elimination of all confounding. No raw video/sealed test/SHT test; per-clip SHA checked. Part B CPU fits stronger L2 logistic head C=.001 vs unweighted Cell31 C=.01 using SAME fold train saved features/scaler, no hard weights, all SHT 329 training normals remain; compare fixed post-hoc .30 and .50 ROC-AUC/AP/misses and normal recall against old C=.01 and Cell36. Separate frozen new run; same observed 532 dev videos and post-hoc threshold, exploratory only, cannot claim 2% generalization; Head A/backbone unchanged not rescored, no improvement in 14class F1 unless separately tested. Saves P2 feature NPZ and scores/heads for independent audit; exclusive paths, no rerun after partial fail. CPU AST/scope and synthetic 768d sklearn fit and fold equivalence tests PASS, no GPU lab test.

---

# LATEST — Cell38 in-sample vs heldout memorization diagnostic delivered, not run

User asks whether model is memorizing; assistant correctly explained unknown, direct fold-heldout isolation vs repeated experiment/threshold overfitting, and proposed comparison of train and heldout. User approved. Authored `SWIN_CLIP_cell38_train_heldout_gap_diagnostic.py`, appended notebook and delivered; no lab execution yet. CPU only, verifies pinned Cell37 audit SHA `3de2d65d86f3aedf87f13ed9be6e0141753aa2afa44f728d6a7a130223279cb0` (4918B) and Cell32 audit SHA `aea1617dca12e95ce3ceb80a8d47d5beb4be6176ddf50e302939ec03f6cf322e` (7448B), feature/head hashes. Independently applies saved Cell36 hard-weighted binary head to UCF-only in-sample train features vs same-fold heldout features, excludes SHT from training metrics (though trained binary head did use SHT), prints per-fold AUC and .30 normal recall/abnormal miss and overall mean fold AUC gap, saves report with .30/.50 metrics `reports/sc5f_hard_abnormal_train_heldout_gap_v1.json`. No new training, no GPU, no videos/test. Train features use 4 grid16 clips/video while heldout P2 has variable clips; train examples repeat across folds and are in-sample; this is an overfitting indication, not proof or isolated explanation. Threshold .30 is post-hoc, only 30/31 train normals vs 7/8 heldout normals per fold. No 14-class evaluation. Source normalized SHA `89d5833aee9f1592174223ba60ef9127d4f48764d71db0fd897f51cb17108c38`; synthetic tests pass; audit error stop, inspect, do not overwrite.

---

# LATEST — Cell37 audit PASS; hard-weighted head yields NO threshold decision changes

Cell37 independent saved-feature logistic refit/weights/metrics audit PASS all folds. Report `reports/sc5f_hard_abnormal_headb_v1_audit.json`, 4918 B sha `3de2d65d86f3aedf87f13ed9be6e0141753aa2afa44f728d6a7a130223279cb0`. At both .30 and .50 exactly 0/532 binary predictions changed from Cell31; not only same confusion. At .30 9/38 normals correct and 9/494 abnormalities missed (1.82% observed) but threshold was chosen post-hoc on same dev OOF and cannot guarantee <=2% on new videos. .50 normals 13/38, abnormal misses 11/494=2.23%. AUC tiny decline .896388->.896122, AP .990043->.990007. Training hard weights yielded no useful improvement in tested fixed decision points, do not promote or rerun. No GPU/test/backbone reforward, Head A unchanged not rescored; 14-class target not reached. User prioritizes <=2% abnormal miss but wants more normal detection; requires better training data/representations and fresh disjoint calibration/confirmation, not more threshold mining from same 38 normal. Staged extra 800-video mirror NOT authorized; if considering use must get explicit approval and verify official provenance, duplicates and permitted split, exclude all heldouts/sealed test; don't silently add. ShanghaiTech already has 329 unique training normals but only one selected clip/video in Cell31; an independent new training recipe with more train-only clips is possible, not guaranteed and no implementation/run yet. Prior full shared-backbone SHT Arm C hurt Head A, so don't blindly repeat. `SC5F_cell37_lab_result.md` stores.

---

# LATEST — Cell36 completed; no observed pooled improvement; Cell37 audit delivered, not run

Cell36 SC5F-36-TRAIN-HARD-ABNORMAL-HEADB-v1 completed CPU 5 folds; source SHA `8a4d39a52472aa83919aae95dd2afc3b01a211a85223cde8f73f1a95da95da6c`, protocol SHA `f83df9a3585366369307ed6f4c17dcc942a0f2f99d683c7d28abbb529c5ba436`. Against audited Cell31 baseline at .30 same pooled confusion [[9,29],[9,485]], normal recall 9/38=.236842, abnormal misses 9/494=.018219; at .50 same [[13,25],[11,483]], normal recall .342105, misses .022267. ROC-AUC .896388 -> .896122, AP .990043 -> .990007. Same confusion totals not necessarily same predictions. Hard abnormal in-sample train weight refit did NOT improve empirical target; one fold normal recall zero, folds small. User goal abnormal miss <=2% with maximal normal; .30 chosen post-hoc and not independently confirmed, no promise. Head A/backbone unchanged, no 14class re-eval, no GPU, no test. See `SC5F_cell36_lab_result.md`. Do not rerun training.

Cell37 `SWIN_CLIP_cell37_audit_hard_abnormal_headb.py` is delivered, NOT YET RUN. CPU audit checks old/new hashes and protocol, recomputes train-only in-sample hardness weights, refits initial and weighted models, reconstructs folded head and predictions, all summary/class metrics, and reports count of changed predictions at .30/.50; no model forward/video/test. Source normalized SHA `9ccb7464fca114f8d0eb7b2931bbf0648e25252e7705496fdf05b898f6db0304`; independent CPU synthetic tests pass. Exclusive report `reports/sc5f_hard_abnormal_headb_v1_audit.json`. If it fails do not rerun unchanged; inspect partial. This is saved-feature audit, not proof of historical model/clip inputs. Need fresh unseen validation/calibration data for credible threshold safety claims; never use sealed test for tuning.

---

# LATEST — user sets <=2% abnormal miss target; Cell35 complete; Cell36 candidate delivered, not run

User prioritizes abnormal detection and selected target abnormal misses <=2% (not guaranteed); maximize normal recall under that. Cell34 post-hoc sensitivity report 28106 B sha `a7d969eb6ba2fbcb78270f81b9ba86ccd2770b8b36cba313187d9e4b4977c5e6`: at threshold .30 9/494 abnormal misses (1.82%), but only 9/38 normal correct (23.68%); at .5 11/494 misses (2.23%), normal 13/38. Threshold .30 chosen after observing same OOF, exploratory only, cannot claim 2% holds on unseen data. Cell35 per-class abnormal-vs-normal misses at .30: Arrest 3/38, Assault 2, Vandalism 2, Explosion 1, RoadAccidents 1, remaining 8 classes zero on 38 each. At .5 also Abuse 1 and Robbery 1. Report 4204 B SHA `8bd70f0566731c6d933d0b3823e07bb86888bc3859d4e342c9d198357cfaca71`. This does not measure 14-way recognition errors or localization; 0/38 is no safety guarantee; don't set class-specific weights using globally inspected heldout class mistakes and present evaluation as independent. 14-way F1 not improved in new work, Head A frozen unchanged. `SC5F_cell34_lab_result.md` and `SC5F_cell35_lab_result.md` store outputs.

User approved proceeding with new experimental binary head. Authored `SWIN_CLIP_cell36_train_hard_abnormal_headb.py` and appended notebook, NOT YET RUN. One CPU-only cell, no GPU, using pinned audited saved features from Cell31: feature extractor and 14-class Head A remain exactly unchanged; same fold train/heldout isolation, no raw clips/test. Fits train-only baseline logistic head and train-side low-confidence abnormal weighting `raw=2-p_initial`, normalized to mean 1 for abnormal, normal weights 1, multiplied by logistic balanced class weights; this raises emphasis on lower-confidence *training* abnormal videos without using any heldout labels for weights. Refit weighted head, compare at .30 (post-hoc) and .50 plus AUC/AP and class errors with baseline, no threshold selection, save weights and scores for future independent audit. Initial training scores are in-sample and may overfit; any differences exploratory, not causal SHT effect. New source/protocol frozen before features used for fit; exclusive output/source/protocol. Avoid re-run after failure, inspect. CPU synthetic full LogisticRegression weighted fitting, weight normalization, 768-d raw feature linear folding, metric tests PASS; source normalized SHA `8a4d39a52472aa83919aae95dd2afc3b01a211a85223cde8f73f1a95da95da6c`. Need independent CPU saved-features audit after lab completion; no model reforward. Cell36 may fail refit numerical stability on different execution environment; inspect output rather than rerun. Never open test.

---

# LATEST — Cell31 complete; Cell32 audit PASS; Cell33 threshold-sensitivity delivered, not run

Cell31 completed, Cell32 saved-feature/head refit and predictions audit PASS all 5 folds. Report `reports/sc5f_sht_ucf_frozen_headb_v1_audit.json`, 7448 B, SHA `aea1617dca12e95ce3ceb80a8d47d5beb4be6176ddf50e302939ec03f6cf322e`. Pooled ROC-AUC .896388 vs baseline .874707; AP .990043 vs .988244; confusion [[13,25],[11,483]] vs [[15,23],[20,474]]; normal recall 13/38=.342105 vs 15/38=.394737, abnormal recall 483/494=.977733 vs 474/494=.959514; balanced accuracy .659919 vs .677126; accuracy .932331 vs .919173; all-abnormal .928571. Head A unchanged, not rescored. Same folds previously seen, just 38 normals; AUC up but normal detection at fixed threshold worse; cannot causally attribute to SHT because new head and feature mean aggregation changed too. Saved-feature audit, not GPU reforward/input provenance. User outputs captured in `SC5F_cell31_lab_result.md` and `SC5F_cell32_lab_result.md`.

Cell33 `SWIN_CLIP_cell33_threshold_sensitivity.py` delivered, NOT YET RUN. It reads pinned Cell32 audit and Cell31 saved predictions, reports fixed descriptive grid 0.5, 0.6, 0.7, 0.8, 0.9 and per-fold/pool normal and abnormal precision and recall and confusion; no re-forward, no test, no training. This is explicitly post-hoc exploratory because threshold grid chosen after seeing OOF; not a selection/confirmation, no calibrated probability claim, and don't report chosen threshold performance as independent confirmation. Source normalized SHA `5e79216f7f92ab03a28a595cb3c54c107b99926cbd5d605632c5510a939420ae`. CPU AST and synthetic threshold tests passed. Output exclusive reports/sc5f_sht_ucf_threshold_sensitivity_v1.json. Do not rerun past cells or threshold report on error without inspection.

---

# LATEST UPDATE — user specifies existing 50 UCF normal files; Cell31 train+evaluate delivered, not run

User answered UCF-source question: `D:\mou-129\thesis_project\behavior_recognition\data\ucf_crime\raw\Normal_Videos_event` contains 50 normal videos. Do NOT use all 50 in every fold: only 38 of these are in allowed development corpus, with 30/31 in each fold's training pool and 7/8 fold held out; 12 are from sealed action-recognition test and must not be touched/trained/scored. Do not use staged extra 800 HuggingFace-mirror normals because user did not approve provenance. ShanghaiTech: 329 previously eligible original-training unique normal videos in pinned cache, test/masks never used; exact-byte SHT vs compared UCF prior dev sets zero, near-duplicate and UCF test overlap unknown.

Cell31 `SWIN_CLIP_cell31_sht_ucf_frozen_headb.py` authored/delivered, not yet lab-executed; normalized source hash `d2752fe90ea62aef5c41a4e5cbb0caec11d513bf30775dbf53aba66134f99359`. One cell 5 serial folds: pins prior audit Cell30, each matching-fold normalbalanced epoch5 Swin checkpoint and SHT train-only 329/5264 cache, UCF split; freezes new protocol and exact source BEFORE real-data inference; freezes Swin backbone+Head A to protect recognition from prior SHT shared-backbone negative transfer; draws 4 UCF grid16 clips per in-fold train video and 1 SHT clip per normal video, averages backbone features per video; fits a NEW binary linear logistic head on train-only features using `StandardScaler` fit on train only and LogisticRegression C=.01 balanced, lr solver lbfgs, random_state42; uses UCF abnormal labels and UCF+SHT normal, never SHT Head A labels; infers heldout UCF video score as sigmoid of mean feature logits, threshold .5 fixed. Stores per-fold linear weights and bias, train/heldout video features NPZ and heldout scores for independent audit; prints ROC-AUC, AP, balanced accuracy, confusion and comparison to prior normalbalanced Head B. NOTE this combines three changes vs baseline: retrained logistic head, SHT training normals, and mean-feature aggregation vs prior mean(sigmoid clip logits); cannot attribute changes causally to SHT. Scores are not calibrated; fixed .5 comparator. Baseline video-level dev OOF, not untouched test, only 38 normal. 14-class branch unchanged because backbone and Head A frozen; not rescored in Cell31. One GPU job, cache checks per selected clip, exclusive paths. On interruption/failure do not rerun or delete files, inspect. CPU synthetic 768-d logistic weight unfolding and binary metrics passed, no lab full GPU test. One followup independent saved-feature/head/prediction audit required. Read `SC5F_cell30_lab_result.md` for previously audited normalbalanced numbers; previous SHT shared-backbone trial DO NOT PROMOTE, not repeated or superseded.

---

# LATEST AUTHORITATIVE UPDATE — Cell30 audit PASS; user requests UCF + ShanghaiTech normal training

# SC5F Cell30 normal-balanced evaluation audit — lab user output

SC5F-30-NORMALBAL-AUDIT PASS; all five fold memberships, multiclass/sparse, reused CLIP, binary metrics, prior 2epoch and 5epoch comparisons pass independent CPU stored-output audit; no reforward/GPU/test. Report reports/sc5f_normalbal_binary_sparse_eval_audit.json, 37,501 B, SHA256 24988672c04cb03fc06295ed1de02699d0a51551221c54bfd9d73ac30551040a. Normal recall prior unweighted 13/38=.342105 -> balanced 15/38=.394737, abnormal recall 483/494=.977733 -> 474/494=.959514; pooled ROC-AUC .874707, AP .988244, balanced acc .677126, confusion [[15,23],[20,474]]. Plain accuracy .919173 vs all-abnormal baseline .928571, AP prevalence .928571; no test generalization or significance. 14-class pooled F1 normalbalanced logit .242638, fixed fusion .260716, topquarter fusion .282549; last unweighted .279215 but fold mean lower .266176 vs .270489. Audited stored outputs cannot prove historical model inputs or training. New user requested training on ShanghaiTech and UCF normal; new separate protocol after prior campaign DO NOT PROMOTE. Preserve UCF dualhead, no SHA false overlap claims, source provenance gates, no ShanghaiTech testing data, no test tuning, no model old CV checkpoint leaks if initializing per fold. Prior SHT ArmC failed original 14class gate .226910 vs ArmB .295293; binary AUC was .788462 for both in tiny 56-video Fold1 validation. 329 eligible SHT original-training normal videos; cached 5264 clips; provenance and exact overlap checks only already established for SHT vs selected original UCF 532, not near duplicates or sealed UCF test. 800 UCF normal mirror videos staged under project data/ucf_crime_training_normals_v1/videos/Training_Normal_Videos_Anomaly (path relative to thesis_project root), but supervisor policy official-only main training, mirror was not confirmed approved, and overlapping with current CV videos / heldout must be excluded, source/split/duplicates verified. Need clarify UCF normal source policy; use existing in-fold UCF 30/31 normals if needed, no test reading. Training normal-only would collapse binary; retain UCF abnormal for Head B and CE UCF for Head A, SHT/extra normals train-only Head-B masked. User seeks few cells/fast, preserve one GPU job, avoid previous DO NOT PROMOTE recipe rerun.


Need user choice about main-training provenance policy before using the 800 HuggingFace mirror normals: use existing in-fold UCF 30/31 normals plus SHT if official-only, or request supervisor confirmation for staged mirror/obtain verified official sources. Avoid claiming no test overlap unless verified without opening sealed test: if unavailable report limitation or exclude risky pool. Previous SHT Arm C failed old multiclass gate; this is a distinct exploratory binary-targeted proposal, keep old closure. No new training, code or audit has run yet.

---

# LATEST UPDATE — Cell29 normal-balanced exploratory evaluation COMPLETE; independent audit Cell30 pending

User reports SC5F-29-NORMALBAL-EVAL-v1 COMPLETE; all five new model files/logs/draws checked, source SHA `7d35bba3d3f30fe9db7246f1bc475131670db362b59101ce3e5d551e77df004e`, eval protocol SHA `409a37180484e01c18dea8d60cd11fb1236a8d10a6f32148ebe30645a602c074`. No sealed test. New Head B pooled ROC-AUC .874707, AP .988244, balanced acc .677126, accuracy .919173; confusion [[15,23],[20,474]] normal/abnormal. Normal recall 15/38=.394737 vs baseline unweighted 13/38=.342105 (+2 correct, +5.26 pp); abnormal recall 474/494=.959514 vs .977733 (-9 correct, -1.82 pp). ROC-AUC .874707 vs .868208; descriptive, same 532 previously viewed development OOF videos and 38 normals, no independent significance or calibration claim. Plain accuracy worse than trivial all-abnormal .928571; AP prevalence .928571.

14-class pooled/fold mean: normal-balanced Swin uniform .243642/.229798, logit mean .242638/.229196, CLIP .236460/.228339, fixed 50/50 fusion .260716/.250011, topquarter Swin .253077/.242486, topquarter fusion .282549/.266176. Prior unweighted topquarter fusion pooled .279215 (+.003334) but fold mean .270489 vs new .266176 (lower .004314); prior logit .255459 vs new .242638. All multiclass far below 70–80%, not a claim of improvement. Full fold output `SC5F_cell29_lab_result.md`. No rerun training/inference.

Cell30 `SWIN_CLIP_cell30_audit_normal_balanced.py` delivered, no lab output yet. CPU independent audit checks source/protocol, per-fold heldout membership and predictions, 14-class/sparse/fusion/Head B binary scores and metrics, reuses pinned audited CLIP, recomputes both baseline 2epoch and prior 5epoch comparisons. Reads metadata/saved scores no clips/model forward/GPU/test; writes exclusive report. Synthetic aggregation/metrics tests and symtable passed; full lab audit pending. If already run ask output, otherwise run once, never overwrite partial files. User prefers few cells.

---

# LATEST UPDATE — Cell28 normal-balanced training COMPLETE; Cell29 evaluation delivered, lab output pending

User reports SC5F-28-NORMALBAL-TRAIN-ALL COMPLETE, five new fixed epoch5 runs, no heldout/test. 5 checkpoint SHA values and losses in `SC5F_cell28_lab_result.md`. All GPU jobs serial; free VRAM fold1..5 14.55,11.51,11.81,11.92,11.95 GiB, still >=11 guard. Avoid concluding success from training loss. No trainer reruns. Cell29 `SWIN_CLIP_cell29_eval_normal_balanced.py` delivered, lab outcome unknown: checks five new training artifacts/logs/draw orders/normal weight ratios, pins prior audit and 2epoch CLIP, freezes eval protocol/source, CPU smoke, GPU guard, then one GPU serial evaluation of Head A/Head B on 532 dev OOF and compares same-fold prior unweighted 5epoch (fixed .5 binary threshold); reuses prior CLIP predictions, no CLIP reforward, sealed test closed. It safely calls gc.collect and torch.cuda.empty_cache before guard (releases unused current-process allocator cache only; no model/file deletion) because VRAM free decreased across completed training folds. Source normalized SHA `7d35bba3d3f30fe9db7246f1bc475131670db362b59101ce3e5d551e77df004e`. AST, synthetic binary + multiclass and symtable function-shadow test passed; no lab GPU test yet. One cell, exclusive files/outputs, no overwrite/retry after partial. All results post-hoc exploratory, no claim calibrated probabilities or guaranteed normal-recall improvement. Subsequent CPU stored-score independent audit required. User wants few cells.

---

# LATEST UPDATE — normal-balanced Head B experiment Cell28 delivered, not yet run

User requested training to recognize normal videos better after 5epoch binary confusion [[13,25],[11,483]], only 13/38 normal correct. Chosen separately frozen exploratory comparison same five video folds, same architecture, Kinetics initialization, seeds, sampler, AdamW, 50-epoch scheduler horizon, batch4 bf16 and fixed epoch5; normal-only video weight in Head B BCE = training abnormal video count / training normal video count (roughly 12.7–13.2), abnormal weight 1. Per-batch weighted BCE mean divided by FIXED population mean weight (2*abnormal/train_total), not batch sum; lambda .20; Head A standard 14-class CE unchanged, but shared backbone can impact multiclass. Equal video-level sampling (8/video) makes weighted class total equal in expectation; not a guarantee of higher normal recall, may reduce abnormal recall or 14-class F1 and weighted scores aren't calibrated. No new normal examples or ShanghaiTech; test sealed. Same dev folds already viewed: exploratory, not untouched confirmation.

Cell28 `SWIN_CLIP_cell28_train_normal_balanced.py` freezes new candidate protocol SHA `889d7066789fc42ed6a1dd513f173d8310a52bc853d28b1f90407afeafa7fa14` (1651 B), training engine SHA `e5f2ca9adab400120587683cabae1a1e092e9d21f3c59d83793f6bdaa3fe158f` (16573 B), checks baseline audited report SHA `856c26e3b1a3e8a82ceb8b74781d325e2948719eae2685b577ec6ed233b507d4`, environment, all five metadata dryruns, CPU scheduler and weighted BCE synthetic gradient symmetry, then actual 5 folds serial one GPU job. It writes exclusive new run/source/protocol paths, training only; runtime ~50 minutes from prior 5epoch x5, then separate evaluation needed. No lab run/output yet. Workspace CPU PyTorch synthetic gradient tests verified equal total class gradients for nnormal 30/31 and 394/395 abnormal at zero logits, finite loss and schedule; complete GPU run untested. Never rerun on partial failure, preserve output. Compare against audited prior 5epoch Head B (AUC .868208, balanced acc .659919, normal recall 13/38=34.21%, abnormal recall 483/494=97.77%) and check 14-class F1; fixed threshold .5 for direct comparison, ROC-AUC and average precision across thresholds, binary scores reweighted not calibrated. Prior normal baseline 38/532, all abnormal accuracy 92.86%; no test.

---

# LATEST AUTHORITATIVE UPDATE — 5-epoch evaluation and binary audit PASS

# SC5F Cell27 independent OOF audit — lab output

SC5F-27-5EVAL-AUDIT PASS: all five fold membership, multiclass/sparse aggregation, reused CLIP and binary metrics passed saved-output CPU independent audit. Pooled Head B ROC-AUC .868208, AP .987149, balanced accuracy .659919, confusion true rows/pred cols normal,abnormal [[13,25],[11,483]]; no reforward. Five-epoch fold-mean / pooled macro F1 uniform .239870/.254788; logit .240373/.255459; CLIP .228339/.236460; fusion .254656/.264397; top-quarter fusion .270489/.279215; top-quarter Swin .244684/.258699. Audit report `reports/sc5f_5epoch_binary_sparse_eval_audit.json` 33462 B sha256 856c26e3b1a3e8a82ceb8b74781d325e2948719eae2685b577ec6ed233b507d4. Exploratory dev dataset 38 normal, 494 abnormal, all-abnormal accuracy .928571, AP baseline prevalence .928571; normal recall 34.21%. No test, GPU or inference in audit; no proof all past model execution. Five-epoch comparison and binary evaluation now audit-passed; no reruns. No real heldout binary evaluation of 2-epoch checkpoints done, no direct comparison with paper dataset, no test use or generalization claim. Further changes must use separate, transparent post-hoc protocol and no test access; recommend discuss thesis writeup and target next achievable study rather than assume F1 70–80.


Supersedes earlier pending audit statuses. No training/inference/audit reruns. Paper review `PAPER_VOSTA_YOW_2022_relevance.md`; outputs detailed in `SC5F_cell26_r1_lab_result.md`. Next work requires a new exploratory protocol or honest report; preserve sealed test.

---

# LATEST UPDATE — Cell26-r1 COMPLETE: five-epoch / binary / sparse OOF results, audit Cell27 pending

User reports SC5F-26-5EVAL-BINARY-SPARSE-r1 COMPLETE, no test; source SHA `f1204ea75f2b767c095cd2d0160dac0d5b983e23252461de25e97222946aaa7c`, eval protocol SHA `00efa2316ddfaede578cc98976b4727dc28569f7cb3dd5d06b2a389fa1ad5d98`. No rescore/retrain. Results detailed in `SC5F_cell26_r1_lab_result.md`: 5epoch uniform mean/pooled .239870/.254788, logit .240373/.255459, 50/50 fusion .254656/.264397, top-quarter Swin .244684/.258699, top-quarter fusion .270489/.279215. 2epoch fusion pooled .275681; new top-quarter fusion +.003534 pooled, exploratory only. Binary Head B pooled video ROC-AUC .868208, AP .987149, balanced accuracy .659919, accuracy .932331, trivial all-abnormal baseline .928571; confusion [[13,25],[11,483]] normal/abnormal, 38 normal vs 494 abnormal; normal recall 13/38=34.21%, abnormal recall 483/494=97.77%. AP also baseline prevalence .928571. No direct comparison to paper's binary AUC due split/population/protocol differences; no claim held-out test generalization or 70-80% multiclass.

Cell27 independent CPU saved-prediction audit authored `SWIN_CLIP_cell27_audit_5epoch_binary_sparse.py` and delivered; lab output not yet received. It independently checks source and eval protocol, output hashes, fold membership, saved CLIP reuse, 14-class aggregation, top-quarter/fusion, binary mean/metrics and comparison to 2-epoch; no model forward, GPU, clips or test. It writes one new audit report, exclusive. Synthetic aggregation/binary/recursive compare passed in workspace; full lab audit unverified. If already run ask output, do not rerun. No test rescore.

---

# LATEST UPDATE — Cell26 r0 failed before freeze/GPU; corrected r1 delivered

User reported Cell26 r0 passed the five training artifact/sampler checks but failed at the first synthetic aggregation test with UnboundLocalError: `main` later assigned local `aggregate={}`, shadowing global function. This is assistant error. Failure was before new eval source freeze, before evaluation protocol write, before output dir, before GPU guard or real heldout forward; no training or test. No files written by this cell in the executed branch; r1 exclusive guards verify absence. Do not rerun r0. Corrected source `SWIN_CLIP_cell26_eval_5epoch_binary_sparse_r1.py` changes local output dict to `summary_by_method`, build `SC5F-26-5EVAL-BINARY-SPARSE-r1`; normalized SHA256 `f1204ea75f2b767c095cd2d0160dac0d5b983e23252461de25e97222946aaa7c`. AST/symtable verified no local global function shadow; pyflakes only expected common/MODULE_DIR/get_ipython warnings. r1 user execution output not yet received; no full GPU run tested in workspace. Details `SC5F_cell26_r0_lab_error.md`. Retry r1 once, preserving output on error and never rerunning training; then independent saved-output audit.

---

# LATEST UPDATE — Cell25 5-epoch training COMPLETE; Cell26 evaluation delivered, outcome pending

User reports five fixed 5-epoch training runs complete, no heldout scoring. Full logs / checkpoint pins in `SC5F_cell25_lab_result.md`. No rerun or overwrite. Source engine SHA `8817d2f269779270b3947d9b2d9a17a6a84ae682d9ee2ba5cf45dee44519fd3a`; new training protocol SHA `ab32a0d77ee6943d8d67ae63cf63f68bedd69641c6e8471ae05e66716d7f019a`. User supplied paper `uploads/paper_ucf.pdf`: Vosta & Yow 2022 ResNet50 + ConvLSTM; paper reports binary ROC-AUC 81.71% / accuracy 62.5% versus 14-class F1 23.60% (averaging unclear), cannot directly compare; details in `PAPER_VOSTA_YOW_2022_relevance.md`. User requested binary prediction alongside 14-class; training Head B already exists but old OOF evaluation discarded Head B logits.

Cell26 `SWIN_CLIP_cell26_eval_5epoch_binary_sparse.py` authored and delivered, but no lab execution output yet. One cell: first CPU-checks all 5-epoch run files, checkpoint hashes and five epochs' recomputed sampling; freezes new evaluation source and explicit post-hoc evaluation protocol, synthetic math tests and GPU guard; then serial heldout inference on 5epoch checkpoints using Head A and Head B; reuses audited existing CLIP video probabilities (no CLIP reforward); reports 14-class macro-F1 for standard and fixed 50/50 fusion, plus new fixed top-quarter temporal sparse pooling, baseline 2-vs-5 paired comparison; binary video mean sigmoid Head B with fixed threshold .5, ROC AUC, average precision, balanced accuracy and class confusion/F1. All on existing development folds previously observed; not untouched confirmation. 38 normal/494 abnormal, all-abnormal accuracy baseline 92.86%; don't compare binary with 14-class or claim benchmark accuracy. Top-quarter pooling ignores temporal order and is a new exploratory rule inspired by event sparsity, not a demonstrated paper method. Source normalized hash `a1818efc4fe7d6290de030e465cfdb74a9ef98ec585ff28066641bc9cf814169`; static and synthetic multiclass/binary checks passed in workspace, full GPU eval untested. Protocol/source and output are exclusive, no automatic retry. If already run request full output; if failure/interrupt do not rerun or delete, inspect. Separate independent saved-output audit still required after success. Test remains sealed.

---

# LATEST UPDATE — new 5-epoch exploratory comparison, Cell 25 delivered, NOT YET RUN

After audited 2-epoch trial the user requested faster progress with fewer cells. Best chosen next experiment: new fixed 5-epoch independently Kinetics-initialized Swin model per same 5 folds, original architecture/sampler/50-epoch LR horizon/3-epoch warmup, no heldout epoch selection, original fixed CLIP predictions reused later. This is a post-hoc exploratory comparison on development folds already inspected, not confirmation and no accuracy guarantee. Approx training wall 50 minutes serial based on 118–128 sec/epoch for 5 folds; one GPU job. The earlier 2-epoch runs are preserved and not rerun; candidate uses entirely new paths. Workspace implementation `SC5F_5epoch_train_engine.py` 15824 B SHA256 `8817d2f269779270b3947d9b2d9a17a6a84ae682d9ee2ba5cf45dee44519fd3a`; candidate protocol `SC5F_5epoch_protocol_candidate.json` 945 B SHA `ab32a0d77ee6943d8d67ae63cf63f68bedd69641c6e8471ae05e66716d7f019a`. Actual CPU AdamW/LambdaLR step order for five epochs both 850 and 852 steps including warmup-to-cosine boundary, and deterministic sampler, tested in workspace CPU PyTorch; lab CUDA execution not performed here.

Delivered Cell25 `SWIN_CLIP_cell25_train_5epoch_all.py` freezes protocol and modified engine in separate lab files, validates baseline/audit/env, production dry-run metadata/sampler all folds, CPU optimizer schedule smoke, then starts five fold training sequentially in ONE cell; 25 epoch logs, fixed epoch5 checkpoints, no heldout inference/test. Output must be awaited. It has not yet been run as of this note; if user interrupted/failure, do not rerun or delete/overwrite partial artifacts; inspect. After successful training implement one combined CPU artifact audit + Swin heldout eval and reuse previous stored CLIP probabilities without reforward, independently audit and report on same OOF folds. Test stays sealed. User wants few cells and efficient progress.

---

# LATEST AUTHORITATIVE UPDATE — SC5F Cell 24 COMPLETE; entire exploratory trial closed

# SC5F Cell 24 final summary — lab user-reported

SC5F-24-FINAL-SUMMARY COMPLETE. Lab report `reports/sc5f_exp_v1_final_summary.md` 3820 B SHA256 d56dc31cbbc21ba3ff9f6ca06f0ecf7b7031f4f87704f6fad4464b61214df6c1. GPU=0, no inference/test; five-fold evaluation had prior Cell23 independent saved-prediction audit PASS. This trial is now complete; no training or evaluation rerun. Pooled OOF macro-F1 and accuracy: Swin probability mean .250252/.253759; Swin logit mean .253478/.255639; CLIP .236460/.259398; fixed 50/50 fusion .275681/.283835. Five fold mean macro-F1 uniform .237247, logit .241609, CLIP .228339, fusion .267445. Fusion minus logit fold deltas +.008560,+.024711,+.062878,+.021136,+.011892, average +.025836; pooled difference +.022203. All exploratory validation, not test or significant improvement claim; 70–80% target missed.

Pooled per-class F1 [uniform, logit, CLIP, fusion], all support 38: Abuse [.432432,.428571,.474576,.478873], Arrest [.148148,.192771,.222222,.197183], Arson [.173913,.200000,.253968,.202899], Assault [.197531,.197531,.046512,.179104], Burglary [.153846,.151515,.325000,.158730], Explosion [.229508,.222222,.222222,.237288], Fighting [.219178,.189189,.268293,.240000], Normal [.410256,.410256,.121212,.405797], RoadAccidents [.224719,.224719,.369231,.323810], Robbery [.358974,.363636,.310000,.354839], Shooting [.117647,.147059,.139535,.156250], Shoplifting [.344828,.348837,.122449,.361111], Stealing [.305882,.285714,.133333,.317073], Vandalism [.186667,.186667,.301887,.246575]. Highest off-diagonal fusion confusions: Shoplifting->Robbery 18, Explosion->RoadAccidents 11, Burglary->Arson 10, Burglary->Robbery 9, Fighting->Robbery 8, Normal->RoadAccidents 8, Arrest->RoadAccidents 7, Robbery->Shoplifting 7, Vandalism->Stealing 7, Shooting->Arrest 6.

Suggested next: preserve all artifacts and design separate, explicitly exploratory new improvement protocol, investigate hypotheses (two-epoch training budget, visual ambiguity and single-frame CLIP) without pretending causality, perform error analysis only on allowed development predictions; pre-specify comparison on noncontaminated evaluation or label exploratory, preserve sealed test. Never tune or score any extra checkpoint on `test_001.txt`. User delegated reasonable next actions and seeks honest performance improvement.


All previous pending-status statements below are stale. Do not rerun any trial training, audits, evaluation or final summary. User wants honest higher performance; any next experiment needs a separate plan and explicit leakage/selection firewall.

---

# LATEST UPDATE — Cell 23 independent evaluation audit PASS; final summary Cell 24 pending

User reports `SC5F-23-OOF-AUDIT PASS`: all five fold membership, clip aggregation, per-class metrics, confusion matrices and file/source pins pass; no re-forward, GPU, training or test. Audit report `reports/sc5f_exp_v1_oof_eval_audit.json`, 3293 B, SHA256 `ccfaa90d2b81de7c76c98824f3a30945ca0ce4d7669fd7c62e2f958d78e26035`. Audit cannot independently prove historical model execution or pixel inputs. Do not rerun Cell22 or Cell23. `SWIN_CLIP_cell24_final_summary.py` prepared for lab as Cell24: source-pinned, CPU summary of already audited results only, writes exclusive report with all 14 pooled per-class F1, confusion counts, fold metrics, accuracy secondary, limitations; no inference/GPU/test. Cell24 output not yet received, do not claim module final report exists. Five-fold training and evaluation already complete, 70–80% not achieved, fusion pooled OOF macro-F1 .275681 vs Swin logit-mean .253478; exploratory, not confirmatory.

---

# LATEST UPDATE — Cell 22 exploratory evaluation COMPLETE; audit Cell 23 pending

User reports `SC5F-22-EVAL-ALL-FOLDS-v1 COMPLETE`, test_opened=0; no scoring rerun permitted. Results exploratory validation only, 532 out-of-fold development videos, 3895 eval_P2 clips. Uniform Swin: fold mean F1 .237247, population SD .010544, pooled .250252; Swin logit mean: .241609 +/- .019999, pooled .253478; CLIP: .228339 +/- .056256, pooled .236460; fixed 50/50 fusion: .267445 +/- .021443, pooled .275681. Fusion minus logit mean +.025836 fold mean, +.022203 pooled (rounded). No target 70–80%, no statistical/generalization claim. Fold numbers and full output in `SC5F_cell22_lab_result.md`. User pasted output without first source SHA line; collect using audit. Evaluation output `runs/sc5f_exp_v1_oof_eval`; source `scripts/sc5f_eval_all_folds_v1.py`. Source file saved by Cell22 before any real-data forward; workspace file `SWIN_CLIP_cell22_evaluate_all_folds.py` normalized (line endings LF and no final newline) SHA `f7355fa55e1130922d594892f1a9957f7da5f118e25c07c53e302ba9c80fc516`. Each saved prediction includes per-clip Swin logits and CLIP probabilities, enabling independent aggregation audit.

NEXT: Cell23 `SWIN_CLIP_cell23_audit_oof_evaluation.py` authored for CPU-only independent artifact, source, fold membership, clip index, metrics and per-clip aggregation audit. It reads saved predictions and metadata, not original clip pixels, no forward/GPU/test/training; writes exclusive audit report. No lab execution output yet. If already run collect output, do not rerun; otherwise paste/run once and preserve partial output on error. No more training/scoring until audit complete.

---

# LATEST UPDATE — Cell 21 PASS (supersedes pending-status text below)

User reported `SC5F-21-AUDIT-FOLD5 PASS`: independent file hashes, two-epoch metadata and pre-audited sampler hashes passed; all 187 checkpoint tensors expected shapes/dtypes and finite; changed vs seeded Kinetics `backbone=171, head_a=2, head_b=2`. Audit report `reports/sc5f_exp_v1_fold5_train_audit.json`, 1,757 B, SHA256 `d4a9cfe74fef87d36fb6cd3142edb48ca1226b43eb0b1209d6cbe82d375015e3`. No training, heldout/test scoring, or GPU during audit. All five folds now trained AND audit-passed; never rerun Cells 1–21. Audit cannot prove every historical batch or heldout performance. No current-trial validation performance exists yet. Next implement, freeze, and synthetic-test the protocol-conforming evaluation code before any real heldout Swin/CLIP forward, then evaluate serially, no sealed test. Latest execution result also recorded in `SC5F_cell21_lab_result.md`.

---

# CURRENT AUTHORITATIVE HANDOFF — 2026-11-06 — SC5F after Fold 5 training, Cell 21 audit PENDING

**Read this section first. It supersedes every older “next step”, launch-state, pending run, or confirmation instruction in this file. The historical sections below remain preserved as history. The user's latest request was to update both `THESIS_MASTER_CONTEXT_V3_updated.md` and `HANDOFF_NEW_CHAT_updated.md` with full context; both files carry this same authoritative update.**

## Exact immediate state and next action
- Lab notebook is `D:\mou-129\thesis_project\behavior_recognition\08_swin_clip_five_fold.ipynb`; notebook numbering is notebook-scoped. User runs one cell at a time, never Run All. Workspace `08_swin_clip_five_fold.ipynb` is a development copy, not automatically synced to lab; it has a leading markdown cell and code Cells 1–21, with the last audit code delivered in chat. Lab execution output is user-reported; do not pretend workspace performed lab/GPU work.
- **Cells 1–20 are complete** as reported. Independently initialized, fixed 2-epoch Swin dual-head models have been trained for all 5 folds. Folds 1–4 passed CPU artifact audits. Fold 5 was trained successfully and Cell 21 (`SC5F-21-AUDIT-FOLD5`) was supplied to the user, but **no Cell 21 execution output has been received**. Do not say Fold 5 was audited. If the user has already run Cell 21, ask for its output, and do not rerun it; otherwise have them run the already supplied Cell 21 once. File `SWIN_CLIP_cell21_audit_fold5_training.py` is a workspace copy, with source code also pasted into conversation. User prefers the actual code inline for notebook pasting rather than only a link.
- The user explicitly asked for context/handoff now, NOT a new training/evaluation action. No new evaluation or code execution was performed as part of this update. After Cell 21 passes, pin its report using actual output bytes/hash. Then **implement, freeze and test** the protocol-conforming Swin + CLIP evaluation; that code is **not yet implemented or source-frozen**. Validate exact fold membership, `eval_P2` metadata/selected clip integrity, CLIP source/dependency/weights and preprocessing parity, fixed prompt ordering, model checkpoint/audit pins, numerical aggregation on synthetic examples, one GPU job at a time, exclusive non-overwriting outputs. Evaluate each validation video only under its own fold model, never touch sealed test. Report video-level 14-class macro-F1 as primary, per-class results, individual folds, unweighted mean/SD, pooled out-of-fold results and accuracy secondary. Include Swin probability mean, Swin logit mean, CLIP alone, and fixed 0.5 fusion. Pin source and record environment before real held-out CLIP/Swin model forward. Independently audit output before interpretation. No validation metrics have been computed yet.
- Do NOT rerun completed Cells 1–20, any trainer or audit. Do NOT overwrite, delete, rename, or resume partial/completed run dirs. On failure/interrupt preserve artifacts and inspect before further work. Do not rebuild frozen grid16 cache. Never run more than one GPU job concurrently. Existing idle Jupyter Python kernels may show on `nvidia-smi` in WDDM; don't blindly kill OS processes.

## Objective, scope and scientific firewall
- User wants genuine, not fake, **70–80% or higher performance** with complementary model while preserving Video Swin and thesis architecture; no guarantee. Re-splitting makes evaluation less noisy, does not itself improve learning. User delegated best reasonable steps and prefers copy-paste cell code with clear next output.
- Thesis model uses shared Video Swin: Head A UCF 14-way recognition trained only with UCF recognition labels; Head B binary normal=0/abnormal=1. No 15th recognition class, no one-head dataset merge. ShanghaiTech normal-only Head-B auxiliary was considered under approval, but Stage 1 Arm C was DO NOT PROMOTE; **no ShanghaiTech is included in the present exploratory CV trial**. No ShanghaiTech test samples, temporal/pixel annotation training targets or pseudo-labels without a separately approved protocol.
- The new split uses the 532 prior-development UCF videos (`train_001.txt`, 476 old Fold-1 train + 56 old Fold-1 validation), 38/class. `StratifiedKFold(n_splits=5,shuffle=True,random_state=42)` on sorted IDs; each held out once, 7–8/class per fold. Fold 1/2: 425 train, 107 validation; folds 3/4/5: 426 train, 106 validation. Historical UCF-trained Fold-1 backbone cannot initialize this trial because its training videos overlap new held-out videos. Every fold initialized independently from pinned **generic Kinetics** only; generic pretraining source overlap unknown.
- This is **post-hoc exploratory development CV**, not an untouched confirmation/test. New splits expose data formerly intended for TA F234 confirmation, so pending TA F234 confirmation is explicitly **de-scoped**, while the historical A2 confirmation result remains valid under its original rule. No claim of test generalization, leakage-free pretraining, or improvement without appropriate evidence. SHA checks detect exact bytes only in the compared sets, not near-duplicates or UCF test overlap.
- Fold-1 A2 `test_001.txt` was scored once and independently audited: **sealed permanently: do not rescore, tune, compare checkpoints, rerun its audit, or open it for this trial**. Do not substitute `Anomaly_Test.txt` or `Testing_Normal_Videos.zip`. A2 met pre-declared `CONF-F234-v1` validation rule; do not claim that as a test improvement. Prior A2 val macro-F1 `.246609`; UCF-only dual-head Arm B val `.295293`; B logit mean post-hoc `.317390744176`; Arm C val `.226910`, DO NOT PROMOTE. Stage1 closure and previous reports remain below in preserved historical text. 14-class recognition F1 cannot be replaced with binary anomaly AUC/accuracy or compared directly with anomaly benchmarks.

## Frozen trial and reproducibility pins
- Frozen lab protocol `behavior_recognition/data/ucf_crime/manifests/swin_clip_exploratory_5fold_v1_frozen.json`, **6,769 B**, SHA256 `c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311`. Freeze record `reports/swin_clip_exploratory_5fold_v1_freeze_record.md`, **715 B**, SHA `e6e2ff61daa01a801d712120ec8c8c1050731de05688f5629fe1a1922d5574b6`. Cell 6 executed source SHA `55dd6eb2ce3d4ad00a9b6d0a9e5cadab8807da88b95afed68f575eecd62a561e`, matches delivered source excluding its final newline. Epoch 2 was chosen after prior Fold-1 development; not originally predeclared, and no held-out checkpoint selection occurs.
- Original Kinetics `Swin3D_T_Weights.KINETICS400_V1` cache **127,447,114 B**, SHA `7615ae035996b65eb38dad437ae533d2dfcd36f9f89d28c0f0fa7bfb8e6b3130`. Fresh `torchvision.models.video.swin3d_t`, 183 backbone tensors; `backbone.head=Identity`, Head A `Linear(768,14)` and Head B `Linear(768,1)`, 27,862,005 trainable params. No old UCF checkpoint in new fold initialization.
- Training: fixed 2 epochs (not best validation), seed 42 initial; per epoch Torch `42+epoch`, sample 8 cached `grid16` clips/video using `numpy.default_rng(42+epoch)`, candidates sorted clip index; without replacement for pool>=8, with replacement for shorter; shuffle `default_rng(42+100000+epoch)`. Batch4, bf16 autocast fp32 master; loss CE + `.20` BCE, normal 0; AdamW backbone `3e-5`, heads `1e-3`, wd `.05`, betas `(.9,.999)`, eps `1e-8`; 3-epoch linear warmup and original 50-epoch horizon; stop fixed after epoch 2. 850 steps/epoch (fold1/2), 852 (fold3/4/5), 3,400 or 3,408 draws. Last step LR factor `2/3`. Pixel layout cache NTHWC uint8 BGR -> NCTHW RGB float, /255, ImageNet RGB mean/std. `STRIDE=8` is hop between clips, frames within clip are 16 consecutive frames.
- Frozen engine lab `behavior_recognition/scripts/sc5f_fold_train_engine_v1.py` **15,241 B**, SHA `115e34b21053c33fbbed9b3e3fc30fbb8291cb9444532dc7301079594e927ef2`; workspace `SC5F_fold_train_engine.py` is the source copy. It validates split/selection/order pins, Kinetics/source/manifest pins, state and shard sizes, GPU availability and at least 11 GiB free, one Python/ML GPU process, 14 sampled train clip hashes, exclusive fold output dir, batch membership and schedule. It writes only fixed epoch2 checkpoint and metadata; does not score heldout. Sampled pixel checks are not full-cache or source verification; past full independent cache audit exists in historical sections. Environment record `reports/swin_clip_exploratory_5fold_v1_training_environment.json`, **908 B**, SHA `5125b8dd2319ee6875abb8994774180528cedb79d011f3c105954c03e4190299`.
- Five-fold sampling audit Cell7 exact SHA pairs are embedded later in this update. During actual training the engine checked those pairs, with no per-batch historical replay; artifact audits verify recorded values, not all historical training computation.
- Frozen CLIP: OpenAI ViT-B/32 isolated at `behavior_recognition/models/clip_openai_vitb32_v1`, official source commit `d05afc436d78f1c48dc0dbf8e5980a9d471f35f6`, source ZIP SHA `c665a33987c7365078c9988fdae5699026ec75cc4424bc0d59ab2599df22229a`, MIT; official weight **353,976,522 B** SHA `40d365715913c9da98579312b702a82c18be219cc2a73407c4526f58eba950af`; isolated setup record **12,843 B** SHA `45029611abe1a05dcff005b9d981ba1248bf5de6e9670627e15977156cfb36c0`; isolated ftfy `6.3.1`, regex `2024.11.6`, wcwidth `0.2.13`; no base environment upgrade. Use frozen 14 prompts exactly as in protocol, no prompt tuning. One center frame **zero-based 8 of 16** per `eval_P2` clip, BGR->RGB and official preprocessing. L2-normalized image/text embeddings, pretrained positive `exp(logit_scale)`, softmax across 14 prompts, average clip probabilities per video. Compare Swin average clip-softmax, softmax(mean logits), CLIP mean probability, fixed equal-weight fusion of Swin logit-mean probability and CLIP video probability. No scaling/weight selection on validation.
- Data: metadata feasibility for 532 prior-development IDs: grid16 6,634 clip rows, eval_P2 3,895 clip rows. Old Fold-1 feature manifest `features_ta_v1/fold1_train_grid16_clips.csv` 528,934 B SHA `49936ca5c21084830b971424c9e4759786f07f06a3c5c90db05053e35f652b4b`; old Fold-1 validation feature manifest `fold1_val_eval_p2_clips.csv` 36,721 B SHA `39bd87c79a6018ee8b52edc4d8f2928f63558faa0e894b7eebb75f49383cb830`; grid16 manifest 1,422,997 B SHA `788d9e1391c643c8ab150d430d3d27d566ceaf01e40a290da20407abab09c62b`. `eval_P2` full manifest SHA `4f4d402cc09ce3e78e58e840c368060e2c9021c07e6cd84be514d7e25a1bae75`. Grid state complete 8,783 clips / 35 shards (includes rows not eligible for this trial; never score sealed test).
- Lab environment captured: Python 3.12.0, `.venv\Scripts\python.exe`, Torch `2.14.1+cu126`, torchvision `0.29.1+cu126`, NumPy `2.5.2`, sklearn `1.9.1`; RTX 4080 15.992 GiB, roughly 14.56 GiB free at each actual fold start; environment JSON is source of exact recorded values. Use existing venv, no reinstall. One GPU job at a time.

## Fold-by-fold actual training and artifact audit, user-reported
All five folds trained exactly once, each 2 fixed epochs. All 14/14 sampled training clip hashes verified by engine. Reported losses are TRAIN losses, not held-out performance; no validation model inference/scoring has yet occurred. Each run is `behavior_recognition/runs/sc5f_exp_v1_fold{N}_swin_b/` containing `run_config.json`, `train_log.json`, `epoch2.pt`, `complete.json`. Checkpoints include model state only (not optimizer resume); no selected-best checkpoint, no restart.

| fold | train/heldout | epoch1 loss / s | epoch2 loss / s | checkpoint SHA256 | independent audit status |
|---|---:|---:|---:|---|---|
|1|425/107|2.161058 / 127.9|0.402388 / 121.9|`0c948c181b35a0aba2dd739cbcba11657bf47beb7fbfaa962c01561ba62cb9bf`|Cell13 PASS, report 1,758 B SHA `6d620004eef2188bc139731111b32e1a6ab7ef9ed70761b42dc83a71bfff2faa`|
|2|425/107|2.151048 / 121.0|0.396437 / 118.4|`847bb4c1af828f7a3eb23c40baf0605b734a3a1d3b182ffc2ae317bae9c7334f`|Cell15 PASS, report 1,758 B SHA `be45bb6183747f27975bbe2ef2c635a35156858d64406019e4d99620bd573fb5`|
|3|426/106|2.167817 / 118.8|0.426377 / 116.7|`6ae9c409919f3946618c9e89be1dda0dceca5eb0efc8b02a24a4a38b9cc25d42`|Cell17 PASS, report 1,755 B SHA `359b3ba3c1762610c470734304c56e650bd1ab27f38038d7ed0bb47c6e1b0858`|
|4|426/106|2.147973 / 117.3|0.410758 / 115.5|`280fdc1273df59bb57b5173e59150039fc50310df95c6914348e88f47f026d93`|Cell19 PASS, report 1,757 B SHA `62d106808a3e8405bea12ca1990a0b98b78eb4a623a1e8c5ca0bb5e11b3f601f`|
|5|426/106|2.143148 / 117.7|0.424725 / 116.1|`a8ddfaae53d54e4c7fb0cab3c891d699f4604e22096027b58e6640d690cb8205`|Cell21 **DELIVERED; output not yet received; status unknown**|

Audit paths are `reports/sc5f_exp_v1_fold{N}_train_audit.json`. For folds1–4, audit verified run config/log/checkpoint SHA and size, fixed geometry/epochs, selection/order hashes, checkpoint source/protocol metadata and all **187** tensor keys/shapes/dtypes/finite values; comparison to independently reconstructed seeded Kinetics init yielded changed tensors `{'backbone':171,'head_a':2,'head_b':2}`. These checks do not prove every historical batch. Cell21 has equivalent logic for fold5; its success and output artifact are not known.

## Cell history and verified pre-compute gates
- Cells1–2 read-only preflights; Cell3 approved isolated CLIP install completed without base upgrades; Cell4 CPU synthetic CLIP image/text embeddings `(1,512)/(2,512)` passed, Torch `jit.load` FutureWarning is not failure. Cell5 r1 BGR->RGB preprocessing parity: one actual cached training clip per class, center index8, max diff 0; original r0 reached parity but errored printing Unicode arrow on Windows cp1252; r1 is the completed fix, don't rerun.
- Cell6 protocol frozen; Cell7 5-fold metadata sampler audit; Cell8 synthetic CPU AdamW/LambdaLR full 850/852 x2 schedule test passed (first head LR `3.92156862745098e-07` / `3.912363067292645e-07`, last `0.0006666666666666666` both; max diff zero). Cell9 froze source and constructed real CPU Swin dual-head with correct params; no forward. Cell10 synthetic CUDA one-step on RTX4080 passed: free 14.723/15.992 GiB, loss 2.825001, all finite gradients, backbone and both heads updated, peak allocated 5.176 GiB / reserved 7.189 GiB, 1.7 sec; no real clips. Cell11 actual production entry point preflight with deliberate stop before GPU/model/run creation passed all source/data/membership/draw/weights/disk gates; 14/14 fold1 training-only clip SHA check; wrote environment record. Cell12/14/16/18/20 trained folds1/2/3/4/5. Cell13/15/17/19 audited folds1/2/3/4. Cell21 audit for fold5 delivered but execution unknown. Do not Run All.
- Full first-hand lab summaries in workspace `SC5F_cell03_lab_result.md` through `SC5F_cell20_lab_result.md` (where they exist) and complete per-cell Python source `SWIN_CLIP_cell01_...py` through `SWIN_CLIP_cell21_...py`. These are workspace, not lab auto-sync. Other valuable workspace files: `VIDEO_SWIN_CLIP_5FOLD_trial_protocol_draft.md` (draft only; frozen Cell6 JSON wins), `TA_F1_cell12_readonly_resplit_feasibility.py` and result, `TA_F1_cell13_5fold_blind_feasibility.py` and result, `TA_F1_cell11_readonly_data_error_audit.py` and result, `MT_TRAIN_cell02_fold1_arm_b_ucf_dualhead.py`, `uploads/thesis_outline_final.pdf` and `thesis_outline_extracted.txt`, `CAMP_SHT_MT_v1_Stage1_Closure_Report.md`, `CONF_F1_TEST_final_report.md`. Original draft was a conceptual roadmap and may not match implementation.
- Prior Cell13 resplit feasibility r0 had copied P2 SHA typo; r1 fixed. Cell5 r0 Windows print Unicode error; r1 passed. Both are resolved, don't rerun. Previously bf16/fp32 tolerance was corrected using normalized metrics after predictions matched; avoid misrepresenting it as exact numerical equality.

## Exact Cell 7 sampling fingerprints, epoch selection and shuffle order
# SC5F-07 lab sampling audit — user-reported

PASS pinned protocol and all five folds, heldout exclusion, per-video draw counts and planned warmup; metadata only, no model/train/GPU/test/write. Folds 1,2: 425 train, 107 held-out, 3400 draws and 850 steps/epoch, warmup factor first 0.00039216, last optimizer step in two epochs 0.66666667. Folds 3–5: 426 train, 106 held-out, 3408 draws and 852 steps/epoch, factor first 0.00039124, last 0.66666667. The actual optimizer/scheduler step order still requires testing in executable trainer.

| fold | epoch | selection SHA-256 | order SHA-256 |
|---|---|---|---|
|1|1|e26ada89e8c68ae2e967ecdbbe21297b0483a778fdd6038e0d2e3cadf51044cc|ad3aeb20303d12f9a4fd9bfeaf70aa10d25e2f415d409b0dfd8ed2280ad142de|
|1|2|713008b4f9ad68e22a1712885886ccd2359a7b914b28e175da46a2f4ef1ff817|5cce0dd59a4db60ac7a15a9bd0a5a74ce8d8c476dcd9a05c9686fae8f9482c87|
|2|1|4a3d37109b6b7cdd14122412af97d3a076a2624a0e3408a5de2d2773caa187e2|fcc364a014465fc86dd5f1417ed15cca0c6a499e299f158b00a5651bc5881d04|
|2|2|d9fc119234a172b7f0d1ea152bec1427aa72f45adc7877e250ab0d6e84aeb6ea|44adfe780434eec47222c18e14d01867d4e0f8874e5350fb1503838b2cd62954|
|3|1|207faa108440477f7ef0488e12c4ed735e08341e99f95e7887cf4f09cf7acf5d|75bb88f4ac3aa659222510de6b6051295b1638ccc0f679c1e9508155b796fdfd|
|3|2|421a76bd34e3f25473f2c23e010a02c5552030db91b39302046049101a9bfddc|5df19c6da6dbc2d8c152ae5e255a8ebd887cfa181c53ec8fb0a1837c9fc61dde|
|4|1|b0ee012dcaf3abc51d5b907c29d61686055a39c8951693b869d76d9bb31ea203|84c76ca5f4d4f6c131f280d3ab85c7c41503c0af46d06caa7cc6e3a64061a474|
|4|2|483d2fec25b45008235596f2b03dff71c46951ce5b5a61ea61c9221606ee49bc|1889e5fda7afae292ab35cc0655d003979b2cc2bbfb27f1e74ca2a4f8888cdc0|
|5|1|e9002d6c8308298e6ed60a03bba84f7dc805a5efdf93bcfabe28596db0e13d3d|5703858dbbd811cbc7cf8422c6b2c060e647be94183e7aeb92e1ebda7434c09a|
|5|2|ac7e050b3f218219755ac30d1d415c5e482214ad5d4b8794c48fc43b7efcff9d|2d82eb37ec445095f36d4e0b37288531772600fa45f1c64a1937d86f2d05b29a|

## Temporal aggregation work between the older history and current SC5F trial
- `07_temporal_aggregation.ipynb` progressed well beyond the stale historical launch notice: Tier1 screened fixed aggregations, Tier2 trained four small candidate aggregators; independent read-only Cell7 audit passed artifact/metric/split checks, but did not re-forward and the frozen backbone had seen all 476 original Fold-1 training videos, so inner CV is not end-to-end held out. Tier2 F1: A/T2_01 `.205916`, A/T2_02 `.272908`, B/T2_01 `.202505`, B/T2_02 `.222166`. B/T1_01 logit mean was highest absolute post-hoc F1 `.317390744176`, delta `.022097941741` over B probability-mean. A/T1_05 entropy-g2 `.279798`, delta `.033189` over A, illustrates that absolute ranking and matched delta differ; old promotion ranking/tie rule was unspecified. These are exploratory, not transferable as confirmation.
- Original Fold-1 B logit-mean per-class F1: Abuse 0, Arrest .2857, Arson .4444, Assault 0, Burglary .25, Explosion .3333, Fighting .375, Normal .3333, RoadAccidents .4, Robbery .5714, Shooting 0, Shoplifting .3333, Stealing .5455, Vandalism .5714; only four old validation videos/class. Recorded errors included Explosion→Fighting 3/4 and Abuse→Fighting / Shoplifting 2/4. Counts alone do not establish error cause. Old TA F234 confirmation is now de-scoped, not pending.
- Resplit feasibility found each new heldout fold included 91–102 old Fold-1 training videos, invalidating old UCF-trained backbones for this trial. The 532 prior-development IDs and original class labels were split at the video level and frozen before the new model training.

## Resume checklist for the next assistant
1. Confirm whether Cell21 audit has been run; if already done, collect exact output only, don't rerun. If never run, use already-delivered Cell21 once; preserve any existing audit file if interrupted. Save the actual report hash, not a guessed one.
2. After audit PASS, implement and freeze source/environment for inference and evaluate under frozen protocol. Independently test synthetic aggregation and correct CLIP preprocessing/model/tokenization; verify no data labels tune prompts/weights. Only touch development held-out clips, not the sealed test or old test video subset. No new training required in this trial.
3. On one GPU at a time, evaluate independently fold by fold; fixed epoch2 Swin checkpoints and CLIP. Don't assume workspace has lab cache, GPU, or synced files. Ensure score outputs non-overwrite and preserve enough per-video predictions/probabilities to independently recompute the predeclared metrics.
4. Report overall pooled OOF and unweighted fold mean/SD (macro-F1 primary), 14-class metrics, accuracy secondary, methods as specified; avoid unsupported claims or artificial 70–80% target. Comparisons are exploratory and old-split baselines are not paired estimates.
5. Respond in the user's language (informal Bangla/Banglish is welcome); provide code inline since requested. No Run All; no more than one GPU job. Keep source pins and errors explicit.

---
# HISTORICAL RECORD BELOW — earlier “next action” items are stale unless consistent with the authoritative handoff above

# Thesis Master Context — V3 (updated 2026-11-05, ABL-F1-v1 CLOSED (A3 selected); CONF-F234-v1 confirmation LOCKED and launched: A2+A3+A4 x folds 2-4 = 9 runs; UCF normal download staged in parallel)

## 0.0a New-chat intake audit — 2026-11-04 (workspace only)

- Uploads received: `uploads/HANDOFF_NEW_CHAT.md` (12,477 B; SHA-256 `68b234cc39b63f0ce13ede05df26360c78fe8205b1d07b21ed74f107fa2eb5f1`) and `uploads/THESIS_MASTER_CONTEXT_V3.md` (159,052 B; SHA-256 `77a3d10c3a1cd68719866f790abc56f6e8c1c2199e233660206f743657978f21`). The original uploads remain unchanged.
- The handoff expects a smaller V3 file with SHA-256 prefix `5f10f63ffb31aab6`. The received V3 does not match that file identity. Its current-status section contains later T12/T13 progress absent from the handoff's pending-Cell-12 snapshot.
- The frozen split/spec/index, P2-cache, batch-lock, exploratory four-fold metrics and D2-discrepancy figures in the handoff are recorded in V3. Checking these textual references does not independently verify any lab artefact.
- **Intake conflict resolved by subsequently supplied evidence:** the handoff said Cell 12 was pending, whereas V3 section 0 recorded completion. On 2026-11-04 the user pasted the Cell 12, T13-v2 and T14-v1 source and outputs. These report a completed grid16 build, T13 25/25 PASS and T14 20/20 PASS. The handoff pending-build instruction is superseded. Do not rerun Cell 12.
- **T14 is now closed on the supplied output, not independently rerun here.** The user subsequently pasted its source; a workspace mirror is saved at `thesis_context/train_cell14_d2_sampler_audit.py` (4,939 B, SHA-256 `52d41ae6631b0bdfd0ccfc29104d3fd0cbcd62ebcf2e3bb86f5c9719c7962813`). The next action is baseline-source inspection before authoring the D2-compliant fold-1 training cell.
- Preserve the exploratory runs, P2 validation cache, batch-4/bf16 lock and sealed official test. No lab command, rebuild, training or test scoring was performed during this intake.
- User initially asked the assistant to wait for Cells 12–14, then supplied all three code/output pairs in the following message. The review below records that receipt. No lab execution is claimed by the assistant.

## 0.0b Cells 12–14 review and the single next action — 2026-11-04

**Evidence scope.** The user pasted source and console output for `02_preprocessing_spec.ipynb` Cell 12 (`12-v1`) and `03_train_fold1.ipynb` Cells 13–14 (`T13-v2`, `T14-v1`). Receipt date is 2026-11-04; the console output does not independently establish its execution date. The assistant has not accessed the lab filesystem or rerun these cells.

- **Cell 12:** 11/11 gates; 700/700 source paths; 8,783 clips / 35 shards; build 518.7 s, total 563.2 s; 112 seek/sequential probes matched, including 6 mid-video; 12/12 source re-decodes byte-identical; 0 short, 29 stored-static; manifest 1,422,997 B; state complete. The pasted source still has the known display-only `min(8,n_full)` label while its condition is `min(16,n_full)`. Preserve this as-run evidence; no cache rebuild is needed.
- **T13-v2:** 25/25 PASS. All 35 shard hashes, shapes/dtypes and byte totals verified in the supplied output. Actual shard-file bytes are 21,153,403,264 = 21,153,398,784 raw payload + 4,480 NPY-header bytes. Manifest SHA-256 `788d9e1391c643c8ab150d430d3d27d566ceaf01e40a290da20407abab09c62b`. All 8,783 manifest rows align to the frozen index; fold train/val membership is disjoint and balanced.
- **T14-v1:** 20/20 PASS. Each fold has 476 training videos and exactly 3,808 draws/epoch. At batch 4 / accumulation 1 this is 952 complete optimizer batches/epoch. Short-pool counts are 99/98/91/91; duplicate draws across epochs 1/2/17/50 are 1,670/1,682/1,548/1,505. Those duplicates are expected under the explicitly chosen replacement policy, not failed gates. With 34 training videos/class and 8 draws/video, the intended class exposure is 272 draws/class/epoch.
- **Sampler implementation reviewed:** sorted video keys, sorted candidate clip indices, `np.random.default_rng(42 + epoch)`, eight draws/video, replacement only below eight candidates. Non-training roles are filtered out before pool construction. The local source passes AST parsing and synthetic property checks for determinism, pool membership, draw counts and changing samples between epochs. These are local synthetic checks, not lab-data verification. Exact duplicate totals cannot be reconstructed from histograms alone because sorted video identity/order affects the RNG stream; an initial histogram-only replay was therefore not a valid exact reproduction and is not evidence against the lab result.
- **What T14 does not prove:** actual cache loading, RGB/channel order, normalization, batch shuffling, optimizer updates, per-epoch invocation of the sampler, fixed eval_P2 validation, checkpoint contents, or GPU execution. Its non-train gate checks membership in the constructed train map rather than independently re-reading a separate val/test set; role filtering and T13 provide the supporting evidence. Its printed validation/test statement is a contract reminder, not a measured validation run. The new training cell must verify the integration rather than treating T14 as a completed training run.

**Superseded next action:** the user then asked directly for Cell 15. A self-contained `T15-v1` was delivered from the documented recipe instead of waiting for the executed T2 source. The missing-source caveat is preserved: exact T2 transform/scheduler/shuffle details were not verified, so the run must not be described as a controlled one-factor D2 ablation.

**Historical delivery note (superseded by §0.6/§0.8):** `T15-v1` was written as `thesis_context/train_cell15_fold1_d2.py` for one new Cell 15 of `03_train_fold1.ipynb`. It used grid16 train sampling with the audited eight-draw rule, fixed fold-1 eval_P2 validation (56 videos / 415 clips), excluded test from tensorization/scoring, initialized from the pinned Kinetics-400 backbone plus a fresh 14-way head, and wrote only to a new `runs\fold1_d2_v1` directory with overwrite refusal. It subsequently ran on the lab GPU and completed; T16b-v1 then accepted the run 43/43. The existing four runs remain exploratory and preserved; no improvement is guaranteed and the official test stays sealed.


**Project:** Risk Analysis in Smart Surveillance for Enhancing Public Security
**University:** University of Asia Pacific, Dept. of CSE
**Team:** Ibrahim Hasan (22201142), Faizun Nesa (22201139), Israt Jahan Mou (22201129)
**Supervisor:** Shaila Rahman (Assistant Professor) · **External:** Bidita Sarkar Diba (Lecturer)
**Recommended lab-PC filename:** `D:\mou-129\thesis_project\THESIS_MASTER_CONTEXT_V3.md`

> **Precedence.** This V3 file is authoritative for current status. It supersedes `THESIS_MASTER_CONTEXT_UPDATED.md` (2026-11-02) and everything older; older files are kept for provenance only. **The lab PC and the assistant workspace are separate filesystems — never assume synchronisation.** Every lab-PC number below comes from user-pasted notebook output; the assistant cannot read lab files.

> **Moving to a new chat?** Read `HANDOFF_NEW_CHAT.md` first — it lists exactly which files to attach and carries a
> ready-to-paste opening message. This file plus that one are the complete handoff; nothing else is required.

> **Structure of this document.** §0 = live status and the single next action. §1 = working agreement. §2 = chronological session log for 2026-11-03. §3 = ledger for 2026-11-02. §4–§7 = dataset evidence, the frozen split, measured facts, correction records and decision records. §8 = preprocessing spec state. §9–§10 = Module 1 and the remaining modules. §11 = traps. §12 = hard constraints. §13 = artefact inventory. §14 = roadmap. §15 = continuation prompt.

---

## 0.0 How to carry this context into a NEW chat

This file **is** the context. It is written to be self-contained: nothing needed to continue is stored only in chat.

1. Attach or paste **`THESIS_MASTER_CONTEXT_V3.md`** and say "authoritative context; read §0 first".
2. For the next D2-compliant training cell, provide the current lab `03_train_fold1.ipynb` so the executed baseline source can be read before patching. A workspace script alone may be stale. T14-v1 source and its user-reported output are saved in this workspace; the completed Cells 12–14 must not be rerun merely to continue.
3. Lab PC and assistant workspace are separate. Every lab fact comes from user-pasted output; every assistant file must be copied manually to the lab. Never assume sync.
4. Standing rules: one notebook cell / one command per message; wait for real output; never Run All; Bangla/English chat, English files; update this context and `HANDOFF_NEW_CHAT.md` in the same turn as every finding/correction/decision.

---

## 0. LIVE STATUS (2026-11-05, current)

#### 0.41b UCF normal-video staging: download verified, extraction hit a layout mismatch — fixed, 2026-11-05

`UCF-DL-NORMAL-v1` completed on the lab PC: **both pinned zips downloaded and SHA-256 verified**
(Part 2 reported `VERIFIED … 6d689eae1733107e`, 31.68 GiB hashed in 106.4 s). But it **staged 0
videos**, with `added 0, already present 0, non-target entries ignored 370`.

Cause: the v1 extractor accepted a member only if its path contained the literal directory
`Training_Normal_Videos_Anomaly`. The repacked HuggingFace archives use a different internal folder
name, so every video was classified as a non-target entry. **This is an authoring bug in the
extractor, not a bad download** — the pinned SHA proves the archives are the official Training-Normal
parts, and no TEST data is involved.

Fix: `thesis_context/stage_ucf_training_normals.py` = **UCF-STAGE-NORMAL-v2** (11463 B, SHA `f197e48ff8c6b42fa26670cd70d3bee42db6b72d32526071bf9f89617e458978`), pure
stdlib, which (1) prints each zip's real internal layout read-only, then (2) stages every regular
video file into `data/ucf_crime_training_normals_v1/videos/Training_Normal_Videos_Anomaly/`,
flattened, refusing traversal, skipping `__MACOSX`, never overwriting a size-differing file, and
reporting the staged count against the official 800. Optional `--verify` re-checks both zip SHAs.
Mock suite `local_verification/stage_v2_mock_test.py` **17/17 PASS** (synthetic zips reproducing the
exact wrong-folder failure, idempotence, traversal refusal, junk skip, size-mismatch protection,
missing-zip refusal). Nothing in the manifests, splits, clip caches, runs or models is touched, and no
GPU work is affected: the A2 confirmation jobs continue in parallel.

#### 0.41c UCF training-normal staging COMPLETE — 800/800 videos staged on the lab PC, 2026-11-05

`UCF-STAGE-NORMAL-v2` ran to completion. **`STAGED 800 training-normal videos`** in
`data\ucf_crime_training_normals_v1\videos\Training_Normal_Videos_Anomaly`, `added 800, already
present 0`, **`count matches the official UCF-Crime training-normal count of 800`**,
`VERDICT: UCF-STAGE-NORMAL-v2 STAGING COMPLETE`.

Layout on the record (this is the evidence the earlier hypothesis was right, not a guess):

| zip | entries | extension | internal top-level folder | added |
|---|---|---|---|---|
| Part-1 | 430 | 100%% `.mp4` | `Training-Normal-Videos-Part-1` | 430 |
| Part-2 | 370 | 100%% `.mp4` | `Training-Normal-Videos-Part-2` | 370 |
| **total** | **800** | — | — | **800, rejected 0, collisions 0** |

So `UCF-DL-NORMAL-v1`'s extractor failed **only** because it required the literal directory
`Training_Normal_Videos_Anomaly`, which exists in neither archive — exactly the 430 + 370 = 800 entries
it marked "non-target". Both zips had already been SHA-256 verified against their pinned LFS OIDs, so
the data were never in doubt. `stage_v2_state.json` records build, staged count and directory.

**Scope unchanged and untouched:** no clip cache built, no manifest edited, no split changed, no model
touched, **no TEST data fetched** (only the two Training-Normal parts were ever opened). The 800 normal
videos are staged for **CAMP-UCF-v1 / PREDEF-HIER-v1** integration, which has its own pre-declared
protocol and is **not** part of CONF-F234-v1. Deleting the 67.14 GiB of zips is now optional
(`--keep-zips` default keeps them); free disk was 517 GiB before staging.

##### 0.48 CONF-F234-v1 CLOSED — jobs 5–9 complete, T39 returned, **A2 CONFIRMED**, 2026-11-05

All nine confirmation runs are trained and audited; the T39 confirmation summary was executed and its
output saved to `reports/t39_v1_confirmation_summary_output.txt` (2,808 B,
SHA `686922a9b546557c35b05db7154d28b17aec5189fab24e07fbd123bddc6d5e76`).

**VERDICT: `CONFIRMED ARMS: A2` / `NOT CONFIRMED: A3, A4`.** Rule (pre-declared, protocol `f699905b…`):
mean Δ ≥ +0.020 over folds 2–4 **and** Δ > 0 on ≥ 2 of 3 folds.

| arm | f2 | f3 | f4 | mean Δ | wins | verdict |
|---|---|---|---|---|---|---|
| **A2** backbone LR 3e-5 | **+0.080473** | −0.039460 | **+0.078226** | **+0.039746** | **2/3** | **CONFIRMED** |
| A3 partial freeze | +0.057115 | −0.067351 | +0.033130 | +0.007631 | 2/3 | NOT CONFIRMED |
| A4 label smoothing 0.1 | −0.023127 | −0.015419 | +0.065493 | +0.008982 | 1/3 | NOT CONFIRMED |

Raw macro-F1: A2 **0.434640 / 0.303571 / 0.325113** (arm mean **0.354441**); A3 0.411281 / 0.275680 /
0.280017 (0.322326); A4 0.331040 / 0.327613 / 0.312380 (0.323678); D2 baseline 0.354167 / 0.343032 /
0.246887 (0.314695). A2 margin over threshold **+0.019746**; best epochs **12 / 3 / 2**; correct counts
vs baseline **24 vs 20 · 18 vs 19 · 20 vs 14**.

**Independent arithmetic check performed in the workspace:** every delta, arm mean, win count, margin and
leave-one-fold-out value was recomputed from the raw counts and reproduces the pasted T39 output exactly —
0 discrepancies. One video = 0.0179 accuracy on a 56-video fold.

**Descriptive caveats recorded (not rule changes, the rule was fixed in advance):**
1. Fold 3 is negative (−0.039460 = **exactly one video** in accuracy terms); the pass rests on folds 2 and 4.
2. Best epochs 12 / 3 / 2 — **two of three folds** peaked at epoch ≤ 3, the same early-stopping pattern
   already known from the epoch-1 anomaly.
3. **Leave-one-fold-out means +0.0194 / +0.0793 / +0.0205**: dropping fold 2 leaves +0.0194, i.e. *just
   under* the +0.020 threshold. The confirmation is real but **thin**, and the thesis must say so.
4. The endpoint is checkpoint-selected validation on 56 videos/fold — **not** a test estimate.

**Wording law (verbatim from the T39 cell):** allowed = *"A2 met the pre-declared CONF-F234-v1 rule on
validation."* Forbidden = any claim of improvement, generalisation or test performance.

**Nothing was written and no test data was touched:** `files written: 0 | test clips tensorized: 0 |
official test still sealed`. **Adoption of A2 as the thesis recipe is a separate explicit user decision and
has not been taken.**

**Next, in this order:** (1) write the A2 **recipe-lock record** — it must exist *before* the test is
scored, because there is no second chance; (2) author the single official **test-scoring** cell;
(3) author its independent **test-scoring audit**; (4) join the ShanghaiTech parts now that all 8 files are
downloaded. The three code artefacts are still **unauthored**.

**Other state closed this turn:** all **8 ShanghaiTech files** are downloaded (`readme.txt` + `.aa…​.ag`);
the join + `--check` has **not** been run yet. `HANDOFF_NEW_CHAT.md` was rebuilt from scratch to
12237 B, SHA `e826a81f02e3fd12f3b4dac8a897fada9d7f141aaafc32a0e9162e9e807f0e0a`, and is now the handoff of
record — it opens with a tiered attach table carrying full SHA-256 for every code file.

### 0.47 SUPERVISOR POLICY CORRECTED — Kaggle is allowed for fine-tuning/adaptation, only MAIN training needs official data, 2026-11-05

The user clarified their supervisor's ruling, and it is **not** an absolute Kaggle ban. The corrected rule:

| stage | allowed data |
|---|---|
| **Main training** (building the model / the thesis' primary training run) | **official datasets only** |
| **Fine-tuning / domain adaptation / scenario polish** (adapting an already-trained model to a new deployment-style domain) | **Kaggle is acceptable** |

This **supersedes** the blunt "Kaggle is forbidden" wording recorded earlier in §0.44 and §0.46. Those
notes are left in place as history but must be read through this correction.

**What it changes:**

1. **Module 1 CCTV domain adaptation is UNBLOCKED.** The planned fine-tune — take the audited static
   detector `weapon_detection\runs\full\weights\best.pt` and re-train it on a CCTV dataset so it adapts
   to surveillance footage — may use a Kaggle CCTV dataset. No supervisor question is needed for the data
   source any more.
2. **Module 2's main training stays official-only, and it already is.** UCF-Crime comes from the official
   CRCV distribution; the ShanghaiTech auxiliary data is being pulled from the **official** page
   (`svip-lab.github.io` OneDrive release), not Kaggle. No change needed.
3. **One open item survives, and it should be settled:** the **800 UCF training-NORMAL videos** were
   staged from a **third-party HuggingFace mirror** (`jinmang2/ucf_crime`), not official CRCV. They are
   **main-training auxiliary data** (negatives for the binary head), so the "official only" half of the
   rule applies to them. Either re-download from CRCV, or disclose the mirror in the thesis. Nothing
   finished depends on them — they were staged for CAMP-UCF-v1, which has not run.

**Conditions attached to the Module 1 fine-tune (these are mine, from the recorded failures):**

* Start from the audited `best.pt`; **do not** train from scratch and **do not** freeze the backbone —
  V2a proved a frozen backbone cannot adapt (validation 0.000 throughout).
* **No patience trap:** use a fixed epoch budget with `patience=0` and evaluate the **last** checkpoint, or
  explicitly evaluate every epoch and keep the best on a held-out **scene**, not a held-out frame.
* **Split by scene/camera, never by frame** — V1's failure was scene overfit (TRAIN R 0.623 / VAL R 0.000)
  and V3b memorised outright (TRAIN R 0.928 / VAL R 0.000).
* Report the **static-domain numbers unchanged** alongside any adapted numbers, and never claim the
  adapted model is better on the static test it was not evaluated on.
* Check the Kaggle dataset's licence and class list before use; map its classes onto the frozen seven
  (Gun, Pistol, Knife, Sword, Axe, Sickle, Traditional Cleaver) and refuse the run if they cannot map
  cleanly.

**Do not run it concurrently with CONF-F234-v1 jobs 5–9.** The lab has one RTX 4080: the confirmation runs
**Module 1 CCTV adaptation — dataset shortlist and attempt-5 protocol drafted (2026-11-05).**
Written to `thesis_context/module1_cctv_dataset_shortlist_and_protocol_v1.md` (8575 B, SHA `25860ae2ec0db25fa49ecb3f100d16bc192e1d922cea436a1135606ac71985b8`).
Nothing downloaded and nothing run; it is sequenced after jobs 5–9.

**The load-bearing finding:** no Kaggle CCTV weapon dataset carries our seven classes. Every candidate is
one to three weapons deep, in practice **gun/pistol + knife only**; Sword, Axe, Sickle and Traditional
Cleaver essentially do not exist in CCTV form. So a naive fine-tune on a CCTV gun/knife set **would destroy
five of the seven classes** — and would look like a success if only gun recall were measured. Attempt 5 is
therefore defined as **adaptation with replay** (CCTV ~50 % / original static v7 ~40 % / hard negatives
~10 %), not substitution. This is also a plausible contributor to the earlier failures: those runs moved
the model hard onto a tiny domain with no mechanism holding the old decision boundary in place.

Shortlist (from the dataset cards): **PRIMARY** `kruthisb999/guns-and-knifes-detection-in-cctv-videos`
(16,131 files ~1 GB, explicitly CCTV, classes to verify on disk, licence to verify); **SECONDARY**
`simuletic/cctv-weapon-dataset` and `simuletic/cctv-knife-detection-dataset` (CC BY 4.0, CCTV perspective,
clean licence, synthetic, too coarse to drive a 7-way head alone); **HARD-NEGATIVE SUPPLEMENT**
`mehmetcubukcu/weapon-detection` (Pistol, Knife, Smartphone, Purse, Bill, Card — the phone/wallet family is
our known false-positive family). **Rejected:** `unidpro/weapon-detection` (data paywalled),
`dataclusterlabs` (partly paywalled, gun only, phone photos), `rexayyyy/cctv-surveillance-dataset`
(classification labels, no boxes), `simuletic/cctv-atm-robbery` (CC BY-**NC**-SA and only 237 images).
**Architecture defence note written (2026-11-05).** The user became anxious that the pipeline cannot work
because UCF-Crime has no weapon boxes and the YOLO detector finds nothing on CCTV, on top of Module 2's low
recognition numbers. Answer recorded in `thesis_context/architecture_defence_note_v1.md` (8424 B, SHA `71f7dd450a54b27779660a05878894bc758aa94b959951382614777cb683cb6f`).

**The load-bearing argument:** the weapon channel is **auxiliary evidence, not a gate** — the fusion rule is
one-directional (`weapon detected ⇒ escalate`), and there is deliberately **no** rule
`no weapon ⇒ de-escalate`. A missed weapon therefore cannot make a shooting clip look safer, so the
detector's CCTV weakness does not propagate into the anomaly decision. **"UCF has no weapon boxes" is a
non-problem because the detector is never trained or scored on UCF** — only run on it. Its accuracy claim
(mAP50 0.9085) belongs to the static benchmark and must always be written with the words *static domain*;
on UCF only a **firing rate**, and at most a hand-checked precision estimate with N stated, may be
reported. The channel is also narrow by design: only Shooting (1 of 13 anomaly types) can carry a visible
weapon, and the measured median ground-truth weapon width in the CCTV attempts was **12 px**.

On Module 2: the correct claim is *"the architecture is validated end-to-end and each module's claim is
scoped to the evidence that supports it"*, **not** *"every module performs strongly"*. Macro-F1 is the
harshest summary available (it averages the zero-F1 rare classes equally), best published multiclass UCF
results sit in the mid-40s and are normally test-selected, and the design deliberately does not depend on
14-way accuracy — that is what the binary detection head and the type-unknown bucket are for. The note
carries an explicit **never-write** list and a five-step viva answer, plus the four genuinely open items
(CCTV adaptation unresolved; low recognition ceiling; no UCF weapon ground truth; full source-disjointness
not claimable).
already hold 5.42–6.98 GiB, and a **WDDM paging collapse at batch 32 is on record** (batch 16 was locked
because of it). A second training job risks OOM, silent slowdown, or an unattributable failure inside a run
that must stay auditable. Sequence it after the confirmation, or accept that both jobs become untrustworthy.

### 0.46 MODULE 1 (weapon detection) — reopening the parked CCTV domain gap was raised; PARKED, decision pending, 2026-11-05

The user asked whether the leftover Module 1 work — "95 % done, only the domain gap left, a Kaggle
fine-tune was planned" — should now be run **in parallel** with CONF-F234-v1 jobs 5–9.

**What the record actually says (master §9 and §10, §0 status rows):**

| item | state |
|---|---|
| Module 1 weapon detection, **static domain** | **DONE** — dataset `weapon-detection-smvsm` v7 (Roboflow, CC BY 4.0), 35,555 images / 39,509 boxes → dedup 35,543, grouped 70/15/15; **mAP50 0.9085, mAP50-95 0.5955**, ECE 0.1211 → ~0.019 |
| Module 1 **CCTV adaptation** | **PARKED — Phase 5, "do not start"** (explicit status row) |
| Attempts so far | **4, all failed**, recorded as *"do not retry as-is"* |

The four failures are not a data problem, they are an adaptation-regime problem: run-1 invalid (`frames/`
directory broke ultralytics `images/`→`labels/` resolution); V1 scene-overfit (CCTV-TRAIN R 0.623 /
CCTV-VAL R 0.000); V2a frozen backbone cannot adapt (val 0.000 throughout); V3 under-trained (patience
trap, best = ep 1); **V3b memorised** (TRAIN R 0.928 / VAL R 0.000 / static-spot 0.828–0.931) and was
parked; SAHI 2×2 tiled probe on UCF Shooting **failed**; static-model CCTV transfer 0 @ 0.7, and one
apparently-correct detection on video 043 was **overturned** (giant box on a car).

**Three reasons not to start it in parallel:**

1. **GPU contention, with a known trap.** The lab is a single RTX 4080 (15.99 GiB). A2/A4 confirmation
   runs already take **5.42 / 6.98 GiB** and ~138 s/epoch; Module 1 already produced a **WDDM paging
   collapse** at batch 32, which is why batch 16 is locked. Running YOLO training beside a confirmation
   run risks OOM, silent slowdowns, and — worse — an unattributable failure in a run that is supposed to
   be auditable.
2. **It is formally PARKED**, with "4 failed attempts, do not retry as-is". Starting a 5th attempt without
   a new hypothesis would be repeating a documented dead end.
3. **The dataset question is now blocked by the supervisor ruling.** The planned fine-tune used a
   **Roboflow** dataset and a Kaggle dataset was contemplated; the supervisor forbade Kaggle (2026-11-05).
   Whether **Roboflow** counts as an acceptable source under the same rule is **unresolved and must be
   asked**, because if the rule is "official/primary sources only", the existing Module 1 dataset itself
   would need a disclosure (it does not invalidate the published static numbers, but the thesis must say
   where the data came from).

**User clarification (2026-11-05): what "domain gap" means here.** The user confirmed the remaining
Module 1 item is **CCTV adaptation**, and recalled the standing plan correctly: *take a CCTV dataset
(originally a Kaggle one) and re-train the YOLO model from `best.pt` so it adapts to CCTV footage — i.e.
domain adaptation, not a new detector.*

**That plan is now blocked in exactly one place: the data source.** The supervisor forbade Kaggle
datasets (2026-11-05, §0.44), so the fine-tune cannot use the Kaggle CCTV set as planned. Three routes
remain, cheapest and safest first:

1. **Zero-new-data adaptation on our own CCTV footage.** We already hold real CCTV: UCF-Crime train-fold
   clips, including the **Shooting** class with video-level weak labels. Self-training / pseudo-labelling
   on those adapts the detector with no external download and no source-policy question. The evaluation
   problem is real and must be pre-declared: UCF provides no weapon boxes, so the gain has to be judged on
   a small hand-checked CCTV set or on detection-consistency metrics, never on mAP against absent labels.
2. **A permitted non-Kaggle CCTV source** — needs the supervisor's answer first, because the **existing
   Module 1 dataset is itself Roboflow** (`weapon-detection-smvsm` v7, CC BY 4.0). If the rule is
   "official/primary sources only" rather than "no Kaggle specifically", Module 1's provenance needs an
   explicit thesis disclosure.
3. **Leave it parked** as Phase 5 / future work and defend the static module on its audited numbers
   (mAP50 0.9085, mAP50-95 0.5955, ECE 0.1211 → 0.019).

**No 5th attempt without a new hypothesis.** The documented failures (V1 scene-overfit, V2a frozen
backbone cannot adapt, V3 under-trained / patience trap, V3b memorisation, plus the failed SAHI probe) all
varied data volume, augmentation or freezing — none changed the adaptation mechanism. Also do not start it
while jobs 5–9 hold the only GPU (5.42–6.98 GiB, WDDM paging collapse already on record at batch 32).

**Recommended position (not yet agreed):** leave CCTV adaptation as **future work / Phase 5**, defend the
static module on its audited numbers, and if it is to be reopened, first write a one-page protocol with a
**new** hypothesis (the previous four all tested data/regularisation changes, not the adaptation
mechanism) and get the source-policy answer in writing. Free, CPU-only work that can genuinely run in
parallel right now: the ShanghaiTech downloads, and drafting that protocol.

### 0.45 Chat handoff rebuild and workspace pruning, 2026-11-05

The user moved to a new chat because the old one had grown too long. Actions taken:

1. **`HANDOFF_NEW_CHAT.md` rebuilt from scratch** (16509 B, SHA `0eb5d2c040a3ea2319954fedab82d05f756a0376fdcd21de161acc27a2f9641e`) — the previous file had accumulated a
   long chain of "Earlier record:" paragraphs that made a fresh chat read stale state first. The new file
   leads with a **tiered attach list** (Tier 1 = the five files needed to finish the confirmation), then
   a one-screen state, the locked constants and fold pins, the A3/A2/A4 tables, the two known defects
   (T37 line-798 display bug; T38-v1's fold-blind duplicate gate fixed in v2), the standing rules
   including the supervisor's Kaggle ruling, the lab disk state, the remaining plan and cost, the external
   data status, the open decisions, and a file map.
2. **`reports/module2_remaining_work_status.md` rewritten** — the old copy described 8 remaining runs; the
   true count is now **5 runs, 3 audits-worth of cells, T39, recipe lock, one test scoring**. It now also
   carries the A3/A2/A4 table and the A2 arithmetic.
3. **No evidence deleted.** The workspace is only ~2.8 MB; the size problem was chat context, not disk.
   Every user-pasted log stays in `reports/`, and every verifier and mock suite stays in
   `thesis_context/local_verification/` so any recorded number can be re-derived in a new chat.

**State at handoff, unchanged by this edit:** A3 closed and audited NOT CONFIRMED; A2 1/3 with
+0.080473 unaudited; jobs 5–9 pending; official test sealed; no number used before its audit.

### 0.44 ShanghaiTech Campus: download approved as a parallel, manual, pin-on-arrival task, 2026-11-05

User asked whether to download ShanghaiTech Campus too. **Yes — but it is not a one-command job like
UCF-Crime, and it must not be confused with the confirmation work.**

Verified from the official page (`https://svip-lab.github.io/dataset/campus_dataset.html`): ShanghaiTech
Campus has **13 scenes, 130 abnormal events, >270,000 training frames**, with **pixel-level ground-truth
masks**; download links are **Google Drive and OneDrive**, i.e. **manual, no scriptable URL and no
published hash**. (Confirmed again: no direct HTTP source, unlike the HuggingFace UCF mirrors.)

Three consequences that shape the plan:

1. **No upstream hash exists**, so there is nothing to pre-pin. Honest procedure: record size + SHA-256
   the moment each archive lands and treat that record as the pin. New pure-stdlib tool
   `thesis_context/pin_external_archive.py` = **EXT-PIN-v1** (4207 B, SHA `e68e4a1233fa50741a2bb51e2a06a47f48f47373521344f055463d4f26a2fb4c`) does exactly that
   (`--dir ... ` to pin, `--dir ... --verify` to detect drift; tested locally: pin, clean verify, and
   drift detection all behave).
2. **The distribution is frames, not videos.** Our whole pipeline is video -> clip -> 16-frame grid16
   `.npy`. Ingesting ShanghaiTech therefore needs a **new preprocessing path** (frame folder -> 16-frame
   clip -> same 224x224 cache contract). That is a protocol-level decision belonging to
   **PREDEF-HIER-v1 / CAMP-UCF-v1**, and it is **not** something to improvise mid-confirmation.
3. **The anomalies live in `test.zip`.** `training.zip` is the 330 normal training videos (as frames);
   the 130 abnormal events are only in the test archive. So "generic abnormal class from ShanghaiTech"
   necessarily consumes ShanghaiTech's **own test split as training data**. That is permissible only
   because the scope already forbids any ShanghaiTech benchmark AUC claim; it must be declared plainly
   in the thesis, and our own **UCF official test stays sealed** regardless.

**Decision:** download both archives now in parallel (network-only, 517 GiB free), store under
`data\shanghaitech_v1\raw\`, pin them with EXT-PIN-v1, and **do not integrate anything yet**. The 800
UCF training-normal videos (§0.41c) already staged are the first external addition; ShanghaiTech is the
second and larger decision, taken under PREDEF-HIER-v1.

**Verified download links (2026-11-05).** The official page's "Download(Google Drive)" anchor is
**empty in the HTML** (`<a href=" ">`), i.e. dead; the only live official link is OneDrive
`https://1drv.ms/u/s!AjjUqiJZsj8whLt-1ABerTT-9eH9Ag?e=eJbY6Y`, which returns **HTTP 200** with a normal
browser user-agent (a bare `curl` UA gets 403, so open it in a browser). No HuggingFace mirror carries
the actual anomaly-detection Campus data (`KGolden/shanghaitechVAD` holds only a README,
`123zdm/ShanghaiTech` is the crowd-counting dataset, not this one). Practical verified alternative:
Kaggle mirrors, both MIT-labelled and API-visible without auth —
`nikanvasei/shanghaitech-campus-dataset` (**11,686,344,365 B = 10.88 GiB**, train part) and
`nikanvasei/shanghaitech-campus-dataset-test` (**9,337,789,915 B = 8.70 GiB**, test part), updated
2025-10-07. Either route ends with `pin_external_archive.py` recording size + SHA-256 on arrival, since
neither publishes a hash.

**SUPERVISOR RULING (2026-11-05): Kaggle is forbidden.** The user reported that their supervisor (ma'am)
does not allow using Kaggle datasets. **Standing constraint from now on: only the official distribution
page is acceptable for external data** — `https://svip-lab.github.io/dataset/campus_dataset.html` for
ShanghaiTech. The Kaggle mirrors identified above (`nikanvasei/...`, 10.88 + 8.70 GiB) are therefore
**NOT** to be used; they stay recorded only as a rejected option. Since the official page's Google Drive
anchor is empty, the **OneDrive link is the sole usable official route**:
`https://1drv.ms/u/s!AjjUqiJZsj8whLt-1ABerTT-9eH9Ag?e=eJbY6Y` (verified 200 with a browser user agent; the
share page is a JS app, 419 KB, so archive names appear only in the browser).

**Consequence flagged honestly, not yet resolved:** the 800 UCF-Crime training-NORMAL videos staged in
§0.41c came from a **third-party HuggingFace mirror** (`jinmang2/ucf_crime`), not from the official CRCV
download. Their SHA-256 pins are the mirror's own LFS OIDs, so identity is internally consistent but
**not** an official CRCV checksum. If the supervisor's rule is "official sources only" rather than
"no Kaggle specifically", those 800 videos need either an official re-download or an explicit thesis
disclosure. **No finished result depends on them** — they were staged for CAMP-UCF-v1/PREDEF-HIER-v1,
which has not run, so nothing already reported becomes invalid. Awaiting the user's clarification; the
question is recorded in the handoff.

**Official release identified (screenshot, 2026-11-05).** The OneDrive share opens
`OpenSources/ano_pred_cvpr_2018/ShanghaiTechCampus/splits/` and contains **`readme.txt` plus seven split
parts**: `shanghaitech.tar.gz.aa .ab .ac .ad .ae .af .ag` (all dated 2022-04-19). This is the CVPR-2018
Future-Frame-Prediction distribution the official page cites — **not** the Kaggle mirror, so it satisfies
the supervisor's rule. **The parts are not usable individually**: they must be concatenated in order
into one `.tar.gz` before extraction, and no SHA is published anywhere.

Tool: `thesis_context/assemble_external_parts.py` = **EXT-JOIN-v1** (9287 B, SHA `077c527b39a4d0b0ef49c956538d8ae9c680dc7df6a9678404aaadd0de360a66`) — pure stdlib —
which (1) finds the parts and **refuses a non-contiguous sequence or a gap**, (2) joins them in order
into `shanghaitech.tar.gz` (resumable: a correct-size output is skipped, a wrong-size one is refused, the
output is byte-identical to the concatenation), (3) writes `external_archive_pins.json` holding every
part's bytes + SHA-256 **and** the joined archive's bytes + SHA-256 (the provenance record, since nothing
is published upstream), `--verify` re-checks for drift, and (4) `--extract` unpacks with **path-traversal
guards** (`..` and absolute members rejected and reported). Mock suite
`local_verification/parts_join_mock_test.py` **19/19 PASS** (join byte-identical, pin contents, verify
clean/drift, idempotent re-run, wrong-size refusal, gap detection, missing-folder refusal, safe extract
with a traversal member rejected).

Procedure handed to the user: download all eight files into
`data\shanghaitech_v1\raw\`, read `readme.txt`, then
`python .\assemble_external_parts.py --dir data\shanghaitech_v1\raw --extract`. Integration still
deferred to PREDEF-HIER-v1.
**OneDrive folder zip diagnosed (2026-11-05).** The user's download landed as a single auto-named
archive, `OneDrive_1_11-5-2026.zip` (**3,614,380,288 B ≈ 3.37 GiB**), in
`data\shanghaitech_v1\raw\`, and Windows reported it as **invalid**. Most likely that is not a bad
file but the expected consequence of a folder download: it contains the split parts (`.aa`…`.ag`),
which no archiver can open individually. To separate a truncated download from a healthy one, new tool
`thesis_context/inspect_external_zip.py` = **EXT-ZIP-v1** (8308 B, SHA `96c06d5926a4b778846db60207f1a83dfbfa31852911bea95d25690c05ee6372`) exists: it checks the zip
signature **and the presence of the end-of-central-directory record** (absent ⇒ truncated download,
unrecoverable), detects an HTML/JSON error page saved instead of a zip, lists the entries and their
compression, `--test` CRCs every member, and `--extract` unpacks with traversal guards then tells the
user to chain into `assemble_external_parts.py` when the output is split parts. Mock suite
`local_verification/ext_zip_mock_test.py` **21/21 PASS** (valid zip, zip-of-7-parts, CRC pass, truncated
⇒ exit 3, HTML page ⇒ exit 3, safe extract + hand-off message, traversal member rejected, missing file
⇒ exit 2). **Integration still deferred** to PREDEF-HIER-v1; the confirmation is unaffected.
**OneDrive folder zip was TRUNCATED — diagnosis confirmed, 2026-11-05.** `EXT-ZIP-v1` on
`data\shanghaitech_v1\raw\OneDrive_1_11-5-2026.zip` (3,614,380,288 B) reported `starts as a zip : yes`
but **`has end record : NO`** ⇒ `TRUNCATED ZIP`, central directory missing. **A partial archive cannot be
repaired**; the file must be re-downloaded. Root cause is structural: pulling a >3 GiB OneDrive *folder*
as one zip routinely aborts mid-transfer.

**Revised instruction: download the parts individually**, not the folder. Each part is far smaller, and a
failure costs one part instead of the whole 3.4 GiB. To make that safe, `EXT-JOIN-v1` was extended:

* **part-size consistency report** — a fixed-chunk split yields equal-sized parts except the last; a
  *middle* part shorter than its siblings is flagged as a probable truncated download.
* **`--check`** — streams every member of the joined archive and validates the **gzip CRC at EOF**, so a
  truncated part cannot pass silently; it reads the data but writes nothing.

Mock suite re-run **26/26 PASS** (was 19/19): adds `--check` on an intact archive, a short *last* part
accepted as a normal final chunk, a short *middle* part warned, and a corrupt join failing `--check`
with exit 1 rather than passing. Tool is now 12206 B, SHA `94c907932fcc41c314caf1e1ec8c90f6f8186ac99df42d8251f32af36af9ac0b`.

### 0.43 Workflow change at the user's request: T40-RUNNER-v1 runs the remaining jobs back-to-back, 2026-11-05

The user asked to stop pasting the trainer into a fresh cell for every job ("bar bar alada alada cell e
run dea ta pera lagtese"), and separately asked whether jobs 5–9 can be made faster.

**Training speed: no.** Every knob that would shorten a run — epochs, batch 4, bf16 autocast, 952
steps/epoch, the fixed 56-video validation set, patience 10 — is part of the locked protocol.
Touching any of it breaks T38's gates and the pre-declaration. A2 is simply the expensive arm (no
freeze: 5.42 GiB, ~138 s/epoch vs ~90 s for A3).

**Workflow speed: yes, without changing the science.** New `thesis_context/run_remaining_jobs.py` =
**T40-RUNNER-v1** (6990 B, SHA `a4dc5263b1666a57c96fb86f0244ce02627080e51d910932d5eac7085539c710`), a driver cell that executes the **locked trainer file** as a
separate process once per pending job, in the locked queue order, until the queue is empty:

* refuses to run unless the trainer file is exactly **46,587 B / SHA `f1d9b0e4…`** (locked build);
* skips any job whose `runs/<dir>` already exists, so it is resumable and can never overwrite a run;
* **stops at the first non-zero exit** and prints that job's log tail — a failure is diagnosed, never
  batched past, which preserves the reason the one-cell-at-a-time rule existed;
* writes one log per job to `reports/conf_driver/` — deliberately **outside** `runs/`, so the T38
  audit's queue scan cannot see anything new;
* streams every job's console output live, so the epoch rows are still visible as they happen;
* touches no hyper-parameter, no run artefact, no manifest, no cache, and no test data.

This relaxes the user's own "one cell at a time" instruction **at the user's explicit request**; every
scientific gate that instruction protected is still enforced by the trainer's own preflight, by the
stop-on-failure rule, and by T38. Mock suite `local_verification/runner_mock_test.py` **20/20 PASS**
(refuses a missing tampered trainer, runs all nine in order, resume skips six and launches three,
all-done no-op, stops at a simulated exit-7 job without launching job 6, keeps the failed log, logs
outside `runs/`).

### 0.42 CONF-F234-v1 job 4/9 COMPLETE — A2 wins fold 2 by +0.080473 (largest delta so far), 2026-11-05

**Trained, locally verified 37/37, NOT yet audited.** Cell 45 ran T37-v1 for **job 4/9 = A2 on
fold 2** (backbone lr 3e-5). Log `reports/t37_v1_job4_complete_output.txt` (**5911 B**, SHA-256 `c5394bbea86fab46750e56cd635aa1bc5ff714ea33ca44d669e1810300387aad`);
verifier log `verify_t37_job4_complete.log` (**3558 B**, SHA `fc1701cd2649d066200050f3ddb4957110debeac5ab67bb100866c2d7648b0ac`). The verifier was extended to cover A2 and A4 preflight
signatures (no freeze, all 27,861,236 parameters trainable, `backbone_lr 3e-05`, `label_smoothing
0.00`), so it now serves all nine jobs from one script.

| Quantity | Value |
|---|---|
| Run | `runs/fold2_conf_v1_a2` — A2 backbone lr 3e-5, fold 2, job 4/9 |
| Best epoch | **12** of 22 (early stop) |
| Val video macro-F1 | **0.434640** |
| Val video accuracy | **0.4286 (24/56)** — best-epoch row |
| Audited D2 fold-2 baseline | 0.354167 (20/56) |
| **Δ macro-F1** | **+0.080473 → WIN (largest so far)** |
| **Δ correct videos** | **+4** |
| Epoch val F1 | min 0.1940, max 0.4346, mean 0.3000, SD 0.0521 |
| Last-5 val F1 | mean 0.2794, SD 0.0236 |
| Duplicate draws | 408–433, mean 420.8 (98 short pools, matches the T38-v2 derived expectation 420.780) |
| Wall time | 3184.4 s = **53.1 min** (22 epochs, ~138 s/epoch) |

Fold-2 pins matched exactly. The display defect reproduced a **fourth** time: the verdict prints
`(17/56)`, which is epoch 22; best epoch 12 is **24/56**, so the true video delta is **+4**, not −3.

#### Cost note

A2 is the **expensive** arm: no freeze means the whole backbone is trainable, so VRAM rose to
**5.42 / 6.98 GiB** and epochs cost ~138 s versus ~90 s for A3 — 53 min for 22 epochs, and the
remaining A2 folds could run to the 50-epoch cap. Budget accordingly: A2 folds 3–4 plus A4 folds 2–4
(jobs 5–9) are the bulk of the remaining lab time, plausibly 3–5 h.

#### Provisional scoreboard

| Arm | fold 2 | fold 3 | fold 4 | mean Δ so far | wins | status |
|---|---|---|---|---|---|---|
| **A3** | +0.057114 ✓ | −0.067352 ✗ | +0.033130 ✓ | **+0.007631** | 2/3 | **AUDITED — NOT CONFIRMED** |
| **A2** | **+0.080473 ✓** | pending | pending | +0.080473 (1 fold) | 1/1 | 2 folds to go |
| A4 | pending | pending | pending | — | — | not started |

**Arithmetic, not a gate:** with +0.080473 banked, A2's remaining two folds only need to sum to
**≥ −0.020473** for the mean to clear +0.020, **plus at least one more win** for the 2-of-3 condition.
That is a materially easier bar than A3 faced, and it follows from the unchanged locked rule.
Nothing is decided: a single fold decides nothing, and the number is unaudited.

`reports/conf_f234_v1_arm_summary.txt` (1637 B, SHA `225c5e5bd8383434b9e3698be5575ef448fffba60e155846315d96e3fe87d55b`) now covers both arms and prints
`NOT YET DECIDABLE` for A2 rather than guessing.

#### Next action

**Job 5/9 = A2 on fold 3** — paste the unchanged T37-v1
(`thesis_context/train_cell39_conf_trainer.py`, 46,587 B, SHA `f1d9b0e498b1b81219e47951f786b689a0d22471887706de78e636fac07df905`) into **Cell 46**. Preflight must show
**5,987 candidates / 91 short pools / 409 val clips / `a3143a42a18ae038`**, `A2`, `bb_lr=3e-05`.
Then job 6 (A2 fold 4), then **T38-v2 (Cell 48) closes A2**, then A4 folds 2–4, T38-v2, T39.
**Official test remains sealed.**

---

### 0.41 T38-v2 reproduces all three A3 runs (192/192) — ARM A3 FORMALLY NOT CONFIRMED, 2026-11-05

Cell 44 = T38-v2 audited the three A3 runs in one stateless read-only pass and **all three passed
64/64** — **192 gates, 0 failures**. Output saved verbatim as
`reports/t38_v2_jobs123_audit_output.txt` (**35403 B**, SHA-256 `1d771fef25e4a24a7667515a3b13cef240b3401f49986d6e849d1655d0f94747`), independently re-derived
**41/41** by `local_verification/verify_t38_v2_jobs123.py` (log `verify_t38_v2_jobs123.log`, **3790 B**, SHA `f0689f7225e1568e382c67e00dd72760686ee8d2903167c0347bfcfafeb1d0ed`).

#### The gate now derives its own expectation, per fold

| fold | short pools | pool-size histogram | derived expectation | observed | worst deviation | verdict |
|---|---|---|---|---|---|---|
| 2 | 98 | `{1:7, 2:7, 3:19, 4:13, 5:14, 6:17, 7:21}` | **420.780** | 408–433 | 12.8 | 64/64 PASS |
| 3 | 91 | `{1:8, 2:5, 3:19, 4:9, 5:11, 6:15, 7:24}` | **388.974** | 377–399 | 12.0 | 64/64 PASS |
| 4 | 91 | `{1:6, 2:6, 3:16, 4:9, 5:11, 6:17, 7:26}` | **378.500** | 362–390 | 16.5 | 64/64 PASS |

The derivation is now exact rather than approximate: the verifier **recomputes each expectation from
the printed histogram** and matches to <5e-4 (420.780 / 388.974 / 378.500), and each derived
candidate/short-pool count matches its locked pin (5,930/98, 5,987/91, 5,959/91). The earlier
scaled approximation (±416.9 / 387.1 / 387.1) is superseded by these exact values.

**Proof the fix is surgical:** 469 of the 493 log lines are byte-identical to the saved T38-v1 log; the
only lines that changed are the build stamp, the corrected duplicate-draw gate plus its three new
derivation lines, the roll-up rows and the final verdict. Everything in sections (A)–(C) and (E)–(H)
— checkpoint identity, epoch/early-stop audit, fixed validation set identity, optimizer identity, the
bitwise Kinetics freeze check, and the GPU re-forward — reproduced identically.

#### ARM A3: FORMAL RESULT — NOT CONFIRMED

`reports/conf_f234_v1_a3_arm_summary.txt` (1244 B, SHA `fd76bb492a12e952082bd623fe6008f2432d1417ae49d39c9f57a40d6275383c`):

| fold | A3 macro-F1 | D2 baseline | Δ | accuracy | best epoch | audit |
|---|---|---|---|---|---|---|
| 2 | 0.411281 | 0.354167 | **+0.057114** ✓ | 24/56 | 3/13 | T38-v2 64/64 |
| 3 | 0.275680 | 0.343032 | **−0.067352** ✗ | 16/56 | 11/21 | T38-v2 64/64 |
| 4 | 0.280017 | 0.246887 | **+0.033130** ✓ | 17/56 | 24/34 | T38-v2 64/64 |
| | | **mean** | **+0.007631** | | | **192/192** |

**Wins 2 of 3 (satisfied). Mean Δ +0.007631 < +0.020 (fails by 0.012369). ⇒ A3 IS NOT CONFIRMED.**
**The D2 baseline remains the thesis recipe.** The protocol is executed exactly as locked; there is no
retuning, no extra run, no fold re-run, and no threshold change. This is now an **audited** conclusion,
not a provisional one.

Thesis wording: A3's three deltas (−, +, +) with a mean inside the per-epoch noise band mean the
effect is **inconclusive**, and A3 must not be described as an improvement. The confirmation did its
job: it prevented promoting a recipe on a +0.008 mean that would have looked like a win under a
wins-only rule.

#### Next action

**Job 4/9 = A2 on fold 2** (backbone lr 3e-5) — paste the **unchanged** T37-v1
(`thesis_context/train_cell39_conf_trainer.py`, 46,587 B, SHA `f1d9b0e498b1b81219e47951f786b689a0d22471887706de78e636fac07df905`) into **Cell 45**. Preflight must show
**5,930 candidates / 98 short pools / 414 val clips / `f1f83fb6aa8d301b`** and `A2` with `bb_lr=3e-5`,
171 trainable backbone tensors. Then jobs 5–6 (A2 folds 3–4), then **T38-v2 (Cell 48) closes A2**,
then jobs 7–9 (A4), then **T38-v2 closes A4**, then T39 summary. **Official test remains sealed.**

---

### 0.40 T38-v1 audit of all three A3 runs: 2 of 3 FAILED one gate — the GATE was wrong, fixed as T38-v2, 2026-11-05

T38-v1 (Cell 43) audited all three A3 runs in one stateless execution. Output saved verbatim as
`reports/t38_v1_jobs123_audit_output.txt` (**34173 B**, SHA-256 `bfff9b275564aa204e4e206730bf979565f4e2037b0b8d3fe107864a9c1d72d5`); verified **24/24** by
`thesis_context/local_verification/verify_t38_jobs123_audit.py` (log `verify_t38_jobs123_audit.log`, **3142 B**, SHA `3e54101d576d1230d36aa59a422e1065b35ed0d2df71d82c0e8a7869bd0a7a78`).

#### What happened

| run | gates | verdict |
|---|---|---|
| A3 fold 2 | **62/62** | AUDIT PASSED |
| A3 fold 3 | **61/62** | FAILED — `duplicate draws near analytic expectation | observed 377-399 | expected 421.1` |
| A3 fold 4 | **61/62** | FAILED — `duplicate draws near analytic expectation | observed 362-390 | expected 421.1` |

**Every reproduction gate passed in all three runs**: macro-F1 recomputed exactly
(0.411281 / 0.275680 / 0.280017), confusion matrix `14 x 14 exact`, per-video probabilities
`max |diff| 0.000e+00`, hard-label clip loss and video loss reproduced, checkpoint SHA/bytes matched,
optimizer/scheduler step counts matched best epoch, 62/62 frozen tensors bitwise == Kinetics.
`files written: 0 | test clips tensorized: 0`. **The numbers themselves reproduce perfectly.**

#### Diagnosis — a fold-blind constant in the audit, not a data defect

T38-v1 carried one hardcoded short-pool size histogram,
`hist = {1:7, 2:7, 3:21, 4:9, 5:14, 6:13, 7:28}` = **99 pools**, giving an expected duplicate-draw
count of **421.107** for every fold. But the number of duplicate draws is a *consequence* of the
short-pool count: a pool of size n<8 drawn 8 times with replacement yields
`8 - n(1-(1-1/n)^8)` duplicates — 7.000 for n=1 down to 3.040 for n=7. The real short-pool counts are
**98 / 91 / 91** for folds **2 / 3 / 4**, so folds 3 and 4 *must* produce fewer duplicates:

| fold | short pools | fold-specific expectation | observed | worst dev vs 421.1 | worst dev vs fold-specific |
|---|---|---|---|---|---|
| 2 | 98 | 416.9 | 408–433 | 13.1 ✓ | 13.1 ✓ |
| 3 | 91 | 387.1 | 377–399 | **44.1 ✗** | **11.9 ✓** |
| 4 | 91 | 387.1 | 362–390 | **59.1 ✗** | **25.1 ✓** |

Fold 2 passed only because its pool count happens to be close to the constant. The constant was never
even fold-2-exact: it has **99** pools while the fold-2 pin is **98**. Using the fold-specific
expectation, all three runs sit comfortably inside the unchanged ±40 band.

**Conclusion: the sampled draw counts are consistent with the D2 sampler in every fold. The failure
was an authoring bug in the audit tool. Nothing about the runs, the caches, the splits or the test
seal is in question.** The failed T38-v1 audit is kept in the record and is not deleted.

#### Fix — T38-v2, exactly one behaviour changed

`thesis_context/train_cell44_conf_audit_v2.py` (**50565 B / 941 lines, SHA `49d20153f10177d7d86fc662e7ceec2aea20c99ac063b558dfa4e112c1df94e4`**), derived from the
executed T38-v1 (`47754 B`, SHA `fcb48de972bbf37b2e31fb6f7d66a72e9b32fa42c60a8f9457edcbb02999f19d`) by `local_verification/derive_t38_v2.py`. Changes:

1. `CELL_BUILD` -> `T38-v2` (the audited **runs** are still required to be `T37-v1`; that gate is untouched).
2. The hardcoded histogram is replaced by `fold_pool_size_histogram()`, which counts this fold's
   **train** pools straight from the frozen grid16 manifest metadata (still pinned `788d9e13…`),
   skipping `role_f` = `test` rows, tensorizing nothing.
3. Two new gates pin the derivation itself against the locked fold pins
   (`5930 / 5987 / 5959` candidates, `98 / 91 / 91` short pools) — so a wrong derivation fails loudly
   instead of quietly producing a permissive expectation.
4. `DUP_TOL = 40` — **the tolerance is unchanged**, no threshold was relaxed, no other gate edited.

Proof it is a one-behaviour change: `t38_v2_static_checks.py` **17/17** — only `CELL_BUILD` and
`DUP_TOL` differ among 47 module constants, all tolerances (1e-5 / 1e-4 / 1e-3 / 40), protocol,
ablation and Kinetics pins identical, promotion margin still +0.020, no gate label removed, exactly
two gates added, every `open()` read-only, gate sites 67 -> 69
(**A3 64, A2 64, A4 65**). `t38_v2_unit_tests.py` **16/16** — synthetic manifests prove per-fold pool
histograms exclude test pools and match the trainer's candidate counts; the expectation formula
reproduces 421.107 for the old constant and gives 387.1 for a 91-pool fold; **negative controls still
fail** (600 duplicates fails, 0 duplicates fails, and the old constant still fails fold 3).

#### Status of the numbers — unchanged policy

**Nothing is accepted yet.** A3's three values (`+0.057115 ✓`, `−0.067352 ✗`, `+0.033130 ✓`, mean
`+0.007631`, wins 2/3 ⇒ not confirmed) remain **provisional** until T38-v2 reproduces all three runs.
The no-number-before-audit rule is intact.

#### Next action

**Cell 44 = T38-v2** — paste `thesis_context/train_cell44_conf_audit_v2.py` (50,565 B, SHA `49d20153f10177d7d86fc662e7ceec2aea20c99ac063b558dfa4e112c1df94e4`) into one
new cell and run only that cell. Expect **64/64 for each of the three A3 runs** and a derived
expectation near **387** for folds 3 and 4. **Then Cell 45 = job 4/9, A2 on fold 2**, with the
unchanged T37-v1 (46,587 B, SHA `f1d9b0e498b1b81219e47951f786b689a0d22471887706de78e636fac07df905`). **Official test remains sealed.**

---

### 0.39 CONF-F234-v1 job 3/9 COMPLETE — arm A3 is CLOSED and does NOT confirm, 2026-11-05

**All three A3 folds are trained. Numbers are locally verified 35/35 but NOT yet audited by T38, so
the arm is provisionally, not finally, closed.** Log `reports/t37_v1_job3_complete_output.txt`
(**7523 B**, SHA-256 `9c3c8ae24fab19df8785325d2817af5dc00570fae6f6d3bebeac493c979da86a`); verifier log `verify_t37_job3_complete.log` (**3979 B**, SHA `98fbf781c6645b93e0f5fba0ab9e76c25ef842707669c7e1496bb220093fedda`).

#### Job 3/9 = A3 on fold 4 — provisional WIN

| Quantity | Value |
|---|---|
| Run | `runs/fold4_conf_v1_a3` |
| Best epoch | **24** of 34 (early stop) |
| Val video macro-F1 | **0.280017** |
| Val video accuracy | **0.3036 (17/56)** — best-epoch row |
| Audited D2 fold-4 baseline | 0.246887 (14/56) |
| **Δ macro-F1** | **+0.033130 → WIN** |
| **Δ correct videos** | **+3** |
| Epoch val F1 | min 0.1019, max 0.2800, mean 0.1905, SD 0.0448 |
| Wall time | 3150.4 s = **52.5 min** (34 epochs, ~92 s/epoch) |

Pins matched exactly (5,959 candidates / 91 short pools / 427 val clips / `e2080699d3aaec54`). The
display defect reproduced a third time: verdict `(16/56)` is epoch 34; best epoch 24 is **17/56**.
Note the run only converged late — the best epoch is 24, with epoch 32 (0.2792, 18/56) a near-tie, so
fold 4 is also selection-noisy.

#### Arm A3 final arithmetic — **NOT CONFIRMED**

`reports/conf_f234_v1_a3_arm_summary.txt` (1128 B, SHA `3497b5d704ada9cbfa8ccc35bac636fb913a4a731e1d04d8581f3f4312a102f0`), generated by
`thesis_context/local_verification/conf_arm_summary.py` (3524 B, SHA `8985b2ab4812d5cdb4fbb96da81a5d8c8d105e751cbf34379b7691fb327986f6`):

| fold | A3 macro-F1 | D2 baseline | Δ | accuracy | best ep |
|---|---|---|---|---|---|
| 2 | 0.411281 | 0.354167 | **+0.057114** ✓ | 24/56 | 3/13 |
| 3 | 0.275680 | 0.343032 | **−0.067352** ✗ | 16/56 | 11/21 |
| 4 | 0.280017 | 0.246887 | **+0.033130** ✓ | 17/56 | 24/34 |
| **mean** | | | **+0.007631** | | |

**Sum Δ = +0.022893, mean Δ = +0.007631, wins = 2 of 3.**
The locked rule needs **both** mean Δ ≥ +0.020 **and** ≥2 of 3 wins. The wins condition is
**satisfied (2/3)**, the effect-size condition is **not** (short by **0.012369**). Therefore:

> **A3 does not confirm. The D2 baseline remains the thesis recipe.**

This is the pre-declared outcome, not a failure of the experiment. It is also the scientifically
interesting case: the direction is consistently positive in two folds, but the mean effect is smaller
than the threshold fixed in advance. **The threshold is not lowered, no fold is re-run, and no new arm
is added.** Had the rule been only "wins ≥2/3", A3 would have been promoted on a +0.008 effect that is
well inside fold noise (per-epoch val F1 SD 0.041–0.056); the effect-size floor is precisely what
protects against that.

#### Honest limitation for the thesis

With 56 validation videos per fold (4 per class) and checkpoint selection on the same validation
split, per-fold macro-F1 has a large standard error. A3's three deltas (+, −, +) are consistent with
"no reliable effect" rather than with "a small reliable gain", and also with "a small gain masked by
noise". The thesis must state the estimate as **inconclusive**, giving the mean and the range, and must
not describe A3 as an improvement.

#### Next action

**Run T38-v1 (Cell 43) now** — `thesis_context/train_cell40_conf_audit.py`
(47,754 B, SHA `fcb48de972bbf37b2e31fb6f7d66a72e9b32fa42c60a8f9457edcbb02999f19d`, **unchanged, reuse byte-identical**). It is read-only, audits **every** CONF run with a
complete `run_summary.json` (so all three A3 folds in one execution), refuses incomplete dirs, and
writes nothing. It closes arm A3 authoritatively. Then job 4/9 = A2 fold 2 using the unchanged T37-v1
(46,587 B, SHA `f1d9b0e498b1b81219e47951f786b689a0d22471887706de78e636fac07df905`). **Official test remains sealed.**

---

### 0.38 CONF-F234-v1 job 2/9 COMPLETE — A3 LOSES on fold 3; A3 now needs a large fold-4 win, 2026-11-05

**Training complete, number NOT yet audited.** The user ran T37-v1 in a new cell (Cell 41) for
**job 2/9 = A3 on fold 3**. Output saved verbatim as `reports/t37_v1_job2_complete_output.txt`
(**5842 B**, SHA-256 `987fcae13216118a0681934f80bc1aaa910fd5f25c487d3e7b460895995677e9`).

#### Local verification: 35/35 PASS

Generalised verifier `thesis_context/local_verification/verify_t37_job_complete.py` (8725 B, SHA `ec222c42814f4f10f887990ce45233c33a2488b37ec6539a5768f0ffd3ef85d5`),
log `.../verify_t37_job2_complete.log` (3941 B, SHA `b64b46735fd3c9c74db1be8f2091f28d40e70ae014477eed755a20731331d7bd`). Usage:
`python .../verify_t37_job_complete.py <log> <job_index>`; it looks up the locked fold pins itself.
Verified: job 1 shown `DONE (preserved)`; all fold-3 pins (5,987 candidates / 91 short pools /
409 val clips / fingerprint `a3143a42a18ae038`); 21 contiguous epoch rows; best epoch **11** is the
argmax; `BEST` flags at 1, 2, 10, 11; the full no-improvement sequence
`[0,0,1,2,3,4,5,6,7,0,0,1,2,3,4,5,6,7,8,9,10]` reproduced; patience 10 honoured (21 − 11);
every row accuracy = correct/56; wall 1932.8 s ≥ epoch sum 1900.9 s.

#### Provisional result — PENDING T38 AUDIT

| Quantity | Value |
|---|---|
| Run | `runs/fold3_conf_v1_a3` — A3 partial freeze P2, fold 3, job 2/9 |
| Best epoch | **11** of 21 (early stop) |
| Val video macro-F1 | **0.275680** |
| Val video accuracy | **0.2857 (16/56)** — best-epoch row |
| Audited D2 fold-3 baseline | 0.343032 (19/56) |
| **Δ macro-F1** | **−0.067352 → LOSS** |
| **Δ correct videos** | **−3** |
| Epoch val F1 | min 0.1420, max 0.2757, mean 0.2016, SD 0.0408 |
| Last-5 val F1 | mean 0.2025, SD 0.0432 |
| Duplicate draws | 377–399, mean 386.3 (91 short pools; lower than fold 2's 98, as expected) |
| Wall time | 1932.8 s = **32.2 min** |

The **known §0.36 display defect reproduced exactly as predicted**: the verdict line printed
`this run 0.275680 (13/56)`, where 13/56 is the **last** epoch (21). The best epoch 11 row reads
`0.2857 (16/56)`. So the true best-epoch accuracy is **16/56** and the true video delta is **−3**,
not −6. The trainer remains unpatched; T38 will independently recompute this from the checkpoint.

#### Scoreboard and what the locked rule now requires

| Arm | fold 2 | fold 3 | fold 4 | mean Δ so far | wins | Status |
|---|---|---|---|---|---|---|
| **A3** | **+0.057115 ✓** (audited) | **−0.067352 ✗** (provisional) | pending | **−0.005119** | **1 of 2** | not confirmed |
| A2 | pending | pending | pending | — | — | 0/3 |
| A4 | pending | pending | pending | — | — | 0/3 |

**Derived arithmetic, NOT a new gate.** `CONFIRMED` needs mean Δ over folds 2–4 ≥ +0.020, i.e. the
three deltas must sum to ≥ +0.060, **and** ≥2 of 3 folds won. With +0.057115 and −0.067352 banked
(sum −0.010237), A3's remaining fold 4 must deliver **Δ ≥ +0.070237**, i.e. a fold-4 macro-F1 of
**≥ 0.317124** against its audited baseline 0.246887 — **and** it must be a win, because two wins
are required. This is a demanding bar. It is stated only so the outcome is not surprises; **no
threshold, protocol or gate is changed, and no extra run or arm is authorised.**

#### Scientific reading

This is exactly the result `CONF-F234-v1` existed to detect. A3 was selected on fold 1 (+0.034751)
and won fold 2 (+0.057115), but **loses fold 3 by −0.067352**. The fold-1 selection was optimistic,
and the recipe's benefit does not transfer uniformly across splits. Fold 3 is also visibly unstable:
21 epochs, epoch-to-epoch val F1 SD 0.0408, and the selected best (0.2757) sits barely above
non-selected epochs 14 (0.2701) and 17 (0.2722), so checkpoint selection noise is large.

**If no arm confirms, the D2 baseline stays the thesis recipe.** That is a valid, publishable
outcome of a pre-declared confirmation — not a failure, and not a reason to retune.

#### Next action

**Job 3/9 = A3 on fold 4** — paste the unchanged `thesis_context/train_cell39_conf_trainer.py`
(46,587 B, SHA-256 `f1d9b0e498b1b81219e47951f786b689a0d22471887706de78e636fac07df905`) into a **NEW cell** (Cell 42). Then, per the agreed per-arm cadence, run
**T38-v1** (Cell 43) to audit **all three A3 folds at once**, which closes arm A3. After that,
jobs 4–6 (A2), audit, jobs 7–9 (A4), audit, then the T39 summary. **Official test remains sealed.**

#### Operational corrections, 2026-11-05 (duplicate paste + PowerShell invocation)

1. **Duplicate job-2 paste.** The user re-pasted the job 2/9 (A3 fold 3) output. Compared byte-for-byte
   against `reports/t37_v1_job2_complete_output.txt`: **identical**, 5,842 B, SHA-256
   `987fcae13216118a0681934f80bc1aaa910fd5f25c487d3e7b460895995677e9`. **No new result**; the
   scoreboard is unchanged and job 3/9 has not run.
2. **PowerShell invocation failure (not a script defect).** The user's command failed with
   `The module '.venv' could not be loaded ... CommandNotFoundException`. Two separate causes:
   (a) Windows PowerShell does **not** execute a relative path without the `.\` prefix, so
   `.venv\Scripts\python.exe` must be written **`.\.venv\Scripts\python.exe`**;
   (b) the script filename was corrupted by chat markdown auto-linking into
   `download_ucf_training_[normals.py](http://normals.py)`. The real filename is
   **`download_ucf_training_normals.py`** (one token, no brackets). Corrected command issued:
   `cd` to the project root, `dir download_ucf*` to confirm the filename, then `.\.venv\Scripts\python.exe .\download_ucf_training_normals.py --status`. No file was written and no download started,
   so nothing needs cleanup. Lab free-disk space and download progress remain **unreported**.
3. **Follow-up: there is no `.venv` in the project root.** After the `.\\` fix the shell answered
   `The term '.\\.venv\\Scripts\\python.exe' is not recognized`. `dir download_ucf*` did prove the
   script is staged correctly: **13,359 B, 5:50 AM** — same size as the authored copy, so the transfer
   was fine. **The downloader is pure stdlib (AST check: zero non-stdlib imports), so it needs no
   project venv at all** — any Python 3.8+ works, including `python` on PATH or the notebook kernel's
   own `sys.executable` (the notebook may well be on a conda base kernel, which is why no `.venv`
   exists). Do not spend time hunting for a venv; find the interpreter that actually exists.
4. **`--status` RUNS CLEAN ON THE LAB PC (2026-11-05).** `Get-Command python` resolved, so the
   lab's interpreter is on PATH and **no venv is needed** — confirmed empirically. Reported state:
   project root `D:\mou-129\thesis_project\behavior_recognition`, staging dir
   `data\ucf_crime_training_normals_v1`, **0 videos already staged**, both zips **0.00 GiB complete /
   0.00 GiB partial** (nothing to resume, no dead partials to delete), pinned zip total **67.14 GiB**,
   **free disk 517.11 GiB**. The free-space guard (67.14 + 20 ≈ **87.14 GiB**) therefore passes with
   ~430 GiB of headroom, and even keeping both zips plus the extracted videos (~140 GiB) leaves plenty.
   `--status` performed no network access and wrote nothing. **Download authorised and handed to the
   user; it is fully independent of the GPU and must not block job 3/9.**

---

### 0.37 CONF-F234-v1 job 1/9 AUDIT-ACCEPTED (T38 62/62); class collapse is fold-dependent, 2026-11-05

**A3 fold 2 is now an ACCEPTED, audit-verified validation result.** The user ran **T38-v1 as
Cell 40**; it returned **62/62 PASS**, `RUN VERDICT: A3 fold 2 AUDIT PASSED`, and
`VERDICT: T38 CONFIRMATION AUDIT PASSED for all 1 complete run(s)`. Output saved verbatim as
`reports/t38_v1_job1_audit_output.txt` (**12235 B**, SHA-256 `945695a44524676348f871069b65e687125f3a3ce100e9f8ac4f9dce927d1f31`).

#### Independent local re-deration: 29/29 PASS

`thesis_context/local_verification/verify_t38_job1_audit.py` (7398 B, SHA `594a1910fc80c884145cebcc718f31951b85f81ba287e974e2fe18d07060d6f3`), log
`.../verify_t38_job1_audit.log` (3167 B, SHA `06f34c4445749745a28df889bcb47da35e18ae8d2b6a9907ae458f6c366778cb`). The printed 14×14 confusion matrix was parsed and
**every** per-class precision/recall/F1, the macro-F1, the accuracy, the zero-F1 and never-predicted
lists and the baseline delta were recomputed from it — not taken on trust. All **62 printed PASS
labels** were matched against the gate labels extracted by AST from the delivered T38 source.

#### Accepted result

| Quantity | Value |
|---|---|
| Run | `runs/fold2_conf_v1_a3` — A3 partial freeze P2, fold 2, job 1/9 |
| Val video macro-F1 | **0.411281179** (printed 0.411281) |
| Val video accuracy | **0.428571 (24/56)** |
| Best epoch | **3** of 13 (early stop, patience 10) |
| Checkpoint | 336,949,167 B, SHA-256 prefix `25eea054ec4fe194` |
| Audited D2 fold-2 baseline | 0.354167 (20/56) |
| **Δ macro-F1** | **+0.057115** |
| **Δ correct videos** | **+4** |
| Val clip loss / video loss | 3.265975 / 2.897949 (hard-label; smoothed-would-be 3.654021) |
| Zero-F1 classes | **Arrest, Fighting** |
| Never-predicted classes | **Fighting** |
| Audit cost | peak 1.332 GiB allocated / 1.570 GiB reserved; **0 files written** |

Key reproduction evidence: per-video true-class probabilities matched with **max |diff| 0.000e+00**;
the confusion matrix reproduced **exactly**; optimizer/scheduler step count **2856 = 3 × 952**;
**62/62 frozen tensors bitwise identical to Kinetics**; **109/109** trainable backbone tensors moved;
duplicate draws 408–433 against the manifest-derived expectation **421.1**; **1,259 test-role rows
present in the manifest but never opened**.

The §0.36 console display defect is now **resolved in practice**: the trainer's verdict line said
`(16/56)` (last epoch) while the audit independently recomputed **24/56** (best epoch). The audited
number is the one recorded here. The executed trainer remains unpatched.

Two benign INFO items, not findings: raw Python config equality is `False` while JSON-normalized
values are identical (the known tuple/list serialization artefact, same as T16b), and the checkpoint
loads with `weights_only=False` because the payload carries RNG states — its SHA-256 was verified
first.

#### NEW FINDING — the class-collapse pattern is strongly fold-dependent

Comparison artefact `reports/conf_f234_v1_a3_fold1_vs_fold2.txt` (3072 B, SHA `f43325e8aafdeee35c41ee2845eac66b89355713106fda101a8d17d3b3135c27`), generator
`thesis_context/local_verification/conf_a3_fold1_vs_fold2.py` (4725 B, SHA `8c41cdbd44108968f24fbaef641651eb65af6f561e8c817f9b26200b214f3345`). Both inputs are
audit-accepted (fold-1 A3 from T30 57/57, fold-2 A3 from T38 62/62).

| | fold 1 (selection) | fold 2 (confirmation) |
|---|---|---|
| Zero-F1 classes | **5** — Abuse, Assault, Explosion, Shooting, Vandalism | **2** — Arrest, Fighting |
| Shooting | F1 0.000, **never predicted** (n=0) | F1 **0.200**, predicted **6** times |
| Normal_Videos_event | 0.571 | **0.889** |
| Shoplifting | 0.400 | **0.857** |

**All five** fold-1 collapsed classes recovered on fold 2, while **Arrest and Fighting newly
collapsed**. Therefore the earlier statement *"A3 never predicts Shooting"* was a **fold-1
property, not a property of the A3 recipe**. Single-fold class-level diagnostics must not be
generalised. This is precisely the failure mode `CONF-F234-v1` was pre-declared to guard against.

**Do not read the higher fold-2 macro-F1 as improvement.** Fold 2 is a different and evidently
easier split — its own D2 baseline is 0.354167 versus fold 1's 0.220418. Only the **within-fold**
delta is comparable: fold 1 **+0.034751**, fold 2 **+0.057115**.

#### Confirmation scoreboard (locked rule unchanged)

| Arm | fold 2 | fold 3 | fold 4 | mean Δ | wins | Status |
|---|---|---|---|---|---|---|
| **A3** | **+0.057115 ✓** | pending | pending | — | 1/1 so far | **1/3 folds audited — NOT confirmed** |
| A2 | pending | pending | pending | — | — | 0/3 |
| A4 | pending | pending | pending | — | — | 0/3 |

`CONFIRMED` still requires mean Δ over folds 2–4 **≥ +0.020** *and* a win on **≥2 of 3** folds, per
arm. **Nothing is confirmed.** Validation-selected numbers remain optimistically biased; 56 val
videos with 4 per class; **official test still sealed**.

#### Next action

**Job 2/9 = A3 on fold 3.** Paste the **same** canonical T37-v1 file
`thesis_context/train_cell39_conf_trainer.py` (46,587 B, SHA-256 `f1d9b0e498b1b81219e47951f786b689a0d22471887706de78e636fac07df905`) into a **NEW cell** (Cell 41).
It is unchanged and auto-selects the next pending job; do **not** edit it. Then audit with T38
(Cell 42), and alternate T37 → T38 through all 9 jobs. Job 1 took 20.1 min, so the queue may finish
in roughly 3–5 h. After all 9 are audited, the **T39 confirmation summary** applies the locked rule.

#### Module 2 remaining-work status recorded (2026-11-05)

The user asked how much of Module 2 is left. Snapshot written to
`reports/module2_remaining_work_status.md` (6680 B, SHA `a1630fb7797159df7b0c3d9a9221964dec48be6dcfd7cc0cc43b93ec44be3e6e`). Summary: Module 2 **core** is ~75–80%
complete. Remaining core = **8 confirmation training runs** (jobs 2–9), **3 T38 audit executions**
(recommended cadence: after each arm's three folds, since T38 re-audits all completed runs),
**T39 confirmation summary**, **recipe lock**, and the **single official test scoring + its audit**.
Estimated **≈4–7 h of lab time**, realistically **1–2 days** at one-cell-per-message pacing.
Four cells still need authoring (T39 summary, recipe lock record, test scoring, test audit); all can
be pre-authored while the GPU is busy so they add no critical-path waiting. PREDEF-HIER-v1 is a
separate later block (~1 day + a download-bound 67.14 GiB data gate); CAMP-UCF-v1 stays deferred.
The supervisor scope-change notice is still owed. **Recommended audit cadence changed from
"after every run" to "after each arm" purely to avoid redundant GPU re-forwards — no gate, protocol
or acceptance rule is altered, and no number is used before it is audited.**

#### Terminal procedure for the parallel UCF normal download (issued 2026-11-05)

The user asked what to run in the terminal. Verified locally: the downloader is **pure Python
standard library** (argparse, hashlib, json, os, pathlib, shutil, sys, time, urllib, zipfile) — **no
pip install and no GPU**, so it is safe beside training. `--status` was exercised and returns 0
without network or writes. Staging path is `<root>\data\ucf_crime_training_normals_v1\` with `zips\`
and `videos\Training_Normal_Videos_Anomaly\` beneath it. The download guard **refuses** unless free
disk ≥ zip total + 20 GiB = **≈87.14 GiB**, and extraction needs roughly the same again, so ~140 GiB
free is the practical target; `--root` can point at a larger drive. Instructed order: save the file
to the lab project root, run `--status` first to read free disk, then the plain download command in a
**separate terminal**, never in the training notebook. Downloads are resumable from the existing
byte offset, so interrupting and re-running is safe. This stages data only: no manifest, split,
cache, run or model is touched, and no TEST split is fetched. Lab free-disk space and download
progress remain **unreported**.

---

### 0.36 CONF-F234-v1 job 1/9 COMPLETE (A3 fold 2) — log verified 38/38; T37 console display defect found, 2026-11-05

**Status: TRAINING COMPLETE, NUMBER NOT YET AUDITED.** The user pasted the complete Cell 39 /
T37-v1 output for **job 1/9 = A3 on fold 2**. Saved verbatim as
`reports/t37_v1_job1_complete_output.txt` (**4824 B**, SHA-256 `098061a67fe94a1295a6b0a1f96d54e667725a997d0d5042e3c047f606ce94d6`).

#### Local verification of the pasted log: 38/38 PASS

Script `thesis_context/local_verification/verify_t37_job1_complete.py` (7270 B, SHA `6c58b4de7c19ccff0896589369c0e0f8afdfd72880bf98e44c26277091eb61d7`),
log `.../verify_t37_job1_complete.log` (3730 B, SHA `e55579e6039c2989940d353319ac3544706fd74c1f4dececad1c4c3eabb07bdc`). Verified: all 13 preflight pins unchanged
from the start-of-run log; 13 contiguous epoch rows; **best epoch = argmax of logged val F1 = 3**;
`BEST` flags exactly at epochs 1 and 3; **every** no-improvement counter reproduced from the F1
sequence (`[0,1,0,1,2,3,4,5,6,7,8,9,10]`); early stop honoured patience 10 (13 − 3 = 10); every row's
accuracy equals correct/56; printed Δ equals best F1 − baseline within 6-dp rounding; wall time
1205.1 s ≥ epoch-second sum 1174.4 s (30.7 s overhead); test sealed at preflight **and** verdict.

#### FINDING — T37 console verdict mixes epochs (display-only; artefacts are correct)

The verdict line prints `this run 0.411281 (16/56)`. **16/56 is the LAST epoch (13), not the best
epoch.** The best epoch 3 row reads `val acc 0.4286 (24/56)`.

Root cause located in the canonical, already-executed trainer
`thesis_context/train_cell39_conf_trainer.py` line **798**: the print uses `metrics["correct"]`,
which after the training loop holds the **last** epoch's metrics, while `best_f1` / `best_epoch`
hold the best epoch's. It is a **mixed-epoch console line**.

Persisted artefacts are **not** affected:

- `best.pt` writes `val_correct` / `val_video_accuracy` **inside the `if is_best:` block**, so the
  checkpoint carries the correct best-epoch values (24/56, 0.4286).
- `run_summary.json` stores no best-epoch correct count at all, so no wrong number was persisted.
- The T38 audit derives its correct count from the **recomputed confusion matrix**
  (`int(tp.sum())`), independent of the console line, and its trainer/audit summary and payload
  key contracts were re-checked: **no missing key, no crash, no false failure**.

**Decision: do NOT patch the executed trainer.** Editing it mid-protocol would change the build
stamp, break the T38 `build is T37-v1` gate and violate the locked one-factor protocol. The defect
is recorded as a **known display defect**, exactly like the retained T35 cosmetic bugs. For all
remaining jobs the console `(n/56)` on the verdict line must be read as the **last** epoch; the
**best-epoch accuracy comes only from the epoch row, `best.pt`, or the T38 audit**. This also
corrects an easy misreading: the run did **not** lose accuracy versus the baseline — it gained.

#### Derived numbers — PENDING T38 AUDIT, not yet an accepted result

| Quantity | Value |
|---|---|
| Run | `runs/fold2_conf_v1_a3` — A3 partial freeze P2, fold 2 |
| Best epoch | **3** of 13 completed (early stop, patience 10) |
| Val video macro-F1 | **0.411281** |
| Val video accuracy | **0.4286 (24/56)** — from the best-epoch row, not the verdict line |
| Fold-2 audited D2 baseline | 0.354167 (20/56) |
| Δ macro-F1 | **+0.057114** |
| Δ correct videos | **+4** |
| Checkpoint | 336,949,167 B |
| Epoch val F1 | min 0.1843, max 0.4113, mean 0.2668, sample SD 0.0564 |
| Last-5 val F1 | mean 0.2634, SD 0.0274 |
| Wall time | 1205.1 s = **20.1 min** (epoch mean 90.3 s) |
| Sampler duplicate draws | 408–433, mean 421.7 (exact expectation computed by T38 from the manifest) |

**Mandatory caveats.** (1) This is **one fold**; `CONF-F234-v1` requires the mean over folds 2–4
**and** a win on ≥2 of 3 folds, so **nothing is confirmed**. (2) The number is **validation-selected**
and not a test estimate. (3) The best epoch arrived at **epoch 3 of 13** with train loss collapsing
1.6992 → 0.0671, i.e. rapid overfitting, and epoch-to-epoch val F1 SD is 0.0564 — the same
instability caveat that applied to the fold-1 ladder still applies. (4) **No number may be used,
quoted or written into a results table until T38 audits the run.**

#### Timing revision

Job 1 took **20.1 min**, not the 45–75 min projected from the fold-1 A3 reference, because early
stopping fired at 13 epochs. The original 9-run estimate of ≈6.5–7 h is therefore likely
pessimistic; if the remaining runs behave similarly the queue could finish in roughly **3–5 h**.
This is an estimate, not a promise — epoch counts are data-dependent.

#### Next actions, in order

1. **Run T38-v1 as Cell 40** (`thesis_context/train_cell40_conf_audit.py`, 47,754 B, SHA-256 `fcb48de972bbf37b2e31fb6f7d66a72e9b32fa42c60a8f9457edcbb02999f19d`) to
   audit job 1/9 read-only. It scans the queue and audits every completed CONF run in one pass.
2. Paste the complete Cell 40 output. Only after its verdict may the fold-2 number be accepted.
3. Then paste **T37-v1 into a new cell** for **job 2/9 = A3 fold 3**; it auto-selects the next
   pending job. Alternate T38 → T37 through all 9 jobs.
4. After all 9 are audited, the **T39 confirmation summary** applies the locked rule
   (mean Δ ≥ +0.020 **and** wins on ≥2/3). No retuning, no extra arms, no gate lowering.
   **Official test remains sealed.**

---

### 0.35 CONF-F234-v1 job 1/9 LAUNCHED (preflight 24/24); T38 confirmation audit pre-authored, 2026-11-05

#### Lab state — T37-v1 job 1/9 = A3 on fold 2 is TRAINING

The user pasted the start-of-run output of **Cell 39 / T37-v1** (canonical source
`thesis_context/train_cell39_conf_trainer.py`, 46,587 B, SHA-256
`f1d9b0e498b1b81219e47951f786b689a0d22471887706de78e636fac07df905`). Saved verbatim as
`reports/t37_v1_job1_started_output.txt` (**2413 B**, SHA-256 `9457de62caf0f2fe2e3bc1b020488abc90945b6cf1c3a2080fba8885c41e893b`).

Locally re-verified against the locked pins: **24/24 preflight checks PASS**. Build stamp
`T37-v1`; protocol SHA `f699905b…`; 9 pending jobs, queue position 1 = A3 fold 2; index/spec/lock
pins unchanged; grid16 8,783 clips / 35 shards / 21,153,403,264 B / `788d9e1391c643c8`; eval_P2
5,146 / 21 / 12,393,876,096 B / `4f4d402cc09ce3e7`; fold-2 train **476 videos / 5,930 candidates /
98 short pools**, val **56 videos / 414 clips**, fingerprint `f1f83fb6aa8d301b`; **3,808 draws /
952 batches** per epoch; **0 test clips tensorized**; 183 backbone tensors clean against the cached
Kinetics-400 file; total **27,861,236** params, A3 trainable **26,321,750**, frozen **1,539,486**;
freeze list exactly `patch_embed, features[0..3]`; free VRAM **14.52 GiB**; run directory
`runs/fold2_conf_v1_a3` created.

**This log contains NO epoch row and NO verdict.** It is a start-of-run log only, so **no
confirmation result exists yet** and nothing may be reported as a finding. Timing reference from
the audited A3 fold-1 run: 32 epochs in 48.8 min ≈ 91.5 s/epoch; with max 50 epochs and patience 10
the expected wall time for this job is **≈45–75 min**. Do not interrupt the kernel, do not start
another cell, and do not delete or rename the run directory.

#### Parallel non-GPU work completed while the GPU is busy: T38-v1 confirmation audit

To avoid idle waiting, the confirmation audit was authored **before** any confirmation result
exists, so the audit cannot be tuned to a favourable number. Delivered file
**`thesis_context/train_cell40_conf_audit.py`** — planned lab **Cell 40**, build stamp `T38-v1`,
**47,754 B**, 892 lines, SHA-256 **`fcb48de972bbf37b2e31fb6f7d66a72e9b32fa42c60a8f9457edcbb02999f19d`**.

Design (derived from the audited T35-v1 A5 audit by the assert-counted script
`thesis_context/local_verification/derive_t38_conf_audit.py`, 35181 B, SHA `12b334f258a87c038b99cfb46a69eb3df04114621e95471c307c2425fe146c56`):

- **Strictly read-only.** No write, mkdir, rename, delete or `torch.save` call site; all four
  `open()` calls are read modes; the single `np.load` uses `mmap_mode="r"`.
- **Stateless queue scan.** One execution audits **every** CONF run whose `run_summary.json`
  status is `complete`; no bookkeeping file, so it is safe to re-run after each job. If a queued run
  directory exists but is **incomplete**, it **refuses** — a partial run is a finding, never a
  silent skip. If no run has started it is a clean no-op.
- **Per-run gates (62 for A3, 62 for A2, 63 for A4):** protocol/arm/fold metadata, the new
  fold-training-pool pin, checkpoint bytes **and** SHA-256, strict reload, best-epoch argmax and
  every improvement flag, patience-10 early-stop tail, sampler D2 compliance with the fold-correct
  short-pool count, per-fold validation identity by fingerprint, optimizer identity and
  trainable-only parameter groups, and the arm-specific partition/LR/label-smoothing contract.
- **Full GPU re-forward** of the fixed validation split reproducing the confusion matrix, all 56
  per-video probability vectors, per-class precision/recall/F1, macro-F1 and both losses.
- **A3 correctness detail:** the audit builds a fresh model (all parameters trainable), so the
  declared P2 freeze is **re-applied before** the partition gates. Without this the audit would
  have wrongly reported 0 frozen tensors and failed a valid A3 run; this was caught by the mock.
- **Roll-up is descriptive only.** It prints per-arm mean Δ versus each fold's audited D2 baseline
  and the win count, and explicitly says "no confirmation verdict yet" until 3/3 folds are audited.
  The **CONFIRMED decision belongs to the T39 summary**, not to this audit.

Local verification (assistant workspace only — **not** lab evidence):

| Check | Artefact | Result |
|---|---|---|
| Static safety + trainer/audit contract | `thesis_context/local_verification/t38_static_checks.py` / `.log` (1426 B, SHA `9506ded4da5e4718ed27c828b04cedcd49f15cbf06fd3d2f3afd2d9ad1e4eac5`) | **14/14 PASS** |
| End-to-end CPU mock, 8 case groups | `thesis_context/local_verification/t38_conf_audit_mock.py` (13382 B, SHA `a0c4a8de17a6b3768314bd5270136b0918ef55cf51737e56ffd5d204e8355dc1`) | **8/8 PASS**, zero artefact mutations |
| Combined mock log | `thesis_context/local_verification/t38_conf_audit_mock.log` | 77314 B, SHA `1ee3dac00283eda75552c1b577f8e61cf6757d71dc23019fe0c11727f1c38e33` |

The mock covers A3, A2 and A4 happy paths, three negatives (tampered checkpoint SHA, wrong A2
backbone LR, a run declaring `test_used=True`), an incomplete run (must refuse) and the no-run
no-op. Every negative failed exactly the intended gate. The mock also verified the
**trainer/audit config contract**: all hard-required keys are written by T37, the only unwritten
soft key is `mixup_alpha` (correctly defaulting to 0.0 for CONF), and `ARM_NAME`, `ARM_CHANGE`,
`ARM_SOURCE_RUN` and all shared fold pins are **identical** between T37 and T38.

Three real defects were found and fixed by this verification before delivery: the missing A3
freeze re-application, a mock/audit fold-role mismatch (`role_f1` hardcoded in the fixture, not in
the audit), and a missing training-pool integrity gate (now added). **No lab run was touched.**

#### Next actions, in order

1. **Wait** for T37 job 1/9 to finish, then paste the **complete** Cell 39 output. No result is
   assumed until then.
2. Save and verify that output, then run **T38-v1 as Cell 40** to audit it before any number is
   used or written down.
3. Run **T37-v1 again in a new cell** for job 2/9 (A3 fold 3); it auto-selects the next pending job.
4. After all 9 runs are audited, the **T39 confirmation summary** applies the locked decision rule
   (mean Δ ≥ +0.020 **and** wins on ≥2/3 folds). If no arm confirms, the D2 baseline stays the
   thesis recipe. No retuning, no extra arms, no gate lowering. **Official test remains sealed.**

---

### 0.34 CONF-F234-v1 confirmation protocol LOCKED; T37 trainer + UCF normal downloader delivered, 2026-11-05

**User decisions (`ask_user`, 2026-11-05):** `confirmation_scope` → **`all_three`** (confirm A2 **and** A3 **and** A4 on folds 2–4 = **9 runs**, ≈6.5–7 h); `parallel_download` → **`yes_now`** (start the UCF training-normal download immediately, in parallel).

#### Protocol written and SHA-locked BEFORE any confirmation run

**`thesis_context/confirmation_f234_protocol_v1.md`** — 9,504 B, SHA-256 **`f699905b9b2de269c4f16a8cd2cadc4588537bd352c558d065dc90bfcec63c16`**. Key pre-declared content:

- **Primary endpoint = mean video macro-F1 over folds 2, 3, 4** — three folds that took **no part** in selecting A3. Fold 1 is explicitly labelled the **selection fold (optimistically biased)** and is reported separately, never as the headline.
- **CONFIRMED** requires **both**: mean Δ over folds 2–4 **≥ +0.020** vs each fold's audited D2 baseline, **and** a win on **at least 2 of the 3** folds.
- Winner = highest folds-2–4 mean among CONFIRMED arms; tie-break pooled correct → fewer epochs → pre-declared order A3, A2, A4. A winning margin **< 0.010** must be reported as **statistically indistinguishable at this sample size**.
- **If no arm confirms, the D2 baseline remains the thesis recipe** and ABL-F1-v1 is reported as a fold-1-only effect that did not replicate. No extra arms may be tried to rescue the result.
- **No retuning.** Recipes are carried over byte-for-byte in behaviour from the audited arms. If a recipe needs tuning on another fold, that is a finding.
- Prohibitions restated: no test access, no gate lowering, no protocol edit after results, no rerun of any closed cell, no deletion/renaming, no new data in this protocol, no manual annotation, no full-source-disjointness claim.

**Fold pins (from the already-audited D2 folds):**

| Fold | grid16 train candidates | Short pools | Fixed eval_P2 val clips | Val fingerprint | Audited D2 baseline |
|---|---:|---:|---:|---|---|
| 2 | 5,930 | 98 | 414 | `f1f83fb6aa8d301b` | 0.354166666666667 (20/56) |
| 3 | 5,987 | 91 | 409 | `a3143a42a18ae038` | 0.343031571603000 (19/56) |
| 4 | 5,959 | 91 | 427 | `e2080699d3aaec54` | 0.246887239744383 (14/56) |

**Locked run queue (arm-major, A3 first so an interrupted schedule still yields one fully confirmed arm):** `fold2_conf_v1_a3`, `fold3_conf_v1_a3`, `fold4_conf_v1_a3`, then the same three folds for `a2`, then for `a4`.

> **Pre-delivery cleanup (2026-11-05, before any lab run):** a duplicate `import math` line introduced by the
> derivation was removed. Behaviour is unchanged, but the file hash moved from
> `56245551fff7a592dbfb33bb1c611ad18f817bd85071972a9154c3f22a64b8a8` (46,599 B, 826 lines) to
> **`f1d9b0e498b1b81219e47951f786b689a0d22471887706de78e636fac07df905`** (46,587 B, 825 lines). py_compile, the write-confinement AST audit, a new no-duplicate-import
> assertion and the full 9-job queue mock were all re-run and PASS after the edit. The older hash was
> never executed in the lab, so no run artefact references it.

#### T37-v1 confirmation trainer — next lab cell (Cell 39)

**`thesis_context/train_cell39_conf_trainer.py`** — 46,587 B, 825 lines, SHA-256 **`f1d9b0e498b1b81219e47951f786b689a0d22471887706de78e636fac07df905`**. Derived from the **audit-accepted T29-v1** A3 trainer; everything that is not arm/fold/protocol-specific is inherited verbatim.

- **One job per execution.** It prints the 9-job queue with DONE/pending status, auto-selects the **first pending** job, trains only that one, and stops. The user pastes the same file into a **new cell** each time — no hand-editing of constants, no risk of running the wrong fold/arm.
- Refuses if the selected run directory exists; `mkdir(exist_ok=False)`; **all** writes are confined to that one new directory. When all 9 exist it raises a clean "nothing to train" exit.
- Arm switch: **A3** freeze P2 (`requires_grad=False` only); **A2** `backbone_lr=3e-5`; **A4** training `label_smoothing=0.1` with validation hard-label 0.0 and a smoothed-CE floor assertion.
- Adds a **new gate** the fold-1 trainers did not have: the recomputed validation fingerprint must match the audited D2 fold fingerprint.
- Config carries `protocol_id=CONF-F234-v1`, the protocol SHA, the job index, the arm id, the source fold-1 run/build/audit, and the fold's audited baseline for the delta print.

**Local verification (all offline, no lab access):** `py_compile` PASS; AST audit PASS (every write destination under `RUN`; no delete/rename; guard precedes writes; test-role rows never selected); **queue mock 9/9 jobs** with per-job recipe + fold-pin assertions, plus all-done refusal and existing-run preservation, **zero mutations**; **arm-partition check against a real `swin3d_t`**: A3 26,321,750 trainable / 62 frozen tensors / groups [109,2]; A2 and A4 27,861,236 trainable / 0 frozen / groups [171,2]; real forward+backward gives gradients to exactly the trainable set and **None** to every frozen tensor; A4's smoothed-CE floor verified against `F.cross_entropy` evaluated at the smoothed target (0.547273 nats). Evidence in `thesis_context/local_verification/t37_*`.

#### UCF training-normal downloader — run in parallel, no GPU

**`thesis_context/download_ucf_training_normals.py`** — 13,359 B, SHA-256 **`e13aede073ceac13f748c9b5d8dec265ca0ee394d32473b56122958cfbbc7dbd`**, build `UCF-DL-NORMAL-v1`. Source: HuggingFace `jinmang2/ucf_crime`, `Training-Normal-Videos-Part-1.zip` (38,072,348,701 B, SHA `c68eb096…`) and `Part-2.zip` (34,019,840,040 B, SHA `6d689eae…`), **67.14 GiB of zips**; allow ~140 GiB free including extraction.

- **Staging only.** Writes into a new `data/ucf_crime_training_normals_v1/`. It does **not** touch `clip_index_v1.csv`, any split, any manifest, any clip cache, any run or any model. Integration is deferred to CAMP-UCF-v1 under its own protocol.
- Resumable HTTP Range downloads with retry/backoff; verifies **size and SHA-256** against the pinned LFS OIDs before extracting; extraction filters to `Training_Normal_Videos_Anomaly` video files only and **never overwrites** an existing file.
- **No TEST split is downloaded.** Modes: `--status`, `--verify-only`, `--extract-only`, default download+verify+extract.
- Local tests PASS: extraction filter rejects test-split, non-video and path-traversal entries; re-extraction is idempotent with mtimes unchanged; SHA helper correct; disk guard refuses when free space is insufficient.

**Next single lab step: run T37-v1 as Cell 39** (job 1/9 = **A3 on fold 2**, ≈49 min). The downloader can be started in a separate terminal at the same time because it uses no GPU. Paste the Cell 39 output before the next job. Official test remains sealed.

### 0.33 ABL-F1-v1 CLOSED — T36 36/36, A3 PARTIAL FREEZE SELECTED, 2026-11-05

**T36 ran on Cell 38 and returned 36/36 PASS, 0 FAIL, 0 files written, 0 test clips.** Output saved verbatim as `reports/t36_v1_user_reported_output.txt` (8,610 B, SHA-256 `fca03ac90ae007ec9e7a8d59e612068962fd72c07101887c45d89243fddd61a4`). **The pre-declared fold-1 ablation ladder is now formally closed.**

**Provenance verified by the assistant:** the 6 gate templates in the delivered file (SHA `102114465faae856e02451bc684d46c36682590f9eff5ccf1e38c89ed7dcc382`) expand to exactly **36 labels**, and all 36 match the lab's `PASS` lines one-for-one with no extras. All six ladder macro-F1 values printed by the lab also match the assistant's independent offline re-derivation from the six printed confusion matrices to < 5e-7. The selection is therefore verified twice, by two independent routes.

**FINAL AUDITED LADDER (fold-1 validation, 56 videos, 4/class):**

| Arm | Change | macro-F1 | Correct | Δ baseline | Best ep | Epochs | Wall (min) | Verdict |
|---|---|---:|---:|---:|---:|---:|---:|---|
| baseline | T15 D2 | 0.220418 | 15/56 | — | 5 | 15 | 34.1 | reference |
| A1 | warm-up 6 | 0.228422 | 14/56 | +0.0080 | 9 | 19 | 43.1 | **not promotable** |
| A2 | backbone LR 3e-5 | 0.246609 | 15/56 | +0.0262 | 6 | 16 | 36.4 | PROMOTABLE |
| **A3** | **partial freeze P2** | **0.255169** | **16/56** | **+0.0348** | **22** | **32** | **48.8** | **SELECTED** |
| A4 | label smoothing 0.1 | 0.245741 | 15/56 | +0.0253 | 2 | 12 | 27.4 | PROMOTABLE |
| A5 | clip-level mixup 0.2 | 0.233429 | 14/56 | +0.0130 | 7 | 17 | 38.7 | **not promotable** |

**SELECTED RECIPE = A3 (partial freeze P2).** Winning checkpoint `runs/fold1_abl_v1_a3_partial_freeze/best.pt`, SHA-256 **`5e0abe06ecd9cc35e79c1d9dd8718420d93593e04770f1f963125c94d44098ff`**, 336,948,591 B, best epoch 22 of 32. Recipe = K400 `swin3d_t` + fresh 14-way head; freeze `patch_embed` and `features[0..3]` (`requires_grad=False` only, no `.eval()`, no detach); train `features[4..6]`, `norm`, head; AdamW head 1e-3 / backbone 1e-4, wd 0.05, cosine + 3 warm-up, batch 4 bf16, max 50 / patience 10, video-mean softmax, val macro-F1 selection. 26,321,750 trainable / 1,539,486 frozen.

**Mandatory honesty constraint, now printed by the lab itself:** the winning margins are **+0.008560 over A2** and **+0.009428 over A4** — **both below 0.010**, i.e. less than half of one validation video's accuracy weight (0.4794 and 0.5280 of one video). The cell printed its CAVEAT verbatim: *"this is inside plausible run-to-run noise; do NOT claim a decisive win."* The thesis must state: **"A3 was selected under the pre-declared rule; its margin over A2 and A4 is within plausible run-to-run noise on a 56-video validation set."** Any stronger claim is unsupported.

**New stability evidence from the summary (not previously available):**

| Arm | val-F1 sd (all epochs) | last-5 sd | reading |
|---|---:|---:|---|
| baseline | 0.0397 | 0.0534 | least stable, still swinging at the end |
| A1 | 0.0337 | 0.0300 | no stabilisation from longer warm-up |
| A2 | 0.0309 | 0.0255 | steadiest overall mean (0.2005, highest) |
| **A3** | 0.0379 | **0.0189** | **lowest late-phase variance — it converged, it did not just spike** |
| A4 | 0.0343 | 0.0339 | peaked at epoch 2, never stabilised |
| A5 | 0.0305 | 0.0384 | late-phase variance grew — mixup did not steady training |

This materially strengthens A3's selection beyond the raw F1: A3 has the **lowest last-5-epoch sd of all six arms (0.0189)**, so its epoch-22 peak sits on a converged plateau rather than being a lucky spike, whereas A4's epoch-2 peak and A5's oscillation do not. A2 nevertheless has the **highest mean** val F1 across epochs (0.2005), which is a genuine point in A2's favour and must be reported.

**Class-coverage finding confirmed by the lab table:** A3 **never predicts Shooting** (zero-F1: Abuse, Assault, Explosion, Shooting, Vandalism). A5 is the only arm that recognises Shooting (F1 0.308) and has the fewest zero-F1 classes (3). No arm exceeds 3 zero-F1 classes except by accident of threshold. **Every arm fails Abuse and/or Assault and/or Explosion.** This is a data/label-granularity problem, not a regularisation problem, and it is the empirical justification for PREDEF-HIER-v1 and CAMP-UCF-v1.

**What Cell 38 explicitly does NOT authorise** (printed by the cell): promotion is fold-1 validation-only, checkpoints were selected on the same 56 videos so the numbers are optimistically biased, the +0.020 margin is a practical margin and not a significance test, and **promotion does not authorise test scoring**. The pre-declared order remains: recipe lock → separately pre-declared four-fold confirmation on folds 2–4 (validation only) → **one** official test scoring.

**Status of the standing plan:** ABL-F1-v1 is **CLOSED**. All 6 runs and all 6 audits are complete and accepted (T16b 43/43, T25 46/46, T27 46/46, T30 57/57, T33 62/62, T35 68/68, T36 36/36). Nothing in the ladder may be rerun. Official test still sealed; 1,251 test-role rows never opened.

**Decision resolved (see §0.34):** the user chose **all three** promotable arms (A2 + A3 + A4) on folds 2–4 = **9 runs**. `CONF-F234-v1` was written and SHA-locked before any run, and the T37-v1 trainer plus the parallel UCF normal downloader were delivered. No confirmation run has started yet.

### 0.32 A5 AUDIT ACCEPTED — T35 68/68 (ladder closed in §0.33), 2026-11-04

**T35 ran on Cell 37 and returned 68/68 PASS, 0 FAIL, 0 files written, 0 test clips.** Output saved verbatim as `reports/t35_v1_user_reported_output.txt` (12,014 B, SHA-256 `5a8b549d3bb92d7d4cf0a1a0a5d90eaf95a4d9ad8333ae1d083f2755027bd58d`).

**Provenance check performed by the assistant.** All **68 unique gate labels** parsed from the delivered `train_cell37_fold1_abl_a5_audit.py` (SHA `a64ad184e2432b10fbfc6e983fba22148f3cedc262d4d6810b03c42354ef21b1`) match the 68 `PASS` lines in the lab output one-for-one, including the three pins added after T34 (`…and the T34 report` on bytes / F1 / epochs / argmax, and `improvement epochs match the T34 report`). So the lab demonstrably executed the re-pinned file, not an earlier copy.

**What the audit proved, beyond the training log:**

| Check | Result |
|---|---|
| Checkpoint identity | SHA `41a7668542a735f6…`, **349,316,667 B**, epoch 7, build T34-v1, JSON-normalized config identical |
| Best-epoch logic | argmax of logged F1 = 7; improvement flags **[1, 6, 7]**; 17 − 7 = **10 = patience** |
| Mixup stream replay | **all 17 epochs** re-generated from `42 + 200000 + epoch`; λ+permutation stream SHA matches; λ statistics max diff **0.000e+00**; identity-permutation counts match |
| Entropy floor | floors 0.1501–0.1626 nats; **every** epoch train loss above its own floor |
| Optimizer identity | groups **[171, 2]**, 173 AdamW states, `last_epoch` **6664 = 7 × 952**, `base_lrs` [1e-4, 1e-3] |
| Backbone really trained | **171/171** backbone tensors differ from the pinned Kinetics init; 0 frozen tensors (not A3) |
| Validation identity | 56 videos / **415** eval_P2 clips / fingerprint `7c9245f2386c507e`; each clip used exactly once; 1,251 test-role rows never opened |
| Reproduction | CM **14×14 exact**; per-video true-class probabilities max diff **0.000e+00**; per-class P/R/F1 reproduced to 1e-5 |
| **Validation was unmixed and unsmoothed** | logged clip loss **3.274266** == recomputed **hard** loss 3.274266; smoothed variant would be 3.388476 → rejected |
| Sampler D2 compliance | 17 × 3,808 draws, 952 batches, 99 short pools, duplicates 411–430 vs analytic 421.1 |
| Audit cost | peak 1.332 GiB allocated / 1.572 GiB reserved |

**Independent assistant re-derivation (offline, from the printed 14×14 CM):** macro-F1 **0.233429269143555**, correct **14/56**, accuracy 0.250000. Every one of the 14 printed per-class F1 values matches to ≤ 3.33e-4 (3-decimal rounding). Δ vs baseline **+0.013011**, so **NOT promotable on both conditions**. The lab number is confirmed, not merely accepted.

**Two cosmetic findings, recorded rather than hidden (no gate or metric affected):**

1. The cell prints `CELL BUILD: T35-v1`. The build-stamp string was **not** incremented when the file was re-pinned to the T34 numbers; the revision identity is the file SHA `a64ad184…`. Canonical naming from here on: **"T35-v1 (re-pinned revision, SHA a64ad184…)"**. The 68-gate label match above is the authoritative provenance evidence.
2. Section header **(H)** still prints `ABL-F1-v1 A4 COMPARISON`, a leftover label inherited from the T33 (A4) audit it was derived from. **Every value and every sentence in that section is A5-correct** (it prints "T34 A5 clip-level mixup 0.2 (this audited run)"), and no gate uses the header text. The executed file is left **byte-identical** as evidence and is **not** rerun for a label.

Minor non-discrepancy: the audit prints run total **2322.0 s** (sum of the 17 logged epoch seconds) while the T34 summary records **2324.0 s** wall clock. The 2 s difference is non-epoch overhead (setup + final save). Both are correct for what they measure.

**NEW scientific finding — mixup trades accuracy for class coverage.** A cross-arm re-derivation of all six confusion matrices was written to `reports/abl_f1_v1_cross_arm_analysis.txt` (3,613 B, SHA-256 `cbfec515243f7092e8f0fa1ba43c83418aa3ae96a4933f1163d0cd8ea6ba2860`), reproducible via `thesis_context/local_verification/ablation_cross_arm_analysis.py`:

| Arm | zero-F1 classes | never-predicted classes | Shooting F1 | Arrest predictions (true n=4) |
|---|---:|---:|---:|---:|
| baseline | 6 | 2 | 0.000 | — |
| A1 | 6 | 2 | 0.000 | — |
| A2 | 4 | 1 | 0.000 | — |
| **A3 (leader)** | 5 | 1 (Shooting) | **0.000** | — |
| A4 | 5 | 1 (Shooting) | **0.000** | — |
| **A5 (mixup)** | **3 (fewest)** | 2 | **0.308 (only arm > 0)** | 14 predicted |

A5 is the **only** arm out of six that ever recognises **Shooting** (recall 0.50, 2/4), and it has the **fewest zero-F1 classes**. But it over-predicts the visually salient classes — **Arrest 14 predictions for 4 true videos** (precision 0.143) and **Shooting 9 for 4** (precision 0.222) — which is exactly why its accuracy fell to 14/56. **Interpretation for the thesis:** mixup demonstrably reduced class collapse and recovered a class every other recipe missed, but it did so by loosening decision boundaries rather than sharpening them, so macro-F1 and accuracy dropped. This is a genuine, reportable trade-off, and it is direct empirical motivation for **PREDEF-HIER-v1**: the winning A3 recipe *never predicts Shooting at all*, so a named-class-only pipeline would silently mislabel those videos, whereas the generic-abnormal fallback would still flag them.

**Staged final cell updated:** `thesis_context/train_cell38_abl_ladder_summary.py` — 14,738 B, SHA-256 `102114465faae856e02451bc684d46c36682590f9eff5ccf1e38c89ed7dcc382`, **Cell 38**, no GPU/torch, now **36 gates** (6 per arm × 6 arms; the A5 audit-accepted-value gate is now active because A5's number is pinned). Its A5 audit label reads **"T35-v1 68/68"**. Local verification: py_compile PASS, read-only AST PASS, mock **36/36**, two different promotion outcomes, 3 refusals, zero mutations.

**Predicted Cell-38 outcome (computed offline, to be confirmed by the lab):** promotable = **A2, A3, A4**; **SELECTED A3** (0.255169, 16/56, best epoch 22 of 32); margins **+0.008560 over A2** and **+0.009428 over A4**, both < 0.010, so the cell will print its **noise caveat**. The thesis must therefore say *"A3 selected under the pre-declared rule; the margin over A2/A4 is within plausible run-to-run noise"*, **not** "A3 is decisively best".

**Historical note (closed by §0.33):** Cell 38 ran and returned **36/36 PASS**, formally selecting **A3**. ABL-F1-v1 is closed. Next: recipe lock + a pre-declared four-fold confirmation, then one official test scoring.

### 0.31 A5 mixup TRAINED — best epoch 7, macro-F1 0.233429, 14/56 → NOT promotable; audit staged (accepted in §0.32), 2026-11-04

**T34-v1 ran on Cell 36 and completed.** Output saved verbatim as `reports/t34_v1_user_reported_output.txt` (5,759 B, SHA-256 `379f3c35e43639112d95a5be0af3b39bdb84e031b8759d4551b712c1192ff581`). All preflight pins passed (index/spec/lock, grid16 8,783 clips / 35 shards, eval_P2 5,146 clips / 21 shards), 476 train videos / 5,893 candidates / 99 short pools, 56 val videos / 415 clips, fingerprint `7c9245f2386c507e`, 3,808 draws → 952 batches. `test-role clips tensorized: 0`.

**A5 result (user-reported, audit pending):**

| Quantity | Value |
|---|---:|
| Best epoch | **7** |
| Epochs completed | **17** (early stop True) |
| Val video macro-F1 | **0.233429** |
| Val correct | **14/56** (accuracy 0.2500) |
| Checkpoint bytes | **349,316,667** |
| Wall time | **2,324.0 s = 38.7 min** (mean epoch 134.9 s) |
| Improvement epochs | **1, 6, 7** |
| Peak VRAM | 5.42 / 6.98 GiB (identical to A4) |

**Promotion outcome: A5 is NOT promotable, and it fails BOTH conditions.** Δ vs T15 baseline = **+0.013011** (below the pre-declared +0.020) and correct **14 < 15**. This is a clean negative result and must be reported as such.

**Independent assistant verification of the mixup machinery (no lab access needed).** Replaying the declared rule `42 + 200000 + epoch`, 952 batches, λ~Beta(0.2,0.2) then a 4-slot permutation reproduces the lab's printed numbers **exactly**: epoch 17 λ-mean **0.5041** (lab 0.5041), endpoint mass **0.6723** (lab 0.6723), identity permutations **46** (lab 46). Epoch 1 λ-mean 0.5118 (lab 0.512), epoch 6 0.5025 (lab 0.503), epoch 7 0.5088 (lab 0.509). So the mixing stream is genuinely the pre-declared one.

**Entropy-floor sanity check resolved.** Mean H(λ) ≈ 0.2283 but the logged floor is ≈ 0.1548, i.e. ratio 0.678. This is **expected, not a defect**: a random permutation of 4 slots has on average 1 fixed point, and fixed points plus genuine class collisions give same-class pairs that contribute zero target entropy. Predicted cross-class share `(4 − 1 − 3/14)/4 = 0.696`, matching the observed 0.678 within sampling noise. Every epoch's train loss stayed above its own floor (min train 0.3915 vs max floor 0.1626). This explanation is now printed by the audit itself.

**Behavioural finding:** A5's validation F1 oscillated 0.1147–0.2334 (mean 0.1821, sd 0.0305) and never exceeded 0.2334. Mixup did **not** stabilise fold-1 validation either. Combined with A4 (peak at epoch 2, then 10 flat epochs), **both regularisers failed to beat the simpler A2/A3 changes**. Honest reading: with only 476 training videos and 4 validation videos per class, input/target regularisation is not the binding constraint — capacity/representation and label granularity are.

**Ladder standing (A5 pending its audit; all others audit-accepted):**

| Arm | Change | Best epoch | macro-F1 | Correct | Δ baseline | Outcome |
|---|---|---:|---:|---:|---:|---|
| baseline | T15 D2 | 5 | 0.220418 | 15/56 | — | reference |
| A1 | warm-up 6 | 9 | 0.228422 | 14/56 | +0.008004 | **NOT promotable** |
| A2 | backbone LR 3e-5 | 6 | 0.246609 | 15/56 | +0.026190 | PROMOTABLE |
| **A3** | **partial freeze P2** | 22 | **0.255169** | **16/56** | **+0.034751** | **PROMOTABLE — LEADER** |
| A4 | label smoothing 0.1 | 2 | 0.245741 | 15/56 | +0.025323 | PROMOTABLE |
| A5 | clip-level mixup 0.2 | 7 | 0.233429 | 14/56 | +0.013011 | **NOT promotable** (audit pending) |

**Staged artefacts updated now that the A5 numbers exist:**

- **`thesis_context/train_cell37_fold1_abl_a5_audit.py`** — T35-v2, 43,800 B, SHA-256 `a64ad184e2432b10fbfc6e983fba22148f3cedc262d4d6810b03c42354ef21b1`, 801 lines, **Cell 37**, expected **68/68**. Same read-only A5 audit as before, now additionally pinning the T34-reported best epoch 7, 17 epochs, F1 0.233429, 14/56, checkpoint 349,316,667 B and improvement epochs [1,6,7]. It still replays the full mixup stream for all 17 epochs (λ + permutation, stream SHA, λ statistics, identity permutations, entropy floor) and re-forwards all 415 validation clips on GPU to prove validation was **unmixed hard-label**. Local: py_compile PASS, read-only AST PASS, end-to-end mock **68/68** plus **9 negatives** (5 FAIL, 4 REFUSE), zero artefact mutations.
- **`thesis_context/train_cell38_abl_ladder_summary.py`** — T36-v2, 14,772 B, SHA-256 `ce134917e16ca4831a31cf01831b9f3eb9b576e3fb0a521374afd39bea641775` (**earlier revision; current SHA in §0.32**), **Cell 38**, no GPU/torch. All six arms carry audit-accepted reference values including A5 (0.233429, 14/56). Gate count is **36** in the current revision (see §0.32); the 35-gate figure applied to the earlier unpinned-A5 revision.

**Historical note (closed by §0.32):** Cell 37 ran the A5 audit and returned **68/68 PASS**. The only remaining lab step of the ladder is **Cell 38** (summary), which on current numbers selects **A3**, by +0.008560 over A2 and +0.009428 over A4 — both below 0.010, so the noise caveat applies and no decisive-win claim is permitted. Official test remains sealed.

**Remaining after Cell 38:** recipe lock record → optional pre-declared four-fold confirmation on folds 2–4 → single official test scoring. Then PREDEF-HIER-v1 (R0 needs no new data or training).

### 0.30 Fast-track: Cells 37 and 38 pre-authored so no waiting remains after A5, 2026-11-04 (superseded values in §0.31)

User asked to finish quickly ("bro joldi amar egula shesh korte hobe"). Response: **compress authoring latency, not verification.** No locked protocol was edited and no gate was lowered. Two future cells are now written and CPU-verified in advance, plus a parallel-work plan.

**`thesis_context/train_cell37_fold1_abl_a5_audit.py`** (T35-v1, 42,864 B, SHA-256 `1dc746397480b265a1587f516375c04a1de3a717374b28a5880d7ecc9b95604e` (**v1, superseded by the re-pinned v2 in §0.31**), 788 lines) — read-only A5 audit for **Cell 37**, expected **67/67** in this v1 form (v2 in §0.31 expects 68/68). Derived from accepted T33-v1. Because the A5 run has not happened yet, **no result value is pinned**: instead summary/state/checkpoint/recomputation are cross-checked against each other, and every arm-defining property is verified. New over T33: a full **mixup-stream replay** section (C2) that regenerates `lambda ~ Beta(0.2,0.2)` plus the slot permutation for all 952 batches of every epoch from `42+200000+epoch` and compares the **stream SHA-256**, lambda mean/min/max/endpoint-mass, identity-permutation counts, seed rule, and the per-epoch entropy floor against the log. It refuses if the stream does not replay or if `mixup_epochs` is missing. It still re-forwards all 415 validation clips on GPU and requires the logged validation loss to reproduce as **unmixed hard-label** and explicitly not as smoothed. Local verification: py_compile PASS; read-only AST PASS (4 read-only `open` sites, no write/rename/delete, `np.load` mmap read-only); end-to-end `main()` mock **67/67 happy path** plus **9 negatives** (4 FAIL, 5 REFUSE incl. tampered stream SHA and removed mixup log), zero artefact mutations.

**`thesis_context/train_cell38_abl_ladder_summary.py`** (T36-v1, 14,634 B, SHA-256 `e4b53d1ebaa8f5ceca8880ba01fd092393033df3b09b07b17c6922190dae08d4` (**v1, superseded by the re-pinned v2 in §0.31**), 280 lines) — read-only ladder summary + promotion decision for **Cell 38**, **35 gates**, **no GPU and no torch import**. For all six runs (baseline + A1–A5) it re-derives macro-F1 from each saved confusion matrix, checks per-class JSON agreement, hashes every `best.pt` against its summary, verifies `test_used=False`, verifies the ABL-F1-v1 protocol SHA on every ablation, and compares the five already-audited arms with their accepted values (A5 deliberately unpinned). It then prints the ladder table, a stability table (min/max/mean/sd/last-5 sd/wall), a per-class F1 matrix, zero-F1 and never-predicted lists, and applies the **pre-declared** rule (+0.020 macro-F1 and correct ≥ 15/56, highest F1 wins, tie-break accuracy → fewer epochs → earlier order). It prints an explicit **noise caveat when the winning margin is < 0.010**, and states that promotion does not authorise test scoring. Local verification: py_compile PASS, read-only AST PASS, mock **35/35** with two different promotion outcomes (A5 wins / A3 wins) and 3 refusals (missing A5 dir, tampered checkpoint SHA, an arm declaring test used), zero file mutations.

**`thesis_context/FAST_TRACK_PARALLEL_PLAN_V1.md`** (5,229 B, SHA-256 `0d29fc626400e49e9096922b0d805cab4be1f5d3d662a24db30143e7aa41c14e`) — planning aid, **not a protocol change**. Records the critical path (Cells 36→37→38, all pre-authored), the parallel non-GPU track (UCF normal-video download, ShanghaiTech eligibility, supervisor scope notice, methodology/results drafting, fallback figure), the PREDEF-HIER fast path (R0 needs no new data or training and is demonstrable on its own), what stays deferred (CAMP-UCF P2–P9), and the rule that under time pressure **scope may be dropped but verification may not**.

**Consequence for the schedule:** after Cell 36 finishes there is **no authoring wait** — Cells 37 and 38 can run the same day, closing ABL-F1-v1. The longest remaining non-GPU item is the UCF training-normal download, which should start **during** Cell 36.

**Historical note (closed by §0.31):** T34-v1 ran as Cell 36 and completed; A5 is NOT promotable. The staged Cells 37/38 were then re-pinned to the actual A5 numbers. The current next step is Cell 37.

### 0.29 A4 CLOSED — T33-v1 audit 62/62 PASS; T34-v1 A5 clip-level mixup delivered for Cell 36, 2026-11-04

**A4 is now audit-accepted.** T33-v1 ran on Cell 35 and returned **62/62 PASS**, verdict `T33 A4 FULL AUDIT PASSED`, `files written: 0 | test clips tensorized: 0`. Output saved verbatim as `reports/t33_v1_user_reported_output.txt` (10,878 B, SHA-256 `429c3abe48dc28c1afb023d62129ffc19ee9523ca1296bae2dde0331f7295703`).

**What the audit independently proved (not merely read back):**

- Checkpoint SHA `620d7a19b9e7bde5bb83498857cdb6593704f9f0d23c9a788108cfba256a6da7` matches both `run_summary.json` and the earlier T32 reading; bytes 349,315,899; epoch 2; strict reload into the 14-way Swin3D-T (27,861,236 params).
- **Full GPU re-forward of all 415 fixed validation clips** reproduced macro-F1 0.245741, accuracy 15/56, the 14×14 confusion matrix **exactly**, all 56 per-video predictions, and per-video true-class probabilities with **max |diff| 0.000e+00**.
- **Label-smoothing identity proven, not assumed:** logged validation clip loss 2.461236 reproduced as **hard-label 2.461236** while the smoothed recomputation gave **2.566056** — so validation really was hard-label. Video loss 2.353113 also reproduced.
- Training-side smoothing was active: minimum logged train loss 0.5737 stayed above the analytic smoothed floor 0.5473, and the recorded floor matched the analytic value to all 16 digits.
- Full trainability: 0 frozen tensors, backbone/head split 171/2, optimizer groups `[171, 2]` with `initial_lr=[1e-4, 1e-3]`, 173 AdamW states, **1,904 steps** (epoch 2 × 952), scheduler `last_epoch=1904`.
- **171/171 backbone tensors differ from the pinned Kinetics-400 initialization** — the A4 counterpart of A3's "frozen tensors unchanged" gate, proving the backbone actually trained.
- Sampler D2-compliant: 12 rows, 3,808 draws/epoch, 99 short pools, seed 42+epoch, 12 unique selection and batch-order hashes, duplicates 411–430 vs analytic 421.1, ≥377 long pools changed each epoch.
- Validation identity: eval_P2 manifest `4f4d402c…`, 56 videos / 415 clips / 4 per class, fingerprint `7c9245f2386c507e`. **1,251 test-role rows present in the manifest were never opened.**
- Audit VRAM: peak allocated 1.332 GiB / reserved 1.572 GiB. Training had peaked at 5.42 / 6.98 GiB.

**Assistant-side re-derivation from the pasted confusion matrix (independent of the lab code):** macro-F1 **0.245741163598306**, correct **15/56**, accuracy 0.267857 — identical to the audited value. Δ vs baseline **+0.025323**, correct-count change **+0**. **A4 = PROMOTABLE** under the pre-declared rule.

**A4 per-class finding (new):** zero-F1 classes are **Abuse, Burglary, Explosion, Robbery, Shooting**; **Shooting is never predicted** (same failure as A3). Best classes: Arson .571, Normal .500, Stealing .429, Assault .400 (Assault precision 1.000 but recall .250). A4 fixes A3's Assault/Vandalism zeros but loses Burglary/Robbery — the arms fail on *different* classes, which is itself evidence that fold-1 validation ranking is noisy at 4 videos/class.

**Ladder standing after A4 (all audited):**

| Arm | Change | Best epoch | macro-F1 | Correct | Δ vs baseline | Status |
|---|---|---:|---:|---:|---:|---|
| T15 baseline | — | 5 | 0.220418 | 15/56 | — | accepted reference |
| A1 | warm-up 6 | — | 0.228422 | 14/56 | +0.008004 | **NOT promotable** |
| A2 | backbone LR 3e-5 | 6 | 0.246609 | 15/56 | +0.026190 | PROMOTABLE |
| A3 | partial freeze P2 | 22 | **0.255169** | **16/56** | **+0.034751** | PROMOTABLE — **LEADER** |
| A4 | label smoothing 0.1 | 2 | 0.245741 | 15/56 | +0.025323 | PROMOTABLE |
| A5 | clip-level mixup α=0.2 | — | — | — | — | **next: T34-v1 Cell 36** |

A3 leads A4 by **+0.009428** and A2 by +0.008560; A2 leads A4 by **+0.000868** (less than one validation video's worth of macro-F1). No promotion decision is made until the ladder summary after A5.

**Honest behavioural note:** A4 peaked at epoch 2 and never improved across the following 10 epochs (early stop). Its validation F1 ranged 0.1192–0.2457 (mean 0.1807, sd 0.0343). Label smoothing at ε=0.1 did **not** stabilise fold-1 validation. This is reported as a mild positive on the promotion metric but a negative on stability, not hidden.

**Next artefact — T34-v1 A5 trainer:** `thesis_context/train_cell36_fold1_abl_a5_mixup.py` (49,101 B, SHA-256 `b6f2116b5fd58cb1320dae31334ee9e41b77f5ad664179af0f0b5c826fb66208`, 854 lines), for **Cell 36**, run directory `runs/fold1_abl_v1_a5_mixup` (new; refuses if it exists). Guarded derivation of the audited T31-v1 with exactly one factor changed:

- `MIXUP_ALPHA = 0.2`; per batch, `lambda ~ Beta(0.2,0.2)` then a permutation of the 4 slots, drawn from a **separate** NumPy RNG seeded `42 + 200000 + epoch` in batch order. Sampler (`42+epoch`) and shuffle (`42+100000+epoch`) streams are untouched and provably disjoint.
- `mixed_x = lambda*x + (1-lambda)*x[perm]` applied **after** cache normalization, before the model; loss `lambda*CE(y) + (1-lambda)*CE(y_perm)`.
- **No label smoothing** (`LABEL_SMOOTHING = 0.0`), **no mixing at validation**, validation loss/metrics identical to T15. LRs 1e-4/1e-3, wd .05, warm-up 3, cosine, batch 4, accumulation 1, bf16, 50 max / patience 10, all parameters trainable — all unchanged.
- New per-epoch bookkeeping in `run_state.json → mixup_epochs`: seed, batch count, lambda mean/min/max/endpoint-mass, identity permutations, same-class pairs, **target-entropy floor**, and a **stream SHA-256** so the future A5 audit can replay the exact lambda/permutation stream.
- New runtime gate: epoch `train_loss` must stay **at or above the mixed-target entropy floor**, which catches silently-disabled mixing.
- New preflight probes: stream determinism and epoch variation, seed-stream disjointness, Beta shape (mean ≈ 0.5, endpoint mass > 0.50 — uniform α=1 would fail), endpoint/identity behaviour of input mixing, mixed loss == soft-target CE, λ=1 reduces exactly to hard CE, and mixed loss at the mixed target == binary entropy of λ.

**Local verification of T34-v1 (CPU, no lab):** `py_compile` PASS; AST check confirms the overwrite guard precedes every write, no deletion calls, writes only inside the new RUN; helper math PASS; the **real preflight block** executed against a real Swin3D-T → happy path PASS plus **8 negative refusals** (α=1.0, label smoothing left on, mixup-on-validation, colliding seed offset, A2 LR, A1 warm-up, A3 freeze, frozen mixup stream); the **real training-loop source** executed on tiny tensors → 238 optimizer/scheduler steps, stream SHA equal to the declared `42+200000+epoch` rule, entropy-floor gate satisfied, real epoch print formats correctly, and a bypassed-mixing negative **refused** at the entropy floor; and `sample_epoch`, `audit_epoch_draws`, `make_batch`, `video_metrics`, `lr_factor`, `verify_cache`, `build_pools`, `load_pretrained_model` are **byte-identical to T31**. Evidence in `thesis_context/local_verification/t34_*`.

**Historical note (closed by §0.31):** T34-v1 completed on Cell 36 (best epoch 7, 0.233429, 14/56, NOT promotable). The current next step is the T35-v2 A5 audit as Cell 37, then the ladder summary as Cell 38. Official test remains sealed.

### 0.28 T32-v1 resolved the A4 refusal — A4 was ALREADY COMPLETE; T33-v1 A4 audit delivered for Cell 35, 2026-11-04 (CLOSED by §0.29: 62/62 PASS)

**Resolution of §0.27:** the read-only T32-v1 diagnostic ran on Cell 34 and classified the pre-existing directory **`COMPLETE_A4_RUN`**. Output saved verbatim as `reports/t32_v1_user_reported_output.txt` (6,513 B, SHA-256 `b426f35ecf87fac6d1e2f2a8bd296ef63bdb2189b53debd20b0fb82dc15428c0`). **Branch 1 of the pre-declared rule applies: no rerun, no rename, no deletion.** The earlier T31 refusal was the overwrite guard correctly preventing a duplicate training run.

**Timeline established from lab mtimes:** `run_config.json` written 17:33:49, `best.pt` and the best-epoch JSONs written 17:38:23, and `epoch_metrics.csv` / `run_state.json` / `run_summary.json` / `sampler_audit.csv` finalized 18:00:45. So A4 trained to completion roughly two hours before the refused duplicate attempt. All **9/9** expected artefacts are present, none missing, none extra.

**A4 identity confirmed against the delivered T31-v1 contract — all 13 checks MATCH:** build T31-v1; locked ABL-F1-v1 protocol SHA; A4 `label_smoothing`; training ε **0.1**; validation ε **0.0**; backbone LR **1e-4**; head LR **1e-3**; warm-up **3**; **frozen parameters 0**; batch 4 / accumulation 1 / bf16; frozen 14-class order; `test_used=False`; validation fingerprint `7c9245f2386c507e1c6634369e8013ccc452f7bb8655d1754fcb7f2e568f6820`. Total = trainable = **27,861,236**. The recorded `train_loss_floor_nats` **0.5472727084647251** matches the assistant's independent analytic value bit-for-bit.

**A4 user-reported result (NOT yet audit-accepted):**

| Quantity | Value |
|---|---:|
| Best epoch | **2** |
| Epochs completed | **12** (early stop True) |
| Val video macro-F1 | **0.24574116359830644** |
| Val video accuracy | **0.2679 = 15/56** |
| Checkpoint bytes | **349,315,899** |
| Checkpoint SHA-256 | `620d7a19b9e7bde5bb83498857cdb6593704f9f0d23c9a788108cfba256a6da7` |
| Total seconds | **1642.99** (~27.4 min) |
| Improvement epochs | **1, 2** only |
| Train loss first → last | 1.8339 → 0.6763 (floor 0.5473) |

The checkpoint SHA computed by T32 from `best.pt` **matches** `run_summary.json`. Sampler log: 12 rows, 3,808 draws/epoch, 99 short pools — D2-consistent.

**Provisional comparison (pending T33 audit):** A4 delta vs accepted T15 baseline = **+0.025323 macro-F1**, correct **15/56** (equal to baseline). That satisfies the pre-declared rule (≥ +0.020 and ≥ 15/56), so A4 is **provisionally promotable**. However **A3 still leads**: A3 0.255169 (16/56) is **+0.009428** above A4, and A2 0.246609 (15/56) is **+0.000868** above A4. A4 is currently third among audited/promotable candidates. No selection is made until the ladder summary after A5.

**Behavioural note worth reporting honestly:** A4 peaked at epoch 2 and never improved again across 10 further epochs; its best checkpoint is very early and its validation curve is unstable (0.1192–0.2099 in the last five epochs). Label smoothing at ε=0.1 did not stabilise fold-1 validation here. This is a legitimate negative-ish result relative to A3 and must be reported as such, not hidden.

**Audit artefact:** `thesis_context/train_cell35_fold1_abl_a4_audit.py` (T33-v1, 38,532 B, SHA-256 `16cb5b4e4b9908e1a55f09752a4581861fee7ac827c8e36e6dc10a8fd03d359a`, 709 lines). Read-only guarded derivation of accepted T30-v1, adapted from A3-freeze identity to **A4 label-smoothing identity**. Expected happy-path gate count **62/62**. It checks: T31 run identity and complete status; A4 protocol metadata; training ε=0.1 and validation ε=0.0; no frozen parameters; checkpoint SHA vs summary **and vs the T32 reading**; bytes 349,315,899; epoch 2 / 12 epochs / early stop; JSON-normalized config equality; every logged training loss ≥ the smoothed floor; sampler D2 compliance; fixed 56-video / 415-clip eval_P2 GPU reproduction of macro-F1, accuracy, CM, per-video predictions and per-class metrics; **validation clip loss reproduces as hard-label and explicitly NOT as smoothed**; validation video loss reproduction; optimizer coverage of **all 173 tensors** in two groups (backbone IDs 0..170, head 171..172); AdamW state shapes; step count **2 × 952 = 1,904**; scheduler `base_lrs`/`last_epoch`; pinned Kinetics SHA; and that the backbone **actually moved off** the Kinetics initialization (the A4 counterpart of A3's "frozen tensors unchanged" gate).

**Local verification of T33-v1:** `py_compile` PASS; AST read-only audit PASS (no write/create/rename/delete/save call); CPU torch 2.14.1+cpu / torchvision 0.29.1+cpu helper mocks PASS — happy path 7/7 gates plus five negative cases (A3-style freeze contamination, wrong recorded floor, optimizer missing a parameter, scheduler step mismatch, A2 backbone-LR contamination) all behaved correctly; the analytic smoothed floor reproduced the lab's recorded 0.5472727084647251 exactly. End-to-end `main()` mock also PASS on CPU (synthetic run directory + synthetic eval_P2 cache, CUDA stubbed, Swin3D forward replaced by a deterministic head-only map): happy path **62/62 gates**, exactly the expected count, with zero artefact mutations; five negatives behaved correctly — smoothed-instead-of-hard validation loss → 61/62 FAIL, confusion matrix off by one → 61/62 FAIL, one flipped saved prediction → 61/62 FAIL, A2 backbone-LR contamination → 60/62 FAIL, A3-freeze contamination → immediate REFUSAL. Mock scripts and log kept in `thesis_context/local_verification/` (`t33_main_mock.py`, `t33_helper_mock.py`, `t33_main_mock.log`). This validates audit plumbing only; it does not verify any lab number. No lab audit has run yet.

**Historical next-step note (closed by §0.29):** T33-v1 ran as Cell 35 and returned 62/62 PASS, so A4 is audit-accepted and PROMOTABLE. The current next step is the T34-v1 A5 mixup trainer as Cell 36.

**Remaining locked-ladder lab work:** Cells 36 (A5 training) and 37 (A5 audit, 68/68) are COMPLETE. Only **Cell 38 (ladder summary)** remains = **1 lab cell**, already authored and CPU-verified.

### 0.27 T31-v1 A4 REFUSED — pre-existing A4 run directory; T32-v1 read-only diagnostic delivered, 2026-11-04 (RESOLVED by §0.28: the run was already COMPLETE)

**What happened:** the user ran the delivered T31-v1 A4 trainer and it raised `RuntimeError: REFUSED: run directory already exists; preserved, not overwritten: D:\mou-129\thesis_project\behavior_recognition\runs\fold1_abl_v1_a4_label_smoothing`. Saved verbatim as `reports/t31_v1_user_reported_refusal.txt` (1,270 B, SHA-256 `4bc66e521cd416a4c5a2c7f9c90fa6ffa9fedcea6e0bfab24c3804a030bf6ee4`). The traceback shows notebook execution `In[44]`.

**This is the guard working, not a code defect.** The traceback line numbers match the delivered file exactly: 724 total lines, `main()` at 395, the overwrite guard at 399, `require` raising at 121. The refusal happens **before** any pin hashing, cache verification, GPU use, directory creation or write. **Nothing was trained, written, overwritten or deleted.** No A4 result exists from this attempt.

**Finding that must be resolved before any retry:** an A4 run directory already exists on the lab. Its contents are unknown to the assistant. Possible causes, in order of prior plausibility, all unverified: (a) T31-v1 was already executed once in an earlier session/cell and completed or partially completed; (b) an earlier execution was interrupted or the kernel died, leaving `status=running` or a partial artefact set; (c) the cell was run twice, the first invocation having created the directory. **Do not assume it is a complete A4 run, and do not assume it is garbage.** The lab and assistant filesystems are separate; only a lab-side read can settle this.

**Diagnostic artefact:** `thesis_context/diagnose_cell34_a4_existing_run.py` (T32-v1, 14,688 B, SHA-256 `d4ae6cdb50182dd45ebad3b587ef4cf746d51ba7529ad492daa7f00633adce4b`, 294 lines). Standard library only, **no torch and no GPU required**, so it runs even if VRAM is occupied. It is strictly read-only: it lists the directory with sizes/mtimes, parses `run_config.json` and compares 13 contract fields against the delivered T31-v1 (build, protocol SHA, A4 identity, ε=0.1 train / 0.0 val, backbone LR 1e-4, head LR 1e-3, warm-up 3, zero frozen params, batch/accumulation/precision, class order, test unused, validation fingerprint), reads `run_state.json`, summarizes the epoch and sampler logs, hashes `best.pt` if present and compares it to `run_summary.json`, flags a leftover `best.pt.tmp`, then prints a classification and the available options. **It takes no corrective action.**

**Classification branches:** `COMPLETE_A4_RUN`, `STALE_OR_ACTIVE_RUNNING`, `PARTIAL_INTERRUPTED`, `PARTIAL_FAILED`, `PREFLIGHT_ONLY_OR_EMPTY`, `PARTIAL_UNKNOWN`, or directory-absent inconclusive.

**Pre-declared decision rule, fixed now before seeing the diagnostic output:**
1. If `COMPLETE_A4_RUN` **and** the config matches the T31-v1 contract: **do not rerun T31.** Author a read-only A4 audit for the existing run, exactly as T27/T30 did for A2/A3. The refusal then simply prevented a duplicate run.
2. If partial/interrupted/failed/stale-running/empty: **preserve, never delete.** Preferred remedy is to rename the partial directory to an evidence name such as `fold1_abl_v1_a4_label_smoothing_attempt1_partial` and then run T31-v1 once in the canonical directory. This requires explicit user approval and a versioned note; it is not yet authorized.
3. If the config **differs** from the T31-v1 contract (for example backbone LR 3e-5 or nonzero frozen parameters): the directory is **not** a valid A4 run. It must not be audited as A4 or counted in the ladder; diagnose its provenance first.
4. In every branch: no deletion, no gate lowering, no protocol edit, no official test access.

**Local verification of T32-v1:** `py_compile` PASS; AST audit confirms no write/create/rename/delete/save call exists and all three `open` sites are read-only; eight synthetic fixture scenarios PASS (complete, running, interrupted with `best.pt.tmp`, failed, preflight-only, empty, absent, and a contract-contaminated complete run), and in every scenario a before/after filesystem snapshot proved **0 files changed**.

**Historical next-step note (closed by §0.28):** T32-v1 ran as Cell 34 and classified the directory COMPLETE_A4_RUN with all 13 contract checks matching. Branch 1 applied: no rerun, no rename, no deletion. The current next step is the T33-v1 A4 audit as Cell 35.

### 0.26 T30-v1 A3 audit PASSED 57/57 — A3 CLOSED PROMOTABLE and leading; T31-v1 A4 trainer delivered, 2026-11-04 (A4 attempt REFUSED; see §0.27)

**Audit evidence:** the user pasted the full T30-v1 / Cell 32 console output. Saved verbatim as `reports/t30_v1_user_reported_output.txt` (10,462 B, SHA-256 `a07ca24bc039fd18d23086db592fb03ac282e85bfbc8fb3c07bd659691b483ea`). Verdict: **`T30 A3 FULL AUDIT PASSED`, checks 57/57**, files written 0, test clips tensorized 0. Independently re-derived in this workspace from the pasted 14×14 confusion matrix: macro-F1 **0.255169037312**, accuracy **0.285714285714 = 16/56**; every per-class precision/recall/F1 in the pasted table matches the matrix; 57 PASS lines, 0 FAIL lines.

**A3 audited identity now confirmed on the lab:**
- Checkpoint SHA-256 prefix **`5e0abe06ecd9cc35`** (computed by T30 from `best.pt`, matched `run_summary.json`), bytes **336,948,591**, epoch **22**, build T29-v1, fold 1.
- Config equality holds after JSON normalization; raw Python `==` is False only because of tuple/list serialization, the known T16-v1 defect class, not a setting mismatch.
- Checkpoint load route was `weights_only=False` **after** SHA verification, as designed for the RNG-state payload.
- Freeze partition: total **27,861,236**, trainable **26,321,750**, frozen **1,539,486**; tensors frozen/trainable **62/111**; backbone/head tensors **109/2**.
- Optimizer contains only trainable parameters, group sizes **[109, 2]**, IDs backbone 0..108 and head 109..110, `initial_lr=[1e-4, 1e-3]`; **111** AdamW states with matching `exp_avg`/`exp_avg_sq` shapes.
- Optimizer/scheduler step identity: **20,944 = 22 × 952**, scheduler `last_epoch=20944`, `base_lrs=[0.0001, 0.001]`.
- **All 62 frozen tensors are bitwise unchanged from the pinned Kinetics-400 initialization** (`swin3d_t-7615ae03.pth`, SHA prefix `7615ae035996b65e`), missing 0, changed 0. This is direct evidence that the A3 freeze actually held during training.
- Fixed validation reproduction: 56 videos / 415 clips, fingerprint `7c9245f2386c507e`, macro-F1 and accuracy reproduce, CM exact, per-video true-class probabilities max |diff| **0.000e+00**, 1,251 test-role manifest rows never opened.
- Audit cost: peak allocated **1.332 GiB**, reserved **1.570 GiB**; free VRAM at start 14.521 / 15.992 GiB.

**Audited ABL-F1-v1 ladder standing (fold-1 validation only):**

| Cell | Ablation | Best epoch | Epochs | Macro-F1 | Correct | Δ vs T15 | Status |
|---|---|---:|---:|---:|---:|---:|---|
| T15 | D2 baseline | 5 | 15 | 0.220418 | 15/56 | — | accepted baseline |
| T24/A1 | warm-up 6 | 9 | — | 0.228422 | 14/56 | +0.008004 | audited, **NOT promotable** |
| T26/A2 | backbone LR 3e-5 | 6 | 16 | 0.246609 | 15/56 | +0.026190 | audited, **PROMOTABLE** |
| T29/A3 | partial freeze A3-P2-v1 | 22 | 32 | **0.255169** | **16/56** | **+0.034751** | audited 57/57, **PROMOTABLE — current leader** |

A3 leads A2 by **+0.008560 macro-F1 and +1 correct video**. Promotion is still pending the pre-declared ladder summary after A4 and A5; the leader may change. All numbers are checkpoint-selected validation on 56 videos, optimistically biased, not test estimates.

**A3 per-class weaknesses recorded (audited):** zero-F1 classes **Abuse, Assault, Explosion, Shooting, Vandalism**; **Shooting is never predicted** at all. Best classes: Arson **0.571** and Normal_Videos_event **0.571**, then Robbery **0.444**, Shoplifting/Stealing **0.400**. This is the concrete error structure the later campaign and the PREDEF-HIER-v1 fallback must address; A3's gain does not fix the five dead classes.

**Next ablation artefact:** `thesis_context/train_cell33_fold1_abl_a4_label_smoothing.py` (T31-v1, 40,747 B, SHA-256 `836288c98beca2b3fc4d60d3d26d7a2e29b4fdcb08e507f132f218d7f4f5ec61`, 724 lines). Guarded derivation of accepted T26-v1 with exactly one protocol factor changed: **training cross-entropy `label_smoothing = 0.1`**. Backbone LR restored to the T15 baseline `1e-4` (A2's 3e-5 is not carried over), warm-up 3, no freeze, AdamW wd 0.05, batch 4 bf16, D2 grid16 sampler, fixed eval_P2 validation, max 50 / patience 10, selection on hard-label validation video macro-F1. New run directory `runs/fold1_abl_v1_a4_label_smoothing`, refuses if it exists. **Validation loss and metrics stay hard-label** (`label_smoothing = 0.0`), so A4 remains comparable on the selection metric.

**A4 interpretation guard (new, important):** smoothed training loss has a positive floor — for 14 classes at ε=0.1 the floor is **0.5473 nats**. A4's `train_loss` therefore cannot be compared in magnitude with T15/A1/A2/A3 `train_loss`, and a flattening A4 training curve near ~0.55 is expected, not a failure. The trainer records `train_loss_floor_nats` and `train_loss_comparability` in `run_config.json`.

**Local verification of T31-v1:** `py_compile` PASS; AST/static constants PASS; CPU torch 2.14.1+cpu / torchvision 0.29.1+cpu mocks PASS by exec'ing the delivered preflight block — happy path plus five negative cases (frozen parameter present, smoothing disabled, validation smoothing enabled, A2 backbone-LR contamination, A1 warm-up contamination) all refused correctly; 200 random batches confirm smoothed CE ≥ floor; scheduler endpoints unchanged (warm-up 2,856 steps, zero at step 47,599). **Self-correction during authoring:** the first draft asserted that a confident correct logit reaches the smoothed-loss floor; the CPU mock refused it (confident smoothed CE is 3.7143, not 0.5473). The probe was corrected to evaluate CE at the smoothed target distribution for the floor check and to use the confident logit only for the "smoothing is active" check. No lab run was affected; nothing was delivered before the fix.

**Historical next-step note (superseded by §0.27):** T31-v1 was run and REFUSED because the A4 run directory already exists. Nothing was written. The current next step is the T32-v1 read-only diagnostic as Cell 34; do not rerun T31-v1 until the directory contents are known.

**Remaining locked-ladder lab work:** A4 is blocked on the T32-v1 directory diagnostic (Cell 34). After that, either an A4 audit of an existing complete run, or an approved preserve-and-retry of A4, then A4 audit, A5 trainer + A5 audit, and the read-only ladder summary = **5–6 lab cells** depending on the branch, then the promotion decision under the pre-declared rule (highest macro-F1 among promotable candidates; tie-break accuracy, fewer epochs, earlier run order).

### 0.25 T29-v1 A3 output received — T30-v1 read-only A3 audit delivered for Cell 32, 2026-11-04 (CLOSED by §0.26: audit PASSED 57/57)

**Receipt evidence:** the user pasted the full T29-v1 / Cell 31 console output. It is saved verbatim as `reports/t29_v1_user_reported_output.txt` (6,071 B, SHA-256 `e4147b6d4138c7eb4658f02009302cce8a85e6de7c42f7395cbda7cb0b49b13a`). The console reports **TRAINING COMPLETE**: best epoch **22**, val video macro-F1 **0.255169**, accuracy **0.2857 = 16/56**, epochs completed **32**, early stop **True**, checkpoint bytes **336,948,591**, wall time **2929.4 s**. The console does **not** print the checkpoint SHA-256; T30-v1 must compute it from `best.pt` and compare it with `run_summary.json`.

**Provisional A3 comparison (not audit-accepted):** accepted T15 baseline macro-F1 **0.220418470418**, correct **15/56**. T29 A3 reports macro-F1 **0.255169**, correct **16/56**: delta **+0.034751 F1**, **+1 correct video**. Against audited A2 (**0.246608946609**, 15/56), A3 is **+0.008560 F1**, **+1 correct video**. If T30 confirms the artefacts and validation reproduction, A3 satisfies the pre-declared promotion rule (delta ≥ +0.020 and correct ≥ 15/56). This is still validation-only, checkpoint-selected, and not a test estimate. The locked ladder continues to A4 after A3 audit acceptance.

**Audit artefact:** `thesis_context/train_cell32_fold1_abl_a3_audit.py` (T30-v1, 37,258 B, SHA-256 `54fcf2502eaba3655ac974576d723f82a4d8c155f91a9bac603f4081ad64064c`). It is read-only: no training, no run/data writes, no test clip tensorized. It is a guarded derivation of accepted T27-v1 with A3-specific gates: T29 run identity; ABL-F1-v1 + A3-P2-v1 clarification metadata; frozen/trainable module lists and parameter accounting; checkpoint SHA/bytes/epoch/config/F1/accuracy; epoch and sampler logs; fixed 56-video / 415-clip eval_P2 GPU reproduction; optimizer trainable-only group IDs (backbone 0..108, head 109..110), AdamW state shapes and step count **22 × 952 = 20,944**; scheduler base LRs/last_epoch; and bitwise equality of the 62 frozen tensors to the pinned Kinetics-400 initialization. Expected happy-path gate count: **57/57**. Local verification: `py_compile` PASS, AST/static constants PASS, CPU helper mocks PASS (happy path plus optimizer-ID, scheduler-step and frozen-weight negative cases). No lab audit has run yet.

**Historical next-step note (closed by §0.26):** T30-v1 ran as Cell 32 and PASSED 57/57. A3 is audit-accepted and promotable. Do not rerun T29 or T30. The current next step is T31-v1 A4 label smoothing as Cell 33.

### 0.24 PREDEF-HIER-v1 — corrected pre-defence generic-abnormal fallback design, 2026-11-04

**User correction:** the earlier CAMP-SH-AUX-v1 interpretation missed the main pre-defence idea. The user clarified that the proposal was UCF-Crime Normal + 13 named anomaly classes, with ShanghaiTech supplying evidence for a generic abnormal fallback: if an incident is abnormal but cannot be reliably assigned to one of the 13 named UCF anomaly types, report “Abnormal — type unknown” rather than forcing a wrong named class. The user selected a **3–7 day** planning horizon and reported **T29-v1 / Cell 31 A3 complete**. The full T29 output was subsequently received and saved as `reports/t29_v1_user_reported_output.txt`; A3 remains provisional until T30-v1 audit acceptance.

**Plan artefact:** `thesis_context/predefence_hierarchical_fallback_plan_v1.md` (PREDEF-HIER-v1, 15,859 B, SHA-256 `b492dccd2bfcbed95a8bf1f9ac0a976e0ff2f78582e7b50ed6a7fdd8e8f19a92`). It is a design/decision record, not code; no hierarchical-extension experiment has run. It supersedes CAMP-SH-AUX-v1 for the pre-defence design while preserving that earlier file as provenance. Locked `ABL-F1-v1`, `CAMP-UCF-v1`, and T29-v1 source remain unchanged.

**Design:** hierarchical open-set routing, not a single 15-way semantic softmax. Outputs: Normal; one of 13 named UCF anomalies; Abnormal — type unknown; Uncertain — review. A normal/abnormal gate must support abnormality before generic fallback. R0 is a fast read-only confidence-routing baseline from accepted D2 validation probabilities; R1, if needed, adds a small linear binary head on frozen 768-d Video Swin features and a calibrated named-class reject threshold. No full backbone retrain is required for the first prototype.

**Data/claim limits:** UCF training normals remain necessary negatives; acquiring official UCF training-normal videos is still recommended. Eligible ShanghaiTech abnormal-containing videos are external train-only auxiliary positives under the locked campaign; no new ShanghaiTech validation/test split, benchmark AUC, or unseen-domain claim. No manual temporal labels, no pixel-mask supervision, no pseudo-label ground truth. New videos require additive manifests and exact-hash/pHash gates; frozen UCF splits/caches remain untouched. There is no honest single “15-class accuracy” from the current data.

**Evidence boundary:** A3 is now audit-accepted (T30-v1 PASSED 57/57, checkpoint SHA prefix `5e0abe06ecd9cc35`), but the ladder promotion decision still waits for A4/A5 and the pre-declared summary. No ShanghaiTech download, binary head, feature cache, or extension result exists. Supervisor Shaila Rahman still needs the scope-change notice before thesis finalization.

**Next action:** ABL-F1-v1 is CLOSED. CONF-F234-v1 is locked; run **T37-v1 as Cell 39** (job 1/9, A3 fold 2), one job per cell, auditing each run before its number is used. Do not rerun any ladder cell. After the locked ladder closes, implement PREDEF-HIER-v1 one audited cell at a time under a new implementation sub-protocol embedding the plan SHA.

### 0.23 CAMP-SH-AUX-v1 — ShanghaiTech abnormal-only auxiliary scope recorded, 2026-11-04 (superseded for pre-defence design by §0.24; preserved as provenance)

**User direction:** the user said, “shenghai theke only abnormal video nibo vabsilam pre defence e”; when asked to distinguish auxiliary training from a separate benchmark, the answer was “extra abnormal class-binary detection er jonno korbo vabsilam”. For pre-defence, selected ShanghaiTech abnormal-containing videos are intended as extra positive training examples for the binary detection branch, not a separate ShanghaiTech benchmark. This records user direction, not supervisor approval.

**Clarification artefact:** `thesis_context/campaign_shanghaitech_aux_clarification_v1.md` (CAMP-SH-AUX-v1, 11,352 B, SHA-256 `7263e104a67c6ecce52b2697f8ca797c19e7a82787de65f32b416683e634b5fe`). It narrows the external-data role before any campaign result. The locked parent `campaign_ucf_boost_v1_protocol.md` remains unchanged at SHA-256 `d7da8bb480ff161fad9ec5d22bb491fa9ecb31b78bfe3243e916785eb3ee19f6`; ABL-F1-v1 and T29-v1 are also unchanged.

**Label contract:** recognition stays 14-class, not 15-class. ShanghaiTech positives have binary video-bag label 1 and a masked/ignored recognition target. UCF training-normal videos provide binary label 0; UCF training-anomaly videos provide label 1. No forced ShanghaiTech-to-UCF semantic mapping, no single merged recognition head, no manual frame annotation and no use of temporal/pixel labels to create pseudo-label targets. A positive video is not an all-abnormal video. The binary score means dataset-defined anomaly, not calibrated crime or risk severity.

**Normal-data requirement remains:** abnormal-only ShanghaiTech data cannot supply both binary classes. UCF official training-normal acquisition remains recommended, subject to inventory, licence, disk and leakage gates; only 50 normal videos are currently audited locally. New normal and external auxiliary videos remain additive `train_only`, never additions to frozen validation/test.

**Provenance and claim limits:** the standard ShanghaiTech split is 330 normal-training videos and 107 test videos containing 130 abnormal events [4](https://arxiv.org/html/2004.00222v3). The actual abnormal-containing file count is not yet inventoried. If its official test videos are repurposed for training, preserve source-split provenance, exclude them from all ShanghaiTech evaluation/selection, and make no standard ShanghaiTech benchmark or unseen-domain generalization claim. UCF official test remains sealed. Eligibility requires the new additive manifest and exact-hash/pHash leakage gates; none has run.

**Later comparison:** predeclare matched B0 UCF-only binary/multi-task control versus B1 plus ShanghaiTech abnormal-only positives, with fixed sampling, initialization, negative pool, architecture and update budget. Source-aware sampling/diagnostics are needed because UCF-normal versus ShanghaiTech-abnormal training could teach camera/domain shortcuts. ShanghaiTech contributes only to the binary objective; the recognition guard remains. Loss weights and the binary/MIL sub-protocol are not yet locked.

**Metric granularity finding:** existing UCF validation has video-level labels, so development binary AUC must be called video-level AUC, not frame-level AUC. Each fold has 52 anomaly and only 4 normal validation videos; one normal video's false-positive status changes video-level FPR by 25 percentage points. Report counts/uncertainty and retain four-fold confirmation. Final official frame-level AUC stays test-only after recipe lock; an authorized anomaly-test evaluation manifest is distinct from the recognition test split. Pseudo-labels are never evaluation ground truth.

**Execution boundary:** no ShanghaiTech download, new manifest, binary model, campaign cache, campaign training or campaign result exists. Supervisor Shaila Rahman still needs the multi-task/external-data scope notice before thesis finalization. P0 finishes first. **Next action:** receive the full T29-v1 Cell 31 output (user-reported complete), preserve it, and author the read-only A3 audit. Do not rerun T29, substitute a ShanghaiTech cell, or run A4/A5 early.

### 0.8 T16b-v1 corrected full audit PASSED on lab — fold-1 D2 run accepted, 2026-11-04

**Evidence:** user-pasted output from `03_train_fold1.ipynb` Cell 18, build `T16b-v1`, preserved in `reports/t16b_v1_user_reported_output.txt` (8,260 B, SHA-256 `d701cd1127e395181c166d73da5f72ccd91bcfe2c49e4738228c6acb06607867`). This is user-reported lab evidence, not independent assistant access to the lab filesystem.

| audit quantity | result |
|---|---|
| final verdict | **T16b FULL AUDIT PASSED — 43/43 PASS** |
| checkpoint | `runs\fold1_d2_v1\best.pt`, 349,315,003 B, SHA-256 prefix `ace3500363bc623a` |
| checkpoint epoch | 5 |
| strict reload | PASS into 14-way Swin3D-T, 27,861,236 params |
| config comparison | JSON-normalized equality PASS; raw Python `==` False only from serialization/type representation |
| recomputed val video macro-F1 | **0.220418** |
| recomputed val accuracy | **0.267857 = 15/56** |
| confusion matrix | reproduced saved 14×14 exactly |
| per-video predictions | all 56 reproduced; max true-class probability diff `0.000e+00` |
| per-class metrics | precision/recall/F1/support reproduced saved JSON within 1e-5; support 4/class |
| validation identity | 56 videos / 415 clips / 4 per class; fingerprint `7c9245f2386c507e` |
| sampler/epoch logs | 15 epochs, 3,808 draws/epoch, seed `42+epoch`, 99 short pools, duplicate draws 411–430, early-stop patience honoured |
| GPU audit memory | free 14.521 GiB at start; peak allocated 1.332 GiB / reserved 1.572 GiB |
| test | 0 test clips tensorized; 1,251 test-role manifest rows present but never opened |
| writes | 0 run/data artefacts written by the audit |

**Additional audited findings from the confusion matrix.**
- Six classes have zero validation F1/recall at the selected checkpoint: **Abuse, Assault, Burglary, Explosion, Shooting, Vandalism**.
- Two classes are never predicted: **Abuse** and **Vandalism**.
- The model over-predicts **Stealing** (11/56 predictions) relative to its 4-video support; its precision is 0.273 while recall is 0.750.
- This is consistent with unstable generalisation / class collapse on a very small validation split, not evidence of a cache/checkpoint pipeline failure, because the full pixel-level validation reproduction passed.

**Timing/rounding notes.**
- T16b read `run_summary.json` total as **2047.0 s**; the earlier T15 console final wall line was **2048.9 s**. The difference is finalisation/printing after the summary timestamp, not a run mismatch.
- T16b printed epoch-val F1 sample SD **0.0397** from full-precision CSV values; the earlier hand-computed **0.0398** used rounded displayed epoch values.

**Interpretation remains unchanged:** the D2 protocol fix did **not** improve fold-1 validation versus exploratory T2 (0.220418 vs 0.284336; 15/56 vs 16/56). This is validation-selected, small-sample, and not a controlled one-factor ablation because the executed T2 source was unavailable. No test data was opened.

**Decision recorded (2026-11-04, user selected option c):** run both branches in a fixed order: **D2-compliant folds 2–4 first** to complete the four-fold D2 baseline, **then pre-declared validation-only fold-1 ablations**. The order is locked before seeing new fold results. Do not open test, do not use test metrics for selection, and do not rerun T15/T16/T16a/T16b merely to continue. The ablation list/protocol must be pre-declared before any ablation run.

**Next cell delivered:** `T17-v1` fold-2 D2 training, `thesis_context/train_cell19_fold2_d2.py`, 671 lines / 36,320 B, SHA-256 `705802a8a0f2d64141d4e49902dc9d4d939585ddf506c65bd7760cf1a10a0daa`. It is a fold-2 adaptation of the lab-completed T15-v1 recipe: `FOLD=2`, new run directory `runs\fold2_d2_v1`, expected 5,930 grid16 train candidates, 414 fixed eval_P2 validation clips, 98 short pools. Local verification only: `py_compile` PASS and source diff reviewed; no lab GPU run yet. Run as one new Cell 19 and paste full output.

### 0.8a Interpretation note — why the audited fold-1 score is weak, 2026-11-04

User asked whether the model is underfitting and whether UCF-Crime is still too small. The current evidence does **not** support classic underfitting as the primary description: training cross-entropy fell from 1.6400 to 0.0857 while validation macro-F1 stayed low and unstable. That pattern is more consistent with **overfitting / shortcut learning / poor generalisation**, although low training loss on inherited clip labels does not prove the model learned the true event semantics.

The effective supervised sample is small in independent videos, not in bytes or cached clips: fold 1 has **476 training videos = 34 videos/class**, 5,893 grid16 candidate clips, and 3,808 clip draws/epoch. Those draws reuse the same 476 video-level labels and source scenes; they are not 3,808 independent labelled examples. Validation is only **56 videos = 4/class**, so one video changes recall by 25 points and macro-F1 is heavily affected by the six zero-F1 classes.

Likely contributors, not yet isolated by controlled ablation:
1. **Weak clip labels:** UCF-Crime labels are video-level; a uniformly sampled 16-frame clip may contain no anomalous/event segment, so clip cross-entropy receives label noise.
2. **Domain shift:** Kinetics-400 pretraining is action-centric/trimmed; UCF-Crime is untrimmed surveillance with small actors, scene clutter, camera/viewpoint differences and long background periods.
3. **Short temporal context and mean-softmax aggregation:** a 16-frame window plus arithmetic mean over clips can dilute brief evidence and may miss context needed for semantically close classes.
4. **High capacity relative to independent videos:** 27.86M-parameter Swin3D-T can fit scene/clip shortcuts from 34 videos/class.
5. **Limited augmentation in the frozen-cache recipe:** temporal draw variation exists, but no new spatial appearance variation is created by the cached 224×224 tensors.
6. **Measurement noise/selection:** checkpoint-selected validation on 4 videos/class is noisy and optimistically biased; fold 1 alone is not a generalisation estimate.

This note does not change the locked plan: D2 folds 2–4 first, then pre-declared validation-only fold-1 ablations. No test access, no new lab run, and no claim that any listed cause is proven.

### 0.8b Discussion-only note — honest performance-improvement strategy, 2026-11-04

User asked for a discussion, not implementation, about how to improve performance the right/optimized way. User stated the goal is to show good performance, but not by a wrong method, and said they would have no problem if good results required not using pre-trained/pre-declared weights. This is not yet a protocol change or an ablation decision.

Discussion position to carry forward:
- Pretrained weights are not cheating when disclosed; with only 34 independent training videos/class, random initialisation is likely to hurt unless replaced by legitimate self-supervised pretraining on allowed training data or substantially more labelled data.
- Highest-leverage honest improvements are likely: more independent labelled videos; reducing inherited clip-label noise; better temporal context/pooling; stronger spatial/temporal augmentation; regularised fine-tuning; and strict validation-only model selection.
- Any change to frozen D2, cache policy, batch lock, pretrained initialization, or evaluation protocol must be explicitly recorded as a new protocol version before running; no silent deviation.
- Official test remains sealed; no test metric may guide selection. No seed/fold cherry-picking, no gate lowering, no production/webcam claim, no promised accuracy.
- Locked plan remains: D2 folds 2–4 first, then pre-declared validation-only fold-1 ablations. This discussion does not author or run code.

### 0.9 T17-v1 fold-2 D2 training COMPLETE and T18-v1 audit PASSED — fold-2 accepted, 2026-11-04

**Evidence:** user-pasted output from `03_train_fold1.ipynb` Cell 19, build `T17-v1`, preserved in `reports/t17_v1_user_reported_output.txt` (3,335 B, SHA-256 `710cc547d9a17b27887e1371e3036995883ffd85a3702009ad41043ae1d8d4ac`). This is user-reported lab evidence, not independent assistant access to the lab filesystem.

| quantity | result |
|---|---|
| verdict | **FOLD-2 D2 TRAINING COMPLETE** |
| run directory | `runs\fold2_d2_v1` |
| best epoch | **2** |
| best val video macro-F1 | **0.354167** |
| val accuracy at best | **0.357143 = 20/56** |
| epochs completed | **12**, early stopped |
| checkpoint | `best.pt`, **349,315,003 B** |
| total wall | **1647.2 s = 27.5 min** |
| train loss | first **1.6745**, last **0.0611** |
| epoch val F1 | min **0.1220**, max **0.3542**, mean **0.2174**, sample SD **0.0753** from rounded console values |
| peak GPU | **5.42 GiB allocated / 6.98 GiB reserved** |
| fold-2 train | **476 videos / 5,930 grid16 candidates / 98 short pools** |
| fold-2 val | **56 videos / 414 fixed eval_P2 clips**, fingerprint `f1f83fb6aa8d301b` |
| draws | **3,808/epoch = 952 batches of 4** |
| duplicate draws | **408–428/epoch**; analytic expectation for fold-2 short-pool histogram ≈ **420.8** |
| test | **0 clips tensorized**; sealed |

**Comparison with exploratory fold-2 (T4-v2).** T4-v2 reported macro-F1 **0.338956**, accuracy **18/56 = 0.321429**. T17-v1 reports **0.354167**, **20/56**: point-estimate delta **+0.015211 F1, +2 correct videos**. T18-v1 then accepted the fold-2 run 43/43, but this remains a validation-selected point estimate, not a controlled one-factor ablation or generalisation claim. The executed exploratory T4 source was not re-verified in this workspace; validation is checkpoint-selected and only 4 videos/class.

**Interpretation.** Fold-2 D2 point estimate is higher than exploratory fold-2, unlike fold-1 where D2 was lower. The four-fold D2 picture is still incomplete. The epoch curve is highly unstable: best at epoch 2, then ten non-improving epochs while training loss falls to 0.0611. This remains consistent with overfitting / shortcut learning / noisy weak-label generalisation, not classic underfitting.

**T18-v1 fold-2 audit PASSED 43/43 on the lab.** Evidence: user-pasted output from `03_train_fold1.ipynb` Cell 20, preserved in `reports/t18_v1_user_reported_output.txt` (8,349 B, SHA-256 `c9deaa74a7922011bd0609d86641d0b60d67a62c7267f1246e2666216b60273d`). Checkpoint SHA prefix `6f1dd09ad0e72607`, bytes 349,315,003, epoch 2, strict reload, JSON-normalized config equality, 56-video / 414-clip GPU validation, per-video predictions (max |prob diff| 0.000e+00), per-class metrics and 14×14 CM all reproduced. Sampler: 12 rows, 3,808 draws, seed 42+epoch, 98 short pools, duplicates 408–428 vs expected 420.8, changed long pools min 378. Audit peak 1.332/1.572 GiB; files written 0; test clips tensorized 0; 1,259 test-role manifest rows never opened. Timing note: `run_summary` total 1644.8 s vs T17 console 1647.2 s; different stopwatches/finalisation, both ≈27.4–27.5 min. Full-precision epoch-val F1 SD printed 0.0752; earlier rounded-console estimate was 0.0753. **Duplicate-paste provenance:** a later user message re-pasted this same T18 output; it was compared with the saved report and is byte-for-byte identical (same 8,349 B / SHA-256), so it is not a second audit run and does not change the accepted state.

**Audited fold-2 per-class finding:** only **RoadAccidents** and **Shooting** have zero validation F1/recall. **RoadAccidents** is never predicted. Over-predicted classes include **Burglary** (12/56 predictions), **Arrest** and **Assault** (8 each). This is less collapsed than fold-1 but still unstable and small-sample.

**Historical delivery note (closed by §0.10):** `T19-v1` fold-3 D2 training was then delivered as `thesis_context/train_cell21_fold3_d2.py` and completed on Cell 21; see §0.10 for the user-reported result and the current T20 audit step. Do not rerun T19.

### 0.10 T19-v1 fold-3 D2 training COMPLETE and T20-v1 audit PASSED — fold-3 accepted, 2026-11-04

**Evidence:** user-pasted output from `03_train_fold1.ipynb` Cell 21, build `T19-v1`, preserved in `reports/t19_v1_user_reported_output.txt` (5,111 B, SHA-256 `ba94911e03819d87073e3d536bdefc56103b5ee43fe6a58fcab24f14f73f403a`). The saved report was diffed against the paste and is byte-for-byte identical. This is user-reported lab evidence, not independent assistant access to the lab filesystem.

| quantity | result |
|---|---|
| verdict | **FOLD-3 D2 TRAINING COMPLETE** |
| run directory | `runs\fold3_d2_v1` |
| best epoch | **16** |
| best val video macro-F1 | **0.343032** |
| val accuracy at best | **0.339286 = 19/56** |
| epochs completed | **26**, early stopped |
| checkpoint | `best.pt`, **349,315,003 B** |
| total wall | **3523.3 s = 58.7 min** |
| train loss | first **1.6739**, last **0.0539** |
| epoch val F1 | min **0.1307**, max **0.3430**, mean **0.2270**, sample SD **0.0520** from rounded console values |
| peak GPU | **5.42 GiB allocated / 6.98 GiB reserved** |
| fold-3 train | **476 videos / 5,987 grid16 candidates / 91 short pools** |
| fold-3 val | **56 videos / 409 fixed eval_P2 clips**, fingerprint `a3143a42a18ae038` |
| draws | **3,808/epoch = 952 batches of 4** |
| duplicate draws | **377–399/epoch**; analytic expectation for fold-3 short-pool histogram ≈ **389.0** |
| test | **0 clips tensorized**; sealed |

**Comparison with exploratory fold-3 (T6-v1).** T6-v1 reported macro-F1 **0.263116**, accuracy **15/56 = 0.267857**. T19-v1 reports **0.343032**, **19/56**: point-estimate delta **+0.079916 F1, +4 correct videos**. T20-v1 then accepted the fold-3 run 43/43, but this remains a validation-selected point estimate, not a controlled one-factor ablation or generalisation claim. The executed exploratory T6 source was not re-verified in this workspace; validation is checkpoint-selected and only 4 videos/class.

**T20-v1 fold-3 audit PASSED 43/43 on the lab.** Evidence: user-pasted output from `03_train_fold1.ipynb` Cell 22, preserved in `reports/t20_v1_user_reported_output.txt` (8,435 B, SHA-256 `9e90e1e3bdcf8cf961960c3af5188f3337157af3d50f8d76f39bdaff9ffbc4c1`). The saved report was diffed against the paste and is byte-for-byte identical. Checkpoint SHA prefix `9e46153c67dfd8f7`, bytes 349,315,003, epoch 16, strict reload, JSON-normalized config equality, 56-video / 409-clip GPU validation, per-video predictions (max |prob diff| 0.000e+00), per-class metrics and 14×14 CM all reproduced. Sampler: 26 rows, 3,808 draws, seed 42+epoch, 91 short pools, duplicates 377–399 vs expected 389.0, changed long pools min 385. Audit peak 1.332/1.576 GiB; files written 0; test clips tensorized 0; 1,233 test-role manifest rows never opened. Timing note: `run_summary` total 3521.3 s vs T19 console 3523.3 s; different stopwatches/finalisation, both ≈58.7 min.

**Audited fold-3 per-class finding:** only **Fighting** has zero validation F1/recall. No class is never predicted. Over-predicted classes include **Arrest**, **RoadAccidents** and **Stealing** (9/56 predictions each). Local CM recompute: Σ=56, correct=19, accuracy 0.339286, macro-F1 0.34303157.

**Historical delivery note (closed by §0.11/§0.12):** `T21-v1` fold-4 D2 training was delivered as `thesis_context/train_cell23_fold4_d2.py`, completed on Cell 23, and audit-accepted by T22-v1 on Cell 24. Do not rerun T21 or T22.

### 0.11 T21-v1 fold-4 D2 training COMPLETE — T22-v1 audit subsequently PASSED (§0.12), 2026-11-04

**Evidence:** user-pasted output from `03_train_fold1.ipynb` Cell 23, build `T21-v1`, preserved in `reports/t21_v1_user_reported_output.txt` (3,448 B, SHA-256 `a6a43bba0c9fdda47818b4c67b20280f732988da8f5e82bb1c5f9d2e47003cde`). The saved report was diffed against the paste and is byte-for-byte identical. This is user-reported lab evidence, not independent assistant access to the lab filesystem.

| quantity | result |
|---|---|
| verdict | **FOLD-4 D2 TRAINING COMPLETE** |
| run directory | `runs\fold4_d2_v1` |
| best epoch | **3** |
| best val video macro-F1 | **0.246887** |
| val accuracy at best | **0.250000 = 14/56** |
| epochs completed | **13**, early stopped |
| checkpoint | `best.pt`, **349,315,003 B** |
| total wall | **1782.3 s = 29.7 min** |
| train loss | first **1.6513**, last **0.1184** |
| epoch val F1 | min **0.0753**, max **0.2469**, mean **0.1680**, sample SD **0.0484** from rounded console values |
| peak GPU | **5.42 GiB allocated / 6.98 GiB reserved** |
| fold-4 train | **476 videos / 5,959 grid16 candidates / 91 short pools** |
| fold-4 val | **56 videos / 427 fixed eval_P2 clips**, fingerprint `e2080699d3aaec54` |
| draws | **3,808/epoch = 952 batches of 4** |
| duplicate draws | **367–388/epoch**; analytic expectation for fold-4 short-pool histogram ≈ **378.5** |
| test | **0 clips tensorized**; sealed |

**Comparison with exploratory fold-4 (T8-v1).** T8-v1 reported macro-F1 **0.206473**, accuracy **13/56 = 0.232143**. T21-v1 reports **0.246887**, **14/56**: point-estimate delta **+0.040414 F1, +1 correct video**. This was not audit-accepted at training time; T22-v1 subsequently passed 43/43 (§0.12). It is still not a controlled one-factor ablation or a generalisation claim. The executed exploratory T8 source was not re-verified in this workspace; validation is checkpoint-selected and only 4 videos/class.

**Historical next-step note (closed by §0.12):** the delivered `T22-v1` read-only fold-4 audit ran as Cell 24 and PASSED 43/43 on the user-pasted lab output. Do not rerun T22 or T21. The current next step is the four-fold D2 summary (`T23-v1`, Cell 25), not ablations.

### 0.12 T22-v1 fold-4 audit PASSED — all four D2 folds accepted; T23-v1 summary subsequently PASSED (§0.13), 2026-11-04

**Evidence:** user-pasted output from `03_train_fold1.ipynb` Cell 24, build `T22-v1`, preserved in `reports/t22_v1_user_reported_output.txt` (8,384 B, SHA-256 `7099c63217c77f4e537179e440194a505a1b4780c7d610c4470e84386e25dd96`). The saved report was diffed against the paste and is byte-for-byte identical. This is user-reported lab evidence, not independent assistant access to the lab filesystem.

| quantity | result |
|---|---|
| verdict | **T22 FULL AUDIT PASSED — 43/43** |
| audited run | `runs\fold4_d2_v1`, training build `T21-v1` |
| checkpoint | `best.pt`, 349,315,003 B, SHA-256 prefix `97dfdd562eb126e3` |
| best epoch | **3** |
| recomputed val macro-F1 | **0.246887239744** |
| recomputed val accuracy | **0.250000 = 14/56** |
| confusion matrix | 14×14 exact; Σ=56; trace=14; support 4/class |
| predictions | 56 unique videos; max true-class probability diff **0.0** |
| config equality | JSON-normalized identical; raw Python `==` False (tuple/list serialization), same closed T16 issue |
| early stop | best epoch 3, 10 non-improving epochs, stopped at 13; patience honoured |
| sampler | 13 rows × 3,808 draws; seed=42+epoch; 91 short pools; duplicate draws 367–388; 13 unique selections/orders |
| validation identity | 56 videos / 427 fixed eval_P2 clips; fingerprint `e2080699d3aaec54`; 427 clips used once |
| test | **1,198 test-role manifest rows never opened; 0 test clips tensorized** |
| audit writes | **0 files written** |
| GPU | free 14.521/15.992 GiB; audit peak 1.332 GiB allocated / 1.572 GiB reserved |

**Audited fold-4 per-class finding:** zero validation F1/recall for **Assault**, **RoadAccidents**, **Stealing**; **Assault is never predicted** (column sum 0). Over-predicted classes: **Vandalism 12**, **Explosion 8**, **Shooting 7**, **Abuse 6**. Local CM recompute from the pasted matrix: Σ=56, correct=14, accuracy 0.250000, macro-F1 0.246887239744.

**All four D2-compliant folds are now audit-accepted (user-reported 43/43 each):**

| Fold | Run | Trainer / audit | Best epoch | Val macro-F1 | Correct | Ckpt SHA16 |
|---|---|---|---:|---:|---:|---|
| 1 | `runs\fold1_d2_v1` | T15-v1 / T16b-v1 | 5 | 0.220418 | 15/56 | `ace3500363bc623a` |
| 2 | `runs\fold2_d2_v1` | T17-v1 / T18-v1 | 2 | 0.354167 | 20/56 | `6f1dd09ad0e72607` |
| 3 | `runs\fold3_d2_v1` | T19-v1 / T20-v1 | 16 | 0.343032 | 19/56 | `9e46153c67dfd8f7` |
| 4 | `runs\fold4_d2_v1` | T21-v1 / T22-v1 | 3 | 0.246887 | 14/56 | `97dfdd562eb126e3` |

**Four-fold arithmetic from the audited confusion matrices (subsequently re-read from lab artefacts and confirmed by T23-v1, §0.13):** mean fold macro-F1 **0.291126 ± 0.067392** sample SD; mean fold video accuracy **0.303571 ± 0.052570**; pooled fold-validation correct **68/224 = 0.303571**. Compared with exploratory non-D2 T10 (mean F1 0.273221, mean accuracy 0.276786, 62/224), the D2 point estimates are **+0.017906 F1 / +0.026786 accuracy / +6 correct videos**. This is **not** a controlled one-factor ablation: exploratory T2/T4/T6/T8 sources were not re-verified, validation is checkpoint-selected, and each fold has only 56 validation videos (4/class). No test data was opened.

**Historical next-step note (closed by §0.13):** the delivered `T23-v1` read-only four-fold D2 summary ran as Cell 25 and PASSED 62/62 on the user-pasted lab output. Do not rerun T23. The current next step is approval of the pre-declared `ABL-F1-v1` fold-1 validation-only ablation protocol before any ablation code is executed.

### 0.13 T23-v1 four-fold D2 summary PASSED — ABL-F1-v1 protocol delivered, 2026-11-04

**Evidence:** user-pasted output from `03_train_fold1.ipynb` Cell 25, build `T23-v1`, preserved in `reports/t23_v1_user_reported_output.txt` (10,433 B, SHA-256 `ebfbecb31287cfdbd823afb4ec5c18d4492c76c7b276db176d7d2a1120726e23`). This is user-reported lab evidence, not independent assistant access to the lab filesystem.

| quantity | result |
|---|---|
| verdict | **T23 FOUR-FOLD D2 SUMMARY PASSED — 62/62** |
| inputs | only the four accepted D2 run directories; no cache pixels, no GPU, no training |
| writes | **0 files written** |
| test | **0 test clips tensorized; official test sealed** |
| per-fold gates | build/fold/status, D2 policies, test-unused declaration, class order, checkpoint bytes/prefix, validation identity, best epoch/epoch count, patience, no test metric in epoch log, sampler rows/draws/seeds/short pools, duplicate draws, CM identity, CM metrics, per-class JSON, prediction JSON |
| pooled correct | **68/224 fold-validation instances** |

**Lab-recomputed four-fold D2 validation summary:**

| Fold | Build | Best epoch | Epochs | Macro-F1 | Accuracy | Correct | Val clips |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | T15-v1 | 5 | 15 | 0.220418 | 0.267857 | 15/56 | 415 |
| 2 | T17-v1 | 2 | 12 | 0.354167 | 0.357143 | 20/56 | 414 |
| 3 | T19-v1 | 16 | 26 | 0.343032 | 0.339286 | 19/56 | 409 |
| 4 | T21-v1 | 3 | 13 | 0.246887 | 0.250000 | 14/56 | 427 |

- Mean fold macro-F1: **0.291126 ± 0.067392** sample SD, n=4 folds.
- Mean fold video accuracy: **0.303571 ± 0.052570** sample SD, n=4 folds.
- Pooled fold-validation accuracy: **68/224 = 0.303571**.
- Pooled CM macro-F1, descriptive over fold-validation instances: **0.302276**.
- 224 fold-validation instances are not 224 independent unique videos; validation union is 200.
- Checkpoint-selected validation is optimistically biased; this is not a test estimate.

**Per-class mean D2 validation F1 across folds (from T23):** Shoplifting **0.646**, Stealing **0.441**, Normal_Videos_event **0.438**, Robbery **0.365**, Arrest **0.355**, Arson **0.279**, Fighting **0.258**, Explosion **0.250**, Burglary **0.249**, Vandalism **0.229**, Abuse **0.206**, RoadAccidents **0.138**, Shooting **0.117**, Assault **0.104**. Weakest mean classes: Assault, Shooting, RoadAccidents. Strongest: Shoplifting.

**Honest comparison with exploratory T10:** exploratory mean F1 **0.273220 ± 0.054778**, mean accuracy **0.276786 ± 0.037173**, 62/224. D2 mean F1 **0.291126 ± 0.067392**, mean accuracy **0.303571 ± 0.052570**, 68/224. Delta **+0.017906 F1 / +0.026786 accuracy / +6 correct videos**. This is not a controlled one-factor ablation: executed exploratory T2/T4/T6/T8 sources were not re-verified, validation is checkpoint-selected, and each fold has only 56 validation videos (4/class). No generalisation claim.

**Pre-declared ablation protocol locked:** `thesis_context/fold1_ablation_protocol_v1.md` (9,948 B, SHA-256 `6a14b8f3396f6b02d852cc87d54ef70a0770ca49e690a19effe04d6e4b0c2d4e`), protocol ID `ABL-F1-v1`. It was written before any ablation executed. The user then delegated the final choice with “do whats best”; the assistant approved it as written and locked it (§0.14). Fixed ladder: A1 warm-up 6 epochs; A2 backbone LR 3e-5; A3 partial freeze (`patch_embed`, `features[0]`, `features[1]` frozen); A4 label smoothing 0.1; A5 clip-level mixup alpha 0.2. All are fold-1 validation-only, one-factor changes from accepted T15 baseline, with fixed D2 substrate, new run directories, read-only audits, and a pre-declared promotion rule: macro-F1 at least +0.020 over baseline and correct count not below 15/56. No official test access is authorized. If no candidate passes, baseline remains. If a candidate is promoted, a new recipe lock and any four-fold confirmation must be pre-declared separately before test consideration.

**Historical next-step note (closed by §0.14):** the user delegated the protocol choice with “do whats best”; the assistant approved `ABL-F1-v1` as written and delivered exactly one A1 trainer cell (`T24-v1`, Cell 26). Do not deliver A2–A5 before A1 and its audit are complete. Do not edit/delete accepted runs, do not rerun T15–T23, and do not open official test.

### 0.14 ABL-F1-v1 locked by user delegation — T24-v1 A1 longer warm-up delivered, 2026-11-04

**Decision evidence:** after T23-v1 passed, the assistant asked whether to approve `ABL-F1-v1` as written, amend it, or discuss only. The user answered **“do whats best”**. This is recorded as delegation of the protocol choice, not as a new scientific result. The assistant approved the protocol as written because it is pre-declared, validation-only, one-factor-at-a-time, and keeps official test sealed. At lock time no ablation had run yet; subsequently A1 and A2 were executed and audited.

**Locked protocol:** `thesis_context/fold1_ablation_protocol_v1.md`, 9,948 B, SHA-256 `6a14b8f3396f6b02d852cc87d54ef70a0770ca49e690a19effe04d6e4b0c2d4e`. Fixed ladder: A1 warm-up 6; A2 backbone LR 3e-5; A3 partial freeze (`patch_embed`, `features[0]`, `features[1]` frozen; torchvision `swin3d_t` uses `features`, not `blocks`); A4 label smoothing 0.1; A5 clip-level mixup alpha 0.2 with separate mixup RNG seed rule `42 + 200000 + epoch`. Promotion rule: audited macro-F1 at least +0.020 over T15 baseline and correct count not below 15/56; otherwise baseline remains. No post-hoc additions/metric changes. No official test access.

**Delivered next trainer:** `thesis_context/train_cell26_fold1_abl_a1_warmup6.py` (`T24-v1`), 675 lines / 36,595 B, SHA-256 `8ccd1d2834576a1adeb0709c6a5a377446d432ba72e3f86645cfe8bcd7f173d5`. It is a guarded one-factor derivation from accepted T15-v1: only `WARMUP_EPOCHS` changes from 3 to 6 for training behaviour; build/run-directory/protocol metadata and printed verdict are updated. New run directory: `runs\fold1_abl_v1_a1_warmup6`. It refuses if that directory exists, writes only inside that new directory, keeps D2 grid16 train / fixed eval_P2 val, batch 4 bf16, AdamW head 1e-3 / backbone 1e-4, wd 0.05, max 50 epochs, patience 10, val video macro-F1 selection, and test excluded.

**Local verification only:** `py_compile` PASS; guarded-derivation equality from T15 PASS; AST/static constants PASS (`T24-v1`, fold 1, seed 42, epochs 50, warm-up 6, patience 10, head LR 1e-3, backbone LR 1e-4, wd 0.05, batch 4, protocol SHA embedded); scheduler endpoint sanity PASS (warm-up 5,712 steps, total 47,600 steps, final factor 0). No lab GPU run yet.

**Historical current-state note (closed by §0.16):** user reported `T24-v1` A1 running on Cell 26, then supplied the full completion output. A1 training is COMPLETE user-reported; T25-v1 read-only A1 audit is delivered for Cell 27, lab pending. Do not run A2–A5 until the A1 audit is accepted. Official test remains sealed.

### 0.15 T24-v1 A1 was running (user-reported) — user requests full honest performance-improvement campaign, 2026-11-04

**Evidence:** user message: “run hocche. er por ki korbo? ucf crime e video swin er performance valo korar jonno ja ja kora lage ta korte chai ami”. This recorded that Cell 26/T24-v1 was running and that the user wants all legitimate steps needed to improve UCF-Crime Video Swin performance. It was not a completion result; the completion output is recorded in §0.16.

**Immediate rule at that time (closed by §0.16):** let A1 finish, paste the full Cell 26 output, then run the read-only A1 audit before A2 or any ladder comparison. The A1 completion output has now been supplied; the next delivered cell is T25-v1 Cell 27.

**Locked near-term path:** finish `ABL-F1-v1` exactly as pre-declared: A1 audit → A2 trainer/audit → A3 trainer/audit → A4 trainer/audit → A5 trainer/audit → read-only ladder summary → promotion rule. No post-hoc ablation additions, no metric switching, no official test. If a candidate is promoted, lock the recipe and pre-declare any four-fold validation confirmation before test consideration.

**Broader honest performance campaign requested (strategy only, not yet a protocol):** if the regularisation/optimisation ladder is insufficient, the next pre-declared phases should target the most likely bottlenecks in order:
1. **Video-level / weak-label learning:** reduce inherited clip-label noise with MIL / attention / top-k video pooling or video-level loss, because UCF-Crime labels are video-level and many clips may not contain the event.
2. **Temporal context:** test longer or multi-scale temporal context beyond the current 16-frame clip, subject to a new cache/VRAM/budget protocol.
3. **Surveillance-aware training-only augmentation:** add honest train-only spatial/photometric augmentation or domain robustness steps, without touching validation/test or leaking cache identity.
4. **Data quality / leakage / labels:** review unreviewed pHash candidates, improve source-disjointness evidence, and consider more independent labelled videos or label cleaning if feasible. More independent videos are likely higher leverage than more epochs on the same 476 fold-1 videos.
5. **Initialisation / pretraining changes last:** random init, alternative pretrained weights, or legitimate self-supervised pretraining only under a disclosed protocol; do not assume pretrained is cheating, but do not hide initialisation.

All future phases must be written as new pre-declared validation-only protocols before execution, one cell/command at a time, with audits and preserved negative results. No accuracy promise. Official test remains sealed until one final scoring after the recipe is locked.

### 0.16 T24-v1 A1 training COMPLETE — T25-v1 audit subsequently PASSED (§0.17), 2026-11-04

**Evidence:** user-pasted output from `03_train_fold1.ipynb` Cell 26, build `T24-v1`, preserved in `reports/t24_v1_user_reported_output.txt` (4,269 B, SHA-256 `c4465011b949d03f81fd03eb8339cee51a709dcf09a5dc0ea1908f183b55cd94`). The saved report was diffed against a fresh paste copy and is byte-for-byte identical. This is user-reported lab evidence, not independent assistant access to the lab filesystem.

| quantity | result |
|---|---|
| verdict | **ABL-F1-v1 A1 TRAINING COMPLETE** |
| run directory | `runs\fold1_abl_v1_a1_warmup6` |
| ablation | A1 longer warm-up: `WARMUP_EPOCHS = 6` vs T15 baseline 3 |
| best epoch | **9** |
| best val video macro-F1 | **0.228422** |
| val accuracy at best | **0.250000 = 14/56** |
| epochs completed | **19**, early stopped |
| checkpoint | `best.pt`, **349,315,387 B** (384 B larger than T15 due added protocol metadata) |
| total wall | **2587.1 s = 43.1 min** |
| train loss | first **2.0051**, last **0.1134** |
| epoch val F1 | min **0.0907**, max **0.2284**, mean **0.1641**, sample SD **0.0337** from rounded console values |
| peak GPU | **5.42 GiB allocated / 6.98 GiB reserved** |
| fold-1 train | **476 videos / 5,893 grid16 candidates / 99 short pools** |
| fold-1 val | **56 videos / 415 fixed eval_P2 clips**, fingerprint `7c9245f2386c507e` |
| draws | **3,808/epoch = 952 batches of 4** |
| duplicate draws | **411–430/epoch**; analytic expectation ≈ **421.1** |
| test | **0 clips tensorized**; sealed |

**Comparison with accepted T15 baseline (confirmed by T25 audit, §0.17):** T15 baseline macro-F1 **0.220418470418**, accuracy **15/56**. T24 A1 reports **0.228422**, **14/56**: delta **+0.008004 F1, −1 correct video**. Under the pre-declared `ABL-F1-v1` promotion rule, A1 is **not promotable**: the macro-F1 margin is below **+0.020** and the correct-video count is below baseline **15/56**. This does not stop the locked ladder; A2 follows after the A1 audit is accepted. No test data was opened.

**Historical next-step note (closed by §0.17):** the delivered `T25-v1` read-only A1 audit ran as Cell 27 and PASSED 46/46 on the user-pasted lab output. A1 is audit-accepted but NOT promotable. Do not rerun T25 or T24. The current next step is the delivered A2 trainer (`T26-v1`, Cell 28).

### 0.17 T25-v1 A1 audit PASSED — A1 accepted but NOT promotable; T26-v1 A2 subsequently completed (§0.18), 2026-11-04

**Evidence:** user-pasted output from `03_train_fold1.ipynb` Cell 27, build `T25-v1`, preserved in `reports/t25_v1_user_reported_output.txt` (8,892 B, SHA-256 `6398ecc38bdd9d8233ed95c7c6da9265c030c85b670dfe14c3a6face51e41c20`). The saved report was diffed against the paste and is byte-for-byte identical. This is user-reported lab evidence, not independent assistant access to the lab filesystem.

| quantity | result |
|---|---|
| verdict | **T25 A1 FULL AUDIT PASSED — 46/46** |
| audited run | `runs\fold1_abl_v1_a1_warmup6`, training build `T24-v1` |
| checkpoint | `best.pt`, 349,315,387 B, SHA-256 prefix `43f2815295d663e9` |
| best epoch | **9** |
| recomputed val macro-F1 | **0.228421974851** |
| recomputed val accuracy | **0.250000 = 14/56** |
| confusion matrix | 14×14 exact; Σ=56; trace=14; support 4/class |
| predictions | 56 unique videos; max true-class probability diff **0.0** |
| config equality | JSON-normalized identical; raw Python `==` False (tuple/list serialization), same closed T16 issue |
| early stop | best epoch 9, 10 non-improving epochs, stopped at 19; patience honoured |
| sampler | 19 rows × 3,808 draws; seed=42+epoch; 99 short pools; duplicate draws 411–430; 19 unique selections/orders |
| validation identity | 56 videos / 415 fixed eval_P2 clips; fingerprint `7c9245f2386c507e`; 415 clips used once |
| test | **1,251 test-role manifest rows never opened; 0 test clips tensorized** |
| audit writes | **0 files written** |
| GPU | free 14.521/15.992 GiB; audit peak 1.332 GiB allocated / 1.572 GiB reserved |

**Audited A1 per-class finding:** zero validation F1/recall for **Abuse**, **Assault**, **Burglary**, **Explosion**, **Robbery**, **Shooting**. **Assault** and **Shooting** are never predicted (column sum 0). Over-predicted classes: **Arrest 11**, **Fighting 7**, **Shoplifting 7**, **Vandalism 5**. Local CM recompute: Σ=56, correct=14, accuracy 0.250000, macro-F1 0.228421974851.

**Pre-declared promotion outcome:** baseline T15 macro-F1 0.220418470418 / 15 correct; A1 macro-F1 0.228421974851 / 14 correct. Delta **+0.008003504432 F1, −1 correct video**. A1 is **NOT promotable** because delta F1 < +0.020 and correct count < 15/56. The locked ladder continues; A1 promotion is not required to continue.

**Delivered next trainer:** `thesis_context/train_cell28_fold1_abl_a2_backbone_lr3e5.py` (`T26-v1`), 675 lines / 36,635 B, SHA-256 `5d79570f55ef37e11a6dd870f390af910925b02a2acbc802f3c170f49c27c2e2`. It is a guarded one-factor derivation from accepted T15-v1: only `BACKBONE_LR` changes from `1e-4` to `3e-5` for training behaviour; warm-up remains 3 epochs, head LR remains `1e-3`, and build/run-directory/protocol metadata and printed verdict are updated. New run directory: `runs\fold1_abl_v1_a2_backbone_lr3e5`. It refuses if that directory exists, writes only inside that new directory, keeps D2 grid16 train / fixed eval_P2 val, batch 4 bf16, AdamW, wd 0.05, max 50 epochs, patience 10, val video macro-F1 selection, and test excluded.

**Local verification only:** `py_compile` PASS; guarded-derivation equality from T15 PASS; AST/static constants PASS (`T26-v1`, fold 1, seed 42, epochs 50, warm-up 3, patience 10, head LR 1e-3, backbone LR 3e-5, wd 0.05, batch 4, protocol SHA embedded); scheduler endpoint sanity PASS (warm-up 2,856 steps, total 47,600 steps, final factor 0). No lab GPU run yet.

**Historical next-step note (closed by §0.20):** `T26-v1` A2 ran as Cell 28 and completed; `T27-v1` A2 audit ran as Cell 29 and passed 46/46; `T28-v1` architecture diagnostic ran as Cell 30 and completed. Do not rerun T26/T27/T28. The current next step is an explicit A3 freeze-policy reconciliation decision before any A3 trainer is delivered.

### 0.18 T26-v1 A2 training COMPLETE — subsequently audited by T27-v1 (§0.19), 2026-11-04

**Evidence:** user-pasted output from `03_train_fold1.ipynb` Cell 28, build `T26-v1`, preserved in `reports/t26_v1_user_reported_output.txt` (3,938 B, SHA-256 `88e6984f7c37e2240303301c8332d3c23bb3f5240adff60b14085299350e54cc`). The saved report was diffed against a fresh paste copy and is byte-for-byte identical. This is user-reported lab evidence, not independent assistant access to the lab filesystem.

| quantity | result |
|---|---|
| verdict | **ABL-F1-v1 A2 TRAINING COMPLETE** |
| run directory | `runs\fold1_abl_v1_a2_backbone_lr3e5` |
| ablation | A2 lower backbone LR: `BACKBONE_LR = 3e-5` vs T15 baseline `1e-4` |
| best epoch | **6** |
| best val video macro-F1 | **0.246609** |
| val accuracy at best | **0.267857 = 15/56** |
| epochs completed | **16**, early stopped |
| checkpoint | `best.pt`, **349,315,387 B** |
| total wall | **2185.1 s = 36.4 min** |
| train loss | first **2.0689**, last **0.0293** |
| epoch val F1 | min **0.1316**, max **0.2466**, mean **0.2005**, sample SD **0.0309** from rounded console values |
| peak GPU | **5.42 GiB allocated / 6.98 GiB reserved** |
| fold-1 train | **476 videos / 5,893 grid16 candidates / 99 short pools** |
| fold-1 val | **56 videos / 415 fixed eval_P2 clips**, fingerprint `7c9245f2386c507e` |
| draws | **3,808/epoch = 952 batches of 4** |
| duplicate draws | **411–430/epoch**; analytic expectation ≈ **421.1** |
| test | **0 clips tensorized**; sealed |

**Provisional comparison with accepted T15 baseline (pending T27 audit):** T15 baseline macro-F1 **0.220418470418**, accuracy **15/56**. T26 A2 reports **0.246609**, **15/56**: delta **+0.026191 F1, 0 correct-video change**. If these values audit-confirm, A2 is **promotable** under the pre-declared `ABL-F1-v1` rule because the macro-F1 margin is at least **+0.020** and the correct-video count is not below baseline **15/56**. This is still validation-only, checkpoint-selected, and not a test estimate. Promotion does not stop the locked ladder; A3 still follows after the A2 audit is accepted. No test data was opened.

**Historical next-step note (closed by §0.19):** `T27-v1` ran as Cell 29 and passed 46/46. A2 is now audit-accepted and promotable under the locked rule. Do not rerun T27. A3 trainer delivery is paused because the locked A3 module list does not match the actual torchvision `swin3d_t` feature map; the current next step is `T28-v1` read-only architecture diagnostic (Cell 30).

### 0.19 T27-v1 A2 audit PASSED — A2 audited PROMOTABLE; A3 architecture diagnostic subsequently completed (§0.20), 2026-11-04

**Evidence:** user-pasted output from `03_train_fold1.ipynb` Cell 29, build `T27-v1`, preserved in `reports/t27_v1_user_reported_output.txt` (8,818 B, SHA-256 `ea2d3ab7b8bd92e7a13ff877c154dbbd310e4123dfde73db7eb83ba1d21dfcce`). A cache copy made from the saved report bytes is byte-identical; this is a copy check, not an independent re-transcription. This remains user-reported lab evidence, not independent assistant access to the lab filesystem.

| audit quantity | result |
|---|---|
| verdict | **T27 A2 FULL AUDIT PASSED**, checks **46/46** |
| target run | `runs\fold1_abl_v1_a2_backbone_lr3e5`, build `T26-v1` |
| checkpoint | `best.pt`, **349,315,387 B**, SHA16 `95e3cf674571926b` |
| best epoch / epochs | **6 / 16**, early stop True, 10 stale epochs |
| recomputed macro-F1 | **0.246609** (CM-derived exact **0.24660894660894664**) |
| recomputed accuracy | **15/56 = 0.267857** |
| confusion matrix | Σ **56**, trace **15**, 14×14 exact reproduction |
| max true-class probability diff | **0.0** |
| config equality | JSON-normalized identical; raw Python `==` False, known serialization/type representation |
| sampler | 16×3,808 draws, seed `42+epoch`, 99 short pools, duplicate draws 411–430, min changed long pools 377 |
| validation identity | 56 videos / 415 fixed eval_P2 clips, fingerprint `7c9245f2386c507e` |
| test | 1,251 test-role manifest rows present but never opened; 0 test clips tensorized |
| writes / audit VRAM | **0 files written**; peak allocated **1.332 GiB**, reserved **1.572 GiB** |

**Audited A2 per-class findings:** zero F1 for **Assault, Burglary, Normal_Videos_event, Shooting**. Never predicted: **Assault** only. Predicted counts: Abuse 1, Arrest 5, Arson 7, Assault 0, Burglary 3, Explosion 2, Fighting 6, Normal_Videos_event 2, RoadAccidents 6, Robbery 1, Shooting 3, Shoplifting 6, Stealing 8, Vandalism 6. Compared with A1, A2 reduces zero-F1 classes from six to four and restores one correct video relative to A1, but it still does not solve the weak-class problem.

**Promotion outcome:** accepted T15 baseline macro-F1 **0.220418470418**, correct **15/56**. Audited A2 macro-F1 **0.246608946609**, correct **15/56**. Delta **+0.026190476190 F1**, correct delta **0**. A2 satisfies the pre-declared rule: delta ≥ **+0.020** and correct ≥ **15/56**. Therefore **A2 is audit-accepted and PROMOTABLE**, validation-only. It is the current leading ablation, but the locked ladder is not stopped; A3–A5 and their audits still precede the ladder summary. No official test was opened and no test estimate is claimed.

**A3 delivery blocker (new finding):** while preparing A3, local CPU verification with torchvision 0.29.2 and upstream source inspection for v0.29.1 showed that `swin3d_t.features` is **not** a four-stage sequence. For depths `[2,2,6,2]`, it contains **seven** children: stage, PatchMerging, stage, PatchMerging, stage, PatchMerging, stage. The locked ABL-F1-v1 A3 text says to freeze `patch_embed`, `features[0]`, `features[1]` and train `features[2]`, `features[3]`, `norm`, head. That text assumed four stage children and is inconsistent with the actual module map. The protocol file is execution-locked and was **not** edited. No A3 trainer was delivered or run.

**Historical next-step note (closed by §0.20):** `T28-v1` ran as Cell 30 and completed on the lab. The actual feature map is confirmed. Do not rerun T28. The current next step is an explicit A3 freeze-policy reconciliation decision; no A3 trainer has been delivered.

### 0.20 T28-v1 lab architecture diagnostic COMPLETE — A3-P2-v1 subsequently approved (§0.21), 2026-11-04

**Evidence:** user-pasted output from `03_train_fold1.ipynb` Cell 30, build `T28-v1`, preserved in `reports/t28_v1_user_reported_output.txt` (2,290 B, SHA-256 `e5e3f8b8956ef9f21e7bc0d107d0c0383dbf703bb52c4553a43f9f187912af9e`). Lab environment: torch 2.14.1+cu126 / torchvision 0.29.1+cu126. The diagnostic wrote 0 files, ran 0 training steps, and tensorized 0 test clips.

**Lab-confirmed `swin3d_t` 14-way substrate:** total parameters **27,861,236**. `model.features` has **7** children:

| index | module | params |
|---|---|---:|
| `features[0]` | Sequential (Swin stage 1) | 238,890 |
| `features[1]` | PatchMerging | 74,496 |
| `features[2]` | Sequential (Swin stage 2) | 920,148 |
| `features[3]` | PatchMerging | 296,448 |
| `features[4]` | Sequential (Swin stage 3) | 10,829,304 |
| `features[5]` | PatchMerging | 1,182,720 |
| `features[6]` | Sequential (Swin stage 4) | 14,297,424 |

**Illustrative freeze counts from the lab diagnostic (not approved policies):**

| policy | frozen modules | trainable | frozen | trainable prefixes |
|---|---|---:|---:|---|
| P1 locked literal freeze list only | `patch_embed`, `features[0]`, `features[1]` | 27,538,346 | 322,890 | `features.2–6`, `head`, `norm` |
| P2 first two actual Swin stages + associated PatchMerging | `patch_embed`, `features[0]`, `features[1]`, `features[2]`, `features[3]` | 26,321,750 | 1,539,486 | `features.4–6`, `head`, `norm` |
| P3 first two actual Swin stages only | `patch_embed`, `features[0]`, `features[2]` | 26,692,694 | 1,168,542 | `features.1`, `features.3–6`, `head`, `norm` |

**Decision required:** the locked ABL-F1-v1 A3 wording assumed four stage children and is not directly implementable as an intent-preserving partial freeze. The protocol file remains execution-locked and was not edited. No A3 trainer has been delivered or run. The assistant recommends **P2** as the closest intent-preserving correction if the goal is to freeze the earliest two actual Swin stages and their associated downsampling, then train the later stages, `norm`, and head. This is a recommendation, not an approved protocol change. The user must explicitly approve P1, P2, P3, or a discussion/custom reconciliation before A3 proceeds. Any approved reconciliation must be recorded as an A3 implementation clarification/addendum without editing the locked protocol SHA, and the A3 trainer/audit must embed both the original protocol SHA and the clarification identity.

**Remaining locked-ladder lab work after A3 decision:** A3 trainer + A3 audit, A4 trainer + A4 audit, A5 trainer + A5 audit, then read-only ladder summary = **7 lab cells** if no failures/retries. Promotion decision follows the summary. If a candidate is promoted, a new recipe lock and any four-fold confirmation must be separately pre-declared; official test remains sealed until one final scoring. CAMP-UCF-v1 is now pre-declared; execution still waits for the locked ladder to close.

**Historical next-action note (closed by §0.21):** the user approved P2 via the A3 freeze-policy question. The approved clarification is recorded in `thesis_context/a3_freeze_clarification_v1.md`; the locked protocol file was not edited. T29-v1 A3 trainer is delivered for Cell 31.

### 0.21 A3-P2-v1 approved — T29-v1 A3 partial-freeze trainer delivered, 2026-11-04

**Decision evidence:** after T28-v1 confirmed the 7-child feature map, the assistant asked the user to approve P1/P2/P3/custom. The user selected **P2**. This is recorded as an explicit A3 implementation clarification, not as a new scientific result and not as an edit to the locked protocol.

**Clarification artefact:** `thesis_context/a3_freeze_clarification_v1.md` (3,035 B, SHA-256 `0ec44def75217fdc43b9e6109ba6067d6dab63edb93d60af9e2856965e042078`). It records the original locked protocol SHA, the T28 report SHA, the approved freeze list, expected parameter accounting, optimizer semantics, and run identity. The locked protocol file remains unchanged at SHA-256 `6a14b8f3396f6b02d852cc87d54ef70a0770ca49e690a19effe04d6e4b0c2d4e`.

**Approved A3-P2-v1 policy:** freeze `patch_embed`, `features[0]`, `features[1]`, `features[2]`, `features[3]`; train `features[4]`, `features[5]`, `features[6]`, `norm`, and the fresh 14-way head. Expected total parameters **27,861,236**, trainable **26,321,750**, frozen **1,539,486**. Optimizer contains only trainable parameters: trainable backbone group first at LR `1e-4`, head group second at LR `1e-3`. Frozen means parameter-gradient freeze only; no `no_grad` forward cutoff, no activation detach, and no forced `eval()` on frozen modules.

**Trainer artefact:** `thesis_context/train_cell31_fold1_abl_a3_partial_freeze.py` (T29-v1, 710 lines / 39,479 B, SHA-256 `558384f62705bffb2eccc38fa616fa1bc3a344c919b164997eecc05c20d72b49`). It is a guarded derivation from accepted T15-v1 with the approved A3-P2-v1 clarification. It embeds both `PROTOCOL_SHA` and `CLARIFICATION_SHA`, writes only to new `runs/fold1_abl_v1_a3_partial_freeze`, refuses if that directory exists, keeps D2 grid16 train / fixed eval_P2 val, batch 4 bf16, AdamW, wd 0.05, warm-up 3, max 50, patience 10, val video macro-F1 selection, and test excluded. Local verification: `py_compile` PASS, AST/static constants PASS, scheduler endpoint PASS, CPU torch 2.14.1+cpu / torchvision 0.29.1+cpu freeze/optimizer mock PASS (trainable 26,321,750; frozen 1,539,486; 109 trainable backbone tensors; 2 head tensors; optimizer only trainable). User subsequently reported Cell 31 complete and pasted the full output, saved as `reports/t29_v1_user_reported_output.txt` (SHA-256 `e4147b6d4138c7eb4658f02009302cce8a85e6de7c42f7395cbda7cb0b49b13a`). T29 reports best epoch 22, macro-F1 0.255169, 16/56, 32 epochs, early stop True, checkpoint 336,948,591 B. These numbers are provisional until T30-v1 audit acceptance; the console did not print the checkpoint SHA-256.

**Next single lab step:** T29-v1 / Cell 31 output is received and T30-v1 is delivered. Do not rerun T29. Run `thesis_context/train_cell32_fold1_abl_a3_audit.py` as Cell 32 and paste the full output. Do not run A4/A5 yet, do not rerun closed cells, do not edit/delete existing runs, do not lower gates, and do not open official test.

**Remaining locked-ladder lab work from this point:** T30-v1 A3 audit is delivered but not yet run. The remaining cells are T30 audit, A4 trainer + A4 audit, A5 trainer + A5 audit, then read-only ladder summary = **6 lab cells** if no failures/retries. Promotion decision follows the summary. Any promoted recipe needs a new lock and separately pre-declared confirmation; official test remains sealed until one final scoring. PREDEF-HIER-v1 is the corrected pre-defence extension plan after the ladder closes.

### 0.22 CAMP-UCF-v1 improvement campaign PRE-DECLARED — user scope decisions recorded, 2026-11-04

> **Subsequent pre-defence clarification:** CAMP-SH-AUX-v1 (§0.23) captured auxiliary positives; PREDEF-HIER-v1 (§0.24) supersedes it for the intended generic-abnormal fallback design. The original campaign text below is preserved as locked history.

**Trigger:** after being told that 90% 14-class accuracy is not a realistic near-term expectation, the user asked to apply as many of the "major jump" levers as possible and raise performance as much as possible. The assistant asked four scoping questions; the user answered:

| Question | User answer |
|---|---|
| External data | **UCF-Crime videos + ShanghaiTech videos** (custom: "ucf dataset videos r shenghai techer videos") |
| Temporal / segment labels | **Pseudo-labels only** (MIL-derived; no manual annotation) |
| Task framing | **14-class recognition + binary anomaly-detection head** (report both) |
| Compute budget | **Overnight / multi-hour runs allowed** |

**Artefact:** `thesis_context/campaign_ucf_boost_v1_protocol.md` (CAMP-UCF-v1, 164 lines / 11,169 B, SHA-256 `d7da8bb480ff161fad9ec5d22bb491fa9ecb31b78bfe3243e916785eb3ee19f6`). Pre-declared and locked **before any campaign result exists**. It does not edit or extend `ABL-F1-v1`; the locked ladder still runs first, unchanged. No campaign experiment has been run.

**Key data finding (from our own audits + published composition):** we hold 1,000 MP4s = all 950 UCF-Crime anomaly videos + only **50 normal** videos, and 300 raw-only anomaly videos are unused. The official UCF-Crime anomaly-detection training split contains **800 normal + 810 anomalous** videos. The biggest data gap is therefore **normal video**, not anomaly video, and acquiring `Training_Normal_Videos_Anomaly` is official *training* data, so it does not touch the sealed test. ShanghaiTech adds 330 normal training videos + 107 test videos.

**Honest anchors recorded (published, not ours):** UCF-Crime 14-class recognition 4-fold average **45.53%** (MTFL, and those checkpoints are test-selected); an online modular framework reports **58.96%** video-level; binary anomaly detection reaches **89.78% AUC** on UCF-Crime and **95.32%** on ShanghaiTech. Campaign ambition is therefore **40–55%** four-fold recognition accuracy and **85–92%** binary AUC — explicitly **not** 90% 14-class accuracy. No accuracy is promised.

**Fixed phase order:** P0 finish locked ladder (7 cells) → P1 data acquisition + leakage gate + additive train-only manifest → P2 multi-scale frozen feature cache (8/32/64-frame tubelets) → P3 MIL/attention/top-k video-level heads (binary + 14-class, two heads) → P4 longer/multi-scale temporal context → P5 surveillance-aware train-only augmentation → P6 class imbalance / label noise → P7 stronger init or `swin3d_b` (88,048,984 params) last → P8 targeted leakage review → P9 recipe lock, four-fold confirmation, **one** official test scoring.

**Campaign promotion rule (pre-declared):** validation primary metric must improve ≥ +0.020 macro-F1 or ≥ +1.0 AUC point, secondary must not degrade > 0.010 / 0.5 AUC points, and the run must pass its read-only audit; otherwise the incumbent stays.

**Scope-change obligation:** multi-task (recognition + detection) and ShanghaiTech integration are now authorised by the user. Supervisor Shaila Rahman must still be told about the scope change before the thesis text is finalised.

**Next action is unchanged in order:** P0 is CLOSED. CONF-F234-v1 (9 confirmation runs) is now the active phase, then a single official test scoring. P1/CAMP work follows. P0 must close before P1 begins. Official test remains sealed.

### 0.7 T16-v1 audit FAILED verdict diagnosed and closed — T16b-v1 corrected full audit PASSED on lab, 2026-11-04

- The user supplied only the terminal notebook message: `SystemExit: VERDICT: T15 RUN AUDIT FAILED - diagnose before any further run`. The exact supplied message is preserved in `reports/t16_v1_initial_user_reported_failure.txt` (SHA-256 `a3b87c29b665f3478dd92ae42fff851ebe941e4941b253fcab5348c14fc66976`).
- This text matches the final failure branch of the delivered T16-v1 source. In that source, the branch is reached after the gate list is evaluated; individual `FAIL` labels and details, followed by `checks: ... PASS`, are printed above it. Those lines and the executed build stamp were not included in the supplied message.
- **Root cause confirmed on the user-pasted T16a-v1 lab output:** T16-v1's raw Python config-equality gate failed because `best.pt` contains Python tuples for normalization mean/std while `run_config.json` contains JSON lists. T16a reported `FAIL checkpoint config raw Python equality` but `PASS checkpoint config JSON-normalized equality`; the only failed diagnostic check was that raw-equality gate (32/33 PASS). It also printed a `torch_version` repr difference with identical visible text (`2.14.1+cu126`), consistent with a string-subclass/type artifact; JSON-normalized config equality still passed. Do not describe this as changed training settings, checkpoint corruption, or a D2/sampler failure.
- This was an **audit failure verdict**, not a new training failure. It is now closed: T16b-v1 subsequently passed the full checkpoint/log/GPU-validation audit 43/43, so the fold-1 D2 run is accepted as audited.
- **T16a-v1 lab run completed and was pasted by the user.** Source mirror: `thesis_context/train_cell16a_audit_failure_diagnostic.py` (312 lines, 16,661 B, SHA-256 `2b5ee4fdbe5bec07c0fbf3f40f74569ac4f3041e4ff70795f0942a6c36a0e7fa`). Full user-pasted output is preserved in `reports/t16a_v1_user_reported_output.txt`. It ran as Cell 17 in `03_train_fold1.ipynb`, read the existing run on CPU, and reported 32/33 PASS. Checkpoint SHA prefix `ace3500363bc623a`, bytes 349,315,003, epoch 5, 185 state tensors, head `(14,768)/(14,)`, F1 0.220418 and accuracy 0.267857 all matched the saved logs/artefacts. Sampler, early-stop, validation metadata and saved prediction/CM/per-class consistency checks passed. It did not run a GPU forward or re-read validation pixels.
- The original T16 source remains unchanged as evidence: `thesis_context/train_cell16_d2_run_audit.py`, 17,030 B, SHA-256 `795adf48e022534308905a71747890d54817620001f498e101e54ba904b4ff85`. **Corrected full audit completed:** `thesis_context/train_cell16b_d2_run_audit_corrected.py` (`T16b-v1`), 479 lines, 24,511 B, SHA-256 `ca3ba8f225b4b92b486399182e0dca21a9e7287731503e11a88e17fdea2a2ef2`, ran as Cell 18 in `03_train_fold1.ipynb` and returned **43/43 PASS** on the user-pasted lab output. It kept the scientific gates, replaced the invalid raw config comparison with JSON-normalized config equality, reloaded the checkpoint `strict=True`, and recomputed the 56-video / 415-clip validation metrics from cached validation pixels on GPU. The fold-1 D2 run is now accepted as audited. Do not edit/delete `runs\fold1_d2_v1`, do not rerun T15 training, and do not start folds 2–4 or ablations before the user makes an explicit decision. Official test remains sealed.

### 0.6a Remaining thesis code — honest scope estimate, 2026-11-04

- **Immediate UCF-Crime D2 baseline:** all four D2 folds are complete and audit-accepted (T16b/T18/T20/T22, 43/43 each), and the T23-v1 four-fold D2 summary passed 62/62. User chose option c: D2-compliant folds 2–4 first, then a four-fold D2 summary, then pre-declared validation-only fold-1 ablations. The next step is approval of the delivered ABL-F1-v1 protocol before any ablation trainer is delivered. The core UCF training/preprocessing/sampler code already exists; no whole-module rewrite is needed.
- **Module 1 weapon detection:** static-domain model/calibration code and results are done; fusion `manifest.json` export and final packaging/screenshots remain. CCTV adaptation is parked and is not counted as immediate remaining work.
- **Module 2B ShanghaiTech auxiliary data:** 0% implemented. PREDEF-HIER-v1 supersedes CAMP-SH-AUX-v1 for the pre-defence design: abnormal-containing videos are external train-only evidence for a generic abnormal fallback, not a separate ShanghaiTech benchmark or a fifteenth semantic softmax class. Acquisition, eligibility/leakage audit, additive train-only manifest, preprocessing and matched B0/B1 comparison remain. UCF normal training videos are still required as negatives.
- **Module 2C multi-task / hierarchical routing:** not implemented. PREDEF-HIER-v1 keeps UCF 14-class recognition and adds a normal/abnormal gate plus named-class reject option: Normal, 13 named anomalies, Abnormal — type unknown, or Uncertain — review. ShanghaiTech recognition loss is masked. R0 routing baseline and optional R1 frozen-feature binary head must be locked before execution; supervisor communication remains owed.
- **Module 3 fusion:** 0% implemented. Risk-label scale/annotation protocol, 200–500 video labeling, out-of-fold feature export, hand-rule baseline, attention gating, ordinal regression, temporal risk curve and ablation ladder remain.
- **Do not quote a single percentage or completion date.** A large part of the UCF baseline code exists, but ShanghaiTech/multi-task/fusion are still major code-and-data work. The user has now narrowed the ShanghaiTech pre-defence role to abnormal-only auxiliary positives, reducing the separate-benchmark work; this is not a UCF-only decision and is not supervisor approval.

### 0.6 T15-v1 LAB RUN COMPLETE — 2026-11-04 (fold-1 D2-compliant, validation only)

**`VERDICT: FOLD-1 D2 TRAINING COMPLETE`.** Preflight passed after the T15b VRAM release: GPU free 14.56 GiB, all frozen pins and both caches verified, 183 Kinetics backbone tensors loaded clean, fresh 14-way head, 27,861,236 params. Run directory `runs\fold1_d2_v1` created only after preflight.

| quantity | measured |
|---|---|
| epochs completed | **15** (early stop, patience 10 after best) |
| best epoch | **5** |
| best val video macro-F1 | **0.220418** |
| val accuracy at best | **0.2679 = 15/56** |
| checkpoint | `runs\fold1_d2_v1\best.pt`, **349,315,003 B** |
| total wall | **2048.9 s = 34.1 min** |
| per-epoch wall | ~134.1–136.5 s (mean ≈134.5 s) |
| peak GPU | allocated **5.39 GiB**, reserved **7.04 GiB** every epoch (no paging) |
| draws | 3,808/epoch, 952 batches of 4, accumulation 1 |
| duplicate draws | **411–430/epoch** (analytic expectation for 99 short pools ≈ **421.1**) |
| train loss | 1.6400 (ep1) → 0.0857 (ep15) |
| val F1 across epochs | min 0.0920, max 0.2204, mean **0.1703**, SD **0.0398** |
| test | 0 clips tensorized, no test metric |

**Result against the pre-declared decision rule.** The handoff rule said: ≥0.33 → fix worked; 0.28–0.32 → realistic; **<0.28 → D2 was not the main cause**. Measured 0.2204 falls in the third branch.

| run | train pool | best epoch | val macro-F1 | val accuracy |
|---|---|---:|---:|---:|
| T2-v1 (exploratory) | `eval_P2` (non-compliant) | 2 | 0.284336 | 0.2857 (16/56) |
| **T15-v1 (D2-compliant)** | **`grid16`, 8/video/epoch** | **5** | **0.220418** | **0.2679 (15/56)** |
| delta | | | **−0.0639** | **−1 video** |

**Honest interpretation (must be carried into the thesis).**
1. The D2 protocol deviation was **real and is now fixed**, but fixing it **did not raise** fold-1 validation; the point estimate fell. Do not describe D2 as the cause of the weak baseline.
2. The difference is **one validation video** out of 56. With 4 videos/class, one error moves recall by 25 points; this comparison cannot resolve a 0.06 F1 gap reliably.
3. This is **not a controlled one-factor ablation**: the executed T2 source was never available, so transform/scheduler/shuffle details may differ beyond D2. T15's own choices are recorded in `run_config.json`.
4. Training loss fell to ~0.086 while validation F1 stayed ~0.17 mean and oscillated (0.092–0.220): this is **consistent with overfitting / unstable generalisation**. T16b-v1 later reproduced the checkpoint, logs and fixed validation pixels 43/43, so the accepted finding is not a cache/checkpoint pipeline failure; the audited confusion matrix also shows six zero-F1 classes and prediction collapse toward Stealing/Fighting/Arrest.
5. Both runs are **validation-selected** and optimistically biased. **No test data has been opened.** No generalisation or production claim.
6. Best epoch moved from 2 to 5, i.e. the first useful checkpoint now appears after the 3-epoch warm-up — consistent with, but not proof of, the schedule mattering.

**Audit cell delivered (subsequently returned a FAILED verdict; see §0.7):** `thesis_context/train_cell16_d2_run_audit.py` (`T16-v1`), SHA-256 `795adf48e022534308905a71747890d54817620001f498e101e54ba904b4ff85`. Read-only: re-hashes the checkpoint against `run_summary.json`, reloads it `strict=True`, recomputes the 56-video / 415-clip validation macro-F1, accuracy, per-class metrics and confusion matrix, and audits the epoch log, early-stop window and per-epoch sampler log (draw counts, seeds, unique selection/order hashes, duplicate-draw expectation). It writes nothing, trains nothing, and opens no test clip. Local checks: syntax passed; sections A–E replayed against a synthetic run directory (all gates PASS) and a tampered `is_best` log correctly produced a FAIL; metric math matched sklearn.

**After a diagnosed and resolved audit, the open decision (do not act without the user):** whether to (a) run folds 2–4 D2-compliant to get a 4-fold D2 baseline before tuning, or (b) start pre-declared validation-only ablations on fold 1 (longer warm-up / lower backbone LR / partial freeze / label smoothing / mixup), or (c) both in a fixed order. Official test stays sealed either way.


### 0.3 T15a-v1 lab VRAM diagnostic — 2026-11-04 (read-only, completed)

- User ran T15a-v1. Current notebook PID 13044, venv Python 3.12.0, torch 2.14.1+cu126, RTX 4080 total 15.992 GiB. Torch reported free 7.441 GiB / used 8.550 GiB; current-process allocated 0.588 GiB, reserved 7.215 GiB, max allocated 5.393 GiB, max reserved 7.215 GiB. nvidia-smi reported 8,439 MiB used / 7,612 MiB free and listed the current notebook PID.
- Named CUDA holders in the kernel: `optimizer` AdamW 0.208 GiB, `model` SwinTransformer3d 0.118 GiB, `x` float32 `(3,3,16,224,224)` 0.027 GiB, plus small `logits`, `y`, `loss`. GC reachable CUDA tensors totaled 0.560 GiB. This pattern is consistent with a previous probe/training step leaving live objects plus a much larger unused PyTorch caching allocator reservation.
- `runs\fold1_d2_v1` still did not exist. The diagnostic emitted a harmless FutureWarning while scanning objects (`torch.distributed.reduce_op` deprecated); it did not affect the measurement.
- Interpretation: do not kill Windows/TeamViewer/RustDesk/browser processes blindly. First release the current kernel's selected probe globals and unused CUDA cache, then re-measure. The 8.0 GiB free-VRAM gate remains unchanged.

### 0.5 T15b-v1 lab VRAM release — 2026-11-04 (PASS, no training)

- User ran T15b-v1. Before: free 7.441 GiB, used 8.550 GiB, torch allocated 0.588 GiB, torch reserved 7.215 GiB; `runs\fold1_d2_v1` absent.
- Selected and deleted in-memory globals/aliases: `logits`, `loss`, `model`, `optimizer`, `scheduler`, `x`, `y`, plus transient alias `obj`. No file was deleted or written and no OS process was killed.
- After: free 14.559 GiB, used 1.433 GiB, torch allocated 0.016 GiB, torch reserved 0.098 GiB. Released reserved 7.117 GiB, released allocated 0.572 GiB, free-VRAM gain 7.117 GiB. Only a tiny remaining named tensor `t` was reported. Run directory still absent.
- Gate: PASS, free VRAM >= 8.0 GiB. Verdict: `VRAM RELEASED`. The 8.0 GiB T15 gate was not changed.
- Next single step: rerun the original unchanged T15-v1 Cell 15. Its preflight will re-hash the frozen inputs/caches, then train fold 1 with grid16 sampling and fixed eval_P2 validation if all gates pass. No test opening, no Run All, and no overwrite of exploratory runs.

### 0.4 T15b-v1 delivered — 2026-11-04 (lab PASS recorded in §0.5)

- Deliverable: `thesis_context/train_cell15b_release_probe_vram.py`, SHA-256 `fae08ea73c593791c453dee5532528df279165fd43986fc68038ead847698d3e`. Paste into one new cell after T15a and run only that cell.
- It selects only named in-memory globals (`model`, `optimizer`, `scheduler`, `scaler`, `x`, `logits`, `y`, `loss`) when they are CUDA modules/optimizers/tensors or optimizer-adjacent, deletes all global aliases bound to those selected objects, runs `gc.collect()`, `torch.cuda.synchronize()`, `torch.cuda.empty_cache()`, and `torch.cuda.reset_peak_memory_stats()`, then re-measures free VRAM.
- It writes no file, deletes no file, kills no OS process, loads no model, starts no training, and does not modify T15 or the 8.0 GiB gate. If free VRAM remains below 8.0 GiB, it prints `DO NOT RERUN T15`.
- Next after lab output: if T15b PASSes and no important live holder remains, rerun the original T15-v1 cell unchanged as the next single step; if it FAILs, diagnose the remaining holder before any retry.

### 0.2 T15-v1 lab preflight refusal — 2026-11-04 (no training)

- User ran T15-v1 on the lab. Frozen index/spec/batch-lock pins passed; grid16 cache verified (8,783 clips / 35 shards / 21,153,403,264 B); eval_P2 cache verified (5,146 clips / 21 shards / 12,393,876,096 B). Fold-1 pools matched: 476 train videos / 5,893 grid16 candidates / 99 short pools; 56 val videos / 415 fixed eval_P2 clips; 3,808 draws and 952 batches of 4 per epoch.
- The cell stopped at `require(free_b >= MIN_FREE_VRAM_GIB * 2**30)` with `REFUSED: free VRAM below 8.0 GiB`. This happened before model construction, before `RUN.mkdir`, and before any training write. No epoch ran, no checkpoint was written, and no test clip was tensorized or scored.
- The 8.0 GiB free-VRAM gate is retained. The locked batch-4/bf16 probe measured about 6.95 GiB peak reserved, so lowering the gate to force a pass would risk WDDM paging and is not authorised.
- Next single step: `thesis_context/train_cell15a_vram_diagnostic.py` (`T15a-v1`) is a read-only diagnostic. It reports torch CUDA free/used/allocated/reserved memory, named CUDA tensors/modules/optimizers in the current kernel, GC-reachable CUDA tensors, nvidia-smi GPU/compute-process memory, and whether `runs\fold1_d2_v1` exists. It does not empty cache, delete variables, kill processes, load a model, train, or write files.


### 0.1 T15-v1 delivered — 2026-11-04 (historical delivery note; lab run completed in §0.6)

- **Deliverable:** `thesis_context/train_cell15_fold1_d2.py`, 36,240 B, SHA-256 `88dff89e7e069063d1928c8a9b6872fc300445488f6a5d59347219bc350259b2`. Paste the whole file into one new Cell 15 of `03_train_fold1.ipynb`; `CONSENT = True` is already set. Run only that cell.
- **Purpose:** fold-1 D2-compliant training integration, not another metadata-only audit. Train pool = fold-1 `grid16` rows only; validation = fixed fold-1 `eval_P2` rows only; test-role clips are never tensorized or scored.
- **Sampler:** exact T14-v1 selection rule (`np.random.default_rng(42 + epoch)`, sorted videos/candidates, 8 draws/video, replacement only when pool <8), invoked every epoch. Batch order is shuffled separately with seed `42 + 100000 + epoch`. Expected 3,808 draws and 952 full batches of 4 per epoch; fold-1 short pools = 99; class exposure = 272 draws/class/epoch.
- **Recipe implemented:** cached `KINETICS400_V1` backbone (SHA-256 `7615ae035996b65eb38dad437ae533d2dfcd36f9f89d28c0f0fa7bfb8e6b3130`) + fresh 14-way head; batch 4 / bf16 autocast / no gradient checkpointing / AdamW; head LR 1e-3, backbone LR 1e-4, weight decay 0.05; per-step linear warmup for 3 epochs then cosine; max 50 epochs; patience 10; select on video-level validation macro-F1 from mean clip softmax.
- **Input handling:** cached BGR uint8 THWC is converted per batch to RGB float NCTHW, divided by 255 and normalized with the pinned Swin3D-T Kinetics constants (mean 0.485/0.456/0.406, std 0.229/0.224/0.225). No second spatial resize/crop is applied because the frozen cache is already 224×224.
- **Safety:** re-hashes frozen index/spec/batch lock and both caches before training; refuses an existing run directory; writes config, epoch metrics, sampler audit, best checkpoint, best validation predictions/per-class/confusion, run state and summary only under `runs\fold1_d2_v1`; interrupted/failed runs are preserved, not auto-overwritten.
- **Local verification only:** AST/syntax passed; mock tests passed for metric agreement with sklearn, scheduler endpoints, BGR→RGB/normalization/layout, exact T14 sampler selection, per-epoch audit, cache verification and corruption refusal. A real pinned Kinetics checkpoint loaded cleanly on CPU (183 backbone tensors, fresh 14-way head) and one no-grad forward returned finite `(1, 14)` logits. These are not lab GPU training results.
- **Caveat:** the executed T2/T8 source was not available. T15 implements the documented recipe and makes its transform/scheduler/shuffle choices explicit, but exact equivalence to T2 outside D2 is unverified. Do not call the comparison a controlled one-factor ablation until that source is checked.
- **Next:** user runs Cell 15 on the lab and pastes the preflight + epoch output + final verdict. If it refuses/fails, preserve the output and diagnose before any retry. After completion, a read-only checkpoint/validation audit comes before folds 2–4, ablations, or any test consideration.


> **NEXT ACTION:** PREDEF-HIER-v1 records the corrected pre-defence fallback design (see §0.24). The user reports T29-v1 / Cell 31 A3 complete, but the full output is not yet in the workspace. Do not rerun T29-v1. Paste the full Cell-31 output including build stamp, verdict, best epoch/metrics, checkpoint bytes and SHA-256; then save/re-derive and author read-only T30-v1 A3 audit for Cell 32. Do not run A4/A5 yet, do not rerun closed cells, edit/delete existing runs, lower gates, or open official test. The broader campaign remains pre-declared; the shortest pre-defence path is the hierarchical fallback plan, not the full P2–P9 search.

> **Authoritative current state:** preprocessing `02_preprocessing_spec.ipynb` Cells 1–9 are CLOSED; training-budget lock exists. `03_train_fold1.ipynb` Cell 1 plan passed on the lab, fold 1 training completed and validation audit passed. User chose to continue folds 2–4 unchanged. **User wants substantially better honest validation/accuracy, says do whatever is needed; user previously chose validation-only ablations before test. No metric guarantee; never tune on/test-score for selection. I identified that my T2/T4/T6/T8 code deviated from frozen D2 (`eval_P2` train pool used instead of `grid16` candidates with seeded 8/video/epoch). I own this error. Preserve existing runs as exploratory. T11-v1 rerun confirms 700/700 train/val paths via RAW 50 + folder scan 650 + ffprobe 0; no video opened. Grid16 counts: train 5,893/5,930/5,987/5,959 and val 741/691/726/759; balance 34/4 videos per class, train-val overlap 0, free disk 540.67 GiB. Initial direct-only source count 38/532 was a flawed audit; ignore it. `12-v1` full grid16 cache built: 8,783 clips / 35 shards / raw payload 21,153,398,784 B; T13 re-hash confirms actual `.npy` shard files total 21,153,403,264 B (19.70 GiB, including 4,480 B headers); full build 518.7 s, total cell 563.2 s. State `complete=True`; manifest 1,422,997 B; record 2,247 B, SHA256 `c0d44d38af09b0710558deba4e89a49a1ff29b8d7072dab34d09446dd971d02c`; 12/12 re-decodes byte-identical, all shards reload with shape/dtype, 29 stored-static, 0 short, 112 seek probes matched. No training or scoring. Output label incorrectly said `min(8,n_full)` but the code condition enforced `min(16,n_full)`; the source supplied on 2026-11-04 retains that as-run display defect. This is confirmed by T13 to require no rebuild; an older claim of a patched workspace source is not evidence that a corrected script is present here. User delegated the <8-candidate policy to assistant for best expected training balance. Chosen: exactly 8 seeded draws/video/epoch; sampling without replacement if pool >=8, with replacement if pool <8, preserving equal video exposure and D2 fixed draw count (no performance guarantee). User-pasted T14-v1 output reports 20/20 PASS: 3,808 draws/fold/epoch, fixed-seed determinism at epochs 1/2/17/50, replacement only for short pools. This closed the metadata-only sampler audit, not the actual training-loader integration. T15 subsequently completed a D2-compliant fold-1 run. T16 returned a FAILED verdict; T16a-v1 then confirmed on lab output that the only failed diagnostic check was raw config equality (tuple/list serialization), while JSON-normalized config equality and saved-artifact consistency passed. T16b-v1 then passed 43/43 as Cell 18 and the fold-1 D2 run is accepted as audited. User then chose option c: D2 folds 2–4 first, then pre-declared validation-only fold-1 ablations. T19-v1 fold-3 D2 training then completed on Cell 21 (best epoch 16, macro-F1 0.343032, 19/56); T20-v1 read-only fold-3 audit passed 43/43 as Cell 22, so fold-3 is accepted. T21-v1 fold-4 D2 training then completed on Cell 23 (best epoch 3, macro-F1 0.246887, 14/56); T22-v1 read-only fold-4 audit passed 43/43 as Cell 24, so all four D2 folds are accepted. T23-v1 read-only four-fold D2 summary passed 62/62 as Cell 25. ABL-F1-v1 was locked by user delegation (“do whats best”); A1 is audited NOT promotable. T26-v1 A2 completed on Cell 28 and T27-v1 audit PASSED 46/46 on Cell 29, so A2 is audit-accepted and PROMOTABLE (macro-F1 0.246609, 15/56). T28-v1 lab diagnostic confirmed the actual torchvision feature map; A3-P2-v1 was subsequently approved; T29-v1 A3 completed on Cell 31 and T30-v1 audit PASSED 57/57 on Cell 32, so A3 is audit-accepted and PROMOTABLE (macro-F1 0.255169, 16/56) and currently leads the ladder; T31-v1 A4 is delivered for Cell 33. The user requested a broader honest performance-improvement campaign after the locked ladder. Test sealed. Never assume the assistant workspace and lab PC are synced.

| Area | Status |
|---|---|
| Module 1 weapon detection (static) | **DONE** — mAP50 0.9085, mAP50-95 0.5955, ECE 0.1211 → ~0.019 |
| Module 1 CCTV adaptation | **PARKED** — Phase 5; do not start |
| Module 2A UCF-Crime audit | **DONE** — 1,000/1,000 gates; 2,314 pHash candidates still unreviewed; do not claim full source-disjointness |
| Split freeze | **FROZEN 2026-11-03** — 56/56 gates; official test remains untouched |
| `preprocessing_spec_v2_frozen.json` | **FROZEN**, 44,011 B, `e622591d…4af31f53` |
| `clip_index_v1.csv` | **FROZEN**, 1,495,701 B, `53c84499…cdda596` |
| `clips_P2_v1\` | **BUILT + VERIFIED**, `8-v1`: 21 shards, 5,146 clips, 12,393,876,096 B = 11.5427 GiB; 12/12 re-decode checks pass |
| **Cell 9 batch lock** | **CLOSED**: batch 4 / bf16 / checkpointing off / AdamW / grad accumulation 1. `training_budget_v1.json` 1,923 B `a8c90cf5…`; record 3,794 B `636125d4…`. Batch 16 = PAGED, never call it an OOM or result. |
| Training choices | **FIXED**: Kinetics-400 pretrained `KINETICS400_V1`; 50 max epochs; select best video-level val macro-F1; patience 10; official test never for selection |
| `03_train_fold1.ipynb` Cell 1 | **PASS 12/12** on lab; Kinetics backbone tensors load cleanly, plan only, nothing trained/written |
| Fold 1 training | **COMPLETED** after early stopping at epoch 12. Best epoch 2; val video macro-F1 **0.2843**, accuracy **0.2857 (16/56)**; checkpoint 349,231,351 B; total 1455.3 s. This is a weak, small-validation result, **not a test result**. |
| Fold 1 validation audit, Cell 3 | **PASS**: saved checkpoint recomputes to macro-F1 0.2843 and accuracy 0.2857; per-class support 4 videos each; test clips read 0. |
| Fold 2 training, Cell 4 | **COMPLETED**: `T4-v2` early-stopped at epoch 12; best epoch 2, validation macro-F1 .33895589 / accuracy .32142857; checkpoint 349,231,479 B in `runs\fold2_attempt2`; test untouched. Original interrupted run preserved in `runs\fold2`. |
| Fold 2 validation audit, Cell 5 | **PASS**: checkpoint epoch 2 recomputed macro-F1 .3390 and accuracy .3214 exactly (within 1e-5); 56 videos / 414 clips; test clips read 0; per-class support 4. |
| Fold 3 training, Cell 6 | **COMPLETED**: T6-v1 early-stopped at epoch 11; best epoch 1, val macro-F1 .2631 / accuracy .2679; checkpoint 349,231,415 B in `runs\fold3`; test untouched. |
| Fold 3 validation audit, Cell 7 | **PASS**: checkpoint epoch 1 recomputed macro-F1 .2631 / accuracy .2679 exactly; 56 videos / 409 clips; test clips read 0; per-class support 4. |
| Fold 4 training, Cell 8 | **COMPLETED**: T8-v1 early-stopped at epoch 14; best epoch 4, val macro-F1 .2065 / accuracy .2321; checkpoint 349,231,415 B in `runs\fold4`; test untouched. |
| Fold 4 validation audit, Cell 9 | **PASS**: checkpoint epoch 4 recomputed macro-F1 .2065 / accuracy .2321 exactly; 56 videos / 427 clips; test clips read 0; per-class support 4. |
| Four-fold summary, Cell 10 | **PASS**: best val macro-F1 .284336 / .338956 / .263116 / .206473; mean **.2732 ± .0548** (sample SD); video accuracy .285714 / .321429 / .267857 / .232143; mean **.2768 ± .0372**. Selection-biased validation summaries; not a test estimate. |
| Training-protocol compliance | **T15 D2 RUN COMPLETE AND ACCEPTED: T16b-v1 FULL AUDIT 43/43 PASS**: T2/T4/T6/T8 used `eval_P2`, not D2 `grid16` candidates; completed runs are exploratory. Revised T11-v1 confirms source resolution 700/700 and ample disk. T11 source audit passed; T12 full `clips_grid16_v1` build reports `BUILT AND VERIFIED` (35 shards, 8,783 clips, 19.70 GiB). Prior runs and `clips_P2_v1` preserved. T13-v1 path bug was corrected in T13-v2. Lab T13-v2 passed 25/25: all 35 shard SHA-256s recomputed, shapes/dtypes/total bytes match state; manifest SHA matches, all 8,783 manifest rows align with frozen index; fold train/val splits disjoint and balanced. Actual shard files total 21,153,403,264 B (includes 4,480 B NPY headers beyond 21,153,398,784 B raw clip payload). Train videos with <8 grid16 candidates: 99/98/91/91 across folds. No videos decoded, no inference/test metrics. User delegated under-8 handling; chosen policy is replacement only when a training video has <8 candidates, yielding exactly 8 seeded draws/video/epoch and preserving D2 equal video exposure. T14-v1 user-pasted output reports 20/20 PASS. T15 completed the first D2-compliant training run (reported best val macro-F1 0.220418, 15/56); T16 then returned a FAILED verdict; T16a-v1 lab output confirmed an audit-only tuple/list config comparison defect (32/33 PASS; JSON-normalized equality PASS). T16b-v1 corrected full GPU validation audit PASSED 43/43 on lab; fold-1 D2 run accepted. User chose option c: D2 folds 2–4 first, then pre-declared validation-only fold-1 ablations. T17 fold-2 training complete and T18 fold-2 audit PASSED 43/43; T19 fold-3 training complete and T20 fold-3 audit PASSED 43/43; T21 fold-4 training complete and T22 fold-4 audit PASSED 43/43. All four D2 folds accepted; T23-v1 four-fold D2 summary PASSED 62/62 (Cell 25). ABL-F1-v1 is locked; A1 audited NOT promotable; A2 audited 46/46 PASS and PROMOTABLE (F1 0.246609, 15/56); A3-P2-v1 approved; T29-v1 A3 trainer delivered for Cell 31, lab pending. User requests broader honest performance campaign after locked ladder. Test stays sealed. |
| D2 sampler dry audit, `03_train_fold1.ipynb` Cell 14 | **PASS 20/20 in user-pasted T14-v1 output received 2026-11-04**: 476 train videos and 3,808 draws/epoch in each fold; short pools 99/98/91/91; duplicate draws over four epoch probes 1,670/1,682/1,548/1,505. Metadata only; no cache pixels, model, training or test scoring. |
| Official test | **UNTOUCHED** — no test clip or test metric used in training or validation audit |
| Module 2B ShanghaiTech / Module 3 fusion | Not started; see roadmap |
| Supervisor communication (multi-task + enhanced MLP) | **still owed** |

**Run summary and interpretation:** Fold 1 trained with uniform-video then uniform-clip sampling (3,480 draws/epoch), batch 4 bf16, Kinetics-400 initialization. Best checkpoint was epoch 2; training loss declined while validation macro-F1 fluctuated and did not improve for epochs 3–12, triggering the predeclared patience-10 stop. Each of the 56 validation videos is equally weighted, but there are only **4 videos/class**, so one error changes recall by 25 percentage points. Do not over-interpret individual class scores or claim generalisation from this fold alone. The exact saved checkpoint and validation metrics agree; that audit is descriptive and read-only. User selected continuing folds 2–4 **without changing protocol** to obtain cross-fold evidence.

**Fold 2 status (closed):** T4-v1 was interrupted by PC update at epoch 4; preserved in `runs\fold2`. T4-v2 completed after early stop at epoch 12: best epoch 2, val macro-F1 **0.33895589**, accuracy **0.32142857**, checkpoint **349,231,479 B** under `runs\fold2_attempt2`, 414 val clips / 56 videos; wall **1505.5 s**. The subsequent T5-v1 validation audit passed. This is exploratory validation, not a final test result. Do not rerun T5 merely because an older continuation line called it pending.

---

## 1. Working agreement (standing, unchanged)

- Chat in **Bangla/English mix**; thesis-ready files and notes in **English**.
- **Baby steps: one notebook cell or one command per message**, wait for the user's real output, then interpret. No batching of future cells. **No "Run All".**
- Lab root `D:\mou-129\thesis_project\`. Reuse the existing venv `D:\mou-129\thesis_project\.venv\` (`Scripts\python.exe`). **Do not create a new env or reinstall PyTorch without proven need.** GPU: RTX 4080 **16 GB**.
- One folder per module; many small numbered notebooks; audit cells live in `01_dataset_audit.ipynb` (no separate audit notebook). Notebooks start with `from common import *`.
- Kernel restarts lose variables — check or recreate before dependent code.
- **STANDING INSTRUCTION (added by the user, 2026-11-03): every new finding, correction or decision must be written into this context markdown in the SAME turn it is discovered — the document has to stay updated in real time, not at the end of a batch of work.**
- **STANDING INSTRUCTION (added by the user, 2026-11-04): also keep `HANDOFF_NEW_CHAT.md` updated in the same turn so the user can switch to another chat at any moment without losing state.**

**Rules added on 2026-11-03 (all standing):**

- **Notebook-scoped cell numbering.** `01_dataset_audit.ipynb` holds Cells 1–13; `02_preprocessing_spec.ipynb` holds **Cells 1..N of that notebook**. Never say "Cell 14" — always cite notebook + cell.
- **Every delivered cell starts with a printed build stamp** (`CELL_BUILD = "k-vN (purpose)"`), so the pasted output proves which build actually executed.
- **After patching a notebook from outside Jupyter, reload it before running the patched cell** (rule aj1). A correct file on disk does not mean the kernel will run it.
- **Never put a triple-backtick fence inside content destined for a chat paste** (rule ak); hand over a file instead for anything over ~80 lines.
- **Read a text anchor from the target machine before using it** (rule ai). A few-dozen-character diff can mean the target is right and the workspace copy is wrong.

---

## 2. Session log — 2026-11-03 (chronological)

**08:00:18 — Cell 13.5 v2 patched the audit notebook.** P1_OLD had been corrected against the lab's real bullet, read back by Cell 13.4: `- Per fold: common validation of 56 videos (4 per class), official training set of 476 videos, sensitivity training set as recorded (474/475/476/475), and the unchanged official test set of 168 videos.` All three anchors matched exactly once; `11,765 → 13,836 chars`; notebook `5,565,242 → 5,581,936 B`; backup `.bak_20261103_080018`; nine structural tokens unchanged.

**08:06:52 — SPLIT FROZEN.** Cell 8 ran with `CONSENT = True`: **56/56 gate checks `Y`** (4 folds × 14 checks), `ALL GATE CHECKS PASSED`, all eight `train_00N.txt`/`test_00N.txt` `recorded==now: True`, read-back `status FROZEN: True | v1 unchanged: True | path lists byte-identical to v1`. Wrote `split_proposal_confirmed_groups_v2_frozen.json` (**203,098 B**, `69e29743126b8369bf3d78f6d0e12131802a64a9c89bc4b292102dffec30e4b4`) and `split_freeze_record_v1.md` (**3,381 B**, `d202788ee0ffe56a13ba846297d771e360d214ac6f066c5e0d9827eaf9a1f02c`).

**Why the frozen manifest is *smaller* than the draft (203,098 < 206,563 B) — not data loss.** The draft was serialised at a deeper JSON indent; Cell 8 re-serialises the same payload at `indent=2`. Reproduced synthetically: 175,490 B (indent 4) → 139,348 B (indent 2) with a key added. **Never treat a size drop in a re-dumped JSON as data loss — compare parsed objects, not bytes.**

**Post-freeze verifier (`cell8b_post_freeze_check.py`) found a documentation defect.** Data was perfect — `PAYLOAD IDENTICAL to v1: True`, `keys only in v2 = ['freeze']`, `only in v1 = []`, `values changed = ['status']`, per-fold `476/474|475|476|475/56/168/2|1|0|1` — but record v1 was **3,381 B** and still carried all three pre-patch passages, and `freeze.clarifications_recorded_at_freeze` was **absent**. Cause: a patched `REC_TEXT` template is **4,246 chars** (→ ~4.3 KB), so the run had executed the **pre-patch code held in the Jupyter kernel**.

**08:20 — the patch had also been lost from disk.** PART B of the diagnosis read the notebook: **5,570,453 B / 98 cells**, Cell 8 back to **11,771 chars / 201 lines**, `NEW x0` ×3, `OLD x1` ×3, `CONSENT = True` → `DISK CELL 8 IS PATCHED: False`. The stale browser tab had been **saved over the patch**. This also dated the incident: the old cell ran at 08:06:52, **6m34s after** the patch was verified at 08:00:18.

**08:2x — Cell 8c wrote record v2.** `reports\split_freeze_record_v2.md` — **9,156 B**, `9112523887576266102f29ebe869d78325675e5a4b72dc2ee497cf44f7880906`; sidecar `manifests\split_freeze_clarifications_v1.json` — **767 B**, `041278aca944e3a10249db00d9e9914407b9de34a976749036236e9bcb3ddefe` (`sensitivity_train_sizes` = 474/475/476/475, read from the frozen file). Frozen manifest, record v1 and draft v1 re-hashed **unchanged**. Read-back: body `NEW x1` ×3, `OLD x0` ×3.

**08:33:41 — Cell 13.5 re-applied.** `11,771 → 13,842 chars`, notebook `5,570,453 → 5,587,439 B`, **98 cells**, all three `NEW present True | OLD gone True`, backup `.bak_20261103_083341`. The audit notebook and record v2 now agree. **Cell 8 must never be run again** (`assert not J2.exists()` / `assert not REC.exists()` will correctly refuse).

**New convention agreed with the user: preprocessing starts fresh.** `02_preprocessing_spec.ipynb` with its **own** cell numbers 1..N; the audit series keeps 1–13. Eight-cell plan: 1 contract · 2 env+feasibility · 3 spec inspection · 4 spec freeze · 5 clip index · 6 decoder check · 7 P0 smoke · 8 P2 cache · 9 batch probe (the plan in Cell 1 says 8 cells; Cells 5/6 were split later — see §14).

**Cell 1 ran — `CONTRACT OK`, nothing written.** Inputs verified: frozen manifest 203,098 B · record v2 9,156 B · clarifications 767 B · spec v1 41,757 B · **`ffprobe_metadata_v1.csv` 552,654 B** (`de8d6411…`, 1,000 × 35). Per-fold sizes re-add correctly. `MODULE_DIR`, `RAW`, `SPLITS` resolve under `behavior_recognition\`; Python 3.12.0, Windows-11-10.0.26300-SP0. All five output paths reported `free`.

**Cell 2 (v1) ran — and exposed two bugs of mine.** (a) `nvidia-smi --query-gpu=…,driver.version` is an invalid field; correct name is `driver_version`. (b) **§3 probed `dir(torchvision.models)` only**, i.e. the IMAGE namespace, and therefore printed `usable Video Swin routes right now: NONE` — a false negative, because `torchvision.models.video` ships `swin3d_t/s/b` and torchvision 0.29.1 is installed.

**Cell 2 v2 — the measured anchors that now govern everything.**
- `nvidia-smi`: RTX 4080, driver 610.88, **16,376 MiB total, 1,440 MiB used, 14,611 MiB free**, 1 %, 31 °C. **The GPU is not empty at idle** — budget from *free*, not total.
- **`swin3d_t(weights=None)`: 28,158,070 params (28.16 M), 107 MB fp32, head `Linear(768 → 400)`**; published/measured ratio **1.006**; CPU forward `(1,3,16,224,224)` = **1.6 s** → `(1,400)`.
- **GPU forward-only peak allocated: batch 1 = 0.47 GiB, batch 2 = 0.77 GiB.** The §4 estimate table's "all-block" column (3.93 GB at batch 2) is **~5× higher because it models the autograd-resident training step, not a forward pass** — never quote it as a forward cost.
- **Decode: 15.65 and 16.28 clips/s warm** (16.74 cold). P0 700 = 0.72 min · P2 eval 5,146 = **5.27 min** · train grid 8,783 = **8.99 min/pass** · 100 epochs worst fold = **360 min (6.01 h)** single-process. Decoder is **OpenCV only** → a multi-worker DataLoader is the first lever; installing `decord` is not authorised.

**Cell 3 delivered (`pp_cell03_spec_inspect.py`, 6,206 B) — READ-ONLY, output pending.** Prints the spec's file facts, structure tree (depth 3), the `decisions` block verbatim, a **numeric inventory** mapping every known figure (5,146 / 8,783 / 13,960 / 3,471 / 3,465 / 3,504 / 3,520 / 281 / 399 / 52 / 672 / 200 / 168) to its JSON path, a **recomputed** cross-check against the frozen manifest, and the `not_authorised_by_this_spec` + `limitations` lists. Inspection first because only the spec's top-level keys are known in the workspace, and guessing paths inside 41,757 B is how a `KeyError` becomes a wrong freeze.

---

## 2h.2 LAB BUILD — `8-v1`, 2026-11-03 (`CONSENT = True`): **CELL 8 CLOSED**

**`VERDICT: P2 CACHE BUILT AND VERIFIED`.** Total cell time **323.2 s** (rehearsal 13.9 s + build 287.2 s + verify/write).

| quantity | measured |
|---|---|
| gate | **11/11 PASS** (identical to both rehearsals: 5,146 rows, max `end_frame` 8,872, `n_full` disagree **0**, paths 700/700 = RAW 50 + scan 650, disk 594.7 GB, manifest absent) |
| shards | **21** × 256 clips, last shard **26** clips |
| bytes | full shard **616,562,816 B**, last shard **62,619,776 B**, total **12,393,876,096 B = 11.5427 GiB** |
| build wall | **287.2 s** → **17.9 clips/s** end to end (decode + sha256 + `np.save`), vs **20.2 clips/s** for the shard-0 rehearsal — the honest rate is the whole-build one |
| verify | every shard reloaded, shapes/dtype OK, **12/12** re-decoded clips byte-identical, short **0**, stored-static **15** |
| writes | manifest **827,869 B** / 5,146 rows; `state.json` `complete = True`; record **2,209 B** `bf947f4551c416b0741ef535e6d2479b034ff209d1fc4b9bd73d008b8c20bb2e` |
| probes | **112**, six mid-video (starts 1,040 / 512 / 480 / 872 / 1,768 / 384), **0 DIFFERENT** |
| temp | `temp folder deleted: True` — the 616 MB leak fix held |

**Per-shard sha256 (first 16 hex; `state.json` holds the full values):** 0000 `40bd4765eef0e6eb` · 0001 `6347e4f7d26fa73a` · 0002 `588364bc5bbda334` · 0003 `8752debd7322f1c2` · 0004 `7d5ddfbcd6dfbc90` · 0005 `945cfbe90537b91f` · 0006 `a7ebe74fe24b5370` · 0007 `4a2747acbab08113` · 0008 `746c12747f44a290` · 0009 `2c715835950bdb40` · 0010 `60221b75da60b9ea` · 0011 `a723f331b4852483` · 0012 `7193f80904a82d15` · 0013 `7f3e095fe63905a2` · 0014 `bbfea8e376a8e802` · 0015 `7636d7d90aa13e15` · 0016 `4a541e98e14f7d90` · 0017 `570e05686c99252f` · 0018 `aa8f4ed4973aaa3c` · 0019 `6be0e519a57797c7` · 0020 `26b4d0a0f450e69e`.

**Disclosed, not a defect:** stored-static clips are **15**, but only **1** is the `Shooting047` window measured in Cell 7 — the other 14 are real freeze-framed stretches elsewhere. They are **kept, never filtered** (decided in Cell 7). Cell 7's "1 static clip" is a **P0** fact (one clip per video); Cell 8's 15 are an **eval_P2** fact (up to 8 clips per video). The two numbers are not in conflict and must never be quoted as one.

**A re-run now REFUSES** at `manifest does not already exist` (mode `"x"`). That refusal is intended. **Never delete `clips_P2_v1\`.**

---

## 2i Cell 9 — batch probe (`9-v1`), written + mock-verified 2026-11-03 (lab run pending)

**Script `thesis_context/pp_cell09_batch_probe.py` — 629 lines, 31,521 chars, one pasteable cell, `CONSENT = False` at rest.**

**What it does.** Reads the cache (never the videos), proves the cache is intact, then runs **one real forward + backward + AdamW step** for every config in `{1,2,4,8,16} × {fp32,bf16}` on `swin3d_t` with the head replaced by `Linear(768 → 14)`, measures `max_memory_allocated` / `max_memory_reserved` after `reset_peak_memory_stats`, and locks a batch size.

- **Twelve gates before any CUDA work**, all against the cache itself: `state.complete`, spec + index sha pins, `state` records the same pair, every shard present with its recorded size, **every shard re-hashed** against `state.json`, manifest rows == `state.n_clips`, geometry == `(16,224,224)`, the 14 class names identical to the frozen list, fold 1 has non-empty train/val/test, **no video in both train and test**, and **12 sampled train clips byte-identical to the manifest sha256**.
- **Test clips are never indexed.** The probe pool is drawn from `role_f1 == "train"` only; val is used only to price the no_grad pass; the held-out test set is never opened.
- **Selection rule, fixed before the run:** a config is feasible only if `headroom = (GPU free at config start) − (peak reserved) ≥ 2.0 GiB`; among feasible configs take the best `clips/s`, keep those within **97 %** of it, choose the **smallest batch** in that band, `fp32` preferred on a tie. Printed, written into the record, not re-tuned after seeing the numbers.
- **Gradient checkpointing** is retried only at the **smallest batch that OOMs**, so the lever is priced where it would actually be used.
- Outputs: `manifests\training_budget_v1.json` and `reports\batch_probe_v1_record.md`, both mode `"x"`; a re-run refuses. `CONSENT = False` runs the identical probe and writes nothing.
- **Disclosed:** `weights=None` (VRAM and step time do not depend on pretrained weights), TF32 and fp16 are **not** in the matrix, multi-worker DataLoader throughput is not measured, and the 2.0 GiB reserve is a planning heuristic, not a measurement. **No accuracy, no metric, no model selection.**

**Mock-verified four ways** (`/tmp/m90`, 126 synthetic clips / 4 shards / `(4,32,32)` geometry, CPU torch 2.15.0):
1. **CPU rehearsal** (`CONSENT = False`): gate **12/12**, model built, **27,861,236 params** (= 28,158,070 − 296,834, arithmetic confirmed), one smoke step OK, `VRAM NOT MEASURED`, **NO RECOMMENDATION**, nothing written — a CPU box can never lock a batch.
2. **Simulated CUDA + full matrix** (`CONSENT = True`): OOM columns render `n/a`, the checkpointing retry fires at the smallest OOM batch, the elbow rule picks **batch 8 / bf16** out of 12 rows, lock + record written, read-back 3/3 True.
3. **Re-run with the lock present** → `REFUSED: training_budget_v1.json already exists - a locked budget is never overwritten`.
4. **One byte flipped in `shard_0001.npy`** → shard-sha gate fails, **11/12**, `REFUSED`, **no file written**.
5. An earlier mock also proved the **train/test video-overlap gate** fires (it caught a real defect in the mock's role assignment, not in the cell).

---

## 2i.1 LAB RUN — `9-v1`, 2026-11-03 (`CONSENT = False`): **PASS, nothing written**

**`VERDICT: BATCH PROBE PASSED - NOTHING WRITTEN`**, total wall **153.8 s**. Gate **12/12**, and the cache proved itself again on the way in: **21/21 shards present, sized and sha256-matching `state.json`**, 12,393,876,096 B re-hashed in **59.9 s (207 MB/s)**, manifest **5,146 rows** `4f4d402c…`, 12/12 sampled clips byte-identical.

**Fold 1 measured from the cache manifest:** train **3,480 clips / 476 videos**, val **415 / 56**, test **1,251 / 168**, video overlap **0**. (Matches the frozen split exactly — 476 + 56 + 168 = 700.)

**Model:** `swin3d_t`, head `Linear(768 → 14)`, **27,861,236 params** = 28,158,070 − 296,834 ✓. `weights=None`. GPU **14.72 GiB free of 15.99 GiB** at probe start (desktop holding 1.27 GiB). TF32 matmul off, cuDNN TF32 on → the fp32 numbers are strict fp32.

### The matrix (s/step = mean of 3 measured steps after 1 warm-up)

| batch | amp | s/step | clips/s | peak alloc | peak reserved | headroom | verdict |
|---|---|---|---|---|---|---|---|
| 1 | fp32 | 0.060 | 16.79 | 1.68 | 2.21 | 12.52 | feasible |
| 2 | fp32 | 0.080 | 25.15 | 2.96 | 3.85 | 10.77 | feasible |
| 4 | fp32 | 0.153 | 26.22 | 5.55 | 7.91 | 6.72 | feasible |
| 8 | fp32 | 0.330 | 24.25 | 10.73 | **15.04** | **−0.41** | **infeasible** (fits the card, not the reserve) |
| 16 | fp32 | 11.918 | — | 21.08 | **30.41** | −15.79 | **PAGED — not a result** |
| 1 | bf16 | 0.079 | 12.68 | 1.67 | 2.09 | 12.54 | feasible |
| 2 | bf16 | 0.073 | 27.58 | 2.92 | 3.63 | 10.99 | feasible |
| 4 | bf16 | 0.116 | **34.51** | 5.40 | 6.95 | 7.67 | **feasible — CHOSEN** |
| 8 | bf16 | 0.232 | 34.49 | 10.37 | 14.06 | 0.56 | infeasible (fails the 2.0 GiB reserve) |
| 16 | bf16 | 6.672 | — | 20.30 | **27.83** | −13.21 | **PAGED — not a result** |

**Recommendation (pre-declared rule, 97 % band → smallest feasible batch): `batch 4 / bf16 / no checkpointing`.**
0.116 s/step · **34.51 clips/s** · peak allocated **5.40 GiB** · peak reserved **6.95 GiB** · headroom **7.67 GiB**.

### FINDING 1 — batch 16 did not OOM, it PAGED (and `9-v1` mislabelled it `OK`)

Peak **reserved** 30.41 GiB (fp32) and 27.83 GiB (bf16) **on a 15.99 GiB card** is physically impossible as an allocation. What happened is the **WDDM paging collapse already recorded for Module 1 at batch 32**: the Windows display driver moves pages to system RAM instead of raising `torch.cuda.OutOfMemoryError`, so `run_config`'s `except torch.cuda.OutOfMemoryError` never fired and the row printed `OK` with an 11.918 s step (≈200× the 0.060 s at batch 1). **The recommendation was never at risk** — headroom was −15.79, so the feasibility rule excluded those rows anyway — but a record that lists "11.9 s/step, OK" would be false, and an examiner who checks 30.41 GiB against a 16 GiB card would find it.
**Fix in `9-v2`:** `status = "PAGED"` whenever `peak_reserved_gib > physical VRAM`, PAGED rows get `clips/s = n/a`, never become candidates, and the console and the record both print an explicit "these are paging artefacts, not results" paragraph.

### FINDING 2 — bf16 is a speed gain, **not** a memory gain

| batch | fp32 peak alloc | bf16 peak alloc | saving |
|---|---|---|---|
| 1 | 1.68 GiB | 1.67 GiB | 0.6 % |
| 2 | 2.96 GiB | 2.92 GiB | 1.4 % |
| 4 | 5.55 GiB | 5.40 GiB | 2.7 % |
| 8 | 10.73 GiB | 10.37 GiB | 3.4 % |

bf16 bought **+32 % throughput at batch 4** (26.22 → 34.51 clips/s) for **2.7 % less memory**. The mechanism is not needed for the thesis, but the wording is: **do not write "bf16 halves memory"** — on this configuration it does not. `9-v2` prints the table and states the conclusion in the record. If a memory argument is ever needed, **gradient checkpointing** is the lever that was pre-declared for it.

### FINDING 3 — batch 1 bf16 is slower than batch 1 fp32 (0.079 vs 0.060)

The only inversion in the matrix, and it is **noise/warm-up**, not a real effect: it disappears at batch 2 and reverses hard by batch 4, and the two large-batch comparisons (b4, b8) agree with each other. `9-v2` therefore reports **mean ± sd of the 3 measured steps** in both the console table and the record, so a reader can see the spread instead of trusting a single number.

### Cost model now measured, not estimated

| quantity | value |
|---|---|
| train steps/epoch (fold 1) | **870** at batch 4 over 3,480 clips |
| forward+backward per epoch | **1.68 min** |
| 100 epochs, train only | **2.80 h** |
| 100 epochs incl. data assembly (14 % of a step) | **≈3.2 h** |
| validation per epoch | 104 forward-only passes, **~9 min over 100 epochs** (priced at an assumed 0.45× a training step — **not timed**, disclosed) |
| all four folds at 100 epochs | **≈12.8 h** |

### `9-v2` — what changed, and why it must be run once more before the write

`pp_cell09_batch_probe.py` **686 lines / 34,986 chars** (`9-v2`). Changes: PAGED detection and labelling; mean ± sd step times; the retry of gradient checkpointing now fires **only when no feasible config exists** (it skips here and says so, instead of spending a minute paging at batch 16); the measured bf16-vs-fp32 memory table; the "why" line no longer implies `fp32` was preferred when bf16 won; `val forward-pass cost` and `bf16 memory saving` added to `not_measured`.

### `9-v2` LAB REHEARSAL — 2026-11-03, 96.8 s, `CONSENT = False`: **the matrix reproduced**

Same 10 configs, same recommendation (**batch 4 / bf16**), gate **12/12** again. Both fixes behaved as designed: batch 16
now prints **`PAGED`** with `clips/s = n/a`, the console states that 6.621–11.816 s are paging artefacts, and the
checkpointing retry prints `skipped: batch 16 failed, but a feasible config exists`. The bf16-vs-fp32 memory table prints
and concludes "a SPEED choice, not a memory one". **The lock has still never been written.**

**Run-to-run drift, which decides how these numbers may be quoted:**

| config | `9-v1` | `9-v2` | drift |
|---|---|---|---|
| batch 1 fp32 step / reserved | 0.060 s / 2.21 GiB | 0.060 s / **1.85** GiB | step identical, reserved **−0.36 GiB** |
| batch 8 fp32 step / headroom | 0.330 / −0.41 | 0.315 / **−0.42** | step −4 %, verdict identical |
| batch 4 bf16 step / clips/s | 0.116 / 34.51 | 0.116 / **34.56** | < 0.2 % |
| batch 8 bf16 clips/s | 34.49 | 34.58 | +0.3 % |
| shard re-hash pass | **59.9 s (207 MB/s)** | **10.0 s (1243 MB/s)** | **6× faster — OS file cache, not the disk** |
| host batch assembly | 0.016 s (14 % of a step) | 0.008 s (7 %) | same cache effect |

**Two conclusions:** (a) **step time is reproducible to ~±4 %** but **reserved memory is not** (batch 1 moved 0.36 GiB
between identical runs, allocator state), so feasibility is judged on the **margin**, not the third decimal — batch 4's
**7.67 GiB** headroom is robust, batch 8 fp32's **−0.42** is not a coin flip; (b) hash/IO throughput depends entirely on
the OS cache state, exactly as in Cell 7 — **quote the pair, never one alone**.

### `9-v2` CONSENT RUN — 2026-11-03, 97.3 s: **CELL 9 CLOSED, BATCH LOCKED**

**`VERDICT: BATCH LOCKED - training_budget_v1.json`.** Third run, third identical matrix; batch 16 `PAGED` again at both dtypes, checkpointing retry correctly skipped, bf16 memory table unchanged.

| | |
|---|---|
| lock | `manifests\training_budget_v1.json` **1,923 B** `a8c90cf59a0163baef74630dd57aee0da917952af31deb0cb20128de3a26ac7b` |
| record | `reports\batch_probe_v1_record.md` **3,794 B** `636125d4bed664ced70d35315381d2d38f3645691d60cfa3d6fa51d91925ae73` |
| locked config | **train batch 4 · bf16 · gradient checkpointing off · AdamW · grad accumulation 1** |
| measured | **0.117 s/step · 34.33 clips/s · peak allocated 5.40 GiB · peak reserved 6.95 GiB · headroom 7.67 GiB** |
| step-time stability across the 3 runs | 0.116 / 0.116 / 0.117 s (< 1 %) |
| reserved-memory stability | batch 1 fp32 moved 2.21 → 1.85 GiB between runs, batch 4 bf16 did not (6.95 every time) |
| hash pass | 59.9 s cold → 10.0 s → 9.9 s warm (207 → 1250 MB/s) — see trap (az) |

**Replayed against the lab's exact matrix** in `/tmp/m90` through the shipped code path: PAGED rows labelled, retry skipped with the right message, bf16 memory table printed, recommendation unchanged at **batch 4 / bf16**, lock + record written, CPU path unchanged (`NO RECOMMENDATION`, nothing written). **The lock has never been written on the lab** — `training_budget_v1.json` does not exist yet.

---

## 2j `03_train_fold1.ipynb` Cell 1 — training contract and plan (`T1-v1`), written 2026-11-03

**Builder `thesis_context/create_03_train_fold1_notebook.py` (24,512 chars) creates sibling `03_train_fold1.ipynb` beside `02_preprocessing_spec.ipynb`; it refuses overwrite and embeds the read-only T1-v1 plan as the notebook's sole code cell (Cell 1). The embedded plan source is `thesis_context/pp_train_cell01_plan.py` (currently 285 lines).**

- **(A)** reads `training_budget_v1.json` and proves it belongs to this cache (`lock.cache.manifest_sha256` == the manifest on disk) and that `state.complete` is true.
- **(B)** builds the fold-1 index from `clips_P2_v1_manifest.csv`: videos → clips, clips-per-video distribution, per-class video and clip counts. It shows in numbers why **clip-level shuffling is wrong** (clips per video vary 1–8, so videos with more clips get more weight) and then **simulates 20,000 draws** of the planned sampler to prove the class mix is uniform.
- **(C)** looks for **Kinetics-400 weights** on disk and states, in the output, that random init on 3,480 clips cannot learn this task. `ALLOW_DOWNLOAD = False` by default; it never silently fetches 110 MB.
- **(D)** prints the plan: AdamW, **head lr 1e-3 / backbone lr 1e-4**, wd 0.05, cosine with 3 warm-up epochs, batch from the lock, epochs, eval cadence, measured cost per epoch and for all four folds.
- **(E)** fixes the **evaluation protocol before any result exists**: clip softmax → **mean over the video's clips** → metrics at **video level**; test opened **once**, after the fold, with the checkpoint chosen on validation only.
- **(F)** 11 gates: lock↔cache identity, `state.complete`, class order, fold-1 train/val disjoint, **no test video in train or val**, 1–8 clips per video, both roles class-balanced, batch fits the locked headroom.

**Mock-verified** (`/home/user/_mock`, 98 clips / 4 shards, CPU, numpy only): **11/11 PASS**, `VERDICT: TRAIN PLAN OK - NOTHING TRAINED, NOTHING WRITTEN`, and the sampler simulation printed a uniform class mix. A first mock also caught an ugly expression in the validation-count line, fixed before shipping.

**The three decisions were put to the user on 2026-11-03 and are now FIXED:** **pretrained `KINETICS400_V1`**, **50 epochs**, **select on `val_video_macro_f1`**. They are hard-coded as named constants at the top of `T1-v1` (`ALLOW_DOWNLOAD = True`, `WEIGHTS_TAG`, `EPOCHS = 50`, `SELECT_ON`) so the training cell reads them from one place instead of re-deciding them.

### The pretrained route was PROVED, not assumed

`T1-v1` (the new notebook's Cell 1) builds `swin3d_t(weights="KINETICS400_V1")` and performs the exact head surgery the training cell will use. Run in the mock workspace with a real download:

| item | value |
|---|---|
| checkpoint | `swin3d_t-7615ae03.pth` — **127,447,114 B (~122 MiB)**, not the "~110 MB" first assumed |
| url | `https://download.pytorch.org/models/swin3d_t-7615ae03.pth` |
| state_dict | **185 tensors**, head = `head.weight (400, 768)` + `head.bias` |
| after swapping in `Linear(768 -> 14)` | **183 backbone tensors load, 0 missing outside the head, 0 unexpected -> CLEAN** |
| gate | **12/12 PASS**, `VERDICT: TRAIN PLAN OK` |

**A defect found while doing it (and fixed):** `load_state_dict(sd, strict=False)` **still raises on a shape mismatch** — `strict=False` forgives missing/unexpected *keys*, not a `(400,768)` tensor landing in a `(14,768)` layer. The cell must drop `head.*` from the checkpoint dict first, then load with `strict=False`; that is now what it does, and it prints the counts so the surgery is visible. The gate treats an unavailable download as a **hard stop**, not a warning: a 14-way video task cannot be learned from scratch on 3,480 clips.

**Measured campaign cost at the approved 50 epochs:** one epoch **107.3 s** (101.8 s train + 5.5 s validation) → **1.49 h per fold**, **5.96 h for all four folds** (30 ep would be 3.6 h, 100 ep 11.9 h).

### Lab run on `03_train_fold1.ipynb` Cell 1 — 2026-11-03

User pasted the actual lab output: Kinetics checkpoint cached (127,447,114 B), 183 backbone tensors loaded CLEAN, torch 2.14.1+cu126 / torchvision 0.29.1+cu126. Plan prints exactly the approved config (AdamW, head 1e-3, backbone 1e-4, wd 0.05, cosine + 3 warm-up, bf16 batch 4, 50 epochs, val every epoch, select on video macro-F1, patience 10), measured cost 1.8 min/epoch / 89.0 min for 50 / 5.94 h projected for 4 folds. **Gate 12/12 PASS; `TRAIN PLAN OK - NOTHING TRAINED, NOTHING WRITTEN`.** This is a pass to build Cell 2, not evidence of training or a metric.

### Cell 2 draft status

`thesis_context/train_cell02_fold1.py` (`T2-v1`, **320 lines / 15,168 chars**) has been written for `03_train_fold1.ipynb` Cell 2. It verifies the lock/cache identity and re-hashes every shard immediately before training, indexes train/val only (filters test rows without retaining them), uniformly samples video then clip, fine-tunes Kinetics400 Swin3D-T with the locked batch-4/bf16 configuration, evaluates macro-F1 on video-averaged softmax each epoch, uses patience 10, and writes best checkpoint + metrics/config into a new `runs\fold1` directory (refuses overwrite). Syntax (`ast.parse`) passed before handover. **Lab execution began 2026-11-03 and is currently STILL RUNNING per user.** 21/21 shard hashes verified; lock batch 4/bf16; train 3,480 clips/476 videos, val 415/56; test rows retained/clips read 0; pretrained backbone loaded; 3,480 video-uniform draws/epoch. User pasted epochs 1–7 only:

| epoch | train loss | val video macro-F1 | val video accuracy | seconds |
|---:|---:|---:|---:|---:|
| 1 | 1.0853 | 0.2430 | 0.2679 | 122.2 |
| 2 | 0.3005 | **0.2843 (best so far)** | 0.2857 | 120.4 |
| 3 | 0.3520 | 0.2571 | 0.2679 | 120.3 |
| 4 | 0.1629 | 0.2162 | 0.2321 | 120.3 |
| 5 | 0.1875 | 0.2221 | 0.2500 | 120.1 |
| 6 | 0.1060 | 0.2490 | 0.2321 | 120.1 |
| 7 | 0.1525 | 0.2544 | 0.2857 | 120.3 |

The run subsequently completed: **early stop after epoch 12** (10 consecutive epochs without improvement, 3–12). Best checkpoint epoch **2**, validation macro-F1 **0.2843**, accuracy **0.2857**; checkpoint **349,231,351 B**, metrics `runs\fold1\epoch_metrics.csv`, config `runs\fold1\run_config.json`. Total wall time **1455.3 s = 24.3 min**. Validation loss declined sharply while video macro-F1 stayed low/fluctuated, an overfitting/generalization concern, not grounds to claim a final result. Official test not opened; no test metric. The checkpoint is the selected validation checkpoint only.

**Next read-only step prepared:** `thesis_context/train_cell03_val_audit.py` (`T3-v1`, 153 lines) re-loads this saved checkpoint, re-computes only the 56 validation videos, reports per-class video metrics/confusion matrix, checks recomputed macro-F1 agrees with checkpoint, and writes nothing. Syntax parsed before handoff. **Lab run failed at model reconstruction only**: `swin3d_t(weights=None)` creates the default 400-way head, while saved fold checkpoint correctly contains `Linear(768->14)` (`head.weight (14,768)`, `head.bias (14)`). Gate-style failure is informative, not checkpoint corruption. `T3-v1` has been patched to replace `model.head = torch.nn.Linear(model.head.in_features, 14)` before `strict=True` load; local `ast.parse` passes, patch order checked. **Not rerun on lab**. User replaced/reloaded the full Cell 3 code and it passed. Actual audit: checkpoint epoch 2; recomputed macro-F1 **0.2843** and accuracy **0.2857**, exact agreement within 1e-5; 56 videos/415 clips, test clips read 0. Per-class support is only **4 videos each**: recalls/F1 — Abuse .50/.571; Arrest .50/.500; Arson .25/.222; Assault 0/0; Burglary 0/0; Explosion 0/0; Fighting .25/.400; Normal .50/.400; RoadAccidents .25/.222; Robbery .50/.308; Shooting .25/.250; Shoplifting 0/0; Stealing .25/.250; Vandalism .75/.857. Confusion matrix was printed (full run output lives in chat). Accuracy corresponds to **16/56** validation videos. Read-only audit completed, **official test untouched**. This is a weak/unstable validation result, not a final test result; each class has n=4, so one video changes recall by 25 points. Do not infer class-level conclusions strongly and do not adapt repeatedly to this validation split without documenting selection bias.

### Fold 2 run — 2026-11-03, `T4-v2`

The first `T4-v1` was interrupted by PC update during epoch 4. Its `runs\fold2` partial attempt was preserved: 4 metrics rows, best so far epoch 2 (macro-F1 .33895589 / accuracy .32142857), checkpoint 349,231,351 B. The rerun correctly refused overwrite, producing only an IPython exit hint. User chose a new same-protocol attempt in `runs\fold2_attempt2`.

`T4-v2` lab output: 21/21 shard hashes; fold 2 train 3,473 clips / 476 videos; val 414 clips / 56 videos; test rows retained/clips read 0. Early stop epoch 12, best epoch 2, **val macro-F1 .33895589 (printed .3390), accuracy .32142857**, checkpoint 349,231,479 B; metrics and config saved in `runs\fold2_attempt2`; wall 1505.5 s. This is still validation-only and no performance claim; official test untouched.

`T5-v1` lab output: checkpoint 349,231,479 B / epoch 2; 56 validation videos / 414 clips; recomputed macro-F1 **.3390**, accuracy **.3214**, agrees within 1e-5; test clips read 0. Per class support = 4, so per-class scores remain noisy. Official test untouched.

`T6-v1` lab output: 21/21 shard hashes; fold 3 train 3,504 clips / 476 videos; val 409 clips / 56 videos; test rows retained/clips read 0. Early stop epoch 11 (10 epochs after best), best epoch 1, **val macro-F1 .2631**, accuracy **.2679**, checkpoint 349,231,415 B in `runs\fold3`; wall 1344.8 s. Test untouched; no final/test claim.

`T7-v1` lab audit: checkpoint 349,231,415 B / epoch 1; 56 validation videos / 409 clips; recomputed macro-F1 **.2631**, accuracy **.2679**, agrees within 1e-5; test clips read 0. Per class support = 4, so per-class scores remain noisy. Official test untouched.

`T8-v1` lab output: 21/21 shard hashes; fold 4 train 3,521 clips / 476 videos; val 427 clips / 56 videos; test rows retained/clips read 0. Early stop at epoch 14, best epoch 4, **val macro-F1 .2065**, accuracy **.2321**, checkpoint 349,231,415 B in `runs\fold4`; wall **1721.1 s**. Official test untouched; no test result.

`T9-v1` lab audit: checkpoint 349,231,415 B / epoch 4; 56 validation videos / 427 clips; recomputed macro-F1 **.2065**, accuracy **.2321**, agrees within 1e-5; test clips read 0. Per class support = 4; official test untouched.

`T10-v1` lab output: all four completed runs pass the 10-epoch early-stop window. Best per-fold validation macro-F1: fold1 **.284336** (ep2), fold2 **.338956** (ep2), fold3 **.263116** (ep1), fold4 **.206473** (ep4); mean **.2732 ± .0548 sample SD**. Video accuracy: .285714 / .321429 / .267857 / .232143; mean **.2768 ± .0372**. This is an average of **checkpoint-selected validation** scores and is optimistically selection-biased, not an unbiased test/CV estimate. Four val sets each have 56 videos / 4 per class. Test not read; no files written.

### Critical protocol-compliance finding (noticed after T10)

Reviewing frozen D2 against T2/T4/T6/T8 shows a **training-input deviation**: completed runs used `eval_P2`; D2 requires the deterministic `grid16` candidate pool with seeded choice of 8/video/epoch. Preserve prior runs as exploratory. T11 resolved 700/700 sources. T12 full build output: frozen hashes match, 8,783 clips/700 videos/14 classes, 35 shards, 21,153,398,784 B raw payload (19.70 GiB); T13 confirms actual .npy shard files total 21,153,403,264 B including 4,480 B headers; 580.5 GB free, 11/11 prebuild gates, 112 seek probes all matched, shard-0 rehearsal passed/deleted, build 518.7 s / total cell 563.2 s; 35 shards reloaded with shape/dtype, 12/12 source re-decodes byte-identical, 29 stored-static, 0 short, manifest 1,422,997 B, `state.complete=True`, record SHA256 `c0d44d38...71d02c`. Printed cap label said `min(8,n_full)` but actual condition enforced `min(16,n_full)`; workspace label corrected, lab output preserved as-run. No training/test scoring. T13-v1 path bug was corrected in T13-v2. Lab T13-v2 passed 25/25: all 35 shard hashes, shapes/dtypes and state byte counts match; manifest SHA matches; 8,783 rows align to frozen index; all four folds have disjoint 476-train/56-val, 14-class balance. Train video candidates <8: 99/98/91/91 (folds 1–4). Actual shard bytes 21,153,403,264 B = raw payload 21,153,398,784 B + 4,480 B NPY headers. No videos decoded or test metrics computed. User delegated under-8 handling for best expected training balance; choose 8 draws/video, without replacement at n>=8 and with replacement at n<8. This preserves fixed 8 draws/video under D2; it is a protocol rationale, not an empirical claim of superior performance.

**Interpretation:** modestly above uniform chance for 14 balanced classes (~.071), but weak absolute performance for a usable classifier; best-score range .206–.339 and early stopping at epochs 1–4 indicate unstable/poor generalization. Do not claim the system performs well; report as a weak baseline and discuss limits. No official test score exists.

**Historical decision, now resolved:** the user chose validation-only work before final test. The immediate priority is a D2-compliant fold-1 rerun, not opening test. Official test remains sealed; no test metric may guide selection.

The earlier choice to continue folds 2–4 unchanged was carried out before the D2 discrepancy was discovered. Those four runs are now preserved as exploratory. Do not treat that historical instruction as authorization to repeat the non-compliant sampler.

---

## 2g. Cell 7 — P0 smoke (`7-v1`), written + mock-verified 2026-11-03

Script `thesis_context/pp_cell07_p0_smoke.py` — **28,549 B, 594 lines**, `CONSENT = False`, one pasteable cell. **Lab run pending.**

**What it does.** Decodes the whole P0 workload **end to end** (seek → 16 frames → anisotropic resize to 224×224 → uint8) and measures the rate a real epoch will see, plus the data-side GPU footprint of one whole P0 set. Cell 6's 68–72 clips/s never resized a frame, so it is an upper bound; this cell is the honest number. **No model, no forward/backward, no frame written; `clips_P0_smoke\` is NOT created** — Cell 8 owns every byte of cache.

**Structural facts it depends on (important for Cell 8 too):**
- **`clip_index_v1.csv` holds ONLY `eval_P2` (5,146) + `grid16` (8,783) — there are no P0 rows.** So Cell 7 derives P0 from the ffprobe durations and the frozen rule (`n_full = max(1, floor(dur*30/128))`, `picks(n,1)`) and then **cross-checks `n_full` against the frozen index on all 700 videos** — that cross-check is what ties the derived P0 set to the frozen artefact.
- Centre convention is **exactly Cell 5's shipped `picks(n, 1)` = `[n // 2]`, and `[0]` when `n_full == 1`** — not re-invented.
- Path resolution repeats the order Cell 6 validated: `RAW/<split_relative_path>` first, ffprobe `absolute_path` second.
- **New decision made by this cell (the frozen spec is silent): interpolation kernel = `cv2.INTER_AREA`.** It is printed and written into the record; **Cell 8 must use the same kernel** or the cache will not match the measurement. Same for `RESERVE_GIB = 4.0`, the headroom a whole-set tensor must leave for the model before a set counts as "resident" (a planning heuristic, not a measurement).

**Eight gates:** one P0 clip per official video · every clip 16/16 frames · 224×224×3 uint8 · ffprobe `n_full` == frozen index · P0 total == frozen spec total · P0 per-class == frozen spec (14/14) · centre clip lies on the frozen `eval_P2` lattice for the `n_full ≤ 8` subset · no clip is 16 identical frames.

**Disclosed limitation:** for the `n_full ≤ 8` videos, `eval_P2` covers the *whole* lattice, so that cross-check validates the **lattice arithmetic** but **cannot single out the centre index**. The record says so in those words.

**Expected official counts come from the spec, never hardcoded:** `EXPECT_OFFICIAL = spec["measured_dataset_facts"]["official_videos"]` (700 on the lab), and the P2/grid16 workload sizes come from the index's own row counts. This is why the same script runs unchanged against a 14-video mock.

**Mock-verified (`/tmp/m70`, 14 synthetic 320×240 videos, 128–6,000 frames):** dry run → **8/8 PASS**, `ALL CHECKS PASSED`, nothing written · `CONSENT = True` → record **5,014 B**, read-back finds the verdict, the index hash and the rate, `clips_P0_smoke\ exists: False` · re-run → `REFUSED: p0_smoke_v1_record.md already exists` (a graceful `SystemExit`, not a traceback). The **VRAM branch was executed too**, against a stub `torch` (`/tmp/faketorch`) because the sandbox has no CUDA: uint8 → float32 → `/255.0` peaks printed, and the `RESERVE_GIB` test printed `DOES NOT FIT - Cell 8 must chunk` when the set is too big. The no-torch branch prints `VRAM NOT MEASURED … a SKIP, not a failure` and the record shows `not measured` instead of `nan`.

---

### 2g.1 LAB RUN — `7-v1`, 2026-11-03 (`CONSENT = False`, nothing written): 7/8, one gate was wrong

**Everything that mattered passed. The cell's last gate was badly worded and the wrong gate lost.**

| measurement | lab value |
|---|---|
| P0 clips | **700**, 14 classes × **50** each, 14/14 `ok` |
| `n_full` vs the frozen index | **0 disagreements** |
| paths resolved | **700 / 700** — `RAW/<split_relative_path>` **50**, ffprobe `absolute_path` **650** |
| decoded | **11,200 frames in 50.47 s** → **13.87 clips/s end to end** |
| attribution | **open+seek 33.19 s (66 %)** · read 7.39 s · resize+store 6.72 s · 0.66 ms/frame |
| memory | array (700, 16, 224, 224, 3) uint8 = **1.57 GiB** |
| single-thread subset | 100 clips, 4.30 s → **23.27 clips/s per worker** (warm OS cache — upper bound) |
| VRAM | uint8 **1.57 GiB** · float32 peak **7.85 GiB** · `/255.0` as a *copy* peak **14.13 GiB** |
| disk | free **594.7 GB** of 1,000.2 GB; P2 + 20 % needs **14.9 GB** → ROOM OK |
| static clips | **1** |

**The finding:** `FAIL no clip is 16 identical frames — 1 frozen clips`. That check assumed every clip contains motion, which nothing on the lab says. A static CCTV window is **real data**, not a decoder bug. **A gate built on an unstated assumption is a wrong gate** — the same class of error as `5-v1`'s `train + test = 700` (trap bo).

**What the numbers already tell us (keep these):**
- **open + seek is 66 % of the wall time.** Opening the container, not decoding, dominates. One clip per video (P0) forces one open per video, so a **cache removes that cost for every later epoch** — this is now a measured argument for Cell 8, not an assumption.
- 13.87 clips/s vs Cell 2's **16.28 clips/s** planning figure — the older figure is **validated to within 15 %**, so it stands as the planning number and neither replaces the other.
- **The `/255.0` copy is a trap:** peak **14.13 GiB** on a 15.99 GiB card. Normalisation must be **in place** (`x.div_(255)`) or done per batch; a whole-set float32 copy is effectively an OOM waiting for the model to load.
- **A whole P2 set (11.54 GiB) or grid16 set (19.70 GiB) cannot sit next to a model.** Cell 8 must chunk; per-epoch the loader streams from the cache.
- data-side epoch cost at the measured rate: P2 **6.18 min/pass**, grid16 **10.55 min/pass**, 100 epochs ≈ **10.31 h** (data only, no GPU time).

### 2g.2 The fix — `7-v2` (RAN ON THE LAB 2026-11-03: 8/8 PASS, nothing written)

The gate is replaced by what should have been asserted: **the extractor must not destroy diversity the source actually has.**
- **`(C2)` diagnosis:** every clip with 16 identical *stored* frames is re-decoded by **two independent routes** — `CAP_PROP_POS_FRAMES` seek, and `grab()` sequentially from frame 0 — and the **raw, pre-resize** frames are compared per frame with `np.array_equal`, plus distinct counts and consecutive `max|diff|`.
  - raw frames identical on both routes and 1 distinct → **`SOURCE STATIC`** (real data, kept).
  - raw frames distinct → **`EXTRACTOR COLLAPSE - BUG`** → the gate fails.
- **Gate:** `no clip was collapsed by the extractor`. Stored-static clips are reported as **INFO** and the record states plainly that they are **kept, never filtered** (the frozen long-video rule is a sampling rule only).
- The record also now carries the **open+seek dominance** and the **warm-cache caveat** on the single-thread figure.

**LAB RESULT (`7-v2`, `CONSENT = False`): `checks: 8/8 PASS` → `ALL CHECKS PASSED`.**
The diagnosis named the one suspect and cleared it:

```
Shooting/Shooting047_x264.mp4
  class Shooting | start_frame 256 | nb_frames 8,287 | duration 276.2 s | n_full 64
  raw frames: seek 16/16 distinct 1 max|diff| 0.000 | sequential 16/16 distinct 1 max|diff| 0.000
  the two decode routes are identical: True
  VERDICT: SOURCE STATIC
static sources: 1 | extractor collapses: 0
```

So the extractor is clean on all 700 clips: 699 clips carry genuine motion, and
**`Shooting047` frames 256–271 are a genuinely static 0.53 s window** kept as real data.
Everything else repeated exactly (700/700 clips, 14/14 classes × 50, 0 `n_full`
disagreements), and the VRAM block reproduced: uint8 **1.57 GiB**, float32 **7.85 GiB**,
`/255.0` copy **14.13 GiB**.

**Mock tests (all executed):**
1. `/tmp/m70` with `Vandalism000` rewritten as a genuinely static 6,000-frame video → **1 suspect → `SOURCE STATIC`** (raw 1 distinct of 16 on both routes, max|diff| 0.000, routes identical) → **8/8 PASS**, record 6,185 B with the static section populated.
2. **Injected collapse** (`arr[i, j] = arr[i, 0]` for j > 0, i.e. the extractor repeating the first frame) → **13 `EXTRACTOR COLLAPSE - BUG`**, gate **7/8 FAIL**, `projected size 0 B`, nothing written. The failure branch is proven, not assumed.
3. `CONSENT = True` on the clean mock → record written + read-back (verdict, index hash, rate all found) · re-run → `REFUSED` · gate-fail path → `SystemExit: REFUSED: the gate did not pass`, never a traceback.

---

### 2g.3 The second finding — the OS file cache moves the rate by 1.7× (`7-v3`)

`7-v1` measured **13.87 clips/s** with open+seek **33.19 s**. `7-v2` measured **23.81 clips/s** with open+seek **12.68 s**. Same plan, same files, same code path. The difference is the **OS file cache**: `7-v1` touched the 26.01 h of footage cold, `7-v2` re-read files the machine had just served.

**Why this had to be fixed before `CONSENT = True`:** freezing a single number would have written a **cache-warm** figure into the record labelled simply "the rate". That number is unusable as a planning figure, because a first `clips_P2_v1\` build pays the cold cost.

**The fix (`7-v3`):** the decode is split into `decode_pass()` (both passes share one buffer, so peak RAM is unchanged) and the cell reports **both**:
- **pass 1** — cache state as found; **this is the number the projection tables use**, because it is what a first Cell 8 run pays;
- **pass 2** — warm by construction; the recurring cost, and what a cached epoch avoids.
- The cache effect is printed as a percentage with both open+seek figures, and the record states plainly that **neither number replaces the other and neither is quoted alone**.
- Diversity counting moved **before** pass 2 (pass 2 reuses the buffer), and the single-thread worker figure is flagged as warm-cache, i.e. an upper bound.

**Measured ranges to carry forward:** end-to-end P0 decode is **13.87 clips/s cold → 23.7–24.0 clips/s warm**; open+seek is **33.19 s cold → ~12.6–12.8 s warm** over 700 videos. Cell 2's **16.28 clips/s** planning figure sits inside that range, so it stays valid and is not replaced.

**`7-v3` LAB RUN (2026-11-03, `CONSENT = False`, nothing written): 8/8 PASS again, and it exposed a hole in the two-pass idea.**
Pass 1 **23.71 clips/s** (open+seek 12.80 s) vs pass 2 **24.04 clips/s** (12.59 s) = **+1.4 %**. So by the time `7-v3` ran, the OS file cache was **already warm** — the cell was measuring **warm-vs-warm stability**, not the cold cost. Two useful facts survive: (a) the warm rate is **reproducible** (23.81, 23.71, 24.04 across three runs, ±0.7 %), and (b) the **only cold observation remains `7-v1`'s 13.87 clips/s / 33.19 s**, because a reboot was never part of the sequence.

**The fix — `7-v4`:** `already_warm = abs(cache_gain) < 10 %`, and the branch decides what the output and the record may claim:
- cache warm → *"pass 1 did NOT pay first-touch cost, so this is a WARM figure"*, plus the cold reference by name (`7-v1`, 13.87 clips/s, 33.19 s);
- cache cold → *"pass 1 DID pay first-touch cost"* and pass 1 is the cold-ish figure.
The record gains a **cold-reference row** in the two-pass table and a sentence giving the full observed span with *"none of them replaces another"*. Both branches were executed in the sandbox (natural run → cold branch; forced-threshold copy → warm branch), and the overwrite refusal was re-tested.
**`7-v4` LAB DRY RUN (2026-11-03, `CONSENT = False`, nothing written): 8/8 PASS, and the verdict fired correctly.**
Pass 1 **23.80 clips/s** (open+seek 12.65 s) vs pass 2 **23.81** (12.80 s) = **+0.1 %** → warm-warm again, and the cell said so in its own words:

```
VERDICT: the file cache was ALREADY WARM when this run started - pass 1 did NOT
pay first-touch cost, so 23.80 clips/s is a WARM figure, not a cold one.
The only cold observation on record is 13.87 clips/s (7-v1, 2026-11-03, open+seek 33.19 s).
measured range for the P0 decode, all observations: 13.87 - 23.81 clips/s
```

**The warm rate is now reproducible to better than 1 %** across four independent measurements — 23.81, 23.71, 23.80, 23.81 clips/s (open+seek 12.65–12.80 s) — against a single cold observation of **13.87 clips/s / 33.19 s**. Use **≈ 23.8 clips/s (warm)** and **13.87 clips/s (cold, `7-v1`)** as the two citable figures; never quote one without the other.

**Projected record size 7,995 B.** `(C2)` reproduced `Shooting047` → `SOURCE STATIC`, `static sources: 1 | extractor collapses: 0`; VRAM reproduced (1.57 / 7.85 / 14.13 GiB); disk 594.7 GB free; P2 and grid16 both `DOES NOT FIT - Cell 8 must chunk`.

**Deliberately NOT done:** no forced cache flush (needs admin tooling) and no reboot experiment. A cold number is nice-to-have, not decision-changing — Cell 8 measures its own wall time, and any epoch after the cache exists never re-reads the videos at all.

### 2g.4 `7-v4` CONSENT RUN — CELL 7 CLOSED (2026-11-03)

**Result:** `VERDICT: P0 SMOKE RECORD WRITTEN` — `8/8 PASS`; read-back 7,994 chars with
`has the verdict: True | mentions the index hash: True | states the rate: True` (3/3) and
`clips_P0_smoke\ exists: False` (correct — P0 is measured, never cached).

**Record artefact — cite this, not the console:** `reports\p0_smoke_v1_record.md` — **7,995 B**,
sha256 `b222a7dfe820ed8db94ecc20dacc82589c59f3a2a22952dbbc02115fe5ecad32`. The 7,995 B projection made in
§2g.3 was **exact**. Read-back is 7,994 characters because the file ends in a newline.

**Consent-run numbers:** pass 1 **23.81 clips/s** (open+seek 12.66 s), pass 2 **23.75 clips/s** (12.93 s) =
**−0.3 %**. Two consecutive passes inside one process again prove **warm-vs-warm**, not cold-vs-warm
(traps bx/cc); the verdict fired correctly and said so in its own words.

**Citable throughput pair — never quote one without the other:**
- **warm ≈ 23.8 clips/s** (reproducible over four runs: 23.71 / 23.80 / 23.81 / 23.81; open+seek 12.6–12.9 s)
- **cold 13.87 clips/s** (`7-v1`: 50.47 s total, open+seek 33.19 s)
- single-thread 23.35 clips/s → **3.67 min/epoch**; 4-worker projection **0.92 min/epoch**.

**Invariants (unchanged in every run):** 700 clips = 14 × 50; `n_full` mismatch **0**; paths 700/700
(RAW 50 + ffprobe 650); array `(700, 16, 224, 224, 3)` uint8 = **1.57 GiB**; exactly **1 static clip**
(`Shooting/Shooting047_x264.mp4`, start 256, `n_full` 64, 276.2 s → `SOURCE STATIC`); **0 collapses**.

**Not measured, still open:** no cold cache number for the consent run (a reboot/`RAMMap` flush was never
part of the sequence), and the 4-worker figure is a projection, not a measurement.

**Pass-1 time budget (29.40 s wall for 11,200 frames, per-frame read 0.62 ms):** open+seek **12.66 s** + frame read
**7.00 s** + resize/store **6.72 s** = 26.38 s attributed, leaving **3.02 s (10.3 %) unattributed**
(loop/alloc/bookkeeping). Two consequences to carry into Cell 9: (a) **~67 % of the wall time is decode I/O** and
**~23 % is the CPU `INTER_AREA` resize** — the resize costs almost exactly as much as reading all 11,200 frames
(6.72 vs 7.00 s), so it is not free and a 4-worker DataLoader only pays off if decode, not resize, is the bottleneck;
(b) `cv2` was left at **24 threads** (cpu count 24) and restored to 24 after the single-thread subset
(100 clips in 4.28 s → 23.35 clips/s per worker — warm-cache, so an upper bound).

**Sampling diversity of the P0 set:** **69 distinct centre start frames** (min 0, max 4,432); **10 videos have
`n_full == 1`**, so their only clip necessarily starts at frame 0; **163 videos have `n_full <= 8`**, i.e. `eval_P2`
spans their whole lattice — those 163 are exactly what the lattice gate checks. P0 is one clip per video and
therefore a *coverage* sample, not a diversity sample: 700 clips over 26.01 h of footage is **3.2 % coverage**, and
no P0-based claim about temporal coverage inside a video is licensed.

### 2h Cell 8 — `8-v1` WRITTEN + MOCK-VERIFIED 2026-11-03 (lab run still pending)

**`thesis_context/pp_cell08_p2_cache.py` exists and has now been run on the lab: 29,929 B, 654 lines, sha256 `a457faf4c9450596…`** (the first lab rehearsal found two defects — see §2h.1).
(The earlier chat-only paste was lost when the conversation was condensed; this is a fresh implementation of the
same contract, built against the **real** 16-column header read from the lab's `clip_index_v1.csv`.)

**Mock-verified in `/tmp/m80`** (14 classes × 1 video, 320×240, 73 `eval_P2` rows + 73 `grid16` rows to exercise
the policy filter, half the videos deliberately outside `raw\` to exercise the path fallback), six scenarios:

| scenario | result |
|---|---|
| `CONSENT = False` rehearsal | **PASS** — shard 0 built in `mkdtemp`, mmap reload shape/dtype OK, 3 clips re-decoded byte-identical, manifest + state round-trip OK, temp folder deleted |
| `CONSENT = True` full build | **BUILT AND VERIFIED** — 10 shards (mock `SHARD_SIZE = 8`), every shard reloaded, **12 / 12** clips re-decoded byte-identical, manifest mode `"x"`, `state.json` `complete = True`, record written |
| re-run with the manifest present | **REFUSED** at the gate (`manifest does not already exist`), nothing decoded |
| corrupt 1 byte in `shard_0003.npy`, delete the manifest | **9 / 10 shards reused, 1 rebuilt**, and the rebuilt shard reproduced the **identical sha256** → the build is deterministic |
| one video hidden | gate prints `unresolved 1` + `MISSING`, `checks: 10/11`, **`REFUSED`**, no traceback, nothing written |
| disk too small (sandbox: 1 GB free) | disk gate fired **before any decode** |

**Three defects found and fixed by the mock, not by the lab:** (a) the banner and the record hardcoded `21 shards`
and `8,783 grid16 clips` — both now computed from the index (trap bx); (b) the `n_full` gate recomputed the frozen
rule from `duration_sec` alone, which can floor one frame differently on a value rounded in the CSV — it now
evaluates the same rule on **both** `duration_sec` and `nb_frames` and prints both counts (0 disagreements in the
mock, 73/73 on each route); (c) an empty long-video probe list rendered as a blank line in the record.

**Contract to check on the first lab run:** `clips_P2_v1\` = **21 shards × ≤256 clips** of
`(n, 16, 224, 224, 3)` uint8 (2,408,448 B/clip, **12.4 GiB** total); atomic `state.json` with per-shard sha256
(resume reuses only hash-matching shards); `clips_P2_v1_manifest.csv` with per-clip sha256 + `role_f1..f4`,
opened mode `"x"` so it **refuses to overwrite**; `INTER_AREA`; disk gate **≥ 14.9 GB**; `eval_P2` only
(5,146 clips) — **`grid16` (8,783) deliberately not cached**. With `CONSENT = False` it rehearses the whole
write path on shard 0 inside `tempfile.mkdtemp()` (build → reload → re-decode 3 clips and byte-compare
→ manifest + state round-trip) and then deletes the folder, so a `NameError` in the build path surfaces for free.

### 2h.1 LAB REHEARSAL — `8-v1`, 2026-11-03 (`CONSENT = False`): **PASS, nothing written**

**Gate `11/11 PASS`** on the real data: 5,146 `eval_P2` rows, `(video, clip_idx)` unique 5,146/5,146, max
`end_frame` 8,872, `n_full` disagreements **0**, `clips per video == min(8, n_full)` 700/700, 14 classes,
`role_f1..f4` valid over 4 folds × 5,146 rows, paths **700/700**, disk 594.7 GB free, manifest absent.

**Plan measured on the lab:** **21 shards** × ≤256 clips, 2,408,448 B/clip, total **12,393,873,408 B = 11.54 GiB**;
700 videos; per-class `eval_P2` counts run 281 (RoadAccidents) … 399 (Arrest). Path routes: **RAW 50 | folder scan
650**, 0 unresolved — the folder-scan fallback (added because the ffprobe column name is unverified) found exactly the
650 that Cell 7 got from `ffprobe absolute_path`, so the ffprobe route was never needed.

**Shard 0 built in the temp folder: 256 clips, 616,562,816 B, 12.7 s** → **20.2 clips/s** including per-clip sha256 and
`np.save` (below the 23.8 clips/s decode-only rate, as expected). mmap reload `(256, 16, 224, 224, 3)` uint8 OK;
3 clips re-decoded byte-identical; manifest 256 rows and the state sha256 round-tripped; **static clips 1** (the known
`Shooting047` window). Full-build projection from this measured rate: **≈ 4.2 min** of decode+hash+save, plus the verify pass.

**Two real defects the lab found, both fixed the same day (`8-v1` → 29,929 B, 654 lines, `a457faf4…`):**
1. **`temp folder deleted: False`** — the rehearsal left **616 MB** behind in
   `C:\Users\RPC02\AppData\Local\Temp\p2_rehearsal_qh_o69g6`. Cause: `np.load(mmap_mode="r")` kept the file handle
   open and `shutil.rmtree(ignore_errors=True)` silently swallowed the Windows error. Fix: materialise the mmap, `del` it,
   `gc.collect()` before deleting, then verify the folder is really gone and **fail the cell if it is not**. The leftover
   folder still has to be deleted by hand once.
2. **The long-video probe was blind.** 106 `eval_P2` videos exceed 6,000 frames, but every one of their *first* clips starts
   at frame 0, so the probe compared frame 0 with frame 0 and proved nothing about seeking into a long file. Fix: keep the
   first-clip probe and add up to **6 mid-video probes** whose start frame is **> 0** (bounded by 20,000 frames so the
   sequential route stays affordable). Mock run with the probe forced on: 20 probes, 6 mid-video, **0 DIFFERENT**.

**Also confirmed necessary:** the `n_full` gate's two-route form. On the real index the `duration_sec` route matches
**5,146/5,146** rows while the `nb_frames` route matches **5,138/5,146** — i.e. **8 videos sit on a 128-frame rounding
boundary**, and a single-route gate would have failed the whole cell on a data artefact rather than a real disagreement.

**Second rehearsal, after both fixes (`8-v1`, `CONSENT = False`, same lab session): CLEAN PASS.**
Gate 11/11 again (identical numbers — 5,146 rows, 21 shards, 11.54 GiB, paths 700/700 = RAW 50 + scan 650,
disk 594.7 GB). **112 probes, 6 of them mid-video, 0 DIFFERENT**; the mid-video starts were
1,040 / 512 / 480 / 872 / 1,768 / 384 — i.e. real non-zero seeks into long files, which the first probe never tested.
Shard 0: 256 clips, 616,562,816 B, **12.5 s → 20.4 clips/s** (decode + sha256 + save) → **full build ≈ 4.2 min**;
mmap reload OK, 3 clips byte-identical, manifest 256 rows, state sha256 matched, **static 1, short 0**,
**`temp folder deleted: True`** (the leak is genuinely fixed, not hidden). Total cell time 22.4 s.

**Status: awaiting `CONSENT = True`.** Expected then: 21 shards, 11.54 GiB, `clips_P2_v1_manifest.csv` 5,146 rows,
`state.json` `complete = True`, `reports\p2_cache_v1_record.md`, verdict `P2 CACHE BUILT AND VERIFIED`.

**Rules that must not be relaxed:** the per-class gate is **not** to be hand-fixed if it fires — a mismatch is
a finding, diagnose it before touching the gate (trap ca); and nothing is written until the rehearsal is green.

---

## 2f. Cell 6 — decoder check and timing (`6-v1`)

Script `pp_cell06_decoder.py`, **15,414 B**, one pasteable cell. **No frame is written to disk.**

- **Sample:** up to 12 videos, deterministic and stratified by `n_full` (quantile cuts at 0 / 10 / 25 / 50 / 75 / 90 / 100 %, plus up to 2 of the ten `n_full = 1` videos). Video path resolved as `RAW/<split_relative_path>` first, then the ffprobe `absolute_path`, and every resolution is printed.
- **Equivalence (the real question):** for each sampled video the same frames are decoded **twice** — once by sequential `grab()`/`retrieve()`, once by `set(CAP_PROP_POS_FRAMES, start)` + 16 × `read()` — then compared with `np.array_equal`. A per-frame mean absolute difference is also reported so a "close but different" frame cannot hide behind a boolean. Videos longer than 6,000 frames get seek timing only (a full sequential pass on the 4,730 s video would dominate the cell).
- **Speed:** clips/s for seek+read16, fps for sequential, then the **whole workload** priced: P0 700, P2 5,146, grid16 8,783 clips — and a single sequential pass over all 700 videos, which costs the same no matter the workload.
- **Cache pricing:** 2.41 MB per clip at 224×224 uint8 → P2 eval ≈ **12.4 GB** uint8 (≈ 49.6 GB float32), grid16 ≈ 21.2 GB uint8.
- **Disk:** printed as a **WARNING, not a gate** — free space is Cell 8's precondition and must not stop the measurement being recorded. The figure is carried into the record so Cell 8 can refuse.
- **Clip sanity:** the 16 frames of one clip must not be identical (a seek bug would produce a still).
- The record is written **only when the decoder verdict is known** (`if seek_ok:`), so a disk warning or a failing clip-sanity check can never suppress the measurement.

**Mock-verified:** 7 synthetic videos written with `cv2.VideoWriter` at exact frame counts 317 … 9,968. Dry run → 528 frames compared, **528 identical, worst mean|diff| 0.000**, `ALL CHECKS PASSED`, nothing written · `CONSENT = True` → record 2,254 B, read-back finds the verdict and the index hash · re-run → overwrite refused.

### 2f.1 LAB RUN — `6-v1` dry run, 2026-11-03 (`CONSENT = False`, nothing written)

`=> ALL CHECKS PASSED`, **checks 3/3 PASS**.

**(A) Inputs re-verified by the cell:** spec 44,011 B `e622591d…4af31f53` `status 'FROZEN'`; index 1,495,701 B `53c84499…cdda596` (5,146 eval_P2 + 8,783 grid16 over 700 videos); ffprobe 552,654 B.

**(B) Sample actually used = 8 videos, not 12** (`candidates 8 | files found 8 | not found 0`). The stratified picker's quantile cuts collided on the small set of distinct `n_full` values and duplicates were dropped — this is expected, and the record must state **8**, not the "up to 12" ceiling.

| video | n_full | nf | duration | path resolved via |
|---|---:|---:|---:|---|
| Assault/Assault038_x264.mp4 | 1 | 137 | 4.57 s | ffprobe `absolute_path` |
| RoadAccidents/RoadAccidents022_x264.mp4 | 5 | 716 | 23.87 s | ffprobe `absolute_path` |
| Fighting/Fighting012_x264.mp4 | 9 | 1,169 | 38.97 s | ffprobe `absolute_path` |
| Shooting/Shooting003_x264.mp4 | 17 | 2,277 | 75.90 s | ffprobe `absolute_path` |
| Shoplifting/Shoplifting001_x264.mp4 | 33 | 4,344 | 144.80 s | ffprobe `absolute_path` |
| Burglary/Burglary005_x264.mp4 | 60 | 7,729 | 257.63 s | timing only (> 6,000) |
| Explosion/Explosion046_x264.mp4 | 1,108 | 141,900 | 4,730.00 s | timing only (> 6,000) |
| Normal_Videos_event/Normal_Videos_345_x264.mp4 | 1 | 209 | 6.97 s | `RAW/<split_relative_path>` |

Both path-resolution branches fired on real files — the fallback works.

**(C) Equivalence:** **416 frames compared, 416 identical (100.00 %), worst mean|diff| 0.000**, 0 frames differ. Per-video: 16 / 48 / 80 / 128 / 128 / 16 frames all identical.
- **Disclosed limitation:** equivalence was proved on **6 of 8** videos. `Burglary005` (7,729 f) and `Explosion046` (141,900 f) were **timing-only by design**, so the largest / longest videos are *not* in the equivalence evidence. The cell's own standing rule covers this: if a later video mismatches, fall back to sequential `grab()` for that video (Cell 8 must keep that per-video fallback).
- Clip sanity: `Assault038` clip 0 → consecutive mean|diff| 0.27–4.84, **16/16 distinct frames** — a seek bug producing a still is ruled out.

**(D) Speed / cost:**

| measurement | value |
|---|---|
| seek + read16 | 47 clips in 0.69 s → **68.04 clips/s** (decode only) |
| sequential | 9,936 frames in 1.19 s → **8,341 fps** (grab/demux only) |
| P0 smoke 700 | 0.17 min seek-based |
| P2 eval 5,146 | **1.26 min** seek-based |
| train grid16 8,783 | **2.15 min** seek-based |
| one sequential pass over the 700 videos | 5.61 min (identical for every workload; **a lower bound**, since the fps above is grab-only and real extraction also calls `retrieve()`) |
| total official footage | 2,808,829 frames = 26.01 h @ 30 fps |
| disk | **594.7 GB free of 1,000.2 GB** at `D:\mou-129\thesis_project\behavior_recognition` → P2 uint8 + 20 % needs **14.9 GB** → **ROOM OK** |

**Do not overwrite the planning number.** Cell 2's locked **16.28 clips/s warm** is end-to-end (resize + normalise); Cell 6's **68.04 clips/s** is decode-only. They measure different things — 16.28 stays the planning figure, 68.04 is the I/O component. Likewise the 8,341 fps grab rate must never be quoted as "decode rate".

**Verdict carried into Cell 8:** frame seeking is safe; the cache can be built by random access, with the sequential fallback retained per video and the disk precondition enforced before the first clip is written.

---

## 2e. Cell 5 — clip index (`5-v1` lab run → `5-v2`)

**`5-v1` real run (2026-11-03):** inputs verified (frozen spec `e622591d…` matching its recorded split sha `69e29743…`), 700/700 official videos found, `n_full` range **1 … 1,108** (107 distinct), **10 videos with n_full = 1**, all six index invariants PASS, and **per-class eval_P2 = 5,146 / grid16 = 8,783 with all 14 classes `ok`** — the index itself is correct.

**It then FAILED 4 checks, and the failure was in my check, not in the data:** `fold N: train + test = 700` reported **644**. The frozen manifest's `official_train` holds **476** videos because **validation is held out of it**; 476 + 168 = 644, and adding that fold's 56 validation videos gives exactly 700. The older "532 train + 168 test" phrasing was the source of the wrong check (532 = 476 train + 56 val = the source `train_00N.txt` line count).

**`5-v2` fixes:** role assignment is now **train / val / test** (three roles, not two); checks are `pairwise disjoint`, `train + val + test = 700`, `validation is 4 videos per class per fold`; validation cross-fold reuse is **printed, not gated**; the `role_f1..f4` columns carry `train`/`val`/`test` with **no `none`**.

**`5-v2` REAL RUN (2026-11-03): `=> ALL CHECKS PASSED`, 26/26.** Measured on the lab:

| Fold | train | val | test | sum | eval_P2 train | val | test | grid16 (train) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 476 | 56 | 168 | 700 | 3,480 | 415 | 1,251 | 5,893 |
| 2 | 476 | 56 | 168 | 700 | 3,473 | 414 | 1,259 | 5,930 |
| 3 | 476 | 56 | 168 | 700 | 3,504 | 409 | 1,233 | 5,987 |
| 4 | 476 | 56 | 168 | 700 | 3,521 | 427 | 1,198 | 5,959 |

- every fold: **0/0/0** overlap across train&val, train&test, val&test; validation is exactly **4 per class** in every fold
- eval_P2 per fold sums to **5,146** in all four folds; grid16 (train only) is **5,893–5,987** per fold
- **validation union 200** across the 4 folds, pairwise overlaps `[(1,2,4),(1,3,2),(1,4,4),(2,3,6),(2,4,4),(3,4,4)]` = **24 shared slots** — this is the audit's "union 200, ~24 shared by more than one fold", now measured independently
- per-class eval_P2 **5,146 / 5,146** and grid16 **8,783 / 8,783**, all 14 classes `ok`
- `n_full` range **1 … 1,108**, 107 distinct values, **10 videos with n_full = 1** (one clip in both policies)
- index = **13,929 rows** = 5,146 eval_P2 + 8,783 grid16

---

## 2d. **SPEC FROZEN (2026-11-03) + the grid definition Cell 5 fixes**

**Cell 4 `4-v3` real run:** `internal consistency 27/27 PASS`, `=> ALL GATES PASSED`, then `CONSENT = True` → `WROTE preprocessing_spec_v2_frozen.json: 44,011 bytes`, `WROTE preprocessing_spec_freeze_record_v1.md: 5,045 bytes`, read-back all `True` → **`VERDICT: SPEC FROZEN AND VERIFIED`**. The read-back confirmed: status FROZEN, decision block byte-identical to v1, rule recorded as `dur_exact_128over30_floor`, split dependency repointed to the FROZEN manifest (sha matched), v1 spec unchanged on disk (`f640193b…`), frozen split unchanged (`69e29743…`), 1 limitation re-pointed.

**The grid, as fixed by Cell 5 `5-v1`** (this is the definition every later cell must use):
- `n_full = max(1, floor(duration_seconds * 30 / 128))` — the frozen rule, **uncapped**.
- Clip starts live on the dense stride lattice: `start_frame = 8 * k` for `k = 0 … n_full-1`, each clip 16 frames.
- `eval_P2` = `min(8, n_full)` evenly spaced lattice indices; `grid16` = `min(16, n_full)`.
- *Evenly spaced* = index `round(i * (n_full-1) / (m-1))`; `m == n` takes the whole lattice; a single clip takes the centre.
- The first clip always starts at frame 0 and the last ends at the last full window.
- **The grid depends only on `(nb_frames, duration_seconds)` — never on the fold.** The same video has the same clips whichever fold it trains in; that is what makes cross-fold comparison honest.

**Projection vs reality:** Cell 4 previewed v2 at 44,008 B, the file is 44,011 B. The preview used `len(json.dumps(...))` (characters) and the file size counts UTF-8 bytes plus the trailing newline — not a discrepancy in content.

---

## 2c. **THE CLIP-COUNT RULE — FOUND (2026-11-03, lab run of `4-v2`)**

The lab run of `4-v2` printed its diagnosis and the answer was inside it:

| Evidence from the real run | Reading |
|---|---|
| P2 total **5,146 = stated 5,146**, and **13 of 14 classes exactly `+0`** against `dur_div_window_floor` | the rule is `floor(duration / window)` capped — not a frames/stride rule |
| the only "missing" class printed as `Normal_Videos_  -1` | **class-key artefact**, not a count error: `label_protocol.classes` stores the *prefix* `Normal_Videos_` while the CSV folder and the per-class keys use `Normal_Videos_event` |
| grid16 total **8,779 vs stated 8,783** — a 4-clip gap, entirely in the normal class | the window is **not** the rounded `4.2667` but the exact `128/30 = 4.2666666…`; the rounded value is *larger*, so `floor()` drops exactly one clip on videos sitting on a boundary — invisible at cap 8 (cap binds), visible at cap 16 |
| `dur_div_window_floor_nomin` = 5,145 / 8,778 | the `max(1, ·)` floor is real: exactly 1 video is shorter than one window |

**CONFIRMED ON THE LAB (2026-11-03, build `4-v3`, real run):** `dur_exact_128over30_floor` gives **P2 5,146 YES / grid16 8,783 YES / 14/14 per class**, and `nf_div_128` ties with it (both algebraically equivalent here; the duration form is recorded, the tie is disclosed). `dur_div_window_floor` (rounded 4.2667) now also matches all 14 classes at cap 8 but gives **8,779** at cap 16 — exactly the 4-clip gap that identified the problem. Continuous search returns **6,742 parameter sets**, window interval **4.2645850 – 4.2666660 s**, and the exact `128/30 = 4.2666667` sits on the upper edge (delta −0.0000340 s from the rounded 4.2667). Cap-1 cross-check = 700. Gate: **ALL PASSED**, 27/27 internal checks, environment re-measured (torch 2.14.1+cu126, RTX 4080, 28,158,070 params).

**The rule (as now recorded by Cell 4):** `clips_per_video = min(cap, max(1, floor(duration_seconds * 30 / 128)))` — i.e. 16 clips × 8-frame stride at 30 fps = **128 frames = 4.266666… s**, *not* 4.2667 s. Cross-checks at cap 1 = 700, cap 8 = 5,146, cap 16 = 8,783.

**Two fixes this forced, both now in build `4-v3`:**
1. **class-name canonicalisation** — every class name on both sides is flattened (case/punctuation-insensitive) and matched to the actual CSV folder names, longest prefix wins. `Normal_Videos_` → `Normal_Videos_event` is reported explicitly. Without this, one class out of fourteen could never match and the gate could never pass.
2. **exact-window candidate rules** — `dur_exact_128over30_floor` (and its no-floor twin, plus `nb_frames // 128`) were added, and the continuous search now also seeds the exact rational windows (`128/30`, `16/3`, `128/29.97`, …) because a ±3×10⁻⁵ s difference is invisible to a 1 ms grid. The search short-circuits cap 16 / cap 1 to windows that already match at cap 8 (**4 min 20 s → 21 s**).

Mock `m52` was built to reproduce the lab's exact signature (prefix class key + 4 planted boundary videos where `4.2667` and `128/30` disagree, with exact counts of 10 so cap 8 hides the flip): `4-v3` recovers `dur_exact_128over30_floor` **14/14 at both caps**, freezes, verifies the read-back, and refuses on re-run.

---

## 2b. Session log — Cell 4 build `4-v2` (2026-11-03)

- Lab run of build `4-v1` failed with **`KeyError: None`** — no named rule reproduced the spec's per-class counts, and the unconditional v2 build then indexed `best_totals[None]`.
- Rebuilt as **`4-v2`**: prints the spec's stated per-class table, adds 19 named rules (incl. `nb_frames/30` duration source), adds the two-phase continuous window search, adds the per-class / clips-per-hour refusal diagnostics, and wraps **the entire build+write section** in `if gate: … else: <refusal>`.
- Mock-verified on 5 paths; the honest mock now recovers the window to **4.26668–4.26692 s**, the perturbed mock refuses cleanly with the full diagnosis and writes nothing.
- **Cause of the lab failure is not yet known**: the v1 output showed only the traceback. Build `4-v2`'s first block (the stated per-class table) and the rule table are what will identify it.

---

## 3. Cell execution ledger — 2026-11-02 (Cells 3–13, completed)

| Cell | Purpose | Files written on lab | Run on lab? |
|---|---|---|---|
| 3 | fix report docs (dry-run first) | — (patch logic) | **YES** → produced v4 |
| 4 | verify the fixed docs | — | **YES** PASSED |
| 5 | audit the draft split JSON | — (read-only) | **YES** (rev 2) ALL CHECKS PASSED |
| 6 | write leakage report **v5** + sensitivity design **v3** | `reports\leakage_audit_report_draft_v5.md` (25,284 B), `reports\sensitivity_design_draft_v3.md` (4,673 B) | **YES** |
| 7 | verify v5/v3 (sizes, hashes, table rows) | — (read-only) | **YES** ALL v5 CHECKS PASSED |
| 8 | **freeze** the split behind a `CONSENT` flag; 14 gate checks × 4 folds; refuses to overwrite | would write `manifests\split_proposal_confirmed_groups_v2_frozen.json` + `reports\split_freeze_record_v1.md` | **YES, but `CONSENT = False`** → 56/56 gates `Y`, nothing written. **Freeze still pending.** |
| 9 | first clip-policy / resolution / fps / padding / long-video census | — (read-only) | **YES**; **superseded** — had 3 column mis-resolutions and mixed raw-only rows into the aggregates |
| 10 | policy pricing on the **official 700 only**, manifest-driven per-fold cost | — (read-only) | **YES** → authoritative numbers in §5–§6 |
| 11 | extreme-duration video identification + fold roles + explicit correction of Cell 10's wrong note | — (read-only) | **YES** → §6 |
| 12 | temporal-annotation probe + write `preprocessing_spec_v1.json` (DRAFT) + cross-check vs Cells 10/11 | **none — aborted** | **YES** → cross-check **10/10 YES, 0.0 % diff**; then **aborted on my own wrong assertion** (`168` unique test videos vs measured **672**). No spec written. |
| 13 | split-structure audit + `Anomaly_Detection_splits` probe + **corrected** `preprocessing_spec_v1.json` | `manifests\preprocessing_spec_v1.json` (41,757 B, sha256 `f640193b41871074…`) | **YES — full pass.** `problems found: 0`, cross-check **10/10 YES at 0.0 % diff**, read-back PASSED. Two new findings, see §6c. |
| **13.5** | **one-run patcher**: applies the three Cell 13 wording corrections to the Cell 8 code inside `01_dataset_audit.ipynb` on disk (backup + anchor-exactly-once + compile check + read-back proof + idempotent) | rewrites `01_dataset_audit.ipynb` in place, plus a timestamped `.bak_YYYYMMDD_HHMMSS` copy | **RAN with `DRY_RUN = True` → correctly ABORTED.** Notebook 5,565,242 B, 97 cells, Cell 8 = index 28, source **11,765 chars / 201 lines**. **P2 and P3 matched exactly once; P1 matched 0 times.** Nothing was written. See §6e. |
| **13.4** | **read-only inspector**: prints the lab's real Cell 8 text around all three anchors, `repr()` of the diverging `- Per fold:` bullet, the full *What is frozen* block and the freeze-dict tail | none (read-only) | **RAN ON LAB — returned the real bullet; P1_OLD corrected** |
| **13.5v2** | **corrected patcher** (P1_OLD = the lab's real bullet, read back by Cell 13.4); P2/P3 unchanged | `01_dataset_audit.ipynb` + `.bak` | **DONE: patched → frozen 56/56 → stale-kernel defect found → record v2 written (`91125238…f7880906`)** |
| 14 | environment / Video Swin / VRAM probe | none (read-only) | **superseded** — renumbered as **Cell 2 of `02_preprocessing_spec.ipynb`**, which has now run (see §2) |

Assistant-workspace copies (for reference, not synced to the lab): `thesis_context\cell3_fix_docs.py`, `cell4_verify_docs.py`, `cell5_json_audit.py`, `cell6_write_v5.py`, `cell7_verify_v5.py`, `cell8_freeze.py` (11,790 B), `cell9_clip_policy.py` (8,937 B), `cell10_policy_pricing.py` (10,192 B), `cell11_outliers.py` (5,748 B), `cell12_spec_draft.py` (30,108 B), `cell13_structure_and_spec.py`.

---

## 4. Dataset audit — established evidence (Module 2A)

- **1,000 MP4s**; **700 official** fold references (50 per class), **300 raw-only** paths (Burglary 50, RoadAccidents 100, Robbery 100, Stealing 50). Raw-only videos stay outside official folds unless a later explicit protocol says otherwise.
- Per fold: **532 official train / 168 official test** (38 / 12 per class), and per fold `train_00N ∩ test_00N = ∅` with `532 + 168 = 700`. Across folds the test union is **672** (each video tested exactly once) and **28 videos are train-only** — i.e. a genuine 4-fold cross-validation over the official 700, **not** one fixed held-out test set.
- Gates completed on all 1,000: ffprobe metadata, **full video-stream decode** (audio **not** audited), SHA-256 (24.96 GiB), pHash at 10/35/60/85 %, padding scan, motion, duration.
- **All 320×240.** Codecs: 997 H.264 + 3 MJPEG. FPS: 999 @ 30 + 1 @ 29.970029 → **all 700 official videos are exactly 30.0 fps**.
- 118 files have container−stream duration gap > 0.1 s (max ≈ 11.932 s, `Robbery105_x264.mp4`) → always use **`video_stream_duration_sec`**, never container duration.
- Padding: 569 videos with vertical bars, 96 with horizontal bars, 596 unique.
- **Exact SHA-256 duplicate:** `Assault050_x264.mp4` (official) ↔ raw-only `Robbery138_x264.mp4` — cross-class **label-inconsistency candidate**. No relabel, no drop, no automatic addition.
- **SEQ-GROUP-001:** `Arrest009_x264.mp4` ↔ `Shooting015_x264.mp4` — 1,713 aligned frames, SSIM median 0.997658, pHash median 0, MAE median 0.4996; **different class labels**; official train/test crossover in **folds 1 and 2**.
- **SEQ-GROUP-002:** `RoadAccidents005_x264.mp4` ↔ `RoadAccidents043_x264.mp4` — after ECC registration (vertical scale 0.7492, y + 30 px) SSIM median ≈ 0.976, MAE ≈ 1.356, residual SSIM ≈ 0.960; crossover in **folds 1 and 4**.
- **Possible camera/background only** (identity NOT established): `RoadAccidents007` / `RoadAccidents050` (SSIM median 0.632); `Assault008` / `Fighting044` (SSIM median ≈ 0.397).
- **pHash:** 499,500 pairs → 6,278 shortlist → **2,327 potential official train/test overlaps** (2,123 cross-class). **13 adjudicated**: 2 confirmed groups, 2 camera/background-only, 9 false positives. **2,314 remain unresolved** — manual one-by-one previews were **paused by the user at 13/2,327** and must not be resumed without instruction.
- **Never claim full source-disjointness.** Only **2** confirmed leakage groups exist. Unresolved ≠ confirmed leak and ≠ proven clean.
- Evidence ledger: `data\ucf_crime\manifests\leakage_pair_evidence_ledger_v1.csv` (14 rows, includes the SHA pair).

## 4b. Split protocol — **FROZEN 2026-11-03**

**Artefacts (cite these):** `manifests\split_proposal_confirmed_groups_v2_frozen.json` — 203,098 B, `69e29743…ec30e4b4`, `status: FROZEN`; `reports\split_freeze_record_v2.md` — 9,156 B, `91125238…f7880906`; `manifests\split_freeze_clarifications_v1.json` — 767 B, `041278ac…cb3ddefe`. The draft `…v1.json` (206,563 B, `6f08d7e15d662c1ae4f7deb552b1d8530df2c11a610289ad47464870a2e316bc`) and `split_freeze_record_v1.md` (3,381 B, `d202788e…`) are retained unedited as provenance.

- **The four official test files are four different partitions** — not one shared test set. Union **672**; each video appears in exactly one test fold; **28 videos in no test fold** (672 + 28 = 700); all six pairwise test overlaps **0**. This matches the official description of `Action_Regnition_splits` as "four training and testing partitions for action recognition experiments".
- **Per fold the three roles are `476 train + 56 validation + 168 test = 700`, and they are pairwise disjoint.** MEASURED by Cell 5 `5-v1` on the frozen manifest (2026-11-03). `official_train` **excludes** validation; the source split file `train_00N.txt` has **532** lines = 476 train + 56 validation, which is where the older "532 train" phrasing came from. The manifest field `common_validation` is a **legacy name**: it is that fold's own 56-video validation set (4 per class), not a set shared by all folds.
- **Validation is fold-specific, not shared.** Cell 13 measured **0 of 56 validation videos are common to all four folds** and a **union of 200** across the four sets (4 × 56 = 224 slots, so ~24 videos appear in more than one fold's validation). "No video is in all four" and "the sets are pairwise disjoint" are **different statements and only the first is true** — do not gate on pairwise disjointness.
- Within a fold, official and sensitivity use the **same** validation and the **same** official test videos; sensitivity only removes confirmed-group train counterparts.
- **4 videos per class** drawn from that fold's official training split → **56 validation videos/fold**; test stays 12/class = 168, untouched.
- Selection: stratified by class, sorted class names + sorted candidate paths, `random.Random(42 + fold)` → **seeds 43–46**.
- Per class per fold: **34 train / 4 validation / 12 test**. 532 − 56 = **474/475/476/475** after exclusions.
- **8 protected videos excluded from the validation candidate pool**: the 4 confirmed-group members plus 4 camera/background-pair members (`RoadAccidents007`, `RoadAccidents050`, `Assault008`, `Fighting044`). Excluded **before** any training or scoring; still eligible for training and test. Disclose the sequence.
- Sensitivity only: a confirmed group straddling train/test has its **original train counterpart excluded**. No split file was altered; official crossover remains in the benchmark condition and must be disclosed.

| Fold | Official train | Sensitivity train | Validation | Official test | Sensitivity-only exclusion |
|---|---:|---:|---:|---:|---|
| 1 | 476 | 474 | 56 | 168 | Shooting015, RoadAccidents043 |
| 2 | 476 | 475 | 56 | 168 | Arrest009 |
| 3 | 476 | 476 | 56 | 168 | none |
| 4 | 476 | 475 | 56 | 168 | RoadAccidents005 |

- **Per-fold path lists, not counts:** `official_train`, `sensitivity_train`, `common_validation`, `official_test_unchanged`, `sensitivity_train_exclusions`, plus `source_train_file/sha256`, `source_test_file/sha256`. Always check a field's type before using it.
- 4,712 `.mp4` occurrences across the per-fold lists.
- **Change policy:** validation membership, the protected list, the seeds and the exclusion rules are fixed. Any change needs a new frozen manifest version + a new report draft + a fresh verification pass. Frozen files are never edited in place.

---

## 5. Measured dataset facts — official 700 only (Cell 10, authoritative)

**Duration (s):** min 3.47 · p05 15.19 · p25 40.64 · **median 75.30** · p75 141.69 · p90 258.24 · p95 372.00 · **p99 875.78** · **max 4,730.00** · mean 133.75 · **total 26.01 h**.
Mean ≫ median → heavy right tail; any "average" statement must be paired with the median.

**Per-class median / max (s):** RoadAccidents 33.7 (shortest) · Normal_Videos_ 53.6 · Explosion 55.8 / **max 4,730.0** · Assault 59.5 · Shooting 59.9 · Vandalism 64.8 · Robbery 76.7 · Arson 84.3 / **max 4,218.4** · Burglary 88.9 · Abuse 89.7 · Shoplifting 92.3 / **max 2,223.3** · Arrest 109.2 / **max 2,102.0** · Stealing 109.2 · Fighting 117.8 / **max 1,054.7**.

**Roles:** `{both train and test: 672, train-only: 28}`. **FPS:** `{30.0: 700}`. **`nb_frames`:** min 104 / median 2,259 / **max 141,900**.

**Stride → window at 30 fps (16-frame clips):** 30 → 16.00 s · 15 → 8.00 · **8 → 4.27** · 4 → 2.13 · 2 → 1.07 · 1 → 0.53.

**Spatial options, 320×240 → 224×224 (Cell 9, geometry is data-independent):**
- **A** anisotropic resize: x 0.7000 / y 0.9333 → **25.0 % aspect distortion**, 0 px padded, 0 px discarded.
- **B** crop embedded bars → content 224×168 + **56 px vertical pad**.
- **C** resize to 299×224 + centre crop → **discards 75 px = 25.1 % of frame width**.

**Clip policy pricing on the official 700 (window / clips / coverage / per-class min–med–max / decode GB):**

| Policy | Rule | Window | Clips | Cover % | per-class min/med/max | Decode GB |
|---|---|---:|---:|---:|---|---:|
| P0 | centre, cap 1 | 4.27 s | 700 | 3.2 % | 50/50/50 | 2.6 |
| P1 | uniform, stride 8, cap 4 | 4.27 s | 2,723 | 12.4 % | 170/198/200 | 10.0 |
| **P2** | **uniform, stride 8, cap 8** | **4.27 s** | **5,146** | **23.4 %** | **281/380/399** | **19.0** |
| P3 | uniform, stride 4, cap 4 | 2.13 s | 2,785 | 6.3 % | 190/200/200 | 10.3 |
| P4 | uniform, stride 4, cap 8 | 2.13 s | 5,468 | 12.5 % | 346/396/400 | 20.2 |
| P5 | uniform, stride 8, 32 frames, cap 8 | 8.00 s | 4,408 | 37.6 % | 202/326/372 | 16.2 |
| P6 | uniform, stride 8, cap 16 | 4.27 s | 8,783 | 40.0 % | 399/649/741 | 32.4 |

**Per-fold sensitivity-train clip counts (from the manifest, sum over 4 folds):** P0 1,900 · P1 7,397 · **P2 13,960** · P3 7,560 · P4 14,853 · P5 11,917 · P6 23,741.
**Worst-fold minutes per epoch at 20 / 40 / 80 clips-per-second:** P1 1.5/0.8/0.4 · **P2 2.9/1.5/0.7** · P5 2.5/1.3/0.6 · P6 5.0/2.5/1.2.
Full experiment cost = 100 epochs × (4 official + 4 sensitivity runs) = **×800 epoch-fits**.

**Long-video concentration (Cell 11, official only):**

| Threshold | Videos | % videos | % official footage |
|---|---:|---:|---:|
| > 1,800 s | 4 | 0.57 % | **14.2 %** |
| > 900 s | 7 | 1.00 % | 17.3 % |
| > 600 s | 12 | 1.71 % | 21.5 % |
| > 300 s | 52 | 7.43 % | **39.0 %** |

The four > 1,800 s videos and their fold roles:

| Video | Seconds | Class | Test fold | Train folds | Validation | P2 cover |
|---|---:|---|---:|---|---|---:|
| `Explosion/Explosion046_x264.mp4` | 4,730.0 (78.8 min) | Explosion | **4** | 1,2,3 | – | **0.72 %** |
| `Arson/Arson019_x264.mp4` | 4,218.4 (70.3 min) | Arson | **2** | 1,3,4 | – | 0.81 % |
| `Shoplifting/Shoplifting014_x264.mp4` | 2,223.3 (37.1 min) | Shoplifting | **1** | 2,3,4 | – | 1.54 % |
| `Arrest/Arrest047_x264.mp4` | 2,102.0 (35.0 min) | Arrest | **4** | 1,2,3 | – | 1.62 % |

Other long videos worth recording: `Fighting/Fighting041` 1,054.7 s (test 4) · `Abuse/Abuse042` 949.2 s (test 4, **validation fold 1**) · `Shoplifting/Shoplifting040` 906.9 s (test 3) · **`Fighting/Fighting050` 875.5 s — test fold `-`, i.e. one of the 28 train-only videos** · `Shoplifting/Shoplifting030` 806.4 s (test 3) · `Shoplifting/Shoplifting012` 781.1 s (test 1, **validation fold 3**) · `Stealing/Stealing025` 727.2 s (test 2, **validation fold 1**) · `Shooting/Shooting032` 722.7 s (test 3, **validation fold 4**).
**None of the long videos is in the protected 8** — the two rules are independent.

**Coverage loss (P2):** 26.01 h official → **6.10 h covered (23.4 %)**, **19.91 h uncovered**; the **10 longest videos alone account for 25.5 %** of the uncovered footage.

---

## 6. Correction record (public, must be preserved)

**Wrong claim made by the assistant:** the 4,730 s (78.8 min) maximum-duration video was described as a *raw-only* Explosion clip not present in the official 700, based on Cell 9's aggregate over all 1,000 rows.

**Measured truth (Cell 10 official-only, re-confirmed by Cell 11):** official-only max duration = **4,730.0 s** (`Explosion046_x264.mp4`), raw-only max = **1,620.8 s**. The longest video **is official** and **is in official test fold 4**.

**Consequences:** the long-video rule cannot be an outlier cleanup — it must handle a real part of the official set, and because all four > 1,800 s videos sit in official test folds it **must be a sampling rule, never a filter, trim or relocation**. Cell 10's printed parenthetical note is factually wrong and must be ignored; **Cell 11 prints an explicit correction block** and Cell 12 records it in the spec.

**General lesson recorded:** never attribute an aggregate outlier to a subset without a subset-filtered measurement.

## 6b. Second correction record — fold structure and the anomaly-detection splits (from Cell 12 output)

**(a) My assertion was wrong, the data was right.** Cell 12 asserted `len(unique official test videos) == 168`. On the lab PC it measured **672** and aborted before writing the spec. The 168 figure is the **per-fold** test size; the **union across folds** is 672. Combined with `train_00N = 532`, `test_00N = 168`, `532 + 168 = 700`, `train ∩ test = ∅` per fold, and 28 videos in no test fold, the official protocol is a **genuine 4-fold cross-validation over the 700 official videos**: every video is tested exactly once and trained on in the other three folds. Consequences: (i) "the official test set" must always be written as *fold k's official test set*; (ii) `roles {both: 672, train-only: 28}` is a cross-fold statement, not a within-fold one; (iii) all four folds together evaluate the whole official dataset once.

**(b) Retraction of a mock "fix".** Believing the test set was fold-invariant, I copied `test_001.txt` over `test_002..004.txt` in the assistant's mock tree to make an assertion pass. That was backwards — the original mock (different test membership per fold) was faithful. Recorded as a trap in §11.

**(c) `Anomaly_Detection_splits` exists locally and had not been inventoried before.** Cell 12's `metadata\` listing revealed **11** files, not 8:
`Action_Regnition_splits\ClassIDs.txt` (184 B), `test_001..004.txt` (5,412 B each), `train_001..004.txt` (17,138 B each), **`Anomaly_Detection_splits\Anomaly_Test.txt` (13,056 B)** and **`Anomaly_Detection_splits\Anomaly_Train.txt` (0 B — empty)**.
Per the official CRCV description, `Anomaly_Detection_splits` holds the train/test partitions for the **weakly-supervised anomaly-detection** task, which is a *different* task from our 14-class event recognition. `Anomaly_Train.txt` normally holds video **names only** (no temporal annotation, by design), so a 0-byte local copy is either a truncated download or an artefact of extraction — **to be reported as an observation, not explained away**.

**(d) No temporal annotation is present locally.** The two files Cell 12's `*emporal*` pattern matched are **our own audit artefacts** (`roadaccidents005_roadaccidents043_registered_temporal_metrics_v1.csv` and its config JSON), not UCF-Crime annotations. The official temporal annotation is a **separate download** named `Temporal_Anomaly_Annotation_for_Testing_Videos.txt`, format `Name Class startFrame endFrame start2 end2` (`-1` = absent), and it is **not** in the metadata tree. Therefore `TEMPORAL_PRESENT = True` in Cell 12's output is a **false positive of the probe**, and D6 resolves to: **oracle event-window evaluation is not possible with local files**; it would require an explicit, recorded separate download, and would cover only the anomaly-detection test videos. Uniform sampling stays the rule for train / validation / test and the clip-level label-noise limitation is disclosed.

**(e) The correct number was already in our own documentation.** The earlier ffprobe inventory record in the behavior handoff already states "Role counts in the ffprobe inventory: **672 with test-fold membership, 28 train-only across all folds**, 300 raw-only". So Cell 12's `168` was not a gap in the evidence — it was a failure to re-read evidence we had already written down. Rule added: before asserting a dataset-structure constant, grep the existing reports/handoffs for it.

**(f) Split-file sizes differ from the assistant's mock** (real `test_00N.txt` 5,412 B vs mock 5,304 B; real `train_00N.txt` 17,138 B vs mock 16,796 B) — path-string length differs, line counts are unaffected. Never compare byte sizes across machines.

## 6c. Cell 13 findings — two corrections that change documentation

**(1) `common_validation` is a misleading field name: the validation set is NOT common across folds.** Cell 13 measured **`validation identical across all 4 folds: 0 of 56`, union 200**. Each fold has its own 56 videos (4 per class, seeds 43–46), and the four sets are pairwise essentially disjoint (4 × 56 = 224 vs union 200, so only ~24 entries are shared by more than one fold). Every one of the 200 videos sits in validation in exactly the folds where it is also in that fold's official train pool, which is correct behaviour — but the manifest key name says "common".
*Action before freezing:* Cell 8's freeze record says "Per fold: **common validation** of 56 videos" and the `v2_frozen.json` would inherit the `common_validation` key name. **Two wording patches are required** so the permanent record is not wrong: (a) rename the phrase to "per-fold validation set of 56 videos (fold-specific, not shared across folds; manifest key `common_validation` is a legacy name)"; (b) line 178 of Cell 8 lists sensitivity sizes as "476/**474/475/476/475**" — five numbers where four belong, and in the wrong order. The measured truth is **fold 1 = 474, fold 2 = 475, fold 3 = 476, fold 4 = 475**. Do not edit the draft `v1` JSON in place (frozen-file policy: drafts are retained unmodified); fix the wording in Cell 8 and let the freeze record carry the clarification.

**(2) `Anomaly_Detection_splits\Anomaly_Test.txt` is a plain path list and it exposes a data gap.** 13,056 B, **290 non-empty lines**, **0 lines with numeric tokens** → **not** a temporal annotation file; first line verbatim `Abuse/Abuse028_x264.mp4`. Of the 290 entries **190 resolve to videos we have locally** and **100 do not** — all 100 are under `Testing_Normal_Videos_Anomaly/` (`Normal_Videos_003/006/010/014/018/019/024/025_x264.mp4`, …). That is exactly the official anomaly-detection test composition: **190 abnormal + 100 testing-normal videos**, and **the 100 testing-normal videos were never downloaded**. Class histogram of the resolved 190: `Normal_Videos_event` 50, RoadAccidents 23, Shooting 23, Explosion 21, Shoplifting 21, Burglary 13, Arson 9, Arrest 5, Fighting 5, Robbery 5, Stealing 5, Vandalism 5, Assault 3, Abuse 2. Overlap with the 672 videos that appear in some action-recognition test fold: **167 of 190** (23 do not overlap).
*Consequences:* (i) this reinforces the standing instruction "do not use anomaly-detection splits for this task" — different benchmark, different video population; (ii) if the ShanghaiTech/anomaly head is ever extended to a UCF-Crime anomaly benchmark, **100 testing-normal videos are missing locally** and would have to be acquired and audited first; (iii) `Anomaly_Train.txt` being **0 bytes** is recorded as an observation only.

**(3) Everything else confirmed.** Per fold `532 train + 168 test = 700` with **overlap 0** and exactly **12 test videos per class**; test union **672**; **28** videos in no test fold; **all six pairwise test overlaps are 0**; histogram `{0 test folds: 28, 1 test fold: 672}` → a genuine 4-fold cross-validation. Manifest reconciles on every checked invariant (`problems found: 0`), including `official_test_unchanged == test_00N.txt` exactly, validation ⊆ that fold's train, validation ∩ test = ∅, `official_train ∪ validation == train_00N`, `sensitivity_train == official_train − exclusions`, 4/class × 14 classes, and no protected video in any validation list. Protected-8 fold roles measured: **Arrest009 test 1 / train 2,3,4 · Shooting015 test 2 / train 1,3,4 · RoadAccidents005 test 1 / train 2,3,4 · RoadAccidents043 test 4 / train 1,2,3** — matching the exclusions fold 1 = {RoadAccidents043, Shooting015}, fold 2 = {Arrest009}, fold 3 = none, fold 4 = {RoadAccidents005}.
The train-time 16-clip grid prices at **8,783 clips / 40.0 % coverage / 32.4 GB**, identical to Cell 10's P6 row — an independent confirmation that the grid implementation matches the earlier pricing. P0 = **700 clips / 3.2 %**, matching Cell 10's P0. Sensitivity clips per fold **[3471, 3465, 3504, 3520]**, sum **13,960**, worst fold **2.9 / 1.5 / 0.7 min per epoch at 20 / 40 / 80 clips-per-second**.

## 6d. Cell 13.5 — the one-run patcher for Cell 8 (`thesis_context/cell13_5_patch_cell8.py`)

The user asked for a single piece of code that applies all post-Cell-13 corrections instead of hand-editing three places. Cell 13.5 does that to `01_dataset_audit.ipynb` **on disk**.

- **Run it from `00_env_check.ipynb`, not from `01_dataset_audit.ipynb`.** It rewrites that notebook file; if the target notebook is open with unsaved changes, a later browser save would overwrite the patch. Save and close the target first.
- **Two-stage:** `DRY_RUN = True` prints the three exact before/after diffs and writes nothing; then `DRY_RUN = False` applies them.
- **Locates Cell 8 by signature**, not by index: a code cell whose source contains both `CONSENT` and `split_freeze_record_v1.md`. Requires exactly one match.
- **Three patches:** P1 replaces the "common validation of 56 videos … sensitivity training set of 476/474/475/476/475" bullet with three corrected bullets (fold-specific validation, measured 0-of-56 common / union 200, and the four-partition test structure 672 + 28). P2 fixes the gate-size sentence to label the five numbers per fold. P3 inserts a `clarifications_recorded_at_freeze` block into the `freeze` dict that lands in `split_proposal_confirmed_groups_v2_frozen.json`, including `sensitivity_train_sizes {"1":474,"2":475,"3":476,"4":475}` and `measured_by: Cell 13`.
- **Guards, all verified in the assistant workspace:** every OLD anchor must occur exactly once (otherwise abort, nothing written); already-patched notebooks are detected and skipped, so re-running is safe; a half-patched cell aborts rather than guessing; a timestamped `.bak` copy is made before writing; the patched source is `compile()`-checked **before** the write and again **after**, read back from disk; structural token counts (`CONSENT`, `EXPECT = {1:(476,474,56,168,2)`, `ALL GATE CHECKS PASSED`, `random.Random(42 + fold)`, `PROTECTED_FN`, both `SEQ-GROUP` ids, both `source_*_sha256`) must be unchanged, proving the patch is **wording only**.
- **Never touches:** the draft `v1` manifest, any report draft, the official split `.txt` files, the videos, or any gate check. Cell 8's stale saved outputs are cleared (`outputs = []`, `execution_count = None`) because they would otherwise show a pre-patch run.
- Restore command printed at the end: `copy /Y "<backup>" "<notebook>"`.

## 6e. Cell 13.5 dry-run result — the lab's Cell 8 text differs from the assistant's copy

Measured on the lab PC (2026-11-03):

| Item | Lab notebook | Assistant's `cell8_freeze.py` |
|---|---|---|
| Notebook size | **5,565,242 B** | n/a |
| Cell count | **97** | n/a |
| Cell 8 index | **28** | n/a |
| Cell 8 source | **11,765 chars / 201 lines** | **11,790 chars / 201 lines** |
| P1 anchor (`- Per fold: common validation of 56 videos … 476/474/475/476/475 … official test set of 168 videos.`) | **0 occurrences** | present |
| P2 anchor (`Sizes 476/474/56/168/2, …; test sets identical to the official test files;`) | **1 occurrence — exact match** | present |
| P3 anchor (`"pretrained weight selection",…"any model training"],\n}`) | **1 occurrence — exact match** | present |

**Interpretation.** The gap is **25 characters**, the line count is identical, and two of the three anchors match byte-for-byte. So the lab's Cell 8 is *almost* the delivered code but the "What is frozen" first bullet is worded differently from the assistant's copy. Because P2 — which contains the suspicious `476/474/475/476/475` string — matched exactly, that numeric defect **is** present on the lab side and still needs fixing; only the surrounding bullet text differs.

**Why this matters as a lesson.** The assistant reconstructed the lab's Cell 8 text from its own workspace copy rather than reading the notebook. The patcher's anchor-exactly-once guard turned that guess into a clean, harmless abort instead of a corrupted `.ipynb`. **Rule: never assume the lab file matches the workspace copy — inspect the real bytes first, then patch.** This is the same class of error as the 4,730 s mis-attribution (§6) and the 168-vs-672 assertion (§6b): acting on an unverified assumption about data we could have measured.

**RESOLVED by Cell 13.4 (2026-11-03) — the real lab bullet, read back verbatim (Cell 8 = cell index 28, source line 171):**

```
- Per fold: common validation of 56 videos (4 per class), official training set of 476 videos, sensitivity training set as recorded (474/475/476/475), and the unchanged official test set of 168 videos.
```

So the lab's bullet already carried the **correct four sensitivity numbers `(474/475/476/475)`** — the five-number string `476/474/475/476/475` existed **only in my own `cell8_freeze.py` copy and in the patcher's `P1_OLD`**, never on the lab. The 25-char / 1-line gap was: my bullet was 4 chars longer (the misplaced extra `476/` and the moved parenthetical) and the lab has one extra blank line before the `**What is frozen**` block. **Correction to §6e's claim (2) : the "five numbers" defect lives in the `Sizes …` gate sentence (P2, which did match exactly), not in the P1 bullet.** P1 is therefore a **wording-only** fix: `common validation` → `a **fold-specific** validation set`, `the unchanged official test set` → `that fold's unchanged official test set`, plus the two new measured bullets. No number in P1 changes.

`cell13_5_patch_cell8.py` was patched in place (14,117 B): `P1_OLD` now holds the lab's real bullet verbatim with a comment forbidding re-derivation from memory, the header's WHY reason 2 was rewritten, and P1's label is now `P1 what-is-frozen bullet: common -> fold-specific validation`. Mock-tested on `/tmp/m20` (Cell 8 rebuilt with the lab's real bullet, 11,785 chars): DRY_RUN → **all three anchors `occurrences 1 OK`** + full diff; DRY_RUN=False → `PATCH APPLIED AND VERIFIED`, 13,019 → 16,710 B, `.bak_20261103_014605`, read-back 3 NEW present / 3 OLD gone, patched cell compiles, structural tokens unchanged; re-run → `ALREADY PATCHED (3/3)` skip.

**Cell 13.5 v2 DRY_RUN on the lab (2026-11-03 07:28) — FULL PASS, nothing written yet.** Notebook `D:\mou-129\thesis_project\behavior_recognition\01_dataset_audit.ipynb`, 5,565,242 B, 97 cells, Cell 8 = index 28, source **11,765 chars / 201 lines** (identical to the earlier dry-run, so the notebook has not drifted). **All three anchors `occurrences 1 OK`.** Projected `source length: 11,765 -> 13,836 chars (+2,071)`, `compile()` OK, all nine structural tokens unchanged in count (`CONSENT`, `EXPECT = {1:(476,474,56,168,2)`, `ALL GATE CHECKS PASSED`, `random.Random(42 + fold)`, `PROTECTED_FN`, `SEQ-GROUP-001`, `SEQ-GROUP-002`, `source_train_sha256`, `source_test_sha256`). The trailing `SystemExit: 0` plus the IPython `To exit: use 'exit'...` warning is the intentional guard, not an error.

**Brace / f-string safety audit before applying (AST walk over the patched mock `/tmp/m20`):** P3_NEW's `{...}` lands in **real Python code** (the freeze dict, line 135) — braces required and correct. P1_NEW and P2_NEW land in the **markdown record text**, which AST reports as a plain `ast.Constant` (line 179 / 189) reached through a large JoinedStr at line 165 whose only interpolations are `FormattedValue` nodes; the record block contains **0 unescaped single braces** and **0 `{{` escapes**, and the new text adds none, so no f-string can break. Patched cell `compile()` = OK. (A first naive check flagged "PROBLEM - braces inside an f-string" — that was my checker confusing a JoinedStr's *descendant* Constant with the JoinedStr's own literal text. Lesson: test where a patch lands by counting unescaped braces in the enclosing string, not by ancestor type.)

**Cell 13.5 v2 APPLIED on the lab (2026-11-03 08:00:18) — `PATCH APPLIED AND VERIFIED`.** Backup `01_dataset_audit.ipynb.bak_20261103_080018` (5,565,242 B) written first; notebook **5,565,242 → 5,581,936 B**; read-back from disk: **97 cells**, Cell 8 source **11,765 → 13,836 chars (+2,071)**, all three patches `NEW present True | OLD gone True`, patched cell compiles. The nine structural token counts are unchanged, so **no gate logic, path list, seed or EXPECT value moved — wording only**. Cell 8 (cell index 28) in `01_dataset_audit.ipynb` is now corrected; the draft v1 manifest, all report drafts, all split `.txt` files and all videos were untouched. Workspace mirror `cell8_freeze.py` was re-synced from the patched source (13,611 → **13,860 B / 13,856 chars**, `fold-specific`/`Sizes (official_train`/`clarifications_recorded_at_freeze` each exactly 1, `common validation of 56 videos` and `476/474/475/476/475` now 0), so mirror and lab agree again. **Rollback if ever needed:** `copy /Y "D:\mou-129\thesis_project\behavior_recognition\01_dataset_audit.ipynb.bak_20261103_080018" "D:\mou-129\thesis_project\behavior_recognition\01_dataset_audit.ipynb"`.

**Cell 8 write guards, re-read from the mirror before authorising the freeze:** `assert not J2.exists()` and `assert not REC.exists()` run *before* the consent gate, so an existing frozen manifest or freeze record aborts the cell instead of overwriting. `CONSENT = False` → verifies everything then stops at the gate with `NOTHING WRITTEN` (already done once, 56/56 gates Y). `CONSENT = True` → writes `data\ucf_crime\manifests\split_proposal_confirmed_groups_v2_frozen.json` and `reports\split_freeze_record_v1.md`, then reads both back.

**Do NOT wholesale-paste Cell 8 into the lab notebook — route (aj).** My workspace mirror and the lab differ by an **unlocalised 20 chars / 1 line** (mirror 13,856 chars / 215 lines vs lab **13,836 / 216**; the same 25→20-char gap existed pre-patch, and Cell 13.4 already showed the extra blank line sits in the lab). The lab's Cell 8 is **verified patched from disk read-back**, so the correct action is a **one-line edit in place** (`CONSENT = False` → `True` on line 11); pasting the mirror would inject an unverified 20-char delta into a 5.6 MB notebook for zero benefit. Verifier added: **`cell8_pre_freeze_check.py`** (read-only, `nbformat`, finds Cell 8 by signature `CONSENT` + `split_freeze_record_v1.md`, asserts exactly one match, prints chars/lines, then `NEW` 1×3 / `OLD` 0×3 and a VERDICT line). Tested both paths: patched mock → `VERDICT: PATCHED CELL IS IN THE NOTEBOOK`; unpatched `/tmp/m16` backup → `VERDICT: PROBLEM - this is not the patched cell; do NOT freeze`. On the lab it must print **Cell 28 | 13,836 chars | 216 lines** and `NEW 1 1 1 / OLD 0 0 0`.

## 7. Decision records (chosen in chat, drafted into the spec by Cell 12)

**D1 — Clip policy = P2.** 16 frames per clip, stride 8 (**4.27 s window**), uniform grid over the full duration, **cap 8 clips per video**.
*Why:* 5,146 official clips, 23.4 % coverage, per-class 281–399 (**imbalance 1.42×**), sensitivity-train 13,960 clips/fold → worst fold **2.9 / 1.5 / 0.7 min per epoch at 20 / 40 / 80 clips-per-second**; 800 epoch-fits ≈ 20–40 h, feasible.
*Rejected:* P0 (3.2 % coverage — smoke test only), P1 (12.4 %, too sparse for sparse-event classes such as Shoplifting/Abuse), P3/P4 (2.13 s window shorter than most class event medians), P5 (32 frames = 2× temporal-window cost, not native 16 f), P6 (32.4 GB/fold decode and imbalance 1.86×).

**D2 — Train grid 16 clips, evaluation grid 8 clips.** Training builds a deterministic **16-clip** uniform grid per video and each epoch takes a **seeded random choice of 8** of them (free temporal augmentation; effective coverage rises towards ~47 %). **Validation and test use a fixed deterministic 8-clip grid — no randomness at evaluation.**

**D3 — Spatial rule = Option A** (anisotropic 320×240 → 224×224, x 0.700 / y 0.933, 25 % aspect distortion, full field of view kept).
*Rejected B:* 57 % of videos have embedded bars; cropping them leaves 168 px content height, and after resizing into a 224×224 model input the content becomes ≈ 168×126 plus ≈ 98 px pad — **worse effective content resolution than A** — and bar detection is a heuristic that would need validating on all 1,000 videos.
*Rejected C:* discards **25.1 % of frame width**; wide static CCTV scenes place action near frame edges (Shoplifting aisles, Burglary doors/windows, RoadAccidents road periphery).
*Planned ablation:* **A vs C on the validation fold only** (2 runs) to quantify the distortion/domain-gap effect. **No superiority claim before it is measured.**
*Disclosed caveat:* Kinetics-400 pretraining used undistorted video, so a 30 % horizontal compression is a real domain gap — reported as a limitation, not hidden.

**D4 — Long-video rule = sampling only.** Never a filter, never a trim, never a relocation, because all four > 1,800 s videos appear in official test folds and official test must remain untouched. The cap applies **identically** to official train, sensitivity train, validation and test.
*Required reporting:* overall test macro-F1 **and** test macro-F1 restricted to the 52 videos longer than 300 s **and** a per-video coverage table for every video longer than 300 s.
*Disclosed limitation:* clip labels are inherited from video-level labels, so for long videos a uniformly sampled clip can contain no event at all → **clip-level label noise is present and reported, not removed**.

**D5 — Loss weighting = per-video equal weight** (primary). Per-class clip counts are already near-balanced (281–399, 1.42×), but clips per video differ by up to 8×; without per-video weighting the long-video classes (Arrest, Arson, Explosion, Shoplifting) would dominate the loss through sheer clip volume. **Per-class inverse-frequency weighting is held as an ablation only — no claim that it is needed.**

**D6 — RESOLVED by Cell 12's output: no temporal annotation is available locally.** The probe's two hits were our own RoadAccidents registration artefacts, and the only other metadata files are the four action-recognition partitions, `ClassIDs.txt`, and the anomaly-detection splits (`Anomaly_Test.txt` 13,056 B, `Anomaly_Train.txt` **0 B**). The official `Temporal_Anomaly_Annotation_for_Testing_Videos.txt` is a separate download and is absent. **Decision: no oracle event-window evaluation; uniform sampling for train / validation / test; clip-level label noise disclosed as a limitation.** Reopening this would require an explicit, recorded download plus verification of its coverage of each fold's 168 test videos. Original probe text follows for provenance.

**D6 (original probe design, Cell 12).** If `Temporal_Anomaly_Anotation*.txt`-style files exist locally, an **oracle event-window evaluation** on the 168 abnormal test videos becomes possible as a supplementary result, provided its coverage of those videos is verified first. If absent, uniform sampling is the only defensible rule and the label-noise limitation is disclosed. **Cell 12 lists every file under `metadata\` so absence is provable, not assumed.**

**Label protocol:** clip label = inherited video-level UCF-Crime label; **14 classes** `Abuse, Arrest, Arson, Assault, Burglary, Explosion, Fighting, Normal_Videos_, RoadAccidents, Robbery, Shoplifting, Stealing, Vandalism, Shooting`. `Normal_Videos_` is kept — the task is **14-class event recognition, not binary anomaly detection**.

**Smoke-test policy = P0** (1 centre clip per video, 700 clips, ≈ 20 s/epoch) purely to measure real clips/sec and VRAM before committing to P2.

---

## 8. `preprocessing_spec_v1.json` — state and the road to freezing

**Current: DRAFT — not frozen.** `behavior_recognition\data\ucf_crime\manifests\preprocessing_spec_v1.json`, **41,757 B**, sha256 `f640193b41871074…`, written by audit Cell 13 after `problems found: 0`, cross-check 10/10 `YES` at 0.0 % diff, read-back PASSED. Top-level keys: `split_structure_audit`, `anomaly_detection_splits_audit`, `temporal_annotation`, `cross_check_vs_cell10_cell11`, `decisions`, `coverage_report_videos_longer_than_300s`, `not_authorised_by_this_spec` (6), `limitations` (6).

**Internally consistent numbers (Cell 13 re-derived at 0.0 % diff):** P2 clips 5,146 · per-class 281/380/399 · train grid 16 → 8,783 · sensitivity clips per fold 3,471/3,465/3,504/3,520 (sum 13,960) · 52 videos longer than 300 s · test union 672 / 28 in no fold · validation union 200 / 0 shared.

**It will be frozen by Cell 4 of `02_preprocessing_spec.ipynb`**, not by any audit cell. Cell 3 (delivered) inspects it read-only; Cell 4 must **re-derive the clip counts from `ffprobe_metadata_v1.csv`** and compare before writing `preprocessing_spec_v2_frozen.json` + `reports\preprocessing_spec_freeze_record_v1.md`, behind a two-stage consent flag, with `x`-mode writes and read-back.

**Cell 4 must also record the measured environment** (Cell 2): torch 2.14.1+cu126, torchvision 0.29.1+cu126, RTX 4080 15.99 GiB with ~1.4 GiB already used, `swin3d_t` = 28,158,070 params, decode 16.28 clips/s, forward-only peak 0.47/0.77 GiB. **Batch size stays UNLOCKED until Cell 9 measures a real training step.**

**`not_authorised_by_this_spec` (from the spec itself):** building any clip/frame cache · any training/fine-tuning/evaluation · Video Swin weight selection · freezing the split · ShanghaiTech acquisition or multi-task wiring · any change to the official test split.

### 8b. Cell 4 — the spec freeze (build `4-v1`, delivered 2026-11-03)

Script: `thesis_context\pp_cell04_spec_freeze.py`, **38,873 B**, one pasteable cell into `02_preprocessing_spec.ipynb`, `CELL BUILD: 4-v3`. Two-stage `CONSENT` gate (identical pattern to the split freeze). It does four things and refuses to write unless all three gates pass:

- **(A) source dependencies** — re-points `source_manifest` from the DRAFT split (`…_v1.json`, `6f08d7e1…`, `status_field 'DRAFT — not frozen'`) to the **FROZEN** `split_proposal_confirmed_groups_v2_frozen.json`, keeps the draft reference in a new `source_dependencies` block for provenance, and rewrites the one stale `limitations[]` entry.
- **(B) the spec's own arithmetic** — 27 internal checks: per-class sums vs stated totals, 14 classes present, min/max, max/min balance ratio, coverage % = covered/footage hours, covered+uncovered = total footage, sensitivity sum, coverage-report row count and `cover_pct == cap × window / seconds`, decision ids, P2 = 16/8/cap 8, sampling-only long-video rule, deterministic eval selection.
- **(C) the clip-count rule is recovered empirically** — first it prints **the spec's own stated per-class table** (P0/P2/grid16 per class + totals) so the output is self-contained, then **19 named candidate rules** (frames/stride and duration/window variants, floor/ceil/round, with and without the `max(1, ·)` floor, plus an `nb_frames/30` duration source) must reproduce **14/14 per-class counts at cap 8 *and* cap 16**. If no named rule matches, a **two-phase continuous search** runs: phase 1 vectorised over **14,001 window values (1–15 s at 1 ms) × 4 rounding bases × 2 duration sources × 2 floors = 224,016 evaluations**; phase 2 refines every near miss (≥12/14 classes) to **20 µs**, so a rule whose feasible window interval is narrower than the grid step is still found. A continuous hit is recorded as a real rule with its window interval. Ties are disclosed (algebraically equivalent rules tie, e.g. `dur_div_window_floor` ≡ `dur_minus_win_div_win`).
- **(C-fail) refusal diagnostics** — if nothing reproduces the counts, the cell prints the closest named rule **per class (stated vs predicted vs diff)** plus **implied clips/hour and clips/video per class** (with the "is 8.00 binding?" reading), then refuses to freeze. This is exactly the output needed to identify the true formula.
- **(D) environment re-measured** — python/platform/torch/torchvision/CUDA/GPU via `nvidia-smi`, `swin3d_t` parameter count with `assert` on 28,158,070, pretrained-weights-on-disk probe. Degrades gracefully if torch is not importable (records "quoted from Cell 2" instead of failing).

Then writes `preprocessing_spec_v2_frozen.json` (new keys `source_dependencies`, `clip_count_rule`, `rederived_verification`, `frozen`) and `reports\preprocessing_spec_freeze_record_v1.md`, both in `x` mode (**refuses to overwrite**), and reads both back: `status FROZEN`, decision block byte-identical, rule recorded, split dependency FROZEN, v1 spec unchanged on disk, frozen split unchanged, limitations amended → `VERDICT: SPEC FROZEN AND VERIFIED`.

**Mock-verified in the sandbox (5 paths, build `4-v2`):** dry run → 27/27 internal PASS, rule recovered, `ALL GATES PASSED`, nothing written · `CONSENT = True` → writes both files, `SPEC FROZEN AND VERIFIED` · re-run → `AssertionError: … already exists - will not overwrite` · spec deliberately built from a rule **not** in the candidate list → `clip-count rule reproduced FAIL` + full per-class diagnosis + `GATE FAILED`, **no files created** · **continuous-search path** proven: the honest mock recovers window **4.26668–4.26692 s** (nearest 4.26670 vs documented 4.2667) after phase-2 refinement, independent of the named rules.

**Two bugs found by these tests (both fixed, both the same class of mistake):** the build of spec v2 ran **unconditionally** after the gate, so when the gate failed the cell died with `KeyError: None` / `TypeError: 'NoneType' object is not subscriptable` **before printing its own diagnostics** — the user hit exactly this on the lab with `KeyError: None`. The whole build+write section is now inside `if gate: … else: <explicit refusal>`, so a failed gate always prints its full report and writes nothing. Lesson: **gate the build, not just the write.**

**Known limits of the local test:** no torch in the sandbox, so §D can only run for real on the lab. The three recorded totals are grouped in one `EXPECT` dict at the top of the cell (700 / 5,146 / 8,783, 52 coverage rows, 28,158,070 params) precisely so they act as hard lab gates.

---

---

## 9. Module 1 — weapon detection (DONE, static domain only)

- Dataset `weapon-detection-smvsm` v7 (Roboflow, CC BY 4.0): 35,555 images / 39,509 boxes → dedup **35,543**; grouped split **70/15/15**.
- Classes (English, locked): `0 Gun, 1 Pistol, 2 Knife, 3 Sword, 4 Axe, 5 Sickle, 6 Traditional Cleaver`. Fusion interface: **`NO_WEAPON = 7`**, **`AGG_THRESH = 0.10`**.
- Model locked: **yolo11m, imgsz 640, AdamW 1e-3 cosine, batch 16 FINAL** (batch 32 caused WDDM paging collapse — **do not retry**), best epoch 51, 4.80 h.
- **TEST: mAP50 0.9085 · mAP50-95 0.5955 · P 0.9123 · R 0.8562.** Isotonic calibration fit on validation → **test ECE 0.1211 → ≈ 0.019**. Fitness `0.1·mAP50 + 0.9·mAP50-95`.
- Artifacts on lab: `weapon_detection\runs\full\weights\best.pt` (39,576 KB), `weapon_detection\artifacts\calibrator.pkl`.
- **USB backup is user-reported only** ("usb te nisi. dont worry"). Drive/path unknown, **no hash or read-back verification performed** — never say verification succeeded.
- CCTV fine-tune: **v3b = MEMORIZE FINAL, parked 2026-10-13** (last checkpoint TRAIN R 0.928 / held-out-scene VAL R 0.000 / STATIC-SPOT R 0.828–0.931). Scene memorization documented; the precise causal share of limited scene diversity is a **hypothesis supported by the experiment, not a uniquely proven cause**.
- **Do not claim production readiness or reliable random CCTV/webcam performance.** Isotonic calibration on the static set does not guarantee CCTV calibration.
- Pending: 04 screenshots · 07 fusion `manifest.json` export · `thesis_project.zip` is **STALE**.

## 10. Module 2B / 2C / 3 — design state

- **ShanghaiTech auxiliary data:** 0% implemented. CAMP-SH-AUX-v1 records the pre-defence role: selected abnormal-containing videos only, as extra binary-positive training bags. UCF training-normal videos supply negatives, so positives-only training is not proposed. Recognition targets are masked for ShanghaiTech. Source inventory, licence/disk checks, leakage gates and an additive train-only manifest remain. Reused ShanghaiTech official-test videos cannot support a ShanghaiTech benchmark or unseen-domain claim. No temporal/pixel labels may supervise training or pseudo-label generation.
- **Multi-task (intended, not implemented):** shared Video Swin features, **Head A** UCF-Crime 14-class and **Head B** binary normal/abnormal detection trained from UCF normal/anomaly bags plus eligible ShanghaiTech abnormal-only positives. ShanghaiTech has no Head A target. **No single-head merge and no fifteenth recognition class.** This is auxiliary multi-task training, not unseen-domain generalization; exact backbone size, losses and sampling require the later campaign lock.
- **Module 3 (decided):** **not a bare MLP** — calibrated inputs + attention-based modality gating + ordinal regression (CORN / soft labels) + temporal risk curve, justified by an **ablation ladder against a hand-rule baseline**.
- **Fusion prerequisites:** independently defined risk labels, source/video-level separation, honest model-generated features (out-of-fold or held-out upstream predictions), validation-only calibration. **Risk-label scale, annotation protocol and the 200–500 video labeling are not started.**
- **Still open:** clip-length/temporal-rate final confirmation via the smoke run, Video Swin pretrained-weight choice, framework choice (mmaction2 vs original repo), 16 GB VRAM feasibility, fusion `manifest.json` interface.
- **Guard for every UCF fold:** no test exposure through pretraining, cross-dataset overlap, or any model-selection stage. Never use test metrics for model selection.

---

## 11. Known errors, traps and dead ends — do not repeat

**Assistant-side coding bugs (all fixed; keep the rules):**
1. `Counter.values()` are ints — never wrap in `len()`; class-count checks must be `v == 4`.
2. `exc` / `excl` typo → `NameError`.
3. Mock builders: naive `move()` broke the 532/168 invariant; building a mock `doc` inside the fold loop → `TypeError: set is not JSON serializable`; `random.Random.lognormvariat` does not exist (`lognormvariate`); **RETRACTED — the opposite is true.** I "fixed" a mock by copying `test_001.txt` over `test_002..004` believing the official test set was fold-invariant. Cell 12 on real data measured a **672-video test union**, proving the four test files are different partitions. The original mock (disjoint per-fold test sets) was correct. Rule: **never "fix" a mock to match an unverified belief about the real data — measure the real data first.**
4. Notebook traceback line numbers can mislead — trust the exception text.
5. **Manifest per-fold fields are path lists, not integer counts.** Confirm a field's type before use.
6. Reports write comma-formatted sizes (`206,563`) → compare against `f"{n:,}"`; markdown table row filters must exclude header/separator rows.
7. Cell 8's "official splits unchanged" gate correctly aborts if the mock JSON carries placeholder `source_*_sha256` — mocks must record genuine hashes.
8. **Naive substring column resolution is unsafe on the real 35-column ffprobe CSV.** Rule: prefer exact known column names first, keep a path-tolerant matcher only for the path column, and always echo the resolved mapping plus assert.
9. **`r_frame_rate` is a fraction string (`"30/1"`)** → `float()` raises → the fps census silently disappears and code falls back to a hardcoded 30.0. Use `avg_frame_rate`/`fps_avg` or parse `num/den`.
10. Table headers must match what is actually computed.
11. Official split entries are `Class/Name.mp4` while CSV full paths carry a `raw/Anomaly-Videos-Part-N/` prefix → full-path intersection gives 0. **Match on basename too and report which mode won.**
12. `raise SystemExit(0)` in Jupyter prints `SystemExit: 0` plus a harmless IPython UserWarning.
13. **The 4,730 s attribution error — see §6.**
14. **Mock fold pins must match real memberships:** Arrest009 test1/train2-4 · Shooting015 train1,3,4/test2 · RoadAccidents005 test1/train2-4 · RoadAccidents043 train1-3/test4. Getting them backwards twice produced sensitivity counts 476/476/476/476 and correctly tripped the `EXPECT_VIDEOS` assert — **that assert is a real consistency gate, keep it** (`{1:(476,474,56,168), 2:(476,475,56,168), 3:(476,476,56,168), 4:(476,475,56,168)}`).
15. Cell 9's aggregates mixed **raw-only** rows into dataset statistics — always filter to the official 700 before reporting dataset facts.

**Weapon / CCTV domain adaptation — 4 failed attempts, do not retry as-is:**
- Run-1 INVALID: a `frames/` directory name broke ultralytics' `images/` → `labels/` resolution → CCTV trained as background, no validation metrics.
- V1 (50 ep): CCTV-TRAIN R 0.623 / CCTV-VAL R 0.000 / STATIC-SPOT 0.833 → scene overfit.
- V2a (`freeze=11` backbone + `copy_paste=0.3`): validation 0.000 throughout → a frozen backbone cannot adapt.
- Synthetic paste saga 10 → 10b → 10c (Poisson blending, **rejected by the user**) → **10d APPROVED** (direct paste, min width 12 px, lower-frame): 600 synthetic images from 965 crops × 283 backgrounds. CCTV ground-truth median width = 12 px.
- V3: early stop at ep 16, best = ep 1, validation R 0.031 → autopsy showed TRAIN recall 0.00 → **under-trained (patience trap)**.
- V3b (lr 3e-4, 100 ep, `patience=0`, evaluate LAST.pt): TRAIN R 0.928 / VAL R 0.000 / STATIC-SPOT 0.828–0.931 → **MEMORIZE FINAL, parked**.
- SAHI 2×2 tiled probe on UCF Shooting CCTV: **FAILED**. Static-model CCTV transfer: 0 @ 0.7. An initially "correct" detection on video 043 was **OVERTURNED** (a giant box on a car = false positive).

**Batch / GPU / OS:** batch 32 on the lab RTX 4080 → **WDDM paging collapse** → batch 16 locked. Trust only `nvidia-smi` Memory-Usage. Stale kernels hold CUDA; a past hog (PID 6468, 43 GB RAM) was killed with `taskkill /F /PID`. Close image viewers before overwriting a PNG (`savefig` `Errno 22`). Known non-error: `best.pt ckpt['epoch'] == -1` is an ultralytics quirk.

**Audit dead ends — do not re-litigate:** a one-component unthresholded pHash graph connects all 700 official videos → **not** a valid leakage grouping. pHash distances alone are weak evidence (9 of 13 reviewed pairs were unrelated-scene false positives). Uniform frame sampling for the CCTV fine-tune was **debunked** by videos 008/043 → event-window sampling adopted there. Frame/clip-level random splitting = leakage → **video-level only**. Offline resize, CLAHE, augmentation, pHash collapsing and a model swap (yolo11m) were all **rejected**.

---


## 11b. Traps added 2026-11-03 (do not repeat)

- **A gate that can never pass is a bug, not a finding.** Before concluding "no rule reproduces the counts", canonicalise the *names* on both sides: a truncated class name (`Normal_Videos_` vs `Normal_Videos_event`) made 13/14 exact matches look like a total failure.
- **Rounded constants silently change integer divisions.** `4.2667` vs `128/30` is a 3×10⁻⁵ s difference and it moved 4 clip counts out of 8,783. Always carry the exact rational and derive the rounded display value separately.
- **Gate the build, not just the write.** A checker that crashes before it can print its own diagnostics is worse than no checker — put the whole construction/write section behind `if gate:`, and never index a "winner" that may be `None`.
- **A fixed-step grid can miss a narrow feasible interval.** 0.005 s steps reported "no window reproduces" for a rule that matched at 4.26668–4.26692 s; always add a refinement phase around near misses, and report the **interval**, not a single value.

- **(aj1) A patch verified on disk does not mean the kernel will run it.** After patching a notebook from outside Jupyter, reload before running. Evidence: read-back proved the file patched at 08:00:18, and 6m34s later the stale kernel executed the OLD cell and produced a wrong freeze record.
- **(aj2) A stale browser tab can overwrite a patch on save.** Close or reload the notebook after any external patch; verify with a read-only inspector afterwards.
- **(ai) Read an anchor from the target, never from your own mirror.** A small char-count diff can mean the target is correct and the copy is wrong (the five-number sensitivity defect existed only in the workspace mirror).
- **(ak) Never embed a triple-backtick fence in content destined for a chat paste** — the inner fence closes the outer code block and the user copies corrupted code. Prefer a file for anything over ~80 lines.
- **(al) A namespace-limited `dir()` probe can only prove absence in that namespace.** `dir(torchvision.models)` reported the image Swin and the cell wrongly concluded "no Video Swin route"; the video namespace had `swin3d_t` all along.
- **(am) A defined-but-never-called helper is invisible to `ast.parse`.** `walk()` was defined and never invoked, so the numeric inventory printed `0` for everything; an earlier `fold_sizes` block was inserted above its definition and raised `NameError` at run time. **Check that an inventory is non-empty and execute both branches of any new code.**
- **(an) A smaller re-dumped JSON is not a smaller payload.** Compare parsed objects (`json.loads` equality), and explain size changes by indentation before suspecting data loss.
- **(ao) Budget VRAM from `memory.free` in `nvidia-smi`, not from the card's total.** The lab GPU already has ~1.4 GiB used at idle by the desktop/WDDM.
- **(ap) An "all-block activation" estimate is a training-step upper bound, not a forward cost.** Measured forward-only was 0.47/0.77 GiB at batch 1/2 against a 3.93 GB estimate at batch 2. Label the two separately or the thesis will overstate cost by ~5×.
- **(aq) A `.npy` file on disk is 128 B larger than its payload.** 256 clips × 2,408,448 B = **616,562,688 B**, but shard 0 measured **616,562,816 B** — the extra 128 B is the `.npy` magic+header. Re-deriving the size from the payload and flagging the gap as a leak would be a false alarm; budget disk from `payload + 128 B/shard`.
- **(bb) `strict=False` in `load_state_dict` does not forgive a SHAPE mismatch.** Swapping a `Linear(768,400)` head for `Linear(768,14)` and loading a 400-class checkpoint raises `RuntimeError: Error(s) in loading state_dict` even with `strict=False`. Remove the `head.*` tensors from the dict first, then load. Always print how many backbone tensors landed and how many were missing/unexpected — a silent partial load is the worst outcome in a fine-tune.
- **(bc) The Kinetics-400 `swin3d_t` checkpoint is 127,447,114 B, not ~110 MB.** Quote the measured size; it matters for disk planning and for anyone copying it by hand to an offline machine.
- **(az) The same bytes hash 6× faster when the OS file cache is warm.** Re-hashing all 21 shards took **59.9 s (207 MB/s)** on the cold `9-v1` run and **10.0 s (1243 MB/s)** on the `9-v2` run minutes later; host batch assembly fell from 0.016 s to 0.008 s for the same reason. This is Cell 7's warm/cold finding again. Never quote a disk or hash throughput figure without its cache state, and never compare an IO timing across two sessions.
- **(ba) Reserved VRAM is not reproducible between runs; step time is.** Identical configs moved reserved memory by up to **0.36 GiB** (batch 1 fp32: 2.21 → 1.85 GiB) while step time stayed within **4 %**. Judge feasibility on the **margin** (batch 4 has 7.67 GiB of headroom), never on the third decimal, and never treat a −0.4 GiB verdict as noise that could flip.
- **(aw) On Windows, "it did not raise OutOfMemoryError" does not mean "it fit".** The WDDM driver pages VRAM to system RAM, so a config far past the card's capacity completes with a grotesque step time instead of throwing. **Test for it physically: `peak_reserved_gib > total VRAM`.** Cell 9 `9-v1` printed batch 16 as `OK` with a 30.41 GiB reserve on a 15.99 GiB card; `9-v2` labels it `PAGED` and excludes it. This is the same failure the project already recorded as the Module 1 batch-32 collapse — it is one bug with two costumes.
- **(ax) bf16 is a throughput lever here, not a memory lever, and the measurement says so.** Same batch: 26.22 → 34.51 clips/s (**+32 %**) but 5.55 → 5.40 GiB peak allocated (**−2.7 %**); the saving never exceeds 3.4 % across batches 1–8. Never write "bf16 halves the memory". If memory is the constraint, the pre-declared lever is gradient checkpointing.
- **(ay) A single-config inversion in a timing matrix is noise until it repeats.** batch 1 bf16 measured *slower* than batch 1 fp32 (0.079 vs 0.060 s) while both larger-batch pairs agreed. Report **mean ± sd** per config and compare across batches, never off one cell of the table.
- **(as) `torch.cuda.is_bf16_supported()` cannot be called on a CPU-only build.** Any probe that offers a bf16 arm must guard that call behind `cuda_ok`, or every CPU rehearsal dies before the gate.
- **(at) A step-timing probe needs a warm-up step, because AdamW state does not exist until after the first step.** Measuring step 1 prices a model with no optimizer state (2 × params × 4 B missing); Cell 9 runs `WARMUP_STEPS = 1` and averages only the measured steps.
- **(au) "Largest batch that fits" and "fastest batch" are different questions — fix the rule before seeing the numbers.** Cell 9 pre-declares: feasible = fits with 2.0 GiB headroom; then the highest-throughput band within 97 % of the best; smallest batch inside it; `fp32` on a tie. A rule chosen after looking at the table is a result picked to please.
- **(av) Gradient checkpointing must be measured where it would be used, not at batch 1.** Retried only at the *smallest batch that OOMed*; its rows compete on throughput like any other row (it buys memory with compute).
- **(ar) The handoff itself must be re-verified, not trusted.** The new chat re-hashed both attached files and re-checked all 19 snapshot facts before doing anything (§0). A stale or truncated upload would otherwise poison every later step with numbers that look plausible.

---
## 12. Hard constraints (never violate)

1. **Official test data remains untouched.** Validation is drawn from training data only. Never use test metrics for model selection.
2. **Never claim full source-disjointness** — only 2 confirmed leakage groups exist.
3. **Don't resume the one-by-one pHash previews** (paused at 13/2,327); disclose the 2,314 as unresolved.
4. **Don't start the CCTV fine-tune now** — Phase 5, after Module 2 + Fusion.
5. **No bare MLP; no single-head UCF+SH merge.**
6. **No production-readiness or random-CCTV/webcam reliability claims** for the weapon model.
7. **No improvement claims before ablations** — design targets ≠ measured results.
8. **Weapon class names in English.** Model/hyperparameters locked as in §9; **batch 16 FINAL**.
9. **One cell per message; wait for real output.**
10. Scope changes (multi-task, enhanced MLP) **must be communicated to supervisor Shaila Rahman**.

---

## 13. Artifact inventory

**Lab PC** (`D:\mou-129\thesis_project\`):

*Behavior recognition module* (`behavior_recognition\`):
- `01_dataset_audit.ipynb` — **98 cells, 5,587,439 B**, Cell 8 (`index 28`) patched to 13,842 chars; backups `.bak_20261103_080018` and `.bak_20261103_083341`
- **`02_preprocessing_spec.ipynb` — CLOSED**, Cells 1–9 complete; Cell 9 budget lock written and verified
- `common.py` (exports `MODULE_DIR`, `RAW`, `SPLITS`, `SEED=42`, `NUM_CLASSES=14`)
- `reports\`: `leakage_audit_report_draft_v1..v5.md` (v5 25,284 B, `aa0154bc…`), `sensitivity_design_draft_v1..v3.md` (v3 4,673 B, `49d572d9…`), `split_freeze_record_v1.md` (3,381 B, superseded), **`split_freeze_record_v2.md` (9,156 B, `91125238…` — cite this)**
- `data\ucf_crime\manifests\`: `split_proposal_confirmed_groups_v1.json` (206,563 B, DRAFT), **`split_proposal_confirmed_groups_v2_frozen.json` (203,098 B, `69e29743…`, FROZEN)**, **`split_freeze_clarifications_v1.json` (767 B, `041278ac…`)**, `preprocessing_spec_v1.json` (41,757 B, `f640193b…`, DRAFT), `ffprobe_metadata_v1.csv` (552,654 B, 1,000 × 35, `de8d6411…`), `padding_video_summary_v1.csv`, `leakage_pair_evidence_ledger_v1.csv`, `full_decode_audit_video_v1.{csv,json}`
- `data\ucf_crime\raw\` — 1,000 MP4s (never modified)
- `data\ucf_crime\metadata\Action_Regnition_splits\` — **misspelling intentional** — `train_00{1..4}.txt` (17,138 B each), `test_00{1..4}.txt` (5,412 B each), `ClassIDs.txt`; `Anomaly_Detection_splits\` — `Anomaly_Test.txt` 13,056 B, `Anomaly_Train.txt` **0 B**
- **Created and verified 2026-11-03:** `preprocessing_spec_v2_frozen.json` (44,011 B `e622591d…`), `reports\preprocessing_spec_freeze_record_v1.md` (5,045 B `982f3b41…`), `manifests\clip_index_v1.csv` (1,495,701 B `53c84499…`), `reports\p0_smoke_v1_record.md` (7,995 B `b222a7df…`), **`data\ucf_crime\clips_P2_v1\` (21 shards, 11.5427 GiB, `state.json` `complete = True`, manifest 827,869 B)**, `reports\p2_cache_v1_record.md` (2,209 B `bf947f45…`)
- **Not created by design:** `data\ucf_crime\clips_P0_smoke\`. **Created on lab:** `manifests\training_budget_v1.json` (1,923 B, `a8c90cf5…`) and `reports\batch_probe_v1_record.md` (3,794 B, `636125d4…`).

*Weapon detection module:* `weapon_detection\runs\full\weights\best.pt` (39,576 KB), `weapon_detection\artifacts\calibrator.pkl`

**Assistant workspace** (`/home/user/thesis_context\`) — deliverable scripts, mock-tested, not synced to the lab:
`cell3_fix_docs.py` · `cell4_verify_docs.py` · `cell5_json_audit.py` · `cell6_write_v5.py` · `cell7_verify_v5.py` · `cell8_freeze.py` (13,860 B mirror) · `cell8_pre_freeze_check.py` (read-only) · `cell8b_post_freeze_check.py` (read-only) · `cell9_clip_policy.py` (superseded) · `cell10_policy_pricing.py` · `cell11_outliers.py` · `cell12_spec_draft.py` · `cell13_structure_and_spec.py` · `cell13_4_inspect_cell8.py` · `cell13_5_patch_cell8.py` (v2) · `cell8c_freeze_record_v2.py` (**17,362 B**) · `cell14_env_feasibility.py` (superseded) · **`pp_cell01_contract.py`** · **`pp_cell02_env_feasibility.py` / `_v2.py` (26,829 B, current)** · **`pp_cell03_spec_inspect.py` (6,206 B)** · `train_cell04_fold2.py` · `train_cell04_fold2_attempt2.py` · `train_cell05_val_audit_fold2.py` · `train_cell06_fold3.py` · `train_cell07_val_audit_fold3.py` · `train_cell08_fold4.py` · `train_cell09_val_audit_fold4.py` · `train_cell10_fourfold_summary.py` · `train_cell11_grid16_audit.py` (T11-v1, 700/700 paths) · `pp_cell12_grid16_cache.py` + `_consent.py` (T12 full build passed; printed cap label corrected locally) · `train_cell13_grid16_cache_audit.py` (T13-v2 passed 25/25; 35 shard hashes verified) · `train_cell14_d2_sampler_audit.py` (T14-v1, user-reported 20/20 PASS; source mirrored in this workspace) · **`train_cell15_fold1_d2.py` (T15-v1, 36,240 B, SHA-256 `88dff89e7e069063…`, lab run COMPLETE: best ep5, val F1 0.220418, 15/56)** · **`train_cell16_d2_run_audit.py` (T16-v1, read-only run audit; user-reported terminal FAILED verdict; T16a confirmed raw tuple/list config gate defect; source unchanged as evidence, SHA-256 `795adf48…`)** · **`train_cell16a_audit_failure_diagnostic.py` (T16a-v1, read-only CPU/metadata diagnostic, 16,661 B, SHA-256 `2b5ee4fd…`, lab COMPLETE: 32/33 PASS; only raw config equality failed; output in `reports/t16a_v1_user_reported_output.txt`)** · **`train_cell16b_d2_run_audit_corrected.py` (T16b-v1, corrected full read-only audit, 24,511 B, SHA-256 `ca3ba8f2…`, lab COMPLETE: 43/43 PASS; output in `reports/t16b_v1_user_reported_output.txt`, 8,260 B, SHA-256 `d701cd1127e395181c166d73da5f72ccd91bcfe2c49e4738228c6acb06607867`)** · **`train_cell19_fold2_d2.py` (T17-v1, fold-2 D2 training, 36,320 B, SHA-256 `705802a8a0f2d64141d4e49902dc9d4d939585ddf506c65bd7760cf1a10a0daa`, lab COMPLETE: best ep2, val F1 0.354167, 20/56; output in `reports/t17_v1_user_reported_output.txt`)** · **`train_cell20_fold2_d2_run_audit.py` (T18-v1, read-only fold-2 D2 audit, 24,745 B, SHA-256 `b085ed49aea89d1a89e090944ef5e00336b9dead3183226682919ad9d3c3b9e2`, lab COMPLETE: 43/43 PASS; output in `reports/t18_v1_user_reported_output.txt`, 8,349 B, SHA-256 `c9deaa74a7922011bd0609d86641d0b60d67a62c7267f1246e2666216b60273d`)** · **`train_cell21_fold3_d2.py` (T19-v1, fold-3 D2 training, 36,320 B, SHA-256 `f9b29a6f32308fb4bcb46fe9b3be4d6f65ad26f1834848b21cb6f75565cedf34`, lab COMPLETE: best ep16, val F1 0.343032, 19/56; output in `reports/t19_v1_user_reported_output.txt`, 5,111 B, SHA-256 `ba94911e03819d87073e3d536bdefc56103b5ee43fe6a58fcab24f14f73f403a`)** · **`train_cell22_fold3_d2_run_audit.py` (T20-v1, read-only fold-3 D2 audit, 24,749 B, SHA-256 `b748ccb46852f1652002b122c5b190f6be1571ae8cbb45497c76ba745294a335`, lab COMPLETE: 43/43 PASS; output in `reports/t20_v1_user_reported_output.txt`, 8,435 B, SHA-256 `9e90e1e3bdcf8cf961960c3af5188f3337157af3d50f8d76f39bdaff9ffbc4c1`)** · **`train_cell23_fold4_d2.py` (T21-v1, fold-4 D2 training, 36,320 B, SHA-256 `a916572469721730f3a091a41831a3d1e1e2dd3ec7483a49a19cef92d9a7eb4e`, lab COMPLETE: best ep3, val F1 0.246887, 14/56; output in `reports/t21_v1_user_reported_output.txt`, 3,448 B, SHA-256 `a6a43bba0c9fdda47818b4c67b20280f732988da8f5e82bb1c5f9d2e47003cde`)** · **`train_cell24_fold4_d2_run_audit.py` (T22-v1, read-only fold-4 D2 audit, 24,787 B, SHA-256 `c0af254e8d4e76c940c7bba85a617ab640c11e18529b24ab68f383dbf3c3c5c9`, lab COMPLETE: 43/43 PASS; output in `reports/t22_v1_user_reported_output.txt`, 8,384 B, SHA-256 `7099c63217c77f4e537179e440194a505a1b4780c7d610c4470e84386e25dd96`)** · **`train_cell25_fourfold_d2_summary.py` (T23-v1, read-only four-fold D2 summary, 15,721 B, SHA-256 `88ca074acd589635efda41d407700e571c770ec1543bee88ea4e19967ca6de78`, lab COMPLETE: 62/62 PASS; output in `reports/t23_v1_user_reported_output.txt`, 10,433 B, SHA-256 `ebfbecb31287cfdbd823afb4ec5c18d4492c76c7b276db176d7d2a1120726e23`)** · **`fold1_ablation_protocol_v1.md` (ABL-F1-v1, pre-declared fold-1 validation-only ablation protocol, 9,948 B, SHA-256 `6a14b8f3396f6b02d852cc87d54ef70a0770ca49e690a19effe04d6e4b0c2d4e`, locked by user delegation; A1/A2 executed and audited, A3-P2-v1 clarification approved, T29-v1 A3 trainer delivered)** · **`train_cell26_fold1_abl_a1_warmup6.py` (T24-v1, ABL-F1-v1 A1 longer warm-up trainer, 36,595 B, SHA-256 `8ccd1d2834576a1adeb0709c6a5a377446d432ba72e3f86645cfe8bcd7f173d5`, lab COMPLETE user-reported: best ep9, val F1 0.228422, 14/56; output in `reports/t24_v1_user_reported_output.txt`, 4,269 B, SHA-256 `c4465011b949d03f81fd03eb8339cee51a709dcf09a5dc0ea1908f183b55cd94`)** · **`train_cell27_fold1_abl_a1_audit.py` (T25-v1, read-only ABL-F1-v1 A1 audit, 26,941 B, SHA-256 `9b4d0cb9b31931cca7c2e85fec2d97fee10195aaba4c3487bc9976738e4bf245`, lab COMPLETE: 46/46 PASS; output in `reports/t25_v1_user_reported_output.txt`, 8,892 B, SHA-256 `6398ecc38bdd9d8233ed95c7c6da9265c030c85b670dfe14c3a6face51e41c20`)** · **`train_cell28_fold1_abl_a2_backbone_lr3e5.py` (T26-v1, ABL-F1-v1 A2 lower backbone LR trainer, 36,635 B, SHA-256 `5d79570f55ef37e11a6dd870f390af910925b02a2acbc802f3c170f49c27c2e2`, lab COMPLETE user-reported: best ep6, val F1 0.246609, 15/56; output in `reports/t26_v1_user_reported_output.txt`, 3,938 B, SHA-256 `88e6984f7c37e2240303301c8332d3c23bb3f5240adff60b14085299350e54cc`)** · **`train_cell29_fold1_abl_a2_audit.py` (T27-v1, read-only ABL-F1-v1 A2 audit, 26,974 B, SHA-256 `8681c6d6034ba8d697332dc8f5ffc205c7d0ef066cbac208aae1fd86486c72cc`, lab COMPLETE: 46/46 PASS; output in `reports/t27_v1_user_reported_output.txt`, 8,818 B, SHA-256 `ea2d3ab7b8bd92e7a13ff877c154dbbd310e4123dfde73db7eb83ba1d21dfcce`)** · **`diagnose_cell30_a3_swin_feature_map.py` (T28-v1, read-only A3 architecture diagnostic, 4,858 B, SHA-256 `b823dc693c2cbec2a8a786d3fe4bb822a5142bae582f2dd1b8c23a2d6a4ccf10`, lab COMPLETE: 7-child feature map confirmed; output in `reports/t28_v1_user_reported_output.txt`, 2,290 B, SHA-256 `e5e3f8b8956ef9f21e7bc0d107d0c0383dbf703bb52c4553a43f9f187912af9e`)** · **`a3_freeze_clarification_v1.md` (A3-P2-v1 approved clarification, 3,035 B, SHA-256 `0ec44def75217fdc43b9e6109ba6067d6dab63edb93d60af9e2856965e042078`)** · **`campaign_ucf_boost_v1_protocol.md` (CAMP-UCF-v1 pre-declared improvement campaign, 11,169 B, SHA-256 `d7da8bb480ff161fad9ec5d22bb491fa9ecb31b78bfe3243e916785eb3ee19f6`, locked before any campaign result; starts after ABL-F1-v1 closes)** · **`campaign_shanghaitech_aux_clarification_v1.md` (CAMP-SH-AUX-v1, user-directed pre-defence abnormal-only auxiliary scope, 11,352 B, SHA-256 `7263e104a67c6ecce52b2697f8ca797c19e7a82787de65f32b416683e634b5fe`, recorded before any campaign result; implementation pending)** · **`predefence_hierarchical_fallback_plan_v1.md` (PREDEF-HIER-v1, corrected pre-defence generic-abnormal fallback design, 15,859 B, SHA-256 `b492dccd2bfcbed95a8bf1f9ac0a976e0ff2f78582e7b50ed6a7fdd8e8f19a92`, design only; no extension result)** · **`train_cell31_fold1_abl_a3_partial_freeze.py` (T29-v1, ABL-F1-v1 A3 partial-freeze trainer, 39,479 B, SHA-256 `558384f62705bffb2eccc38fa616fa1bc3a344c919b164997eecc05c20d72b49`, user-reported Cell 31 complete; output saved in `reports/t29_v1_user_reported_output.txt`, 6,071 B, SHA-256 `e4147b6d4138c7eb4658f02009302cce8a85e6de7c42f7395cbda7cb0b49b13a`; provisional best ep22 / F1 0.255169 / 16/56; audit pending)** · **`train_cell32_fold1_abl_a3_audit.py` (T30-v1, read-only ABL-F1-v1 A3 audit, 37,258 B, SHA-256 `54fcf2502eaba3655ac974576d723f82a4d8c155f91a9bac603f4081ad64064c`, lab COMPLETE: 57/57 PASS; output in `reports/t30_v1_user_reported_output.txt`, 10,462 B, SHA-256 `a07ca24bc039fd18d23086db592fb03ac282e85bfbc8fb3c07bd659691b483ea`)** · **`train_cell33_fold1_abl_a4_label_smoothing.py` (T31-v1, ABL-F1-v1 A4 label-smoothing trainer, 40,747 B, SHA-256 `836288c98beca2b3fc4d60d3d26d7a2e29b4fdcb08e507f132f218d7f4f5ec61`, run attempt REFUSED: A4 run directory already exists; nothing written; refusal saved in `reports/t31_v1_user_reported_refusal.txt`, 1,270 B, SHA-256 `4bc66e521cd416a4c5a2c7f9c90fa6ffa9fedcea6e0bfab24c3804a030bf6ee4`)** · **`diagnose_cell34_a4_existing_run.py` (T32-v1, read-only A4 existing-run diagnostic, 14,688 B, SHA-256 `d4ae6cdb50182dd45ebad3b587ef4cf746d51ba7529ad492daa7f00633adce4b`, lab COMPLETE on Cell 34: COMPLETE_A4_RUN, 13/13 contract MATCH; output in `reports/t32_v1_user_reported_output.txt`, 6,513 B, SHA-256 `b426f35ecf87fac6d1e2f2a8bd296ef63bdb2189b53debd20b0fb82dc15428c0`)** · **`train_cell35_fold1_abl_a4_audit.py` (T33-v1, read-only ABL-F1-v1 A4 audit, 38,532 B, SHA-256 `16cb5b4e4b9908e1a55f09752a4581861fee7ac827c8e36e6dc10a8fd03d359a`, lab COMPLETE on Cell 35: **62/62 PASS**; output `reports/t33_v1_user_reported_output.txt`, 10,878 B, SHA-256 `429c3abe48dc28c1afb023d62129ffc19ee9523ca1296bae2dde0331f7295703`)** · **`train_cell36_fold1_abl_a5_mixup.py` (T34-v1, ABL-F1-v1 A5 clip-level mixup α=0.2 trainer, 49,101 B, SHA-256 `b6f2116b5fd58cb1320dae31334ee9e41b77f5ad664179af0f0b5c826fb66208`, 854 lines, lab COMPLETE on Cell 36: best epoch 7, macro-F1 0.233429, 14/56, 17 epochs, early stop, 349,316,667 B, 2324.0 s; NOT promotable; output `reports/t34_v1_user_reported_output.txt`, 5,759 B, SHA-256 `379f3c35e43639112d95a5be0af3b39bdb84e031b8759d4551b712c1192ff581`)** · **`train_cell37_fold1_abl_a5_audit.py` (T35-v1 re-pinned revision, read-only A5 audit, 43,800 B, SHA-256 `a64ad184e2432b10fbfc6e983fba22148f3cedc262d4d6810b03c42354ef21b1`, lab COMPLETE on Cell 37: **68/68 PASS**; output `reports/t35_v1_user_reported_output.txt`, 12,014 B, SHA-256 `5a8b549d3bb92d7d4cf0a1a0a5d90eaf95a4d9ad8333ae1d083f2755027bd58d`)** · **`train_cell38_abl_ladder_summary.py` (T36-v1 re-pinned revision, read-only ladder summary + promotion decision, 14,738 B, SHA-256 `102114465faae856e02451bc684d46c36682590f9eff5ccf1e38c89ed7dcc382`, lab COMPLETE on Cell 38: **36/36 PASS, A3 SELECTED**; output `reports/t36_v1_user_reported_output.txt`, 8,610 B, SHA-256 `fca03ac90ae007ec9e7a8d59e612068962fd72c07101887c45d89243fddd61a4`)** · **`reports/abl_f1_v1_cross_arm_analysis.txt` (3,613 B, SHA-256 `cbfec515243f7092e8f0fa1ba43c83418aa3ae96a4933f1163d0cd8ea6ba2860`, offline six-arm per-class comparison; generator `thesis_context/local_verification/ablation_cross_arm_analysis.py`)** · **`HANDOFF_NEW_CHAT.md` (working handoff updated 2026-11-04 for immediate chat transfer; original `uploads/HANDOFF_NEW_CHAT.md` preserved)** · `train_cell15a_vram_diagnostic.py` (T15a-v1, read-only lab diagnostic completed) · **`train_cell15b_release_probe_vram.py` (T15b-v1, targeted kernel VRAM release, lab PASS: free 14.559 GiB)** · `ucf_report_review_v3_findings.md` · this file.

Mock trees live only in `/tmp` (`m15`–`m40`, `V3_before_rebuild.md`) and are wiped between sessions — rebuild from the scripts, never rely on them persisting.

**External sources (fetched or referenced):** UCF-Crime project page `https://www.crcv.ucf.edu/projects/real-world/` (3 split folders; the action-recognition folder is "four training and testing partitions"); Kaggle `ReadMe_Anomaly_Detection.txt` (temporal file name and row format `Abuse028_x264.mp4 Abuse 165 240 -1 -1`); `WaqasSultani/AnomalyDetectionCVPR2018`; HuggingFace `jinmang2/ucf_crime`; ADNet + Zenodo FS-UCF-Crime (train videos are video-level labelled only). Weapon dataset `weapon-detection-smvsm` v7 on Roboflow (CC BY 4.0); ShanghaiTech from SVIP Lab (~5–6 GB, 437 videos).

---

## 13b. Notebook and folder placement (confirmed convention, updated 2026-11-03)

- **`01_dataset_audit.ipynb` = the original audit series, Cells 1–13.** Its frozen Cell 8 must never be rerun. Later T11–T14 work is explicitly recorded in the training notebook, not this original audit series.
- **`02_preprocessing_spec.ipynb` = the preprocessing series, Cells 1..N (its own numbering).** Cells 1–9 are closed; Cell 12 built the separate grid16 cache and is also closed on the supplied output. Do not infer that intermediate cell numbers were executed from this summary.
- **`03_train_fold1.ipynb`** contains the training/audit series. Cells 1–10 cover the exploratory four-fold campaign and summary; Cell 11 source audit, Cell 13 cache audit and Cell 14 sampler audit passed on supplied outputs. Cell 15 completed the D2-compliant fold-1 rerun; Cell 16 full audit failed on a raw config-equality gate; Cell 17 T16a diagnosed that audit-only defect. Cell 18 ran T16b-v1 corrected full audit and passed 43/43; do not rerun it merely to continue. Cell 19 ran T17-v1 fold-2 D2 training and completed; Cell 20 ran T18-v1 read-only fold-2 audit and passed 43/43; Cell 21 ran T19-v1 fold-3 D2 training and completed; Cell 22 ran T20-v1 read-only fold-3 audit and passed 43/43; Cell 23 ran T21-v1 fold-4 D2 training and completed; Cell 24 ran T22-v1 read-only fold-4 audit and passed 43/43; Cell 25 ran T23-v1 read-only four-fold D2 summary and passed 62/62. Cell 26 ran T24-v1 A1 and completed; Cell 27 ran T25-v1 A1 audit and passed 46/46; Cell 28 ran T26-v1 A2 and completed; Cell 29 ran T27-v1 A2 audit and passed 46/46; Cell 30 ran T28-v1 read-only A3 architecture diagnostic and completed. A3-P2-v1 was approved; Cell 31 ran the delivered T29-v1 A3 partial-freeze trainer and is user-reported complete; its full output is saved. Cell 32 ran T30-v1 read-only A3 audit and passed 57/57, so A3 is accepted and promotable. Cell 33 ran the delivered T31-v1 A4 label-smoothing trainer and REFUSED because the A4 run directory already exists; nothing was written. Cell 34 ran T32-v1 and classified the directory COMPLETE_A4_RUN, so A4 was already trained and must not be rerun. Cell 35 ran T33-v1 and returned 62/62 PASS, closing A4. Cell 36 ran T34-v1 and completed A5. Cell 37 ran the T35 A5 audit and returned 68/68 PASS, closing A5. Cell 38 ran T36 and returned 36/36 PASS, selecting A3 and formally closing ABL-F1-v1. The next new cell number is **Cell 39**.
- Both notebooks live in `behavior_recognition\` next to `common.py` and start with `from common import *` (Cell 1 of the preprocessing notebook does it internally and asserts `MODULE_DIR == behavior_recognition`).
- **Machine-readable artefacts stay in `data\ucf_crime\manifests\`** — one evidence trail, no second folder.
- **Clip caches go under `data\ucf_crime\`** (`clips_P2_v1\`, `clips_grid16_v1\`), never at module root. P0 was a temporary smoke rehearsal, not a retained permanent cache. Both permanent caches are now built and verified on the supplied lab outputs.
- Every new cell prints a `CELL_BUILD` stamp on its first line.

---

## 14. Roadmap

1. **Cell 3 output** → DONE 2026-11-03: 17 keys, 267 distinct numerics, all manifest cross-checks consistent, 2 stale spots found.
2. **Cell 4 — DONE 2026-11-03** (build `4-v3`): 27/27 internal, rule recovered 14/14 at cap 8 and cap 16; `CONSENT = True` wrote `preprocessing_spec_v2_frozen.json` **44,011 B** `e622591d…4af31f53` (projected 44,008 B) + `preprocessing_spec_freeze_record_v1.md` 5,045 B, read-back `VERDICT: SPEC FROZEN AND VERIFIED`.
3. **Cell 5** — **DONE 2026-11-03.** `5-v1` exposed the wrong `train + test = 700` gate; `5-v2` then passed **26/26 on the lab** (folds 476/56/168, val 4/class, eval_P2 3,480/3,473/3,504/3,521 summing 5,146) and `CONSENT = True` wrote `clip_index_v1.csv` **1,495,701 B `53c84499…cdda596`** (13,929 rows) + record 2,406 B `63b20fb5…58437f`. See §2e.
4. **Cell 6 — DONE 2026-11-03** (`6-v1`, 3/3): 416/416 frames identical, seeking == sequential, 594.7 GB free. `CONSENT = True` wrote `reports\decoder_check_v1_record.md` 2,345 B `11feba5b…` + read-back. See §2f.1 for the measured tables and the two disclosed limits (8-video sample, 2 long videos timing-only).
5. **Cell 7 — CLOSED 2026-11-03.** `7-v2`, `7-v3`, `7-v4` all 8/8; the wrong gate was replaced by a two-route `(C2)` diagnosis and the one static clip (`Shooting047` @256, frames 256–271) was proved a **static source**, 0 extractor collapses. `7-v4`'s cache-state verdict fired: **+0.1 % → already warm** (consent run: 23.81 vs 23.75 = −0.3 %, warm again), so the citable pair is **≈23.8 clips/s warm / 13.87 clips/s cold (`7-v1`)**. **`CONSENT = True` wrote `reports\p0_smoke_v1_record.md` 7,995 B `b222a7df…ecad32`; read-back 3/3 True, `clips_P0_smoke\ exists: False`.** See §2g.1–§2g.4.
6. **Cell 8 — CLOSED 2026-11-03.** `CONSENT = True` printed `VERDICT: P2 CACHE BUILT AND VERIFIED`: **21 shards / 5,146 clips / 12,393,876,096 B = 11.5427 GiB**, build wall **287.2 s (17.9 clips/s)**, 12/12 re-decode, 15 stored-static, 0 short, manifest 827,869 B, `state.json` `complete = True`, record 2,209 B `bf947f45…`; 112 probes / 6 mid-video / 0 DIFFERENT. **Historical note (superseded):** `pp_cell08_p2_cache.py` 29,929 B `a457faf4…` (`8-v1`): gate **11/11**, **21 shards**, **11.54 GiB**, shard 0 built in 12.7 s → **20.2 clips/s** with hashing+save. Two defects found by the lab and fixed the same day (§2h.1): a 616 MB temp-folder leak (open mmap handle) and a long-video probe that only ever compared frame 0. The separate grid16 build was subsequently completed by preprocessing Cell 12 and verified by training Cell 13; it is no longer pending.
7. **Cell 9 — CLOSED 2026-11-03.** Three lab runs; lock written; batch 4 / bf16 / no checkpointing; gate 12/12; batch-16 rows labelled PAGED. See §2i.1.
8. **UCF Swin training — IN PROGRESS.** Fold 1 completed (early stop at epoch 12, best val macro-F1 0.2843); fold 1 audit passed. Fold 2 T4-v2 completed (early stop at epoch 12, best val macro-F1 .33895589) after preserving an interrupted T4-v1 attempt. **Four validation audits/T10 complete**; user wants improved honest performance and chose validation-only ablations before test. Assistant discovered its training cells used `eval_P2` instead of D2 `grid16`. T11 source audit and T12 full grid16 cache build passed on lab; no model training/scoring. Printed min-cap label defect is display-only; the actual condition was min(16,n_full), independently checked by T13. The newly supplied as-run source retains the old label; no corrected Cell 12 workspace mirror is currently present and no rebuild is needed. T13-v2 lab audit passed 25/25. It recomputed all 35 shard hashes and verified dimensions/dtypes/state bytes; manifest/index alignment 8,783/8,783; train-val disjointness and class balance across folds; <8 train candidates in 99/98/91/91 videos per fold. No source video decode, inference, or test scoring. T13-v1 path mistake is closed. User delegated the under-8 behavior to the assistant for best expected training balance. Chosen policy: exactly 8 seeded draws/video/epoch; no replacement for n>=8, replacement for n<8. T14-v1 user-reported output passed 20/20 and is closed as a metadata-only audit. T15-v1 initially refused at the 8.0 GiB VRAM gate; T15a identified stale kernel allocations/cache and T15b released them without lowering the gate. T15 then completed (best epoch 5, val macro-F1 0.220418, 15/56). T16-v1 subsequently returned a FAILED verdict, but only the terminal SystemExit was supplied. T16a-v1 ran as Cell 17 and confirmed the failed gate was raw config equality only; T16b-v1 then passed 43/43 as Cell 18; user chose option c: D2 folds 2–4 first, then pre-declared validation-only fold-1 ablations; all four D2 folds are accepted after T22-v1 passed 43/43, and T23-v1 four-fold D2 summary passed 62/62 as Cell 25. ABL-F1-v1 was locked by user delegation; A1 is audited NOT promotable. T26-v1 A2 completed and T27-v1 audit PASSED 46/46, so A2 is audit-accepted and PROMOTABLE (macro-F1 0.246609, 15/56). T28-v1 lab diagnostic confirmed the actual torchvision feature map; A3-P2-v1 was subsequently approved; T29-v1 A3 completed on Cell 31 and T30-v1 audit PASSED 57/57 on Cell 32, so A3 is audit-accepted and PROMOTABLE (macro-F1 0.255169, 16/56) and currently leads the ladder; T31-v1 A4 is delivered for Cell 33. User requests broader honest performance campaign after locked ladder. Because the executed T2 source was unavailable, do not claim a controlled one-factor comparison. Test remains sealed.
9. **Pre-defence hierarchical fallback:** after P0, execute PREDEF-HIER-v1 one audited cell at a time: R0 read-only routing baseline; if needed, acquire UCF training normals and eligible ShanghaiTech abnormal train-only videos, pass leakage/provenance gates, extract frozen features, fit B0/B1 binary heads, calibrate reject routing, and report UCF validation counts. No separate ShanghaiTech benchmark, no new ShanghaiTech evaluation split, and no single 15-class accuracy claim.
10. **Fusion**: risk-label annotation protocol, source-level splits, honest out-of-fold features, ordinal fusion + the ablation ladder.
11. **CCTV adaptation** only when the user asks (Phase 5).
12. **Inform the supervisor** about the multi-task + enhanced-MLP scope change.

---

## 15. Continuation prompt for a new chat

> Continue the thesis from this authoritative `THESIS_MASTER_CONTEXT_V3.md`. Updated **2026-11-04**; four exploratory folds and audits complete, grid16 cache verified, T14 metadata sampler audit passed, T15-v1 fold-1 D2 training complete on the user-reported lab output, and T16-v1 run audit returned a FAILED verdict; T16a-v1 lab output confirmed an audit-only tuple/list config comparison defect (32/33 PASS; JSON-normalized config equality PASS). T16b-v1 corrected full GPU validation audit PASSED 43/43 on lab; fold-1 D2 run accepted. Do not rerun Cell 12 or T14 just to continue.
> **Language:** Bangla/English mix in chat; English in thesis files. **One notebook cell / one command per message**; wait for my actual lab output. Never "Run All" or batch future cells. Update this file and `HANDOFF_NEW_CHAT.md` in the same turn for every new finding/correction/decision.
>
> **Filesystem rule:** lab PC and assistant workspace are separate. Never assume sync; every lab fact must come from user-pasted output. Do not claim a test/verification that has not actually run. A failed gate is a finding; diagnose, do not hand-fix the data/gate to force a pass. Give complete one-piece patches, not hunt-and-edit instructions. For long code, hand over a file. Notebook-scoped numbering; every cell has a printed build stamp. Reload notebooks after external patching; close/reload stale tabs.
>
> **Environment:** lab root `D:\mou-129\thesis_project\behavior_recognition\`, venv `.venv\Scripts\python.exe`, torch 2.14.1+cu126, torchvision 0.29.1+cu126, RTX 4080 15.99 GiB. Reuse existing environment; no reinstall. Never re-run audit notebook Cell 8.
>
> **Completed:** preprocessing notebook `02_preprocessing_spec.ipynb` Cells 1–9 CLOSED. Cell 8 P2 cache verified (21 shards, 5,146 clips). Cell 9 lock CLOSED: batch 4/bf16, no checkpointing, AdamW, grad accumulation 1 (`training_budget_v1.json` 1,923 B `a8c90cf5…`; record `batch_probe_v1_record.md` 3,794 B `636125d4…`). Batch 16 was Windows WDDM PAGING, not OOM. bf16 was speed (+32% throughput), not memory optimization.
>
> **Training protocol fixed:** Kinetics-400 `KINETICS400_V1`; head LR 1e-3, backbone LR 1e-4, weight decay 0.05; AdamW; batch 4 bf16 from lock; uniform video then uniform clip sampling; cosine with 3 warm-up epochs; max 50 epochs; validate each epoch; best video-level validation macro-F1; patience 10. Test is forbidden for selection. Fold 1 finished at epoch 12 by early stopping; best checkpoint epoch 2, val macro-F1 0.2843 / accuracy 0.2857 (16/56), test untouched. T3 validation audit recomputed exact agreement, support 4 videos/class. Weak/unstable single-fold validation; no final performance claim.
>
> Four-fold training/validation audits complete. T10 selected-validation mean macro-F1 .2732 ± .0548, accuracy .2768 ± .0372 (weak, selection-biased; no test). User wants better honest performance. **Critical assistant error:** completed training used `eval_P2`, not frozen D2 `grid16` + seeded 8/video/epoch. Preserve those runs as exploratory; do not open test. T12-v1 `clips_grid16_v1` build completed: 35 shards / 8,783 clips / 19.70 GiB; `state.complete=True`, 12/12 re-decodes byte-identical. T13-v2 passed 25/25. All shard files and manifest/index alignment verified. T13-v2 passed 25/25; user delegates under-8 behavior to assistant. Use 8 seeded draws/video/epoch, without replacement for n>=8 and with replacement for n<8 (fixed per-video exposure; not a guaranteed performance improvement). T14-v1 output supplied by the user reports 20/20 PASS (3,808 draws/fold/epoch; short pools 99/98/91/91). **T15-v1 then completed the first D2-compliant fold-1 training run: best epoch 5, val macro-F1 0.220418, accuracy 15/56, early stop at 15 epochs — BELOW the exploratory 0.2843 baseline, so the D2 fix did not improve validation.** T15-v1 ran to completion after T15a diagnosed and T15b released stale kernel VRAM (free 7.441 → 14.559 GiB). T16-v1 (`thesis_context/train_cell16_d2_run_audit.py`) was run as Cell 16 and returned `VERDICT: T15 RUN AUDIT FAILED`; only the terminal message was supplied. T16b-v1 (`thesis_context/train_cell16b_d2_run_audit_corrected.py`) then ran as Cell 18 and PASSED 43/43: JSON-normalized config equality, strict checkpoint reload, and GPU recomputation of fixed validation metrics all reproduced. Do not rerun training or alter scientific gates. User then chose option c: D2 folds 2–4 first, then pre-declared validation-only fold-1 ablations. T17-v1 fold-2 D2 training then completed on Cell 19 (best epoch 2, macro-F1 0.354167, 20/56); T18-v1 read-only fold-2 audit passed 43/43 as Cell 20, so fold-2 is accepted. T19-v1 fold-3 D2 training then completed on Cell 21 (best epoch 16, macro-F1 0.343032, 19/56); T20-v1 read-only fold-3 audit passed 43/43 as Cell 22, so fold-3 is accepted. T21-v1 fold-4 D2 training then completed on Cell 23 (best epoch 3, macro-F1 0.246887, 14/56); T22-v1 read-only fold-4 audit passed 43/43 as Cell 24, so all four D2 folds are accepted. T23-v1 read-only four-fold D2 summary passed 62/62 as Cell 25. ABL-F1-v1 was locked by user delegation; A1 is audited NOT promotable. T26-v1 A2 completed and T27-v1 audit PASSED 46/46, so A2 is audit-accepted and PROMOTABLE (macro-F1 0.246609, 15/56). T28-v1 lab diagnostic confirmed the actual torchvision feature map; A3-P2-v1 was subsequently approved; T29-v1 A3 completed on Cell 31 and T30-v1 audit PASSED 57/57 on Cell 32, so A3 is audit-accepted and PROMOTABLE (macro-F1 0.255169, 16/56) and currently leads the ladder; T31-v1 A4 is delivered for Cell 33. User requests broader honest performance campaign after locked ladder. Test stays sealed. The executed T2 source was unavailable, so exact one-factor equivalence is unverified. Official test remains sealed.
>
> **Never violate:** official test untouched until final scoring once; no test metric for selection; only 2 confirmed leakage groups and 2,314 unreviewed pHash candidates—never claim full source-disjointness. No bare MLP, no single-head UCF+ShanghaiTech merge, no CCTV fine-tuning unless asked; no production/webcam/random-CCTV claims; no improvement claims before ablations. Scope changes (multi-task + abnormal-only ShanghaiTech auxiliary data + enhanced MLP) still owed to supervisor Shaila Rahman.


## 2026-11-05 — A2 recipe lock and ShanghaiTech archive status

The user explicitly adopted A2 as the thesis recipe before any official-test scoring. The one-page record is `A2_recipe_lock_CONF-F234-v1.md` (SHA-256 `55156c4d33e085eb919a1ac87855d29e85ced418ab6f74f15cc1b7111d6fc0bd`). A2 met the pre-declared CONF-F234-v1 validation rule (mean Δ +0.039746, 2/3 wins); preserve its four caveats as recorded. This choice is validation-only; it is not a test/generalisation estimate. The official test remains sealed and unscored. Next: author/review the single final test-scoring cell, run once, then perform an independent audit; do not retune from test results.

ShanghaiTech `.aa`–`.ag` parts were joined, CRC-checked, and extracted on the lab machine per user-pasted output: archive 6,992,962,418 bytes, SHA-256 `c13a827043b259ccf8493c9d9130486872992153a9d714fe229e523cd4c94116`; gzip CRC/EOF PASS (23,801,579,520 uncompressed bytes); 41,448 checked tar members; extraction PASS; provenance file `external_archive_pins.json` written. This is user-reported lab output, not independently re-executed here. No inference on ShanghaiTech has yet run.


## 2026-11-05 — final checkpoint pinned before official test (test remains sealed)

The user approved `runs/fold1_abl_v1_a2_backbone_lr3e5/best.pt` for the one official test scoring. Lab-pasted PowerShell reported 349,315,387 bytes and SHA-256 `95e3cf674571926b2fdef513c681527f9bc6a130b0f0c935f1593e79babf49b2`. Pin artefact: `A2_official_test_checkpoint_pin_CONF-F234-v1.md` (SHA-256 `1c19442c16cb27863282a64c7aa28c79a2f10b1f943dca2525d9e1045e8432f6`). This is user-reported lab evidence, not an independent workspace re-read. Fold-1 best epoch was validation-selected; do not claim the model was selected without a performance criterion. Official test remains unscored. Before authoring/executing the one-time scorer, the official test membership/labels, input sampling, aggregation and audit gates still need to be explicitly pinned.


## 2026-11-05 — official test inputs still unresolved; batched read-only audit prepared

User-pasted `data\ucf_crime\raw` listing shows only `Anomaly-Videos-Part-1` through `Part-4` and `Normal_Videos_event`, with no top-level official `Testing_*` directory. Prepared `pretest_inventory_audit.ps1` (SHA-256 `e501c607762b40fc04ababf710115fb01fdc9b0c31ae3f71f953bbd37ca31f67`) for a single read-only inventory of checkpoint/recipe pins, raw video folder counts and candidate split/label/manifest/archive filenames. It does not open videos or run inference. The official test source/labels remain unlocated; the single final scorer must wait for this inventory and a pinned sampling/aggregation contract.


## 2026-11-05 — action-recognition official test inventory identified

User-pasted pre-test inventory lists `metadata/Action_Regnition_splits/test_001.txt` through `test_004.txt`, and separately `Anomaly_Detection_splits/Anomaly_Test.txt` plus `downloads/Testing_Normal_Videos.zip`. These are different tasks. The 14-class Swin action-recognition model must be evaluated on the fold-1 action-recognition partition `test_001.txt` corresponding to its fold-1 training checkpoint, not the separate anomaly-detection test list/archive. Expected target: 168 videos, 12/class, and only eval_P2 rows marked `role_f1=test`; the final scorer must confirm exact split/cache membership and refuse before pixel reads if any gate fails. The user-pasted folder counts show 950 anomaly source videos plus 50 `Normal_Videos_event`; no inference or test scoring has occurred. Membership expectation is from the existing master split audit; the actual lab split file contents were not opened by the inventory command.


## 2026-11-05 — CONF-F1-TEST-v1 registered; scoring/audit authored but not executed

The user approved fold-1 action-recognition `test_001.txt` for the pinned fold-1 A2 checkpoint. Expected 168 videos / 12 per class, to be matched exactly against frozen index and eval_P2 rows marked `role_f1=test`. The separate anomaly-detection test list/archive is explicitly excluded. Protocol SHA-256 `4011508eedf3a7bf7c3eb70bddc9324e464cc7dbb19ca24131c14ad5ba65fb82`; scoring script SHA-256 `f10701deaa8f8b47be3d1884d3de04ee564bcf0ed55d338d96a76b30f835c9ee`; audit script SHA-256 `7e44d1cbbd76c7714c1c1e253d3d8c2111d4810b7b48dbb19db6b133afd8874a`. Policy: fixed eval_P2 clips, each once, clip-softmax mean per video, argmax, no ensemble/TTA/retuning. Local py_compile, AST, and metric smoke tests passed; no real data/GPU was accessible here, and no official test inference has run. Both lab scripts must be copied and hash-verified before execution; scorer is write-once and auditor re-forwards only for reproduction.


## CODE REVISION — 2026-11-05 (supersedes previous scorer/audit hashes)

A final synthetic test exposed and fixed duplicate-per-video handling in index rows: the eval_P2 index has multiple clip rows per video, which must be class-consistent rather than rejected as duplicate videos. Revised hashes: protocol `4011508eedf3a7bf7c3eb70bddc9324e464cc7dbb19ca24131c14ad5ba65fb82`, scorer `4b0033a16f36e6595d60e6efde1f60d855e0adc34a170567858547149dd75202`, audit `6c2ef1e517f29e51ece8af48d1b1e58b1f910e1a77ea816c7e83484146f4cda2`. Both scripts now pass `py_compile`, AST parse, synthetic 168-video/336-clip membership checks (12/class, two clips/video), and separate metric smoke tests. Previous script hashes in the preceding addendum are superseded. **No official test pixels were opened, no real lab data was checked in this workspace, and the test remains unscored.**


## FINAL FILE-HASH OVERRIDE — 2026-11-05

Use these exact final artifacts; they supersede every earlier code-hash listing above. Protocol `4011508eedf3a7bf7c3eb70bddc9324e464cc7dbb19ca24131c14ad5ba65fb82`; one-time scorer `4b0033a16f36e6595d60e6efde1f60d855e0adc34a170567858547149dd75202`; independent re-forward audit `3313413776d13e9297adaa35900098cf816148fb0f7764df6088916f1af32500`. Final static checks: Python compilation, AST parsing, metric smoke tests, and synthetic split/index/cache membership tests passed. No real lab test data or GPU was accessed here.


## FINAL HASHES (last code edit) — 2026-11-05

The scorer was revised to strict-load and validate the checkpoint before creating the write-once scoring marker or reading test pixels. Final hashes now are: protocol `4011508eedf3a7bf7c3eb70bddc9324e464cc7dbb19ca24131c14ad5ba65fb82`, scorer `74afc959f8e93122dd8635a672e3213a8f083738a86bb5a0b6fd36296d8c92eb`, audit `3313413776d13e9297adaa35900098cf816148fb0f7764df6088916f1af32500`. These supersede earlier hash overrides. `py_compile` passed after this change.


## UPDATE — 2026-11-05 (notebook runbook created at user request)

- User asked to run the final code cell-by-cell in one notebook. Created `CONF_F1_TEST_runbook.ipynb` (42247 B; SHA-256 `e4a3bff9a206d3bdb4caf8f6705f6ffe639e5f2e3e5cf4b0f92728b73e011e2c`), 12 cells. It embeds the current CONF-F1-TEST-v1 scorer/auditor; a read-only pin preflight runs first; score and audit have separate explicit consent booleans defaulting to `False`, so Run All cannot consume the test accidentally. Notebook JSON and every code cell compile; no real lab/test execution was done.
- Existing separate scripts remain the sources: protocol SHA `4011508eedf3a7bf7c3eb70bddc9324e464cc7dbb19ca24131c14ad5ba65fb82`, scorer SHA `74afc959f8e93122dd8635a672e3213a8f083738a86bb5a0b6fd36296d8c92eb`, audit SHA `3313413776d13e9297adaa35900098cf816148fb0f7764df6088916f1af32500`. The notebook embeds the source with execution guards.


## NOTEBOOK REVISION — protocol auto-provisioned — 2026-11-05

The first lab notebook preflight stopped at the missing `reports/CONF-F1-TEST-v1_protocol.md`; it failed before opening test-list contents, pixels, or inference. Revised the notebook to create that exact protocol file from its embedded text if absent (no overwrite; SHA verified), then continue the pin preflight. Updated notebook SHA-256 `a6430f52e23952b696178b6a9973c3555d4d02af0c16766f0fbe4aebef3ca146`; 12-cell JSON/code compilation check passes. No test scoring occurred.


## UPDATE — 2026-11-05 (notebook Cell 2 preflight PASS)

User-pasted notebook preflight output confirms protocol SHA, recipe-lock SHA, A2 checkpoint SHA and size, fold-1 `test_001.txt` presence/size, and unused score-output path. The output explicitly reports no test contents/pixels opened and no inference/scoring. Next notebook cell is score-function definitions only; scoring remains gated and unrun.


## NOTEBOOK CELL STATE — 2026-11-05 (user requested step-by-step cells)

Progress ledger: `CONF_F1_TEST_cell_progress.md` (SHA-256 `bfba594033763e0720e35f03e406f01389788fdaef5e185bfe7d548aa05b6645`). Cell 1 protocol writer: user-reported PASS with pinned protocol SHA. Cell 2 read-only preflight: user-reported PASS for protocol, recipe lock, checkpoint SHA/bytes, test_001 file presence/size, and unused output directory; no test content/pixels/inference/scoring. Cell 3 scorer helper definitions and Cell 4 one-time scorer main definition have been sent; execution confirmation is pending. Next assistant action after confirmation is a separate explicit score-consent cell; no scoring function is invoked by Cells 3–4.

Cell source files (workspace): cell 1 `ff8d7e6a9d271aa01f4dc0c798fb90064e79cbf00eb7c0c46895fbcee64d6c02`, cell 2 `561e4e39516dda5d00b17a2c9e5b517e0af76e9e8224a983e428889ba0555bb8`, cell 3 `a9d22e6cd3e273ad70a275af401a02919d6a3fd2395117ca57740383de59f5ad`, cell 4 `660f861375ca802ebbe4bbe6e8130b29fcc446d15faf0e589a76ea9470138109`. The official test is still unscored.


## CELL 5 DELIVERED — one-time score invocation, 2026-11-05

`CONF_F1_TEST_cell05_run_score.py` (SHA-256 `839d5e803d9a666c399ff60ce3af607308639a21c898c0f1de3151c801b6581e`) was sent as the next notebook cell. It requires `main()` to exist (Cells 3–4 loaded) and then invokes it once with explicit consent. This is the first cell that will access test pixels; it has **not** been reported as run. Official test remains unscored.


## USER STATUS — 2026-11-05 (Cells 3–4)

User reports Cells 3 and 4 produced no output. This is expected: they import/define helpers and `main()` without invoking it. Assuming no exception was raised, the definitions are loaded. Cell 5 remains the sole score trigger and has not yet been reported as executed; official test remains unscored.


## OFFICIAL TEST SCORE — 2026-11-05 (user-reported; audit pending)

The user ran the one-time CONF-F1-TEST-v1 scorer; it returned `TEST SCORE COMPLETE`. Target is fold-1 action-recognition `test_001.txt`, 168 videos / 12 per class; split SHA-256 `2aff6635077cf16dd012b1cfccd3aa0e96be05d0fb8a139f8eb6e290e2104d76`. Eval_P2 manifest SHA-256 `4f4d402cc09ce3e78e58e840c368060e2c9021c07e6cd84be514d7e25a1bae75`; 1,251 clips across 17 shards. Pinned checkpoint/hash, strict load, and preflight gates passed on RTX 4080. User-reported metrics: accuracy **0.202381 (34/168)**, macro-F1 **0.193714**, macro precision **0.228119**, macro recall **0.202381**. Verbatim console output saved in workspace `CONF_F1_test_user_reported_output.txt` (SHA-256 `{sha}`). This is user-pasted lab evidence; audit has not yet run. Do not rerun, retune, or use the result to alter the recipe. Next: independent test audit/re-forward only.


## CELL 6 DELIVERED — independent audit helper definitions, 2026-11-05

`CONF_F1_TEST_cell06_audit_helpers.py` is stored in the workspace and py_compile passed. It only imports libraries and defines audit helpers; no test files or cache pixels are read until the later audit `main()` is invoked. Audit phase follows the completed one-time score; it will re-forward clips for reproduction, not selection.


## AUDIT CODE CONSOLIDATED — 2026-11-05

At the user's request for all audit code at once, a standalone single-cell audit file is stored as `CONF_F1_TEST_cell06_full_independent_audit.py` (SHA-256 `6ffdc8958f536aaeb4f65c6bb8969a92880af198d764d859f68b4b71e26dbefc`; syntax compile passed). It redefines its own helpers, verifies the completed one-time score and pinned inputs, independently recomputes metrics, re-forwards all 1,251 fixed eval_P2 test clips to compare saved per-clip probabilities, and writes only `audit_report.json`. It does not select/tune a model. This combined cell supersedes the prior proposed separate audit helper/main/consent cells. Not yet run; wait for user report.


## FINAL WORKFLOW COMPLETE — 2026-11-05

The user reported independent audit PASS for the one-time official score: 168 videos / 1,251 clips; arithmetic and full cached-clip re-forward reproduce; max probability difference 0. Score: accuracy 0.202381 (34/168), macro-F1 0.193714, macro precision 0.228119, macro recall 0.202381. Lab audit artifact: `reports/official_test_a2_fold1_v1/audit_report.json`. Local summary: `CONF_F1_TEST_final_report.md`. Verbatim outputs saved as `CONF_F1_test_user_reported_output.txt` and `CONF_F1_test_audit_user_reported_output.txt`. Status is complete. Do not rescore, retune, or alter the model based on this test result. Restrict conclusions to the pinned fold-1 A2 checkpoint and this 14-class test partition; no generalisation/improvement claim from this single test result.


## POST-SCORE PROPOSAL — D2 checkpoint comparison not authorized (2026-11-05)

User pasted a draft recommending scoring `runs/fold1_d2_v1/best.pt` on the same 168-video fold-1 held-out split after seeing A2 results. This has **not** been run or approved. The locked CONF-F1-TEST-v1 target was the single pinned A2 checkpoint; under the current scope, do not supply/run D2 test-scoring code. Such a comparison now would be post-hoc and cannot be described as confirmatory or as out-of-sample corroboration. If reopened, it must be explicitly labeled exploratory and scope-revised; test-based model selection remains prohibited. Review caution: fold-1 validation checkpoint selection makes a simple validation-vs-test z comparison unsuitable for claiming equivalence/no collapse; chance-baseline z only tests a specified uniform-random null; avoid unsupported literature comparisons and source-leakage-free claims (unreviewed pHash candidates remain).


## USER REVISED THE BROADER THESIS SCOPE — ShanghaiTech auxiliary multi-task campaign (2026-11-05)

After the one-time A2 test score and independent audit were complete, the user selected the option to revive the original auxiliary multi-task training plan. Proposed architecture: shared Video Swin; Head A = UCF-Crime 14-class action recognition; Head B = binary normal/abnormal detection. ShanghaiTech may contribute only eligible abnormal-containing training videos as binary-positive bags; UCF supplies normal/anomaly examples as specified by the final lock. ShanghaiTech has no Head-A recognition target; no fifteenth recognition class or single-head merge. This revises the prior “no ShanghaiTech training in this plan” boundary for a **new, separate campaign**, but is not authorization to jump straight into GPU training. No training, inference, or manifest changes have begun. Next: draft and review a new protocol, inventory/verify ShanghaiTech source split, licensing/provenance, label eligibility and UCF/ShanghaiTech leakage; produce an additive train-only manifest; lock architecture/loss/sampling, validation-only selection and success criteria. Keep the already-consumed `test_001` out of all future selection and comparisons; do not rescore it or use its result to tune. Any new final evaluation requires a separate untouched test set and predeclared protocol.


## CAMPAIGN CHOICE CLARIFIED — 2026-11-05

User confirmed supervisor approval for reviving ShanghaiTech auxiliary multi-task training and selected UCF 14-class action recognition as the primary objective. Draft created: `SHANGHAITECH_AUX_MULTITASK_protocol_draft_v1.md` (SHA-256 `2939f8f83ab1d90bf741e82e704a95645513c98ec740b81c1e4590eaecd0dda5`). It is explicitly DRAFT/no training authorization. Proposed shared Video Swin with UCF 14-way Head A and binary normal/abnormal Head B; ShanghaiTech only eligible abnormal-positive training examples; no Head-A labels for ShanghaiTech. Next safe step is read-only inventory/eligibility/leakage audit and protocol freeze. Keep consumed `test_001` out of all future decisions; no training has started.


## METHOD / NAMING REQUIREMENTS AND FIRST SHANGHAITECH AUDIT DELIVERED — 2026-11-05

User requires serially named notebooks matching the existing module and weapon-detection style, no renames, and wants the easiest/fastest safe path with UCF 14-class performance as the primary goal. Design review: `behavior_multitask_design_review_v1.md` (SHA-256 `4ee9b6f3df01aabf7e9f50ca000827fd4cf6d30ca88add468d19dd44616ec7caf`). First notebook candidate: `04_shanghaitech_eligibility.ipynb` (2 cells; SHA-256 `ea4a03b36a87c2db53bade689dcec6384f56704396980bb65d9cec0d6c69009e`), with a single read-only inventory code cell `SH_AUX_INV_cell01_readonly.py` (SHA-256 `de7a3f73d1b9374fe9f50ca000827fd30462a5f8f1ea8ff8045b02da5eca33b7`). It follows `from common import *`, prints notebook serials and ShanghaiTech extracted file metadata only; no video contents/frames/pixels, no GPU, no writes. Workspace notebook JSON and code compile checked. These are workspace artifacts, **not yet copied/run on the lab**. Do not assume serial 04 is free; the cell reports existing notebook names/conflicts after it is copied. Next user step is copy/open candidate as the next unused serial in lab and run only its inventory cell; then paste output.

Method note: existing Video Swin baseline already uses Kinetics-pretrained weights and a 14-way head plus locked training/evaluation pipeline. New candidates should target weak video-level label noise (video-level MIL/temporal pooling if current trainer supervises every clip with the video label), controlled multi-task arms, temporal coverage, consistent train-only video augmentation, and one class-balance intervention at a time. ShanghaiTech split audit is a hard gate: original anomaly training protocol is normal-only, while a distinct weakly supervised split may provide labelled abnormal training videos; verify exact membership before use. Never train on held-out ShanghaiTech members while claiming an independent benchmark. `test_001` remains closed for all new decisions.


## SH-AUX-INV-01 LAB RESULT — 2026-11-05

User reports the first read-only inventory PASS. Lab notebook list confirms `00_env_check.ipynb`, `01_dataset_audit.ipynb`, `02_preprocessing_spec.ipynb`, `03_train_fold1.ipynb`, and the newly created `04_shanghaitech_eligibility.ipynb`; serial 04 has no conflict. Extracted ShanghaiTech root exists at `data/shanghaitech_v1/raw/extracted`: 114 directories, 41,335 files, 23,769,788,185 B; 330 AVI (2,498,514,352 B), 40,791 JPG, 214 NPY; zero split/label/metadata candidates by the cell's suffix/name search within extracted. No contents/pixels/video/GPU accessed; no writes. This does not establish split membership yet. Next delivered cell SH-AUX-INV-02 lists the complete directory tree and metadata/pin candidates across the whole ShanghaiTech folder, including raw/readme files, using path/stat metadata only. Wait for its output before interpreting eligibility or training.


## SH-AUX-INV-02 LAB RESULT — 2026-11-05

User-reported read-only audit found the extracted layout `shanghaitech/training/videos` plus `shanghaitech/testing/frames`, `test_frame_mask`, and `test_pixel_mask`; 330 AVI training videos, 40,791 test JPG frames, and 214 NPY test masks. Only two candidate provenance files were found across the ShanghaiTech root: `raw/readme.txt` (248 B) and `raw/external_archive_pins.json` (1,441 B). No metadata files were found within `extracted`. No images/video/NPY contents opened. This layout appears to be the standard normal-only training / held-out test-frames release; do not treat test masks/frames as training data. Cell SH-AUX-INV-03 is prepared to read only README/pin JSON and list split counts/names. No eligibility manifest or training has been created.


## SH-AUX-INV-03 LAB RESULT — standard split identified (2026-11-05)

User-reported output confirms the official archive tree: 330 `.avi` files in `shanghaitech/training/videos`; 107 testing frame-sequence directories; 107 `test_frame_mask/*.npy` and 107 `test_pixel_mask/*.npy`. `raw/readme.txt` is only extraction instructions; `external_archive_pins.json` matches the previously recorded archive (6,992,962,418 B, SHA-256 `c13a827043b259ccf8493c9d9130486872992153a9d714fe229e523cd4c94116`). No split metadata/weakly-supervised membership list was found in extracted archive. User selected fastest safe path: use only the 330 original training videos as normal examples for Head B; UCF training event classes supply abnormal positives and UCF `Normal_Videos_event` supplies normal examples. ShanghaiTech test frames/masks remain untouched; no ShanghaiTech test benchmark claim. This is supported by the standard one-class split description; the distinct weakly supervised split is out of scope for this fast path.

Cell SH-AUX-INV-04 is delivered: hashes only the 330 original ShanghaiTech training AVI bytes, checks archive pin/count, reports duplicate exact hashes and previews a train-only manifest in memory. It does not decode video, open JPG/NPY test data, use GPU, or write files. The run is pending.


## SH-AUX-INV-04 LAB RESULT — exact duplicate inside ShanghaiTech training candidates (2026-11-05)

User-reported read-only hash audit: archive pin passed; 330 original-training AVI files, 107 test sequence dirs and 107+107 test masks. SHA-256 over all 330 training AVIs found 329 unique contents; exactly one duplicate pair: `06_010.avi` and `06_011.avi`, SHA-256 `a5f7175924d6c50891e438eaeaf42c71da18513679c7419b3ddf1278d1e8972a`. No filesystem changes. Plan: preserve both source files; candidate train-only manifest will mark `06_010` as canonical and `06_011` excluded as an exact duplicate, preventing double-weighting. This is not an instruction to delete/rename data.

Next delivered SH-AUX-INV-05 checks exact byte overlap between the ShanghaiTech training candidates and only the 476 videos listed in UCF fold-1 `train_001.txt`. It reads no UCF test list/data; no decode, pixels, GPU, or writes. Syntax compile passed locally; lab result pending.


## SH-AUX-INV-05 PATH GATE STOPPED SAFELY — 2026-11-05

User-reported Cell SH-AUX-INV-05 raised `RuntimeError: UCF train_001 count/uniqueness gate failed; expected 476 unique videos.` This happened before any UCF raw video hashing; only the fold-1 train list was read; no test list/video data were opened, no writes/GPU. Do not change the expected count or rerun SH-AUX-INV-05 unchanged. Prepared SH-AUX-INV-05A, a read-only diagnostic of `train_001.txt` only (line/field/path/basename counts and a small sample) to determine whether the split file's actual format/count or the parser assumption caused the gate. Await the diagnostic output before editing any gate.


## SH-AUX-INV-05A DIAGNOSIS — wrong membership source identified (2026-11-05)

User-reported `train_001.txt` has 532 unique lines, 38/class. This is correct for the raw source split; it includes 56 fold-specific validation videos. The expected fold-1 model training pool is 476 = 532 source-train minus 56 validation, per the frozen split contract. SH-AUX-INV-05 used the wrong source list for the expected 476 count. The gate did its job and stopped before hashing any UCF raw video. Do not patch the expected count to 532 and do not rerun it unchanged. Prepared SH-AUX-INV-05B to inspect only `official_train`, fold-specific validation and source-train fields from the frozen split manifest while skipping all test-named fields; it will print counts/path samples only. After confirmation, use exactly the authoritative 476 `official_train` list for the cross-dataset byte-hash comparison.


## SH-AUX-INV-05B LAB RESULT — authoritative fold-1 train membership verified (2026-11-05)

User-reported output confirms the frozen manifest `folds.1.official_train` is 476 unique; `common_validation` is 56 unique; the raw source `train_001.txt` is 532 (476 + 56). `sensitivity_train` is separate (474, two exclusions) and must not replace `official_train` for this UCF-primary MTL plan without a separate protocol decision. The diagnostic skipped test-named fields and opened no media. SH-AUX-INV-05C is now the corrected exact-byte overlap check: it uses only the authoritative frozen `official_train` 476, plus the cached SHA rows for 330 ShanghaiTech training videos; it hashes no UCF test videos and performs no writes/GPU/decode. Await its output.


## SH-AUX-INV-05C LAB RESULT — exact UCF fold-1 train overlap check (2026-11-05)

User-reported corrected check passed: authoritative frozen `root.folds.1.official_train` 476; all 476 raw paths resolved; 476 unique hashes; exact byte-identical matches against 330 ShanghaiTech training videos = none. Runtime 79.8 s. No UCF test list or test video bytes opened, no pixels/GPU/writes. Limitation: exact-byte check only; not full near-duplicate/source-disjointness proof. Before using ShanghaiTech training examples in a model selected on fold-1 validation, SH-AUX-INV-05D checks exact overlap against the 56 fold-1 validation videos; no test data. Then create a write-once train-only manifest (329 unique SH files; retain/exclude duplicate pair in records without deleting source files).


## SH-AUX-INV-05D LAB RESULT — UCF fold-1 validation exact-overlap check (2026-11-05)

User-reported: all 56 frozen fold-1 validation videos resolved and hashed; 56 unique hashes; exact byte-identical overlap with 330 ShanghaiTech training candidates = none; runtime 8.8 s. No UCF test list/video bytes, no SH test data, no pixels/GPU/writes. Combined with SH-AUX-INV-05C, there are no exact-byte matches against fold-1 UCF official_train or validation. This is not a near-duplicate/source-disjointness proof and does not check UCF test. Next: write a new train-only manifest (330 source rows, 329 unique eligible normal samples; retain duplicate 06_011 as excluded metadata, do not delete source); then audit/lock the multi-task recipe before cache/training.


## NEXT ARTIFACT — write-once ShanghaiTech Head-B train manifest (2026-11-05)

Prepared SH-AUX-MANIFEST-01 to create one additive CSV at `data/shanghaitech_v1/manifests/shanghaitech_headB_train_v1.csv`. The manifest includes all 330 original training source rows, labels them Head-B normal / Head-A masked, marks 329 unique samples eligible, and records `06_011` excluded as exact duplicate of canonical `06_010`; no source media is deleted/renamed. It requires archive pin, 330 candidate rows, 329 unique hashes, zero exact overlap with UCF fold-1 official_train and validation; refuses existing output/temp and writes through a verified temp + exclusive rename. No training or cache build occurs. Source `SH_AUX_INV_cell06_write_train_manifest.py` compiled locally and is appended to the workspace notebook; lab execution is pending.


## SH-AUX-MANIFEST-01 LAB RESULT — train-only manifest created (2026-11-05)

User-reported write pass at `data/shanghaitech_v1/manifests/shanghaitech_headB_train_v1.csv`: 330 source rows; 329 eligible unique normal Head-B examples; `06_011` retained in the CSV as excluded exact duplicate of `06_010`; Head-A masks all 0; Head-B label normal (0); no test data included; UCF fold-1 train/validation exact SHA overlap 0; no source media changed. This is one new additive manifest only; no training/cache created. Next SH-AUX-INV-06 runs ffprobe on the 329 eligible training AVI files only to establish codec/resolution/fps/duration for preprocessing compatibility; no frame decoding or test data. Wait for its output.


## SH-AUX-INV-06 LAB RESULT — metadata audit PASS (2026-11-05)

User-reported result: ffprobe parsed all 329 eligible ShanghaiTech training AVIs; zero errors. All are 856x480; codec/FPS/pixel formats: 250 MPEG-1 / 24 fps / yuv420p and 79 H.264 / 25 fps / yuvj420p. Duration min/median/max = 8.000 / 32.042 / 166.760 s. No frame decode, test data, GPU, or writes. Implication: spatial size is uniform, but codecs/FPS and duration vary, so actual UCF decode/sampling implementation must be inspected before designing any preprocess/cache smoke test.

The next read-only cell, SH-AUX-INV-07, has been appended to `04_shanghaitech_eligibility.ipynb`; it inspects source excerpts from existing audit/preprocessing/training notebooks only (does not execute them or open media). Training and cache creation remain blocked pending protocol/data gates. Draft protocol v2 records current results and remaining gates.


## SH-AUX-INV-07 LAB RESULT — UCF pipeline source inspection (2026-11-05)

Cell inspected source text only. It confirms the existing UCF preprocessing spec includes a 16-frame clip, stride 8, target 224x224, Option-A anisotropic resize/full field of view, and a P2 cache route. The initial source display was truncated before showing the actual clip decode/cache implementation: the first six matches were notebook contract/spec-freeze cells, and the first six matches in the training notebook were trainer/audit cells. No cells were executed; no media/cache/model opened. Do NOT rerun those completed notebooks/cells or touch the frozen grid16 cache.

Next: SH-AUX-INV-08 appended to `04_shanghaitech_eligibility.ipynb`; it lists code-cell headers and selectively prints the strongest matching source cells in `02_preprocessing_spec.ipynb`, still source-only. Await output to identify the actual decoder, temporal sampling, resize/normalization, and output/cache behavior. Training/cache creation remains blocked.


## SH-AUX-INV-08 LAB RESULT — UCF preprocessing cell locator (2026-11-05)

Read-only source locator confirmed `02_preprocessing_spec.ipynb` has 16 code cells (`0..15`): Cell 5 (index 6) defines `clip_index_v1.csv` (`eval_P2` + `grid16`), Cell 6 (index 7) checks decoder seek/sequential equivalence, Cell 7 (indices 8–9, `7-v3`/`7-v4`) fixes `cv2.INTER_AREA` downscale to `224x224` (`uint8`), and Cell 8 (indices 11 & 13, `8-v1`) builds `clips_P2_v1` in 21 shards (`SHARD_SIZE=256`, `16x224x224x3` `uint8`, pinned index SHA `53c84499e9d870916fd16e3421038780e3601303eb7268e96d279b6ebcdda596` and spec SHA `e622591da2f27c0b2e30fb0518f786a4b8e1436902f81097fe55b0dd4af31f53`), while leaving `grid16` uncached there (`clips_grid16_v1` was built in `03_train_fold1.ipynb` `12-v1`). The 5,000-character preview of Cell 8 stopped at `def resolve_paths(videos):` before `decode_clip` and shard writing.

No notebook cells were executed; `CONSENT = True` lines in historical source text were only printed as strings, never run. No media, caches, manifests, or checkpoints were opened.

Next: `SH-AUX-INV-09` (`SH_AUX_INV_cell10_extract_decoder_index_and_trainer.py`) appended to `04_shanghaitech_eligibility.ipynb` to extract verbatim: (1) `02_preprocessing_spec.ipynb` cell 6 clip-index/lattice code, (2) `02_preprocessing_spec.ipynb` cell 13 `decode_clip` + shard-writer functions, (3) `03_train_fold1.ipynb` code-cell directory, (4) `12-v1` `clips_grid16_v1` builder equivalence vs `8-v1`, and (5) `T26-v1` A2 sampler/tensor-normalization/training loop. Training and cache creation remain blocked.


## SH-AUX-INV-09 LAB RESULT — Exact UCF decoder, clip-index, grid16, and A2 trainer contract (2026-11-05)

Read-only AST/source extraction across `02_preprocessing_spec.ipynb` (`5-v2`, `8-v1`) and `03_train_fold1.ipynb` (55 code cells `0..55`; `12-v1`, `T26-v1`, `T37-v1`) closed Gate 1:

- **Clip decode & cache format:** `cv2.VideoCapture`, **16 consecutive native frames** (`temporal step = 1` inside clip; `STRIDE = 8` between lattice starts `start_frame = 8 * k`), Option-A `cv2.resize(fr, (224, 224), interpolation=cv2.INTER_AREA)`, stored in 256-clip `.npy` shards as `(N, 16, 224, 224, 3)` `uint8` **OpenCV BGR** (`2,408,448` B/clip). Sequential `grab()`/`read()` is the reference fallback when random `CAP_PROP_POS_FRAMES` differs.
- **Batch input (`make_batch`):** `permute(0, 4, 1, 2, 3).flip(1)` (`BGR -> RGB`, `NCTHW`), `float32 / 255.0`, Kinetics RGB `mean=(0.485, 0.456, 0.406)`, `std=(0.229, 0.224, 0.225)`; no second resize/crop or spatial/color train augmentation.
- **Frozen UCF cache pins:** `clips_grid16_v1` (`12-v1`, 35 shards, 8,783 clips, `21,153,403,264` B, manifest SHA `788d9e1391c643c8ab150d430d3d27d566ceaf01e40a290da20407abab09c62b`); `clips_P2_v1` (`8-v1`, 21 shards, 5,146 clips, `12,393,876,096` B, manifest prefix `4f4d402c`).
- **Pinned A2 trainer (`T26-v1` / `T37-v1`):** `swin3d_t` (`KINETICS400_V1` SHA `7615ae035996b65eb38dad437ae533d2dfcd36f9f89d28c0f0fa7bfb8e6b3130`), 768-d pooled trunk, AdamW (`backbone_lr=3e-5`, `head_lr=1e-3`, `wd=0.05`), batch 4 `bf16` autocast, 3-epoch linear per-step warmup + cosine over 50 planned epochs, patience 10, D2 8 draws/video/epoch (`3,808` draws = `952` steps/epoch; seeds `42+epoch` and `42+100000+epoch`), unweighted clip CE, validation on fixed `eval_P2` mean clip softmax -> argmax -> video macro-F1.

No notebook cells were executed; no media, caches, manifests, or checkpoints opened; no GPU; no writes.

Next: `SH-AUX-INV-10` (`SH_AUX_INV_cell11_smoke_decode_shanghaitech_train.py`) appended to `04_shanghaitech_eligibility.ipynb` and protocol draft updated in `SHANGHAITECH_AUX_MULTITASK_protocol_draft_v3.md`. `SH-AUX-INV-10` pins `shanghaitech_headB_train_v1.csv` SHA-256, checks 329 eligible AVI headers, tests OpenCV random seek vs single-pass sequential `grab()+retrieve()` vs full frame-0 sequential `read()` on 12 stratified eligible training AVIs (`mpeg1video` 24 fps and `h264` 25 fps), reports candidate-pool sizing (Options L1/L2), and inventories `runs/` and free disk — strictly read-only, 0 test files, 0 UCF cache reads, 0 GPU, 0 writes.


## SH-AUX-INV-10 LAB RESULT — ShanghaiTech AVI smoke check PASS & 04_shanghaitech_eligibility CLOSED (2026-11-05)

Read-only smoke test on the lab PC completed in 47.9 s (`0` test files, `0` UCF cache reads, `0` GPU, `0` writes):

- **Pinned manifest:** `data/shanghaitech_v1/manifests/shanghaitech_headB_train_v1.csv`, `77,649` B, SHA-256 `bc4d5db90cc951efc5c296d158f464784221583a37601e442052a660ad98eb7e`.
- **329/329 headers:** all opened at `856x480`, `329/329` numeric `ffprobe` `nb_frames` and positive `cv2` `CAP_PROP_FRAME_COUNT`, matching exact full-read frame counts `12/12` on the stratified sample.
- **Critical decoder discovery:** random `CAP_PROP_POS_FRAMES` failed on **12/12 non-zero `mpeg1video` seeks** (`max|diff|` up to `223`), whereas **single-pass `grab() + retrieve()` + `cv2.INTER_AREA`** matched full frame-0 sequential `read()` **36/36 byte-identically (`max|diff| = 0`)** across both `h264` and `mpeg1video`, with `0` short and `0` static clips (`4.325 s` for 12 videos). Random seek is prohibited for ShanghaiTech; single-pass sequential `grab+retrieve` is locked.
- **Candidate lattice & disk:** Option L2 (`full-video stride-8 lattice`, cap 16) gives **`5,264` clips (`16 x 329`), `21` shards, `11.81 GiB`**, `0/329` short pools (vs Option L1 `1,942` clips, `262/329` short pools). Free disk on `D:` is `340.45 GiB / 931.50 GiB`; `23` existing `runs/` directories inventoried; UCF caches untouched.

`04_shanghaitech_eligibility.ipynb` is now **CLOSED**. Created `05_multitask_spec.ipynb` (SHA-256 `c216bbd423ba91d3b493459588a44ab719d32d5bb4daf8f83182a91e13c4aded`) with Cell 1 `MT-SPEC-01` (`MT_SPEC_cell01_contract_and_pins.py`, SHA-256 `a6701da87922969e9c5273029ddd14d418fa9a4ecb9fccb4b298ba6fbd5be97b`) and `SHANGHAITECH_AUX_MULTITASK_protocol_draft_v4.md` (`CAMP-SHT-MT-v1`). Next: user creates `05_multitask_spec.ipynb` on the lab PC and runs Cell 1 (`MT-SPEC-01`, read-only).


## MT-SPEC-01 LAB RESULT — 05_multitask_spec.ipynb Cell 1 PASS (18/18, read-only, 2026-11-05)

User created `05_multitask_spec.ipynb` on the lab PC and ran Cell 1 (`MT-SPEC-01`): `18/18 CHECKS PASSED | writes=0 | GPU=0 | test_files_opened=0`.
- Confirmed top-level notebooks: `00_env_check.ipynb`, `01_dataset_audit.ipynb`, `02_preprocessing_spec.ipynb`, `03_train_fold1.ipynb`, `04_shanghaitech_eligibility.ipynb`, `05_multitask_spec.ipynb`, `CONF_F1_TEST_runbook.ipynb` (no `05_*`..`08_*` conflicts).
- All upstream UCF, Kinetics-400 (`127,447,114` B), and ShanghaiTech (`shanghaitech_headB_train_v1.csv` `77,649` B, `bc4d5db90cc951ef...`) pins verified.
- All 4 audited Arm-A validation baselines verified on disk (`fold1_abl_v1_a2_backbone_lr3e5`: ep 6, macro-F1 `0.246609`, `349,315,387` B; `fold2_conf_v1_a2`: ep 12, `0.434640`, `349,316,347` B; `fold3_conf_v1_a2`: ep 3, `0.303571`, `349,316,347` B; `fold4_conf_v1_a2`: ep 2, `0.325113`, `349,316,347` B).
- All 12 new spec/cache/run paths confirmed absent; `340.45 GiB` free on `D:`.

Next: appended Cell 2 (`MT-SPEC-02`, `MT_SPEC_cell02_freeze_index_and_protocol.py`, SHA-256 `1057b16db3e3edfda9704991d9b3cde6ff937a39911c679826e97990125f1cb3`) to `05_multitask_spec.ipynb` (SHA-256 `27ffd0944774e8444e156758eb90702dfc68c4e42d017ae28bf5661a241e4300`). It builds and atomically freezes `shanghaitech_clip_index_v1.csv` (`5,264` Option-L2 rows), `multitask_protocol_v1_frozen.json`, and `reports/multitask_protocol_v1_freeze_record.md`.


## MT-SPEC-02 LAB RESULT — CAMP-SHT-MT-v1 Protocol & 5,264-Clip Index FROZEN (11/11 PASS, 2026-11-05)

Cell 2 (`MT-SPEC-02`) of `05_multitask_spec.ipynb` passed all `11/11` gates (`header_diffs=0` across all `329/329` eligible ShanghaiTech AVIs: 250 `mpeg1video` + 79 `h264`, all `856x480`), verified the stratified 952-draw ShanghaiTech epoch sampler across epochs `1/2/50`, and atomically froze & read-back verified:

- `data/shanghaitech_v1/manifests/shanghaitech_clip_index_v1.csv`: **`912,164` B**, SHA-256 **`ef5e4ee74e7a36b78ff1bb666fba5fb0eb4b0b818f204f880b82ade6d63840bc`** (`5,264` rows = `329 x 16`, `0` short pools).
- `data/shanghaitech_v1/manifests/multitask_protocol_v1_frozen.json`: **`8,033` B**, SHA-256 **`094d0f986b1987f2f88d34a53a547caa658afeb9b6d7b76bfb0e6c3e73e7b3dc`**.
- `reports/multitask_protocol_v1_freeze_record.md`: **`2,572` B**, SHA-256 **`47dc77a46e0ec563870e6a3d69dedf47812884265c059d01493573254e42c8a5`**.

Next: appended Cell 3 (`MT-SPEC-03`, `MT_SPEC_cell03_build_sht_grid16_cache.py`, SHA-256 `71f5ce983eb3ec1164222daefe9798cc1ee7d4d748cccdc39401e540a64a35c3`) to `05_multitask_spec.ipynb` (SHA-256 `767bede606d005593974017d276f4289a9807f36ae9806b9badb64a798e8a2e9`). It builds and verifies the isolated ShanghaiTech clip cache `data/shanghaitech_v1/clips_grid16_v1/` (`21` shards, `5,264` clips, `11.81 GiB`) via single-pass `grab()+retrieve()` + `cv2.INTER_AREA`, including a temp rehearsal gate and a 12-clip independent `full_read_ref` byte-identity verification.


## MT-SPEC-03 LAB RESULT — Isolated ShanghaiTech `clips_grid16_v1` Cache BUILT & VERIFIED (2026-11-05)

Cell 3 (`MT-SPEC-03`) of `05_multitask_spec.ipynb` completed cleanly in `412.5 s` (`0` UCF cache writes, `0` test opens, `0` GPU):

- **Temp rehearsal gate:** `REHEARSAL PASS` on `01_001` (`mpeg1video`) & `02_006` (`h264`) — `32/32` clips byte-identical vs full frame-0 sequential `read()`, temp cleanly deleted.
- **Isolated cache `data/shanghaitech_v1/clips_grid16_v1/`:** `21` shards (`shard_0000.npy`..`shard_0020.npy`), `5,264` clips (`329 x 16`), **`12,678,072,960` B (`11.8074 GiB`)**, **`0` short clips**, **`0` static clips**, **`12/12` independent full-read re-decode probes byte-identical**.
- **Pinned artifacts:**
  - `data/shanghaitech_v1/clips_grid16_v1/clips_grid16_v1_manifest.csv`: **`650,679` B**, SHA-256 **`36e548ac2e9e8a10d9d1c3083cda8478967492a49181a0baa47449cb53d17649`**
  - `data/shanghaitech_v1/clips_grid16_v1/state.json`: **`6,177` B**, SHA-256 **`72c5f733e9e8a93900dd8254da28b3b278e1edae990bbae39ceac1d627140eac`**
  - `reports/shanghaitech_grid16_v1_build_record.md`: **`995` B**, SHA-256 **`b4bca710e4317f6923bd30a5ce86157d1d7ab49b1414fd1568d3ee82e02d307c`**

Next: appended Cell 4 (`MT-SPEC-04`, `MT_SPEC_cell04_readonly_cache_and_dualhead_audit.py`, SHA-256 `eeba7476273f5fa6a5d855d13cbeed24231861fa0183355435df6e859bfb9688`) to `05_multitask_spec.ipynb` (SHA-256 `31d42b4b965cd342d5a73d13ccb5867b07f730fa0f063b556a6781b2f5e60213`). Strictly read-only final gate closing `05_multitask_spec.ipynb` before starting `06_multitask_train.ipynb` Cell 1 (`fold1_mt_v1_b_ucf_dualhead`).


## MT-SPEC-04 LAB RESULT — `05_multitask_spec.ipynb` CLOSED (20/20 PASS, 2026-11-05)

Cell 4 (`MT-SPEC-04`) passed all `20/20` read-only gates (`42.7 s`, `writes=0`, `GPU=0`, `test_rows_opened=0`), closing `05_multitask_spec.ipynb`:

- **Independent cache audit:** all `21` ShanghaiTech shards (`12,678,072,960` B), `21/21` sampled `clip_sha256` entries, and `5,264` manifest rows verified 1:1 against frozen `shanghaitech_clip_index_v1.csv`; UCF `clips_grid16_v1` (`8,783`) and `clips_P2_v1` (`5,146`) confirmed untouched.
- **`T26-v1` baseline helper & Fold-1 parity extracted:** `build_pools`, `sample_epoch`, `audit_epoch_draws`, `make_batch`, `lr_factor`, `video_metrics`, `load_pretrained_model` extracted verbatim; Fold-1 Arm-A epoch-1 `selection_sha256 = 04e741369d6b9bf7ba28904f19aca8afd741cae19a1fe1d6da4bf7e8416990ab`, `batch_order_sha256 = 7380f7f971573b774a5cb83ccde516513ae95e9e9b7ecd0c0afe921200ce113c`.
- **CPU `DualHeadSwin3D` empirical proofs on real cached UCF + SHT clips:**
  - `SEED=42` `backbone` (`27,850,470`) + `head_a` (`10,766`) init bit-identical to `SingleHeadA2` (`max|logit_diff| = 0.000e+00`; total params `27,862,005` with `head_b = 769`).
  - ShanghaiTech microbatch produces exact `0` gradient on `head_a`.
  - 2-microbatch (`4` UCF + `1` SHT) backward matches 5-clip mixed batch across all `27.86M` parameters (`loss_diff = 2.384e-07`, `max_grad_diff = 1.220e-06`).

Next: created `06_multitask_train.ipynb` (SHA-256 `d48fe73035d0f9f63f91541259acfe22c33843a071bbd89070096b616e17f0fe`) with Cell 1 (`MT-TRAIN-01`, `MT_TRAIN_cell01_preflight_and_vram_gate.py`, SHA-256 `50d54eb92910f6dcf84addc4994e12fed36d0bee0b3a74130b8286336d4957ac`) — read-only GPU concurrency check, 16-epoch Fold-1 `selection_sha256` replay, `T26-v1` loop inspection, and 1-step in-memory `bf16` VRAM smoke check before Cell 2 (`runs/fold1_mt_v1_b_ucf_dualhead`).


## MT-TRAIN-01 LAB RESULT & MT-TRAIN-02 DELIVERY — Fold-1 Arm B Trainer Ready (2026-11-05)

Cell 1 (`MT-TRAIN-01`) of `06_multitask_train.ipynb` verified (`2.4 s`, `writes=0`, `test_opened=0`):
- All `8` planned `CAMP-SHT-MT-v1` run directories absent; all frozen SHA-256 pins match.
- **16/16 exact Fold-1 `selection_sha256` replay** against `runs/fold1_abl_v1_a2_backbone_lr3e5/sampler_audit.csv` (`sha_obj` + full `T26-v1` `main()` loop extracted).
- **RTX 4080 `bf16` 1-step smoke check:** Arm B (`4` UCF clips) `peak_alloc = 5.185 GiB` (`peak_reserved = 7.025 GiB`); Arm C (`4` UCF + `1` SHT 2-microbatch) `peak_alloc = 5.189 GiB` (`peak_reserved = 7.037 GiB`, only `+4 MiB`).
- Note: Windows 11 WDDM `nvidia-smi --query-compute-apps` lists desktop GUI apps (`explorer.exe`, `Code.exe`, `chrome.exe`) with `[N/A]` memory (0 external Python/ML compute processes). Updated the concurrency check in both `MT-TRAIN-01` and `MT-TRAIN-02` to filter for ML compute processes (`python`/`conda`/`pytorch`) or numeric compute usage `>= 1024 MiB` plus `torch.cuda.mem_get_info() >= 11.0 GiB` free VRAM.

Next: appended Cell 2 (`MT-TRAIN-02`, `MT_TRAIN_cell02_fold1_arm_b_ucf_dualhead.py`, SHA-256 `8237bf39bcc4fc36afe01dd918202a34e1006d8a52d19f6a14ffc33ec584e10b`) to `06_multitask_train.ipynb` (SHA-256 `0c9825cb856bd074c2251e785f79db730a57314366821ec739b1dacfedf5c4b7`), training Fold-1 Arm B (`runs/fold1_mt_v1_b_ucf_dualhead`, UCF-only `DualHeadSwin3D` control, `L_A + 0.20 * L_B`, `0` ShanghaiTech clips, `0` test clips).


## MT-TRAIN-02 LAB RESULT — Fold-1 Arm B (`fold1_mt_v1_b_ucf_dualhead`) COMPLETE, Unaudited (2026-11-06)

Cell 2 (`MT-TRAIN-02`) of `06_multitask_train.ipynb` completed cleanly in `1,797.0 s` (`peak_alloc = 5.61 GiB`, `peak_reserved = 9.34 GiB`, `sht_clips_used = 0`, `test_clips_tensorized = 0`):

- **Epochs completed:** `12` (`early_stop = True`, `patience = 10`).
- **Best epoch (unaudited pending `MT-TRAIN-03`):** Epoch `2` — Fold-1 Head-A `val_video_macro_f1 = 0.295293` (`acc = 0.3036`, `17/56`, vs Arm A `0.246609` = `+0.048684`; Head-B diagnostic `val_head_b_video_roc_auc = 0.7885`). Validation-selected Fold-1 development figure only; not a test estimate.
- **Pinned checkpoint:** `runs/fold1_mt_v1_b_ucf_dualhead/best.pt` — **`349,330,283` B**, SHA-256 **`863648905581eeaadb1c8559aec1056b90e5958b7a3374cd0b927764e7bdb6ce`**.

Next: appended Cell 3 (`MT-TRAIN-03`, `MT_TRAIN_cell03_audit_fold1_arm_b.py`, SHA-256 `3b8de36c9950a8fe1560410e80ecbc77e006158f66fc0a4921abf7bbd5c21b42`) to `06_multitask_train.ipynb` (SHA-256 `b4962d4c1d7e39bce95be72c3d7d0dde634bd8f836af15d152d9dc9cc1ec41e1`) — strictly read-only independent checkpoint reload, 12-epoch Arm-A draw/order stream parity audit, and 415-clip / 56-video Fold-1 `eval_P2` re-scoring before launching Cell 4 (`runs/fold1_mt_v1_c_sht_headb`).


## MT-TRAIN-03 LAB RESULT — Fold-1 Arm B (`fold1_mt_v1_b_ucf_dualhead`) AUDITED CLEAN (15/15 PASS, 2026-11-06)

Cell 3 (`MT-TRAIN-03`) passed all `15/15` read-only audit gates (`9.5 s`, `writes=0`, `test_opened=0`):

- **Artifact & pin verification:** 9/9 files present (`0` `.tmp`), `best.pt` `349,330,283` B (`863648905581eeaadb1c8559aec1056b90e5958b7a3374cd0b927764e7bdb6ce`), `sht_clips=0`, `test_clips=0`.
- **12-epoch stream & schedule audit:** `max_lr_diff = 0.000e+00`, `is_best = [1, 1, 0..0]`, and **12/12 epochs (`45,696` UCF draws / `11,424` batches) byte-identical** to both replay and Arm A (`T26-v1`).
- **Independent `eval_P2` re-scoring (`56` videos, `415` clips):** `matches = 56/56`, `max|d_pA| = 0.000e+00`, `max|d_pB| = 0.000e+00`, audited Fold-1 Head-A `val_video_macro_f1 = 0.295293` (`17/56`, `acc = 0.303571`, `+0.048684` vs Arm A `0.246609` on Fold-1 validation; Head-B `ROC-AUC = 0.788462`). Notably, `Normal_Videos_event` rose `0.0000 -> 0.3333` (`+0.3333`), `Stealing` `+0.2121`, `Robbery` `+0.1714`, `Vandalism` `+0.1714`, `Burglary` `+0.2500`, while `Abuse` dropped `-0.4000` (Fold-1 validation descriptive evidence only; not a test claim).

Next: appended Cell 4 (`MT-TRAIN-04`, `MT_TRAIN_cell04_fold1_arm_c_sht_headb.py`, SHA-256 `1097948f68403a81129ed029f8842dbbfe8ac86b31101af612c74b75ef943ada`) to `06_multitask_train.ipynb` (SHA-256 `e789425d68ec7ecf057aa1ba2bd16f4ab3d81676a8c37108664e5f50d213f027`) to train Fold-1 Arm C (`runs/fold1_mt_v1_c_sht_headb`: UCF + `952` stratified ShanghaiTech normal-only Head-B clips/epoch via 2-microbatch accumulation).


## MT-TRAIN-04 LAB RESULT — Fold-1 Arm C (`fold1_mt_v1_c_sht_headb`) COMPLETE, Unaudited (2026-11-06)

Cell 4 (`MT-TRAIN-04`) of `06_multitask_train.ipynb` completed cleanly in `2,476.5 s` (`12` epochs, `early_stop = True`, `peak_alloc = 5.74 GiB`, `peak_reserved = 9.21 GiB`, `test_clips_tensorized = 0`):

- **Best epoch (unaudited pending `MT-TRAIN-05`):** Epoch `2` — Fold-1 Head-A `val_video_macro_f1 = 0.226910` (`14/56`, `acc = 0.2500`; Head-B `ROC-AUC = 0.7885` at ep 2, reaching `0.8269` at ep 11).
- **Paired Fold-1 validation deltas (unaudited pending `MT-TRAIN-05`):**
  - `C - A` (`0.226910 - 0.246609`): **`-0.019699`** (below predeclared Stage-1 promotion threshold `+0.010` / `0.256609`).
  - `C - B` (`0.226910 - 0.295293`): **`-0.068383`** (cross-domain normal-only ShanghaiTech negative transfer on 14-way Head A vs UCF-only dual-head Arm B).
- **Pinned checkpoint:** `runs/fold1_mt_v1_c_sht_headb/best.pt` — **`349,331,243` B**, SHA-256 **`ebb2d2fc93fc36502cca0b8c082c454f4935c81a9f52579d7c5b746636e4d05f`**.

Next: appended Cell 5 (`MT-TRAIN-05`, `MT_TRAIN_cell05_audit_fold1_arm_c_and_stage1_gate.py`, SHA-256 `4e8b737f44863c8d0cb05f72359f7bf911bfcd69aba2807fc04dfccd42cf5149`) to `06_multitask_train.ipynb` (SHA-256 `5b4090342b93561321211516719533173aadbc573485c36438f116e4d393fa19`) — strictly read-only independent checkpoint reload, 12-epoch dual-stream (`UCF + SHT`) replay audit, 415-clip / 56-video `eval_P2` re-scoring, 3-arm per-class attribution table, and predeclared Stage-1 gate evaluation.


## MT-TRAIN-05 LAB RESULT — Fold-1 Arm C AUDITED CLEAN (16/16 PASS) & `CAMP-SHT-MT-v1` CLOSED AT STAGE 1 (2026-11-06)

Cell 5 (`MT-TRAIN-05`) passed all `16/16` read-only audit gates (`10.3 s`, `writes=0`, `test_opened=0`), closing `06_multitask_train.ipynb` and `CAMP-SHT-MT-v1`:

- **Artifact & pin verification:** `9/9` expected files present (`0` `.tmp`), `best.pt` `349,331,243` B (`ebb2d2fc93fc36502cca0b8c082c454f4935c81a9f52579d7c5b746636e4d05f`), `sht_total = 11,424`, `test_clips = 0`.
- **12-epoch dual-stream & loss algebra verification:** `max_lr_diff = 0.000e+00`, `max_loss_alg_diff = 4.335e-09`, `is_best = [1, 1, 0..0]`, **12/12 epochs UCF draw/batch_order exact** to Arm A & Arm B, and **12/12 epochs ShanghaiTech normal stratified stream exact** (`294x3 + 35x2 = 952/ep`).
- **Independent `eval_P2` re-scoring (`56` videos, `415` clips):** `matches = 56/56`, `max|d_pA| = 0.000e+00`, `max|d_pB| = 0.000e+00`, `vid_loss = 2.9732`, `clip_loss = 3.2455`, `HB_AUC = 0.788462`, audited Fold-1 Head-A `val_video_macro_f1 = 0.226910` (`14/56`, `acc = 0.250000`).
- **Audited 3-arm Fold-1 validation factorial attribution (development evidence only; `test_001.txt` untouched & sealed):**
  - **Arm A (`SingleHeadA2`):** `0.246609` (`14/56`, `10/14` non-zero classes)
  - **Arm B (`UCF-only DualHeadSwin3D`):** `0.295293` (`17/56`, `11/14` non-zero classes; **`B - A = +0.048684`**, `7W / 4T / 3L` — `Normal +0.3333`, `Burglary +0.2500`, `Stealing +0.2121`, `Robbery +0.1714`, `Vandalism +0.1714`, `Shoplifting +0.1077`, `Arrest +0.0635`; `Abuse -0.4000`, `Fighting -0.1143`, `Arson -0.1136`)
  - **Arm C (`UCF + SHT normal Head B`):** `0.226910` (`14/56`, `8/14` non-zero classes; **`C - B = -0.068383`** cross-domain negative transfer, `3W / 4T / 7L` — `Explosion -0.3333`, `Stealing -0.2955`, `Arson -0.2500`, `Burglary -0.2500`, `Robbery -0.1714`, `Arrest -0.1190`, `Normal -0.0476`, vs `Fighting +0.3143`, `RoadAccidents +0.1000`, `Vandalism +0.0952`; **`C - A = -0.019699`**)
- **Predeclared Stage-1 Gate Decision:** `0.226910 < 0.256609` (`Arm A + 0.010`) -> **DO NOT PROMOTE — STOP SHANGHAITECH CAMPAIGN AFTER FOLD 1.**
- **Closure report:** `CAMP_SHT_MT_v1_Stage1_Closure_Report.md` (`13,883` B, SHA-256 `17255beb53756b87bd865ac30075633f84991e052fa56e1e9b8c127afd7d6cd8`).


## CAMP-TA-v1 LAUNCH & TA-F1-01 DELIVERY — `07_temporal_aggregation.ipynb` Cell 1 Ready (2026-11-06)

User approved launching Clip-to-Video Temporal Aggregation (`CAMP-TA-v1`) and created `07_temporal_aggregation.ipynb` on the lab PC. Authored:
- `TEMPORAL_AGGREGATION_protocol_v1.md` (SHA-256 `942ea844b4af4c8ca76eb4a1397fd35979f5fdf12cfac8c56d8864eb1a934e05`)
- `TA_F1_cell01_readonly_preflight_and_bag_geometry.py` (`18,299` B, SHA-256 `1fcc0c25d4f0fe18f6d563b37f5266c632b6db28c0b2817ce94e5ad1a0507ec0`) — AST read-only, recursive `symtable`, and 18/18 mock-execution verified (`writes=0`, `GPU=0`, `test_opened=0`).
- `07_temporal_aggregation.ipynb` (`23,697` B, SHA-256 `9855fec5a9a1f4be0efdb8be89be1facc2bb908e6bb9db64936fae24ae5ae979`).
Pending user execution of Cell 1 (`TA-F1-01`) on the lab PC.


## TA-F1-01 INITIAL LAB RUN — 17/18 Substantive Gates PASS; Idle Kernel PID 26956 Caught (2026-11-06)

Cell 1 (`TA-F1-01`, `2.20 s`, `writes=0`, `GPU=0`, `test_opened=0`) verified **17/17 data, SHA-256, cache, checkpoint, and Fold-1 bag-geometry gates**:
- Live `07_temporal_aggregation.ipynb` confirmed (`00..07` clean), `9/9` planned `CAMP-TA-v1` paths absent, `327.99 GiB` free on `D:`.
- All 7 upstream manifest/checkpoint SHA-256 pins + `grid16` (`8,783` clips, `35` shards) + `eval_P2` (`5,146` clips, `21` shards) + Incumbents A (`0.246609`) & B (`0.295293`) + Folds 2–4 `best.pt` presence (`349,316,347` B each) verified.
- **Exact Fold-1 bag geometry (`0` test rows opened):**
  - `clips_grid16_v1_manifest.csv` & `clips_P2_v1_manifest.csv` both include `['shard', 'slot', 'video', 'class', 'clip_idx', 'start_frame', 'end_frame', 'n_full', 'clips_in_policy', 'role_f1', 'role_f2', 'role_f3', 'role_f4', 'sha256']`.
  - `476/476` train bags (`5,893` clips) and `56/56` val bags (`415` clips, fp `7c9245f2386c507e...`) strictly increasing in `start_frame`.
  - Train `grid16` bag lengths: `min=1, median=16.0, mean=12.38, max=16` (`251` bags of `16`, `225` `<16`, `99` `<8`; `{1:7, 2:7, 3:21, 4:9, 5:14, 6:13, 7:28, 8:18, 9:12, 10:24, 11:17, 12:15, 13:14, 14:18, 15:8, 16:251}`).
  - Val `eval_P2` bag lengths: `min=1, median=8.0, mean=7.41, max=8` (`48/56` full `8`-clip bags, only `8/56` `<8`; `{1:1, 2:2, 3:1, 4:1, 6:2, 7:1, 8:48}`).
- **Gate 18 (`nvidia-smi`) diagnosis:** caught `PID 26956` (`python.exe`, `[N/A]` WDDM memory — the still-open Jupyter kernel of `06_multitask_train.ipynb`). Next: user shuts down `06_multitask_train.ipynb` kernel (`PID 26956`) and re-runs unchanged `TA-F1-01` to confirm `18/18 PASS` before Cell 2 (`TA-F1-02`).
