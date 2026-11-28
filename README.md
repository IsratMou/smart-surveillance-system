# Smart Surveillance System

### Thesis project: multi-stage analysis of surveillance video

**Author:** Israt Jahan Mou  
**Project status:** Experimental work closed; results and limitations are being documented.

> This is a research prototype, not a validated safety or deployment system. The behaviour-recognition target was **not met**, but the experiments produced useful findings about model transfer, data and fusion.

## Project overview

The project studies three connected modules:

1. **Weapon detection (M1):** A YOLO11m detector identifies seven weapon categories in images and is also applied to permitted development videos.
2. **Behaviour recognition (M2):** Video Swin and CLIP are used for 14-class behaviour recognition.
3. **Fusion and tier assessment (M3):** Behaviour scores alone are compared with behaviour scores plus out-of-fold-aligned applied detector scores. The resulting LOW, MEDIUM and HIGH categories are analysed alongside simple rule-based baselines.

**Important:** The three tiers are rule-based coarsenings of behaviour labels, not human-verified risk labels. Their scores must not be compared directly with the 14-class behaviour score. They do not establish real-world risk or system safety.

## Project status

| Module | Status | Main finding |
|---|---|---|
| M1 — Weapon detection | Frozen | Strong image-domain test result, but the applied detector's any-weapon flag was saturated on the video development set. |
| M2 — Behaviour recognition | Frozen | The 14-class macro-F1 target was not met. |
| M3 — Fusion and tier assessment | Closed | Adding weapon scores did not produce a reliable improvement across five seeds. |

## Data and evaluation

| Source | Use in this project |
|---|---|
| Roboflow `weapon-detection-smvsm` v7 | After duplicate removal: 35,543 weapon images — 24,881 training, 5,319 validation and 5,343 test images. The image test is separate from the UCF video test. |
| UCF-Crime action-recognition subset | 532 development videos across 14 classes. The separate official fold-1 test contains 168 videos. Five internal development folds were used for the reported out-of-fold results. |
| ShanghaiTech | Original-training normal videos supported the binary Head B in eligible M2 experiments only. They were not added as a new behaviour class. |
| UCA captions | Training annotations were examined for feasibility; they were not used to retrain M2. Test annotations were not downloaded. |

The official UCF action-recognition protocol has four folds; the five internal development folds are a different partitioning. Dataset access, attribution and redistribution are subject to the original sources' terms.

## Main results

### M1 — Weapon detection

On the separate weapon-image test set, the detector achieved **0.9085 mAP50** and **0.5955 mAP50–95**. These are object-detection metrics, not video classification accuracy.

When the detector was applied to the 532 UCF development videos, the chosen any-weapon flag was active on **532/532** videos, including all **38/38** videos labelled Normal. This shows flag saturation and a limitation in this transfer setting. A Normal behaviour label is not a ground-truth weapon annotation, so these flags cannot all be called false positives. This finding also does not prove that all continuous detector scores contain no information.

### M2 — Behaviour recognition

| Evaluation | Result |
|---|---:|
| Pooled five-fold development out-of-fold macro-F1, 14 classes | **0.282549** |
| Pooled five-fold development out-of-fold accuracy | **0.295113 (157/532)** |
| Predefined macro-F1 target | **0.50–0.70 — not met** |

Macro-F1 and accuracy are different metrics. These are development results, not scores on the separate UCF test.

### M3 — Fusion and rule-based tiers

On the rule-based tier task, the original seed produced a **+0.017968** macro-F1 difference when weapon scores were added to the behaviour-only baseline. The paired bootstrap confidence interval for that difference was **[−0.023398, +0.059039]**. Across five seeds, the mean difference was **−0.002019**, with an improvement in **2 of 5** seeds. The evidence therefore does not support a reliable weapon-enabled gain in this experiment.

The primary simple rule scored **0.495637** macro-F1. A secondary simple rule scored **0.507525**, higher than all ten trained baseline and fusion runs in the five-seed comparison. This is a useful baseline for these rule-derived categories, not proof of real-world risk performance.

### Historical UCF test result

An earlier pinned **A2 model** was evaluated once and independently audited on the separate 168-video official fold-1 test: **0.202381 accuracy (34/168)** and **0.193714 macro-F1**. This historical result is separate from the later five-fold development result above. The test is **now sealed** and must not be reopened, rescored or used for further tuning.

## Limitations

- Two confirmed near-duplicate sequence groups crossed official folds; other candidates remain unresolved. Complete source separation has not been established.
- Source separation between the weapon-image dataset and UCF videos is unverified.
- UCA timeline coverage was an exploratory feasibility measure, not a validated measurement of label-noise removal.
- The risk tiers are derived from behaviour rules rather than independently verified risk labels.
- These results do not establish deployment readiness or a safety guarantee.

## Project folders

The local project workspace uses the following module folders. The files currently visible on GitHub may differ until individual updates have been reviewed and committed.

```text
smart-surveillance-system/
├── README.md
├── .gitignore
├── weapon_detection/          # M1 code and notebooks
├── behavior_recognition/      # M2 code and notebooks
├── risk_assessment/           # M3 code and notebooks
└── phase2/                    # Phase-2 materials, where included
```

## Environment and use

The work uses Python and Jupyter, with machine-learning tools including PyTorch, Ultralytics, Video Swin and CLIP. Exact dependencies, versions, paths, data access and frozen artifacts must be checked against the lab environment and the relevant notebooks. A complete, independently verified reproduction setup is **not yet claimed**.

Do not run all notebooks or rerun the closed experiments. Review notebook source and saved outputs before sharing: outputs can contain private paths, identifiers, images or credentials.

## Repository and artifact policy

- GitHub is intended for **reviewed code, notebooks, documentation, configurations and approved aggregate results**.
- Raw datasets, extracted frames, videos, dataset split or membership lists, checkpoints, cached arrays, training runs and credentials should not be added by default.
- Small JSON or configuration files are not automatically safe; review their contents and sharing permissions individually.
- The root `.gitignore` is a preventive aid for matching **untracked** files. It does not remove files already tracked or committed, clean earlier history, inspect file contents, or control direct browser uploads. Nested ignore rules may also change its effect.

The existing Hugging Face destinations identified for later artifact review are:

- **Model-related destination:** `MOUcat/weapon-detection-thesis-model`
- **Dataset destination:** `MOUcat/weapon-detection-thesis-dataset`

Their current contents, type and access settings have not been independently verified. Mentioning them does not mean an artifact is already available. Before uploading any model, dataset or derivative — even to a private repository — check ownership, source licences, permissions, privacy, attribution and provenance. Sealed-test membership and media must not be shared.

## Academic use and attribution

This repository records a thesis research project and its limitations. Cite the original data sources, pretrained models, software and licences where required. Third-party assets are not automatically licensed by this README.
