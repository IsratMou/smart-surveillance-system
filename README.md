# Risk Analysis in Smart Surveillance for Enhancing Public Security

**University:** University of Asia Pacific, Dept. of CSE  
**Team:** Ibrahim Hasan (22201142), Faizun Nesa (22201139), Israt Jahan Mou (22201129)

## Overview

This repository contains the complete, reproducible codebase and experimental pipeline for a three-module multimodal surveillance video analysis thesis. The system is designed to evaluate whether weapon detection and behavior recognition can be reliably fused to estimate real-world risk tiers (LOW / MEDIUM / HIGH) on the UCF-Crime dataset.

## System Architecture

The pipeline is divided into three distinct modules:

1. **Module 1 — Weapon Detection (YOLO11m):** 
   A 7-class weapon detector trained on static imagery. When applied to surveillance video (CCTV), it exposes a documented cross-domain transfer failure.
2. **Module 2 — Behaviour Recognition (Video Swin + CLIP):** 
   A 14-class action recognition model utilizing `swin3d_t` and frozen CLIP embeddings. 
3. **Module 3 — Risk Fusion (Tabular MLP):** 
   A pre-registered fusion ablation evaluating the addition of weapon features to behavior features, alongside a 0-parameter analytic baseline.

## Key Findings

* **M1 (Weapon Domain Shift):** While achieving an mAP50 of 0.915 on static product photos, the detector flags 100% of CCTV videos (including 38 normal videos) and exhibits near-chance semantic alignment (AUC 0.56).
* **M2 (Behaviour Ceiling):** 14-class pooled OOF Macro-F1 reached **0.2825** (target 0.50–0.70 not met). This is consistent with published transformer baselines on UCF-Crime (10–25%).
* **M3 (Fusion Non-Robustness):** A single-seed run showed a weapon gain of **+0.018**. However, a 5-seed pre-registered replication yielded a mean delta of **−0.002** (positive in only 2/5 seeds, with the original seed being the maximum). 
* **Analytic Baseline:** A zero-parameter rule (summing behavior probabilities within the taxonomy) scored **0.5075**, beating all ten trained neural fusion models. This proves the fusion head was never the bottleneck; the limit is upstream in the behavior model.

## Repository Structure

* `weapon_detection/` — M1 training, export, and diagnostic notebooks.
* `behavior_recognition/` — M2 preprocessing, 5-fold cross-validation, and video clip caching.
* `risk_assessment/` — M3 feature pairing, pre-registration, multi-seed fitting, and analytic baseline.
* `behavior_recognition/thesis_context/` — Full thesis context, handoff documents, and detailed audit chains.

## Data & Model Weights

Due to GitHub file size limits and dataset licensing, raw videos, heavy model weights (`.pt`), and large clip caches are **not** included in this repository.

* **Model Checkpoints & Artifacts:** Available on [Hugging Face Models](https://huggingface.co/MOUcat/weapon-detection-thesis-model).
* **Dataset Manifests & Frozen Splits:** Available on [Hugging Face Datasets](https://huggingface.co/datasets/MOUcat/weapon-detection-thesis-dataset).

## Reproducibility & Safeguards

* The official action-recognition test set (`test_001.txt`, 168 videos) was **sealed** and never opened, scored, or inspected during Module 3.
* The methodology was pre-registered before fitting. All outputs are hash-pinned (SHA-256) and can be verified against the manifest logs.
* Rule-derived targets (LOW/MEDIUM/HIGH) are documented as a deterministic coarsening of the 14 behavior classes, **not** ground-truth risk labels.

## Environment Setup

The pipeline was developed and executed on a Windows lab machine using Python 3.12 and PyTorch 2.14.1+cu126 with an NVIDIA RTX 4080 (16 GB).

```bash
# Clone the repository
git clone https://github.com/IsratMou/smart-surveillance-system.git
cd smart-surveillance-system

# Create and activate virtual environment (Windows)
python -m venv .venv
.\.venv\Scripts\activate

# Install dependencies (ensure PyTorch is installed according to your CUDA version first)
pip install torch torchvision numpy pandas scikit-learn opencv-python matplotlib
