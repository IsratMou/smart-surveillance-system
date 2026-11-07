# UCA Temporal Annotation — Feasibility Findings

**Date:** 2026-11-07
**Build:** `UCA-NOISE-FEASIBILITY-01-v1`
**Status:** Read-only analysis of a real public annotation file. **No training. No GPU. No performance metric.**
**Source file:** `UCFCrime_Train.json` — UCA / UCF-Crime Annotation, CVPR 2024
**Source repo:** `Xuange923/Surveillance-Video-Understanding`, folder `UCF Annotation/json/`

---

## 1. The short answer

We checked whether UCA temporal annotation can reduce the weak-label noise in
UCF-Crime. **It can, but much less than expected, and the simple method does not work.**

The reason is simple. **UCA is a captioning dataset, not an anomaly-localisation
dataset.** The annotators described *everything* that happens in a video, not only
the crime. So the annotated intervals cover most of the video. Marking "inside an
interval" as the crime therefore removes very little noise.

Three methods were measured on the real file. Results are in Section 4.

---

## 2. A correction to our earlier record

Earlier in this project we wrote that UCF-Crime training videos have **no** temporal
annotation. **That statement was wrong and is withdrawn.**

It is true only for the **official** UCF-Crime annotation file, which covers the test
split only. **UCA (CVPR 2024) re-annotated 1,854 of the 1,900 videos**, including
training videos, with start and end times to 0.1 second precision.

Coverage of the full corpus is very high:

| Class | UCF-Crime | UCA | Covered |
|---|---|---|---|
| Abuse, Arrest, Arson, Explosion, Fighting, Shooting, Shoplifting | 50 | 50 | 100% |
| Assault | 50 | 48 | 96.0% |
| Robbery | 150 | 149 | 99.3% |
| Road Accidents | 150 | 148 | 98.7% |
| Vandalism | 50 | 49 | 98.0% |
| Training Normal | 800 | 764 | 95.5% |

So the resource exists. The problem is not availability. **The problem is what the
annotation actually contains.**

---

## 3. What the file actually looks like

Verified on the downloaded TRAIN file:

| Property | Value |
|---|---|
| Videos | 1,165 |
| Abnormal / Normal | 576 / 589 |
| Total intervals | 15,677 |
| Intervals per video | mean 13.5, median 6, max 1,179 |
| Interval length | mean 16.92 s, median 10.90 s |
| Non-positive length intervals | 0 |
| Intervals ending past video duration | 0 |
| Key format | bare basename, **no `.mp4` suffix** |

Two structural facts matter:

1. **Intervals overlap.** Among the 576 abnormal videos, **316** have overlapping
   intervals, with a mean overlap factor of **1.21x**. (Across all 1,165 videos the
   figure is 606 and 1.24x.) Any code that uses these intervals must take a **union**,
   or it will count the same second more than once.
2. **Coverage is very high.** On abnormal videos, the union of all intervals covers
   **77.2%** of the timeline. Normal videos are similar at 75.0%.

That second fact is the whole problem. A useful anomaly annotation would mark a
small part of the video. UCA marks most of it.

### A worked example

`Robbery001_x264`, duration 33.0 s, 9 intervals:

```
[ 0.0 -  5.3]  A man in gray short-sleeves and a white helmet is looking around
[ 5.3 -  8.2]  The man looked around at the counter and scratched his arm
[10.3 - 15.6]  A black-haired man in blue and white stripes walked into the counter
[15.6 - 18.2]  A man in a red helmet ... took out a knife and pointed it at the man
[19.8 - 20.7]  ... waved to signal robbery to the man in blue clothes at the counter
[20.7 - 23.1]  The man in blue ... turned to take out a long knife from the counter
[24.2 - 29.9]  The man in gray ran away immediately upon seeing this
[24.2 - 29.9]  The man in blue chased after him with a knife
[30.5 - 33.0]  The counter is empty
```

The robbery is roughly 15.6–23.1 s. But UCA also marks the man scratching his arm
and the empty counter. **UCA tells us what is happening, not which part is the crime.**

---

## 4. Three labelling routes, measured

All keyword lists used here are **crude and declared as such**. These are feasibility
numbers. They are **not** a validated labelling method and **not** model performance.

### Route A — mark every clip inside any UCA interval as the crime

| Measure | Value |
|---|---|
| Timeline still labelled as crime | **77.2%** |
| Noise removed vs the current 100% weak label | **22.8%** |

**Verdict: too weak to justify a retrain.** This is the obvious method, and it is the
one that fails. It only trims about a fifth of the timeline.

### Route B — mark only clearly innocuous segments as NOT-crime

The idea is safer: do not try to name the crime. Only remove segments that are
plainly harmless, such as "a car passes by" or "the counter is empty".

| Segment type | Share of abnormal timeline |
|---|---|
| Clearly innocuous background | **8.1%** |
| Contains a crime-related word | 30.8% |
| Ambiguous / unlabelled | 62.0% |

