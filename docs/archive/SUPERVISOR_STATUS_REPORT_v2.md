# Project Status Report

## Multimodal Surveillance Video Analysis — Weapon Detection, Behaviour Recognition, and Risk Fusion

**Date:** 7 November 2026
**Version:** 2 (updates version 1 of the same date)
**Prepared by:** Thesis student
**For:** Supervisor
**Status:** Module 2 closed. Module 3 current work closed. A robustness check has since
been completed. Awaiting your guidance on direction.

> **What changed in version 2.** After the first report, one extra check was run: the
> Module 3 comparison was repeated with five random seeds instead of one. No new data
> was used. The result strengthens the earlier conclusion. Section 7 has a new part
> explaining it, and the affected summaries have been updated. Version 1 is kept
> unchanged as a record.

---

## 1. Purpose of this report

This report explains, in plain language:

- what the project tried to do,
- what was built,
- what results were obtained,
- what did not work and why,
- what is finished and what is still missing,
- and what decisions I need from you.

All numbers in this report come from programs that were actually run on the lab
computer. Every output was saved, checked, and given a file hash so it can be
verified later. Nothing here is guessed or estimated.

---

## 2. Short summary

The system has three parts. Two of them work as software, but the accuracy targets
were **not reached**, and the third part could not show a real benefit.

| Part | Goal | Outcome |
|---|---|---|
| Module 1 | Detect weapons in video | Trained well on weapon photos, but **does not work correctly on CCTV video** |
| Module 2 | Recognise 14 behaviour types | Working, but accuracy is **28.3%**, below the 50–70% target |
| Module 3 | Combine both to estimate risk | Built and tested. The weapon part gave **no reliable improvement**, confirmed by a five-seed repeat |

The main problem is a **domain mismatch**. The weapon detector was trained on clean
product photographs of weapons. CCTV frames are dark, blurry, and crowded. The
detector does not transfer to that setting.

There is also a **data problem**. We have no human-labelled risk data. Without it, a
risk-assessment claim cannot be supported.

Since the first version of this report, the Module 3 comparison was repeated with five
random seeds. The small gain seen with one seed **did not appear again**. On average
there was no improvement, and the original seed turned out to be the most favourable of
the five. This makes the negative finding stronger and better supported.

The work is not wasted. The pipeline is complete, reproducible, and honestly
measured. The negative findings are real results and can be written up. But the
original performance claim cannot be made.

---

## 3. What the project set out to do

The original plan was:

1. Train a detector to find weapons (gun, knife, sword, axe, sickle, cleaver, pistol).
2. Train a video model to recognise behaviour (14 types such as Robbery, Shooting, Fighting, Normal).
3. Combine both outputs into a single risk level: **LOW / MEDIUM / HIGH**.
4. Report the accuracy of the combined system.

Steps 1 to 3 were built. Step 4 cannot be reported as a valid performance claim, for
reasons explained below.

---

## 4. Data used

| Item | Detail |
|---|---|
| Dataset | UCF-Crime |
| Development videos | **532** (38 videos for each of 14 classes) |
| Test set | 168 videos, **kept sealed** and never opened during this work |
| Cross-validation | 5 folds, split by video |
| Risk labels | **None available** |

The 532 videos are the only data used for all Module 3 work. The sealed test set was
never used for tuning, checking, or selection. This was a deliberate rule to keep the
result honest.

---

## 5. Module 1 — Weapon detection

### What was done

A YOLO11m detector was trained to recognise 7 weapon types. Training on the weapon
image dataset went well: validation mAP50 was **0.915**. Confidence scores were
calibrated, which reduced calibration error from 0.121 to **0.019**.

The trained detector was then run on all 532 CCTV videos. For each video, 64 frames
were sampled evenly. This took about 15 minutes on the RTX 4080 GPU and completed
successfully for all 532 videos.

### What was found

The detector reports weapons in almost every video, including videos with no crime.

