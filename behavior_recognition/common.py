"""Shared paths, reproducibility constants, and UCF-Crime class metadata.

This file belongs in the behavior_recognition module root, beside its notebooks.
It deliberately creates no directories and imports no heavyweight ML packages.
"""

from pathlib import Path


# -----------------------------------------------------------------------------
# Project/module paths
# -----------------------------------------------------------------------------
MODULE_DIR = Path(__file__).resolve().parent
PROJECT = MODULE_DIR.parent
DATA = MODULE_DIR / "data"
UCF_ROOT = DATA / "ucf_crime"
DOWNLOADS = UCF_ROOT / "downloads"
RAW = UCF_ROOT / "raw"
METADATA = UCF_ROOT / "metadata"
SPLITS = METADATA / "Action_Regnition_splits"  # spelling as in the official archive
RUNS = MODULE_DIR / "runs"
ART = MODULE_DIR / "artifacts"
MANIFESTS = UCF_ROOT / "manifests"


# -----------------------------------------------------------------------------
# Reproducibility
# -----------------------------------------------------------------------------
SEED = 42


# -----------------------------------------------------------------------------
# UCF-Crime event-recognition labels
# Preserve the official ClassIDs.txt order and directory spellings.
# Original UCF IDs are 1-based; model indices below are 0-based.
# -----------------------------------------------------------------------------
CLASS_DIRS = (
    "Abuse",
    "Arrest",
    "Arson",
    "Assault",
    "Burglary",
    "Explosion",
    "Fighting",
    "Normal_Videos_event",
    "RoadAccidents",
    "Robbery",
    "Shooting",
    "Shoplifting",
    "Stealing",
    "Vandalism",
)

CLASS_NAMES = (
    "Abuse",
    "Arrest",
    "Arson",
    "Assault",
    "Burglary",
    "Explosion",
    "Fighting",
    "Normal",
    "Road Accident",
    "Robbery",
    "Shooting",
    "Shoplifting",
    "Stealing",
    "Vandalism",
)

NUM_CLASSES = len(CLASS_DIRS)
CLASS_DIR_TO_IDX = {class_dir: idx for idx, class_dir in enumerate(CLASS_DIRS)}
IDX_TO_CLASS_DIR = {idx: class_dir for class_dir, idx in CLASS_DIR_TO_IDX.items()}
IDX_TO_CLASS_NAME = {idx: CLASS_NAMES[idx] for idx in range(NUM_CLASSES)}

UCF_CLASS_ID_1BASED = {
    class_dir: original_id for original_id, class_dir in enumerate(CLASS_DIRS, start=1)
}
UCF_CLASS_ID_TO_IDX = {
    original_id: original_id - 1 for original_id in UCF_CLASS_ID_1BASED.values()
}


# -----------------------------------------------------------------------------
# Video/split locations
# -----------------------------------------------------------------------------
VIDEO_PART_DIRS = tuple(RAW / f"Anomaly-Videos-Part-{part}" for part in range(1, 5))
NORMAL_VIDEO_DIR = RAW / "Normal_Videos_event"
CLASS_IDS_FILE = SPLITS / "ClassIDs.txt"
TRAIN_SPLIT_FILES = tuple(SPLITS / f"train_{fold:03d}.txt" for fold in range(1, 5))
TEST_SPLIT_FILES = tuple(SPLITS / f"test_{fold:03d}.txt" for fold in range(1, 5))
