"""Shared config + helpers for the weapon_detection module.

Every notebook in this folder starts with:  from common import *
That keeps paths, class names and helpers identical everywhere (no copy-paste drift).
Rule: never edit paths/classes inside notebooks - edit this file only.
"""
from pathlib import Path
import json
import random
import numpy as np

SEED = 42
CLASSES = ["Gun", "Pistol", "Knife", "Sword", "Axe", "Sickle", "Traditional Cleaver"]
NO_WEAPON = 7          # index in the 8-wide weapon one-hot (§5)
AGG_THRESH = 0.10      # aggregation threshold for fusion (§5)
IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

PROJECT = Path(__file__).resolve().parent  # weapon_detection/
RAW = PROJECT / "raw"
DEDUP = PROJECT / "dedup"
SPLITS = PROJECT / "splits"
RUNS = PROJECT / "runs"
FRAMES = PROJECT / "video_frames"
ART = PROJECT / "artifacts"
VIDTEST = PROJECT / "video_weapon_test"


def ensure_dirs():
    for d in [PROJECT, RAW, DEDUP, SPLITS, RUNS, FRAMES, ART, VIDTEST]:
        d.mkdir(parents=True, exist_ok=True)


def set_seed(seed=SEED):
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch
        torch.manual_seed(seed)
    except ImportError:
        pass


def label_path(img):
    """Find the YOLO .txt for an image (roboflow layouts vary)."""
    img = Path(img)
    cand = img.with_suffix(".txt")
    if cand.exists():
        return cand
    sib = img.parent.parent / "labels" / (img.stem + ".txt")
    if sib.exists():
        return sib
    sib2 = img.parent / "labels" / (img.stem + ".txt")
    return sib2 if sib2.exists() else None


def group_key(p):
    """Source-image group: roboflow augmented copies contain '.rf.'."""
    return Path(p).stem.split(".rf")[0]


def save_json(obj, path):
    path = Path(path)
    path.write_text(json.dumps(obj, indent=2))
    return path


ensure_dirs()