| Weapon | Videos flagged | Percentage |
|---|---|---|
| Gun | 502 of 532 | **94.4%** |
| Pistol | 396 of 532 | 74.4% |
| Sword | 264 of 532 | 49.6% |
| Knife | 202 of 532 | 38.0% |
| Sickle | 162 of 532 | 30.5% |
| Axe | 80 of 532 | 15.0% |
| Cleaver | 54 of 532 | 10.2% |

- **Every single video (532 of 532) was flagged as containing a weapon.**
- **All 38 normal, non-crime videos were also flagged.**
- On average, each video was said to contain 3.1 different weapon types.

This is clearly not correct. It is not believable that every video contains a gun.

### Why this happened

Two reasons were identified:

**(a) A settings problem.** The confidence threshold was set very low (0.001) so that
no detection would be missed. With up to 300 boxes per frame and 64 frames, this
means about 19,000 candidate boxes per video. Taking the highest score across that
many weak guesses will almost always pass a low threshold. This part is fixable.

**(b) A deeper domain problem.** Even after correcting for the threshold, the
detector does not distinguish where weapons should and should not appear.

A statistical check was run. If the detector were working, "Gun" should appear much
more often in Shooting and Robbery than in Normal or Shoplifting. It does not:

| Behaviour | Average "Gun" score |
|---|---|
| Arrest | 0.640 |
| Fighting | 0.636 |
| Arson | 0.620 |
| Shooting | 0.612 |
| Robbery | 0.583 |
| Normal | 0.540 |

The scores are almost the same everywhere. A standard measure called AUC was used,
where 0.5 means "no better than random guessing" and 1.0 means "perfect".

| Check | AUC | Meaning |
|---|---|---|
| Weapon score vs normal/abnormal | **0.562** | close to random |
| Gun score, likely vs unlikely classes | **0.566** | close to random |

**Conclusion:** the weapon detector does not transfer from product photographs to
CCTV video. This is a known type of problem called *domain shift*. It is a genuine
finding, not a programming error.

---

## 6. Module 2 — Behaviour recognition

### What was done

A Video Swin Transformer was trained to classify videos into 14 behaviour types. A
CLIP model was added to improve the predictions. Five-fold cross-validation was used,
so every video was scored by a model that had not seen it during training.

Many configurations were tested over the course of the project, including different
pooling methods, temporal models, and class-balancing approaches.

### Result

| Measure | Value |
|---|---|
| **Macro-F1 (main measure)** | **0.2825** (28.3%) |
| 95% confidence interval | 0.244 to 0.317 |
| Accuracy | 0.2951 (157 of 532 correct) |
| Target | 0.50 to 0.70 |
| **Target reached?** | **No** |

Macro-F1 is used because the classes are uneven in difficulty. It treats every class
equally, so a model cannot score well by only predicting the easy classes.

Some classes worked reasonably (Abuse 0.479, Robbery 0.364). Others were very weak
(Assault 0.080, Shooting 0.113).

Six different improvements were compared using a standard statistical correction.
**None of them showed a statistically reliable improvement.**

A separate binary model (normal vs abnormal) reached AUC 0.896. This sounds good, but
it is a much easier task than 14-class recognition, and at usable thresholds it still
missed most abnormal videos. It is not reported as a headline result.

**Conclusion:** Module 2 works, but 14-class behaviour recognition on this dataset is
hard, and the 50–70% target was not reached. Module 2 has been formally closed and
frozen so that its results cannot change.

---

## 7. Module 3 — Combining both modules

### What was done

1. **Matching.** All 532 weapon outputs were matched to the 532 behaviour outputs
   using the video file name. All 532 matched correctly, with none left over.
2. **Feature table.** A single table was created with 66 columns per video, containing
   behaviour scores, weapon scores, and some summary values.
3. **Design conflict resolved.** The original outline described a 13-value input, but
   the actual code produced 25 values with space for 15 behaviours while only 14 exist.
   This was resolved explicitly and written down: the extra slot was removed. No class
   was invented.
