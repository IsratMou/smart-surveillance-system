# Risk Analysis in Smart Surveillance for Enhancing Public Security

**Detailed research repository · Phase 1 and Phase 2**

This repository documents a two-phase research project on multimodal video surveillance, combining weapon detection, video behaviour recognition, and risk-oriented fusion experiments. It contains research notebooks, scripts, selected analysis artefacts, figures, and supporting documentation.

> **Research status:** The reported experimental work is closed. This repository records positive, negative, and inconclusive findings. It is a research prototype—not a validated operational CCTV product, a safety-certified system, or an emergency-response tool. No deployment-readiness claim is made.

## Contents

- [Research overview](#1-research-overview)
- [System architecture](#2-system-architecture)
- [Two-phase research design](#3-two-phase-research-design)
- [Datasets and data boundaries](#4-datasets-and-data-boundaries)
- [Methodology](#5-methodology)
- [Results](#6-results)
- [Domain-gap analysis](#7-domain-gap-analysis)
- [Competence-aware mechanisms](#8-competence-aware-mechanisms)
- [Limitations and metric interpretation](#9-limitations-and-metric-interpretation)
- [Repository structure](#10-repository-structure)
- [Environment and reproduction](#11-environment-and-reproduction)
- [Data and artifact policy](#12-data-and-artifact-policy)
- [Responsible use](#13-responsible-use)
- [Citation and attribution](#14-citation-and-attribution)

---

## 1. Research overview

Public-space surveillance produces more video than human operators can continuously inspect. Computer vision may help identify objects of interest and classify broad activities over time. However, performance on curated datasets does not automatically transfer to operational CCTV. Camera distance, object scale, viewpoint, compression, lighting, occlusion, and scene clutter can differ substantially from training data.

This project investigates three connected modules:

1. **M1 — Weapon detection:** detects weapon-like objects in individual video frames.
2. **M2 — Behaviour recognition:** classifies a video clip into a behaviour or event category.
3. **M3 — Risk-oriented fusion:** evaluates whether weapon-derived evidence adds useful information to behaviour predictions, and investigates an asymmetric escalation mechanism.

The central research questions are:

- How does a weapon detector behave when evaluation moves from a conventional random image split to scene-disjoint data and real surveillance frames?
- Does adding weapon evidence improve behaviour classification when both channels are evaluated on the same clips?
- Which measurable domain differences help explain detector failure on surveillance imagery?
- How does a closed-set behaviour classifier respond to event types absent from its training labels, and can abstention reduce unsafe overconfidence?

The work emphasises data provenance, leakage audits, controlled evaluation, pre-declared success criteria, and transparent reporting of negative results.

## 2. System architecture

The system separates frame-level object detection from clip-level behaviour recognition. Their outputs are then examined in fusion experiments.

| Module | Input | Main method | Output |
|---|---|---|---|
| **M1 — Weapon detection** | Individual video frames | YOLO11m object detector | Weapon classes, bounding boxes, confidence scores |
| **M2 — Behaviour recognition** | Sampled video clips / clip features | Video Swin Transformer and CLIP representations | Behaviour-class scores |
| **M3 — Risk-oriented fusion** | Behaviour features and weapon-derived features | Rule-based baselines and supervised fusion experiments | Comparative risk-oriented scores or tiers |

### Original architecture diagram

![Original system architecture diagram](smart-surveillance-architecture.png)

*Original architecture figure extracted from the project report.*

### Conceptual workflow

```text
                  Surveillance video
                          |
              +-----------+-----------+
              |                       |
        Frame sampling            Clip sampling
              |                       |
      YOLO11m weapon detector   Video Swin + CLIP
              |                       |
       Weapon detections        Behaviour features
              |                       |
       Clip-level features      Behaviour scores
              |                       |
              +-----------+-----------+
                          |
                   Fusion experiments
                          |
          Evaluation, uncertainty and abstention
```

This is a conceptual overview. The two phases use different datasets, label spaces, model configurations, and evaluation protocols; they must not be interpreted as one uninterrupted benchmark.

## 3. Two-phase research design

### Phase 1 — UCF-Crime baseline

Phase 1 established an initial three-module pipeline using a 14-class UCF-Crime behaviour task and a separate static weapon-image dataset. It exposed important evaluation weaknesses: substantial train–test exposure in the random image split, limited behaviour recognition, and the interpretive limitations of rule-derived risk tiers.

### Phase 2 — stricter evaluation and domain diagnosis

Phase 2 investigated the weapon detector under a scene-disjoint split and real surveillance imagery. The behaviour and fusion experiments moved to a seven-class XD-Violence single-label corpus so that both channels could be evaluated on the same clips. The phase also measured the object-scale gap and evaluated open-set abstention and an escalate-only fusion operator.

**The phases are not directly score-comparable.** Phase 1 uses 14 UCF-Crime classes; Phase 2 uses seven XD-Violence classes. Their label distributions, chance baselines, and evaluation sets differ.

## 4. Datasets and data boundaries

| Dataset / source | Role | Scope and boundary |
|---|---|---|
| Roboflow `weapon-detection-smvsm` v7 | Phase 1 M1 training and image evaluation | 35,543 images after removing 12 exact duplicates: 24,881 train, 5,319 validation, and 5,343 image-test images. Seven weapon classes. |
| UCF-Crime action-recognition subset | Phase 1 M2 and paired M3 development work | 532 development videos across 14 classes. The official fold-1 test contains 168 videos and is separate from the later five-fold development OOF estimate. |
| ShanghaiTech original-training normal videos | Phase 1 auxiliary data | Used only for eligible binary Head-B experiments. Not added as a 15th behaviour class; no ShanghaiTech test data or temporal/pixel annotations were used. |
| UCA / UCF-Crime training captions | Phase 1 feasibility analysis | Training annotation JSON was examined for feasibility only. It was not used to retrain M2. The UCA test annotation file was not downloaded. |
| XD-Violence single-label edition | Phase 2 M2 and M3 | 4,463 clips from 1,878 films across seven classes. Eight keyframes per clip were extracted for the paired pipeline. |
| Real UCF-Crime surveillance frames | Phase 2 detector audit | 446 frames from ten videos, with 100 hand-annotated weapon boxes. This is a limited audit, not a broad deployment benchmark. |
| Additional CCTV / synthetic reference imagery | Phase 2 domain analysis | Used only for explicitly described scale/domain comparisons; synthetic data is not treated as real-world evaluation evidence. |

### Phase-1 UCF behaviour classes

Abuse, Arrest, Arson, Assault, Burglary, Explosion, Fighting, Normal, RoadAccidents, Robbery, Shooting, Shoplifting, Stealing, and Vandalism.

### Phase-2 XD-Violence classes

Normal, Fighting, Riot, CarAccident, Explosion, Shooting, and Abuse.

### Weapon categories

Gun, Pistol, Knife, Sword, Axe, Sickle, and Traditional Cleaver. The recorded lab class mapping and model metadata are the source of truth; do not infer class indices from an assumed ordering.

Dataset access, redistribution, and attribution remain subject to the original dataset owners' terms. Raw videos, image collections, annotation files, and sealed test membership lists are not included as general-purpose repository assets.

## 5. Methodology

### 5.1 M1 — Weapon detection

The first-generation detector used YOLO11m trained on the static weapon-image corpus. Its initial random-split result was audited for train–test image exposure. A second-generation detector was trained and evaluated using source/scene grouping to reduce overlap between training and test imagery.

The detector was subsequently applied to sampled frames from the behaviour corpus. Detection outputs were aggregated into clip-level features for fusion experiments. Detection firing rates on a dataset without ground-truth weapon annotations are not accuracy measurements.

### 5.2 M2 — Behaviour recognition

**Phase 1:** Video Swin-based behaviour recognition was evaluated on the 14-class UCF-Crime development subset using five-fold out-of-fold (OOF) predictions. ShanghaiTech original-training normal videos were auxiliary examples for binary Head B only.

**Phase 2:** The behaviour representation combined:
- a 768-dimensional Video Swin Transformer representation; and
- a 512-dimensional CLIP representation.

The concatenated representation had 1,280 dimensions. Eight keyframes were extracted per clip, and film identity was used to construct the five-fold evaluation partition.

### 5.3 M3 — Fusion evaluation

The fusion experiments compare behaviour-only, weapon-only, and combined feature configurations. The primary Phase-2 comparison used identical folds and the same classifier across the three arms. The success criterion was declared in advance: the combined arm had to exceed the behaviour-only arm on macro-F1.

A second, small MLP classifier was used as a replication family. The reported outcome is retained even though the pre-declared improvement criterion was not met.

### 5.4 Statistical and leakage controls

The project uses video- or film-level grouping where specified, out-of-fold predictions, paired comparisons, and cluster-bootstrap intervals. These controls address particular sources of evaluation bias; they do not prove that every source of dependence or near-duplicate overlap has been eliminated.

## 6. Results

Results are grouped by phase and task. Metrics from different label spaces or evaluation sets are not interchangeable.

### 6.1 Phase 1 — UCF-Crime baseline

| Component / evaluation | Result | Interpretation |
|---|---:|---|
| M1 random-split image test mAP50 | **0.9085** | 87.9% of test images had appeared in training; not a clean generalisation estimate. |
| M1 random-split image test mAP50–95 | **0.5955** | Same exposure limitation. |
| M2 14-class pooled five-fold OOF macro-F1 | **0.282549** | Development OOF result, not independent test performance. |
| M2 pooled five-fold OOF accuracy | **0.295113 (157/532)** | Accuracy is distinct from macro-F1. |
| M2 pre-declared macro-F1 target | **0.50–0.70 — not met** | The target applies to macro-F1, not accuracy. |
| M3 primary RULE 1 score | **0.495637** | Agreement with rule-derived tiers, not human-annotated risk ground truth. |
| Historical official UCF fold-1 test (A2 checkpoint, scored once) | **0.202381 accuracy (34/168); 0.193714 macro-F1** | Historical result from a separate evaluation. The test is now sealed and must not be reopened or used for tuning. |

The Phase-1 OOF result is not a clean source-disjoint estimate: two confirmed near-duplicate sequence groups crossed official folds, while the wider candidate review was not completed. Complete source-disjointness must not be claimed.

The Phase-1 fusion record distinguishes primary RULE 1 from secondary RULE 2. RULE 2 scored 0.507525 and exceeded the ten trained pooled M3 runs, but remains secondary because promoting it after observing results would be post-hoc selection. These tiers are deterministic coarsenings of behaviour labels, not independent risk annotations.

### 6.2 Phase 2 — weapon detector under stricter evaluation

| Evaluation protocol | Test set | Result |
|---|---|---:|
| Random image split | Image test with substantial train exposure | mAP50 **0.9085** |
| Scene-disjoint split | 4,988 grouped-source images | mAP50 **0.6334** |
| Clean scene-disjoint subset | 605 images | mAP50 **0.8340** |
| Real surveillance audit | 446 frames, 100 annotated weapon boxes | Recall **0.0000**; 95% upper bound **0.037** |

The random-split score is not a valid standalone estimate of generalisation because 87.9% of its test images appeared in training. The scene-disjoint result is the more appropriate image-domain estimate under the stricter split. The real-CCTV audit is limited to ten videos and one event type; it should not be generalised beyond that scope.

### 6.3 Phase 2 — behaviour recognition on XD-Violence

| Metric | Result |
|---|---:|
| Clips | **4,463** |
| Films | **1,878** |
| Classes | **7** |
| Extracted keyframes | **35,704** (8 per clip) |
| Video Swin + CLIP feature dimension | **1,280** |
| Five-fold film-disjoint OOF macro-F1 | **0.726694** |
| Film-level bootstrap 95% CI | **[0.7048, 0.7475]** |
| OOF accuracy | **0.8597** |
| OOF weighted-F1 | **0.8587** |
| Seven-class chance baseline | **0.142857** |

The reported 0.726694 result includes per-fold checkpoint selection on validation accuracy. A fixed-epoch, unselected replication produced macro-F1 values of **0.694280** and **0.693655** for its behaviour-only and combined arms respectively. These values should be presented with their evaluation context; they are not interchangeable with the primary estimate.

| Class | Clips | F1 |
|---|---:|---:|
| Normal | 2,348 | 0.9194 |
| Riot | 473 | 0.9161 |
| CarAccident | 468 | 0.8960 |
| Explosion | 358 | 0.7832 |
| Fighting | 484 | 0.7446 |
| Shooting | 294 | 0.5813 |
| Abuse | 38 | 0.2462 |

Abuse has only 38 clips and a wide confidence interval. Its point estimate should not be treated as a stable class-level performance claim.

### 6.4 Phase 2 — does weapon fusion improve behaviour recognition?

The primary logistic-regression experiment used three arms on identical folds:

| Arm | Input | Macro-F1 |
|---|---|---:|
| A — behaviour only | 1,280 behaviour features | **0.692881** |
| B — weapon only | 22 weapon-derived features | **0.204021** |
| C — behaviour + weapon | 1,302 combined features | **0.688084** |

`Δ(C − A) = −0.004797`

The paired film-bootstrap interval was **[−0.020342, +0.006431]**, spanning zero. Under the pre-declared success rule, Arm C did not outperform Arm A. The evidence does not establish that weapon features improve behaviour classification; it also does not justify the categorical claim that the weapon channel contains no information.

A second small MLP classifier reproduced the direction:

| Arm | MLP macro-F1 |
|---|---:|
| A — behaviour only | **0.694280** |
| B — weapon only | **0.238399** |
| C — behaviour + weapon | **0.693655** |

For the MLP, `Δ(C − A) = −0.000624`, with 95% CI **[−0.0164, +0.0132]**. This interval also spans zero.

**Main finding:** in the evaluated setup, adding the weapon channel did not produce a measurable macro-F1 improvement over behaviour-only recognition.

## 7. Domain-gap analysis

The Phase-2 analysis measured a substantial difference between the static weapon training images and real surveillance imagery.

| Domain | Median weapon width / frame width |
|---|---:|
| Static training sample | **0.3267** |
| Real UCF-Crime CCTV audit | **0.0367** |

The relative object-scale difference is approximately **8.9×**. A weapon occupying a small fraction of a distant CCTV frame is a substantially different detection target from a close-range object image.

Paired evaluation-time sweeps separated object-scale reduction from image-resolution reduction. At the same resampling factor, the reported recall was **0.0311** for the object-scale sweep and **0.7724** for the corresponding resolution sweep. This points to object scale as the dominant measured factor in that experiment, rather than image quality alone.

A fitted scale-transfer function estimated a detector competence edge at:
- **r₅₀ = 0.0759** of frame width; and
- approximately **48.6 pixels** at the network input.

This is an estimate from the reported sweep, not a universal detector threshold. The sweep had six points and did not identify the curve's sharpness reliably.

## 8. Competence-aware mechanisms

### 8.1 Open-set abstention

A closed-set classifier must assign every input to one of its known classes, even when the event is unfamiliar. In the leave-one-class-out analysis, **44.40% of unseen violent clips were assigned the Normal class**.

An abstention score separated known from unseen clips across the seven evaluated classes, with reported intervals excluding chance. However, at an operating point retaining 95% of known clips, it caught only approximately **0.1015–0.2313** of unknown clips. This is evidence of a ranking signal, not a complete solution to unknown-event recognition.

### 8.2 Escalate-only fusion

The escalate-only operator was designed so that adding the weapon channel could raise—but never lower—the behaviour-derived risk. Its structural property was checked across **4,463 clips**, with zero observed violations of the no-new-miss condition.

That property does not guarantee useful predictions. Under the evaluated weapon channel, which achieved AUROC **0.535976**, the operator incurred an AUROC difference of **−0.036351** and failed its pre-declared accuracy bar. Its value is conditional on having a sufficiently informative and appropriately calibrated escalation channel.

## 9. Limitations and metric interpretation

1. **No deployment claim.** The system has not been validated for operational CCTV, public-space monitoring, emergency response, or safety-critical use.
2. **Phase-specific tasks differ.** Phase 1 uses 14 UCF-Crime classes; Phase 2 uses seven XD-Violence classes. Their macro-F1 values must not be directly ranked.
3. **Image-test exposure.** The Phase-1 random-split weapon test had 87.9% train exposure. The 0.9085 mAP50 figure must always carry this caveat.
4. **Limited CCTV audit.** The real-surveillance weapon audit covers 446 frames, ten videos, 100 hand-annotated boxes, and one annotator.
5. **Incomplete source-disjointness evidence.** The Phase-1 near-duplicate review was not completed; complete source-disjointness is not claimed.
6. **M2 results are OOF estimates.** The Phase-2 behaviour and fusion headline metrics are film-disjoint OOF estimates, not independent held-out test scores.
7. **Small Abuse class.** The Phase-2 Abuse class contains 38 clips and has high uncertainty.
8. **Rule-derived risk tiers.** Phase-1 LOW/MEDIUM/HIGH tiers are generated from behaviour rules, not independently verified risk annotations.
9. **Fusion did not improve macro-F1.** Neither the logistic-regression primary experiment nor the MLP replication showed a measurable improvement from adding weapon features.
10. **Open-set limitations remain.** A substantial share of unseen violent clips were labelled Normal; abstention catches only a limited fraction at the reported operating point.
11. **Uncalibrated escalation channel.** The escalate-only experiment used an uncalibrated weapon score. A calibrated variant was not evaluated.
12. **No external state-of-the-art claim.** Published results are not compared as if they shared the same data, label space, or evaluation protocol.

### Metric discipline

- **Macro-F1 is not accuracy.**
- **OOF is not an independent test set.**
- **Detection firing rate is not precision or recall** without corresponding ground-truth weapon annotations.
- **A rule-derived tier score is not real-world risk accuracy.**
- **A structural no-new-miss property is not a guarantee** that alerts are correct or useful.

## 10. Repository structure

The current GitHub tree is the source of truth for the exact files present.

```text
smart-surveillance-system/
├── README.md
├── requirements.txt
├── REPRODUCE.md
├── LICENSE_NOTE.md
├── analysis/                    # UCA feasibility analysis and figure scripts
├── behavior_recognition/        # Phase-1 UCF behaviour notebooks, scripts, reports
├── weapon_detection/            # Phase-1 YOLO11 notebooks and selected audit artefacts
├── risk_assessment/             # Phase-1 paired-feature / M3 work
├── phase2/
│   ├── stage2_m1_yolo/           # Scene-disjoint detector and CCTV/domain analysis
│   ├── stage2_m2_xd/             # XD-Violence behaviour and fusion experiments
│   ├── stage2_m3_fusion/         # Bootstrap and open-set experiments
│   ├── tables_thesis/            # Thesis tables
│   └── demo/                     # Research demonstration code
├── figures/                     # System and methodology figures
├── docs/                         # Research notes and reports
├── tests/                        # Focused validation and mock tests
└── m3_final_viz_v1/ ...          # Saved result visualisations
```

Useful module-level guides:
- [Weapon detection](weapon_detection/README.md)
- [Behaviour recognition](behavior_recognition/README.md)
- [Risk assessment](risk_assessment/README.md)
- [Phase 2](phase2/README.md)
- [Reproduction notes](REPRODUCE.md)
- [License and redistribution notes](LICENSE_NOTE.md)

Some historical/internal records are retained for provenance and may contain superseded wording. They are not all final publication-ready documents. Resolve conflicts using the current master context and frozen result records rather than treating every archived note as current guidance.

## 11. Environment and reproduction

The repository contains Jupyter notebooks and Python scripts developed across the research phases. The root `requirements.txt` is intentionally minimal; it is not a complete lockfile for every phase.

### Basic setup

```bash
git clone https://github.com/IsratMou/smart-surveillance-system.git
cd smart-surveillance-system

python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

Install PyTorch separately using a build compatible with the machine's CUDA runtime and GPU. Additional dependencies for Video Swin / MMAction2, CLIP, and phase-specific notebooks may be required. Follow the relevant notebook and module documentation; the root requirements file alone is not sufficient to reproduce every experiment.

### Reproduction cautions

- Read [REPRODUCE.md](REPRODUCE.md) before running notebooks.
- Do not use **Run All** across the repository.
- The reported experiments are closed; do not rerun frozen training, evaluation, or audit pipelines as if they were new experiments.
- Do not overwrite checkpoints, feature caches, manifests, or historical run directories.
- Verify data provenance and local paths before executing a notebook.
- The local lab environment is not automatically recreated by cloning this repository.
- A successful notebook execution on another machine does not, by itself, reproduce the reported result.

This repository does not claim a one-command, independently verified reproduction of every experiment.

## 12. Data and artifact policy

This repository is intended to share reviewed source code, notebooks, documentation, selected figures, and approved aggregate results—not unrestricted copies of research datasets or model artefacts.

Do not commit or redistribute the following without explicit permission and a documented licence basis:

- UCF-Crime or XD-Violence videos and extracted frames;
- third-party weapon-image datasets or redistributed copies;
- annotation files whose terms do not permit redistribution;
- sealed test membership lists or test media;
- pretrained or fine-tuned model weights unless redistribution is permitted;
- cached arrays, feature archives, private run outputs, or credentials.

The project has identified these Hugging Face destinations for separate artifact management:
- Model destination: [MOUcat/weapon-detection-thesis-model](https://huggingface.co/MOUcat/weapon-detection-thesis-model)
- Dataset destination: [MOUcat/weapon-detection-thesis-dataset](https://huggingface.co/MOUcat/weapon-detection-thesis-dataset)

These links are informational; they do not assert that a particular model or dataset version is currently available, public, or approved for redistribution.

The root `.gitignore` is not a complete security or privacy audit. It does not remove files already tracked or committed, rewrite Git history, inspect file contents, or control uploads made through the GitHub website. Review the full repository history before publishing additional data or artefacts.

## 13. Responsible use

This project is for academic research and evaluation. It should not be used as the sole basis for:
- identifying, accusing, or profiling individuals;
- dispatching law enforcement or emergency services;
- making automated decisions about a person's intent or dangerousness;
- replacing trained human review;
- claiming that a scene is safe because the model predicts Normal.

False positives, missed detections, domain shift, class imbalance, and unknown-event failures can have serious consequences. Any future real-world study would require representative data, independent annotation, privacy and legal review, human oversight, and a new validation protocol.

## 14. Citation and attribution

If you use this repository, cite the project and the original datasets, pretrained models, and software on which your use depends. Dataset and model attribution requirements are not replaced by citing this repository.

**Project:** *Risk Analysis in Smart Surveillance for Enhancing Public Security — Detailed Combined Report, Phase 1 and Phase 2.*

**Institution:** Department of Computer Science and Engineering, University of Asia Pacific.

Consult the original dataset and model publications for canonical citations and licence terms. No third-party dataset or model is relicensed by this repository.