**Verdict: semantically the safest route, but it removes only 8.1%.** Also note the
62% ambiguous share. Those clips must be **ignored in the loss**, never labelled
"normal". Calling them normal would inject a new, worse kind of noise.

### Route C — keep only intervals whose sentence names the labelled crime

| Class | Videos | Has a match | Match rate | Matched timeline |
|---|---|---|---|---|
| Arson | 18 | 18 | 100% | 34.8% |
| Arrest | 42 | 40 | 95% | 58.4% |
| Robbery | 84 | 69 | 82% | 38.4% |
| Assault | 25 | 19 | 76% | 37.2% |
| Fighting | 37 | 22 | 59% | 13.8% |
| Shoplifting | 30 | 17 | 57% | 28.5% |
| Burglary | 64 | 35 | 55% | 20.8% |
| Abuse | 36 | 19 | 53% | 15.8% |
| Road Accidents | 106 | 47 | 44% | 39.4% |
| Shooting | 31 | 13 | 42% | 25.8% |
| Vandalism | 30 | 9 | 30% | 10.9% |
| Explosion | 7 | 2 | 29% | 14.9% |
| **Stealing** | 66 | **3** | **5%** | 7.1% |

- Videos with at least one match: **313 / 576 (54.3%)**
- Videos with **no** match: **263 / 576 (45.7%)**
- On the videos that do match, the labelled timeline drops from 100% to **33.5%**

**Verdict: real noise reduction, but only on about half the data.** The other 263
videos would receive no positive label at all. They would have to be dropped or
handled by a separate rule, which changes the dataset and breaks a clean comparison
against the frozen baseline.

> **Do not misread a number here.** Averaging Route C over *all* abnormal videos and
> scoring the unmatched ones as zero gives 18.2%. That is **not** a noise-reduction
> figure. It mixes "correctly narrowed" with "no label produced". The honest pair of
> numbers is **54.3% coverage** and **33.5% timeline on that covered part**.

---

## 5. Why some classes fail — a real insight

`Stealing` matched only 3 of 66 videos. This is not just a bad keyword list. Look at
what the annotators actually wrote:

```
Stealing002_x264
[29.7 - 39.1]  The man in green walked to the tire at the rear of the black car,
               squatted down and put his hand over the tire
[32.1 - 39.1]  The man in black walked directly behind the black car and touched
               the trunk lid with his hand
```

Nobody wrote "steal". They wrote what they could **see**.

**The class name describes an intention. The caption describes a motion.**
"Stealing", "Shoplifting" and "Burglary" are defined by intent, which is not directly
visible. "Fighting" or "Explosion" are defined by visible motion, and those match far
better.

This is a structural limit, not a keyword problem. It also gives a plausible reason
why intent-defined classes are hard for a video model trained on appearance features.

---

## 6. A side finding worth keeping

We also checked whether UCF-Crime's own video-level labels agree with the human captions.

| Check | Result |
|---|---|
| Shooting videos in the TRAIN file | 31 |
| No shooting word, narrow keyword list | 18 / 31 |
| **No weapon word, broad list including "gun"** | **8 / 31** |

**Use the broad number, 8/31.** The narrow list overstated the disagreement, and we
corrected it before reporting. This is recorded so the weaker number is never quoted.

Examples: `Shooting002`, `Shooting003`, `Shooting007`. Their captions describe hugging,
talking, walking and fighting. No weapon is mentioned anywhere.

`Shooting002_x264` in full:

```
[ 1.1 - 10.1]  Three men hugging each other
[ 4.9 - 13.9]  There are two more men talking to them in the camera
[13.6 - 15.6]  Five people talking to each other
[26.3 - 29.1]  Passing by a person
[26.3 - 29.1]  The five people gradually dispersed
[34.0 - 40.3]  Five people fighting with each other
[34.0 - 40.3]  A lady came to watch five people fight
```

This video is labelled **Shooting**. Two independent human annotators described a
**fight**. That is direct evidence of label noise in UCF-Crime itself, from a source
outside our own pipeline.

This is a useful, honest supporting result for the existing thesis narrative. It cost
nothing to obtain and it does not depend on any new training.

---

## 7. Recommendation

**Do not retrain Module 2 on UCA intervals at this time.**

Reasons, in order of weight:

1. The simple method (Route A) removes only **22.8%** of the noise. That is unlikely
   to justify a full retrain plus a new evaluation chain.
2. The better method (Route C) works on only **54.3%** of videos. Using it would force
   us to drop or specially handle 263 videos, which breaks the clean paired comparison
   against the frozen baseline.
3. Route C depends on a sentence-to-class mapper. Its mistakes become **new** label
   noise. We would be replacing one noise source with another that we have not measured.
4. Even a perfect temporal label adds **no new independent scenes**. The limit of
   38 videos per class stays exactly where it is.