4. **Risk labels.** Because no human risk labels exist, risk levels were created by a
   fixed rule from the behaviour class. These are clearly called **rule-based labels**,
   not real risk annotations.

| Risk level | Behaviour types | Videos |
|---|---|---|
| HIGH | Abuse, Arson, Assault, Explosion, RoadAccidents, Robbery, Shooting | 266 |
| MEDIUM | Arrest, Burglary, Fighting, Stealing, Vandalism | 190 |
| LOW | Normal, Shoplifting | 76 |

5. **Pre-registration.** Before running any model, the full method was written down and
   frozen: model size, settings, random seed, validation method, and the single measure
   that would be reported. This prevents choosing settings after seeing results.
6. **Two models compared.**
   - **Model A:** behaviour information only
   - **Model B:** behaviour information + weapon information
7. **Testing.** Each model was trained and scored once across the 5 folds.

### Result

| Model | Macro-F1 |
|---|---|
| A — behaviour only | **0.4823** |
| B — behaviour + weapon | **0.5003** |
| Difference | **+0.0180** |

Model B looks slightly better. However, this difference is **not reliable**.

### Why the difference is not reliable

**(a) It is not consistent across folds.**

| Fold | Model A | Model B | Difference |
|---|---|---|---|
| 1 | 0.451 | 0.444 | −0.007 |
| 2 | 0.426 | 0.443 | +0.017 |
| 3 | 0.550 | 0.631 | **+0.081** |
| 4 | 0.486 | 0.391 | **−0.095** |
| 5 | 0.460 | 0.472 | +0.012 |

One fold improved a lot, another got much worse. They almost cancel out. Model B was
better in only 3 of 5 folds, which is what we would expect from chance.

**(b) Statistical tests do not support it.**

| Test | Result | Meaning |
|---|---|---|
| Bootstrap 95% range | **−0.023 to +0.059** | includes zero, so no clear effect |
| Sign test across folds | p = 1.000 | no consistent winner |
| McNemar test | p = 0.335 | difference could easily be chance |

**(c) A control test was run.** To check whether the small gain came from the weapon
information itself, or simply from giving the model more input numbers, two control
models were run with the same settings:

| Control | What was changed | Difference vs Model A |
|---|---|---|
| Shuffled weapons | Weapon scores kept, but assigned to the wrong videos | **−0.019** |
| Random noise | Weapon scores replaced with random numbers | **−0.046** |

Both controls performed *worse* than the real weapon model. This means the small gain
was not simply caused by adding extra input numbers. That is worth noting honestly.

However, because the confidence interval still includes zero and the folds are
inconsistent, this is still **not enough evidence** to claim the weapon channel helps.

**Conclusion of the first run:** the weapon channel gave a small positive result that
could not be confirmed. It was described as **not robust**.

### Follow-up check — the same test repeated with five seeds

The comparison above used one random seed. A single seed can be lucky. To test this, the
identical method was repeated with five seeds, fixed in advance: 42, 43, 44, 45, 46.
**No new data was added.** Only the random seed changed. Everything else — model size,
settings, folds, labels and the measure reported — stayed exactly the same.

First, a safety check: seed 42 had to reproduce the original numbers exactly. It did
(0.482321 and 0.500289, and both control values). This proves the method did not drift.

| Seed | Model A | Model B | Difference |
|---|---|---|---|
| **42** | 0.482321 | 0.500289 | **+0.017968** |
| 43 | 0.499892 | 0.496714 | −0.003178 |
| 44 | 0.474747 | 0.457902 | −0.016845 |
| 45 | 0.485903 | 0.493640 | +0.007737 |
| 46 | 0.500061 | 0.484284 | −0.015777 |
| **Average** | **0.488585** | **0.486566** | **−0.002019** |

Three things stand out:

1. The average difference is **−0.002019**, which is essentially zero, and slightly negative.
2. Model B was better in only **2 of the 5** seeds.
3. **Seed 42 gave the largest gain of all five.** It was the most favourable seed in the
   set, and it was the one used in the original report.

The spread across seeds (standard deviation 0.015) is larger than the original gain
itself. So the original +0.018 is best explained by chance in the training process.

**One point in fairness.** On average the real weapon scores changed the score by
−0.002, while shuffled weapons changed it by −0.010 and pure random noise by −0.034. The
real weapon scores were therefore **less harmful than noise**. It would be wrong to say
they carry no information at all. The correct statement is that they give **no reliable
improvement**.

**Final conclusion:** the apparent weapon benefit did not replicate. We do not claim the
weapon channel helps. We also do not claim it is pure noise. The verdict stays
**not robust**, now with stronger evidence.

This check used 100 model fits on the CPU and took about 4.3 minutes. No GPU was used,
no new data was collected, and nothing was overwritten.

### An important caution about these numbers

The risk levels were created by a rule directly from the behaviour class. This means
the 3-level task is an easier version of the 14-class task, not a separate problem.

Therefore the Module 3 score (0.48 / 0.50) **must not be compared** with the Module 2
score (0.28). They measure different things. The higher number does not mean an
improvement was achieved.

---

## 8. What is finished

| Item | Status |
|---|---|
| Weapon detector trained and calibrated | Done |
| Weapon detector applied to all 532 videos | Done |
| Behaviour model trained, 5-fold validated | Done |
| Module 2 formally closed and frozen | Done |
| Weapon channel problems diagnosed | Done |
| Both modules matched video-by-video | Done |
| Feature table with written specification | Done |
| Method pre-registered before testing | Done |
| Two models trained and compared | Done |
| Statistical checks and control tests | Done |
| Five-seed robustness check of the Module 3 comparison | Done |
| All outputs verified with file hashes | Done |
| Final report and documentation written | Done |

All programs were run one at a time. Nothing was overwritten. Every result is stored
in its own versioned folder with a manifest and hash, so any result can be checked or
reproduced later.

---

## 9. What is still missing

These are the reasons a risk-assessment claim cannot be made today.

| Missing item | Why it matters |
|---|---|
| **Human risk labels** | Without real LOW/MEDIUM/HIGH annotations, risk accuracy cannot be measured |
| **A weapon detector suited to CCTV** | The current detector does not transfer to surveillance video |
| **More normal videos** | Only 38 normal videos exist, which makes statistics unstable |
| **An independent test set** | The sealed test cannot be reused, and 9 of 14 classes have no spare videos |

---

## 10. Honest limitations

I want to state these clearly rather than hide them:

1. The risk labels are rule-based, not real annotations.
2. Only 38 normal videos are available.
3. It has not been verified whether the weapon training images and the UCF videos come
   from completely separate sources.
4. The 532 development videos have been examined many times during the project, so
   results on them are exploratory rather than final.
5. The Module 3 comparison has now been repeated with five seeds. The Module 2 behaviour
   model itself was still trained with one seed, so its own seed sensitivity is unmeasured.
6. The weapon calibration was fitted on weapon photographs, so it is out of its
   intended domain when applied to CCTV.
7. A larger balanced dataset cannot be created: 9 of the 14 classes have exactly 50
   videos, of which 38 are development and 12 are sealed test, leaving none spare.

---

## 11. What I believe can still be claimed

The performance target was not met. However, the following are legitimate results
that can be written in the thesis:

1. **A complete, reproducible pipeline.** Two independently trained models were
   combined under a written specification, with every output verified by file hash.
2. **A pre-registered evaluation method.** The method was fixed before testing, with
   protections against information leakage, a single scoring pass, and one declared
   main measure.
3. **A documented case of domain shift.** A weapon detector that performs well on its
   own dataset (mAP50 0.915) fails on surveillance video. This was measured, not assumed.
4. **A demonstration of a non-robust improvement.** An apparent gain of +0.018 was
   tested with bootstrap intervals, fold stability, a paired significance test, and two
   control experiments, and was found not to be reliable.
5. **A measured example of single-seed risk.** When the same pre-registered method was
   repeated across five seeds, the gain disappeared (average −0.002) and the original
   seed proved to be the most favourable of the five. This is a concrete, reproducible
   demonstration that a single-seed ablation on a small dataset can mislead.

Points 3, 4 and 5 are useful results. Many published systems report a gain without
checking whether it survives these tests. Showing that a gain does *not* survive is a
valid contribution.

---

## 12. Options for the remaining work

I would like your guidance on which direction to take.

### Option A — Write up the current findings

Report the domain-shift result and the non-robust fusion result as the main findings.
Change the thesis claim from "an accurate risk system" to "an evaluation of whether
weapon and behaviour models can be reliably fused for surveillance risk".

- **Cost:** low. No new data or training needed.
- **Risk:** low. All results are already verified.
- **Weakness:** no positive performance result.

### Option B — Improve the weapon detector for CCTV

Obtain or fine-tune a weapon detector using surveillance-style images, then repeat the
comparison under a new pre-registered protocol.

- **Cost:** medium to high. Requires suitable data and GPU time.
- **Risk:** medium. May still not transfer.
- **Benefit:** could produce a genuine positive result.

### Option C — Collect human risk labels

Annotate a set of videos with LOW/MEDIUM/HIGH risk, using a separate group of videos
for final testing.

- **Cost:** high. Requires annotation effort and a labelling protocol.
- **Risk:** medium. 532 videos may be too few for three classes.
- **Benefit:** would allow a real risk-assessment claim.

### Option D — Behaviour-only system with weapon as a documented negative result

Keep the behaviour model as the main system, and include the weapon channel as a
clearly reported experiment that did not help.

- **Cost:** low.
- **Risk:** low.
- **Benefit:** completes the engineering work honestly.

**My suggestion:** Option A combined with Option D. This finishes the thesis honestly
with the evidence we already have. The five-seed check has made this option stronger,
because the negative finding is now supported by a repeat rather than a single run.
If time and resources allow, Option B could be added later as an extension.

---

## 13. What I need from you

1. Which option above should I follow?
2. Do you agree that the thesis claim should change from a performance claim to an
   evaluation and diagnostic study?
3. Is there access to CCTV-style weapon data, or to annotators for risk labels?
4. Should the sealed test set remain sealed, or is there an approved protocol to use it
   once for a final evaluation?

---

## 14. Safeguards followed throughout

To make sure the results can be trusted:

- The sealed test set of 168 videos was **never opened, scored, or inspected**.
- No result was overwritten, deleted, or renamed. Every run went to a new folder.
- The method was written down and frozen **before** any model was trained.
- Information that could reveal the answer (such as the class name) was kept out of
   the model inputs.
- Only one scoring pass was made. No settings were changed after seeing results.
- Where a mistake was found, it was recorded and corrected openly rather than removed.
- No claim is made about safety, real-world deployment, or guaranteed accuracy.
- For the five-seed check, the seed list was fixed **before** running, all five seeds
  were reported, and none were added or removed after seeing the results.

Six corrections were made during the work and are documented: a programming import
error, an incorrect description of the weapon flags, an overstated verification
statement, an early "improved" wording that was withdrawn after the statistical checks,
and two wording issues in the automatically generated five-seed report (the word "gain"
was used where the average effect was negative, and a standard deviation was labelled
"population" when the sample value was computed). The numbers were correct in both
cases; only the wording was corrected, and the correction is recorded in a separate
findings note rather than by editing the saved report.

---

## 15. Summary in one paragraph