**What to do instead:** keep this analysis as a documented feasibility study, and put
UCA-based temporal supervision in **future work**, with the measured numbers above.
That is a stronger and more honest future-work section than a vague sentence, because
it says *why* the obvious approach does not work and *what* would have to change.

### If it is ever revisited

The only version worth trying is a **semantic** mapper, not keywords, combined with
Route B's safety rule:

- use a language model or sentence embeddings to score each interval against the class
- keep high-confidence crime intervals as positive
- keep high-confidence innocuous intervals as negative
- **ignore everything else in the loss** — never default it to normal
- validate the mapper on a small hand-checked sample **before** any training
- pre-register the recipe, use the same 5 folds, several seeds, one primary metric
- keep the frozen Module 2 export untouched as the reference

That is a real project, not a quick experiment. It should not be started without a
clear time budget and supervisor approval.

---

## 8. Safety and scope

- **Only `UCFCrime_Train.json` was downloaded.** `UCFCrime_Test.json` was **never**
  downloaded and is not in the workspace. Verified: no file matching `*Test*` exists
  in the source folder.
- No sealed test split was read, listed, matched or inspected. `test_001` is untouched.
- No video was decoded. No GPU was used. No model was trained.
- No frozen artifact was modified. Module 2 remains closed and hash-pinned.
- The existing Module 3 chain remains a valid record of the frozen baseline.
- **No number in this document is a performance metric.** All are properties of an
  annotation file. None may be compared with the Module 2 macro-F1 of .282549.
- The keyword lists are crude and are labelled as such wherever they are used.

---

## 9. Thesis-ready text

> We investigated whether publicly available temporal annotations could reduce the
> weak-label noise in UCF-Crime. The UCA dataset (Yuan et al., CVPR 2024) provides
> manual event boundaries at 0.1-second precision for 1,854 of the 1,900 videos,
> including the training split. Contrary to an earlier assumption in this work, such
> annotations do exist for training videos.
>
> However, UCA was constructed for video-and-language tasks, and its annotators
> described all observable events rather than isolating the anomaly. On the 576
> abnormal training videos, the union of annotated intervals covers 77.2% of the
> timeline. Labelling every annotated segment as the anomaly therefore removes only
> 22.8% of the weak-label noise. Restricting supervision to intervals whose description
> names the video's class narrows the labelled timeline to 33.5%, but succeeds on only
> 54.3% of videos. Classes defined by intent rather than visible motion fail most
> often: descriptions for the Stealing class matched in only 3 of 66 videos.
>
> We also observed direct evidence of label noise in the source dataset. For 8 of 31
> videos labelled Shooting, no human caption mentions a weapon; some instead describe
> a fight. This is consistent with the low per-class recognition scores we measured
> for that class.
>
> We therefore did not adopt temporal supervision. The available annotations do not
> localise the anomaly reliably enough to justify re-training, and temporal labels
> would not increase the number of independent scenes, which we identify as the
> binding constraint. A semantic interval-to-class mapper with explicit
> ignore-labelling of ambiguous segments is left to future work.

---

## 10. Verified numbers and artifact hashes

Reproduce with `python UCA_noise_feasibility.py`. Full console output is saved in
`UCA_feasibility_output.txt`.

| Quantity | Value |
|---|---|
| Source file bytes | 3,091,246 |
| Source file SHA-256 | `0df6a6e5e1e1b17b87e229edb865c9dea3e23505fd29256a894660687ff4eba2` |
| Videos in TRAIN file | 1,165 |
| Abnormal / normal | 576 / 589 |
| Total intervals | 15,677 |
| Route A: timeline labelled crime | 77.2% |
| Route A: noise removed | 22.8% |
| Route B: innocuous removed | 8.1% |
| Route B: ambiguous, must be ignored | 62.0% |
| Route C: videos with a match | 313/576 (54.3%) |
| Route C: timeline on matched videos | 33.5% |
| Shooting, broad list, no weapon word | 8/31 |
| Abnormal videos with overlapping intervals | 316/576 (mean 1.21x) |
| All videos with overlapping intervals | 606/1,165 (mean 1.24x) |
| Forbidden-token keys in source | 0 |
| Test annotation files in workspace | 0 |

**Files produced**

| File | Purpose |
|---|---|
| `uca_source/UCFCrime_Train.json` | Downloaded public annotation, TRAIN only |
| `UCA_noise_feasibility.py` | Reproducible analysis, all three routes |
| `UCA_feasibility_output.txt` | Full console output |
| `UCA_TEMPORAL_FEASIBILITY_FINDINGS_2026-11-07.md` | This document |

**Related earlier cell, not yet run on the lab:** `M2_uca_feasibility.py` measures UCA
overlap with our own 532 development videos and checks whether cached clips carry
timing. Given the findings above, that cell is now **optional**. Even full overlap
would not change the conclusion, because the limitation is in what UCA annotates, not
in how many of our videos it covers.