The three-module system was built and tested completely. Behaviour recognition reached
28.3% macro-F1 against a 50–70% target, so the target was not met. The weapon detector,
although accurate on its own training data, does not transfer to CCTV video and reports
weapons in every video including normal ones. When both were combined under a
pre-registered protocol, adding weapon information gave a small improvement of +0.018
that was not statistically reliable. A follow-up check repeated the same method with
five seeds and the gain did not appear again: the average effect was −0.002, only two of
five seeds were positive, and the original seed was the most favourable of the five.
No human risk labels exist, so a risk-assessment claim cannot be supported. The pipeline, the measurements, and the negative findings are
complete and verifiable, and I am asking for your guidance on whether to write these up
as the thesis contribution or to pursue new data.

---

## Appendix A — Key numbers

| Measure | Value |
|---|---|
| Module 2 macro-F1 (14 classes) | 0.2825 |
| Module 2 accuracy | 0.2951 (157/532) |
| Module 2 target | 0.50–0.70 (not met) |
| Weapon detector validation mAP50 | 0.915 |
| Weapon calibration error, before → after | 0.121 → 0.019 |
| Videos flagged as containing a weapon | 532/532 (100%) |
| Normal videos flagged as containing a weapon | 38/38 (100%) |
| Weapon score AUC vs normal/abnormal | 0.562 |
| Module 3 Model A (behaviour only) | 0.4823 |
| Module 3 Model B (behaviour + weapon) | 0.5003 |
| Difference | +0.0180 |
| 95% bootstrap range of difference | −0.023 to +0.059 |
| Sign test p-value | 1.000 |
| McNemar p-value | 0.335 |
| Shuffled-weapon control difference | −0.019 |
| Random-noise control difference | −0.046 |

**Five-seed robustness check (added in version 2)**

| Measure | Value |
|---|---|
| Seeds, fixed in advance | 42, 43, 44, 45, 46 |
| Model fits | 100 |
| Average difference across seeds | **−0.002019** |
| Standard deviation across seeds | 0.015042 |
| Range of the difference | −0.016845 to +0.017968 |
| Seeds where weapon model was better | 2 of 5 |
| Rank of the original seed 42 | 1st of 5 (largest gain) |
| Average Model A across seeds | 0.488585 |
| Average Model B across seeds | 0.486566 |
| Average shuffled-weapon control | −0.009534 |
| Average random-noise control | −0.034326 |
| Anchor check (seed 42 reproduced) | Passed |
| Runtime | 256.9 seconds, CPU only |

## Appendix B — Stored outputs

All outputs are on the lab computer under `D:\mou-129\thesis_project`.

| Folder | Contents |
|---|---|
| `weapon_detection\runs\wexp_ucf532_applied_v1\` | Weapon scores for 532 videos |
| `behavior_recognition\runs\mod2_closeout_v1\` | Frozen behaviour results |
| `risk_assessment\runs\m3_paired_features_v1\` | Combined feature table |
| `risk_assessment\runs\m3_prereg_v1\` | Frozen method and rule-based labels |
| `risk_assessment\runs\m3_fit_prereg_v1\` | Model predictions and results |
| `risk_assessment\runs\m3_fit_audit_v1\` | Statistical checks and control tests |
| `risk_assessment\runs\m3_closeout_v1\` | Final verified summary |
| `risk_assessment\runs\m3_seedrep_v1\` | Five-seed robustness check (added in version 2) |

Each folder contains a manifest with file hashes. The final closeout program re-read
the prediction files and recalculated the reported scores, confirming they matched
exactly.

## Appendix C — Computing environment

| Item | Detail |
|---|---|
| GPU | NVIDIA RTX 4080, 16 GB |
| Framework | PyTorch 2.14.1 |
| Weapon export runtime | 914 seconds for 532 videos |
| Module 3 training runtime | 22 seconds (CPU only) |
| Five-seed check runtime | 256.9 seconds (CPU only) |
| Random seed | 42 for the original work; 42–46 for the robustness check |

---

*Every number in this report was produced by an actual run and can be traced to a saved
output file. No result has been estimated, simulated, or projected.*
