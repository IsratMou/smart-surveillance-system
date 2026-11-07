# CELL BUILD: T37-v1 (CONF-F234-v1 four-fold confirmation trainer; folds 2-4 x arms A3/A2/A4)
# Self-contained. Paste this entire file into ONE new cell and run only that cell.
# ONE JOB PER EXECUTION: it auto-selects the first job in the locked queue whose run
# directory does not yet exist, trains only that job, then stops. Paste it again in a
# NEW cell for the next job. It never overwrites, renames or deletes an existing run.
# CONSENT=True trains after all read-only preflight gates pass. No test clip is tensorized or scored.
# Writes only inside the ONE new runs/fold<F>_conf_v1_<arm> directory for the selected job.
# Recipes are carried over UNCHANGED from the audited ABL-F1-v1 arms:
#   A3 = partial freeze P2 (freeze patch_embed, features[0..3]; train features[4..6], norm, head)
#   A2 = backbone_lr 3e-5 (everything else identical to D2)
#   A4 = training label_smoothing 0.1 (validation stays hard-label 0.0)
# Protocol: CONF-F234-v1, SHA-locked BEFORE any confirmation run. Validation-only.
# The official test split is NEVER opened. No new data, no retuning, no gate lowering.

CELL_BUILD = "T37-v1"
print("CELL BUILD: %s (CONF-F234-v1 confirmation trainer; grid16 train / fixed eval_P2 val; test excluded)" % CELL_BUILD)

import csv
import gc
import hashlib
import json
import math
import os
import random
import shutil
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
import torchvision
from torch import nn
from torchvision.models.video import Swin3D_T_Weights, swin3d_t

# ------------------------------------------------------------------ fixed contract
CONSENT = True
BUILD = CELL_BUILD
PROTOCOL_SHA = "f699905b9b2de269c4f16a8cd2cadc4588537bd352c558d065dc90bfcec63c16"
SOURCE_ABL_SHA = "6a14b8f3396f6b02d852cc87d54ef70a0770ca49e690a19effe04d6e4b0c2d4e"
CLARIFICATION_SHA = "0ec44def75217fdc43b9e6109ba6067d6dab63edb93d60af9e2856965e042078"
A3_FROZEN_MODULES = ["patch_embed", "features[0]", "features[1]", "features[2]", "features[3]"]
A3_TRAINABLE_MODULES = ["features[4]", "features[5]", "features[6]", "norm", "head"]
EXPECTED_TOTAL_PARAMS = 27861236
EXPECTED_HEAD_TENSORS = 2
SEED = 42
ROOT = Path(r"D:\mou-129\thesis_project\behavior_recognition")
DATA = ROOT / "data" / "ucf_crime"
MANI = DATA / "manifests"
INDEX = MANI / "clip_index_v1.csv"
SPEC = MANI / "preprocessing_spec_v2_frozen.json"
LOCK = MANI / "training_budget_v1.json"
GRID = DATA / "clips_grid16_v1"
P2 = DATA / "clips_P2_v1"

# ------------------------------------------------- CONF-F234-v1 locked job queue
# Arm-major, A3 first, so an interrupted schedule still yields one fully confirmed arm.
JOB_QUEUE = [
    {"arm": "A3", "fold": 2, "dir": "fold2_conf_v1_a3"},
    {"arm": "A3", "fold": 3, "dir": "fold3_conf_v1_a3"},
    {"arm": "A3", "fold": 4, "dir": "fold4_conf_v1_a3"},
    {"arm": "A2", "fold": 2, "dir": "fold2_conf_v1_a2"},
    {"arm": "A2", "fold": 3, "dir": "fold3_conf_v1_a2"},
    {"arm": "A2", "fold": 4, "dir": "fold4_conf_v1_a2"},
    {"arm": "A4", "fold": 2, "dir": "fold2_conf_v1_a4"},
    {"arm": "A4", "fold": 3, "dir": "fold3_conf_v1_a4"},
    {"arm": "A4", "fold": 4, "dir": "fold4_conf_v1_a4"},
]
# Audited D2 baselines for the confirmation folds (never rerun; comparison targets only).
FOLD_PINS = {
    2: {"train_candidates": 5930, "val_clips": 414, "short_pools": 98,
        "val_fp": "f1f83fb6aa8d301b", "baseline_f1": 0.354166666666667, "baseline_correct": 20},
    3: {"train_candidates": 5987, "val_clips": 409, "short_pools": 91,
        "val_fp": "a3143a42a18ae038", "baseline_f1": 0.343031571603000, "baseline_correct": 19},
    4: {"train_candidates": 5959, "val_clips": 427, "short_pools": 91,
        "val_fp": "e2080699d3aaec54", "baseline_f1": 0.246887239744383, "baseline_correct": 14},
}
ARM_NAME = {"A3": "partial_freeze_P2", "A2": "backbone_lr_3e5", "A4": "label_smoothing_0.1"}
ARM_CHANGE = {
    "A3": "partial_freeze: freeze patch_embed, features[0..3]; train features[4..6], norm, head",
    "A2": "backbone_lr: 1e-4 -> 3e-5",
    "A4": "training cross-entropy label_smoothing: 0.0 -> 0.1 (validation stays 0.0)",
}
ARM_SOURCE_RUN = {"A3": "runs/fold1_abl_v1_a3_partial_freeze",
                  "A2": "runs/fold1_abl_v1_a2_backbone_lr3e5",
                  "A4": "runs/fold1_abl_v1_a4_label_smoothing"}
ARM_SOURCE_BUILD = {"A3": "T29-v1", "A2": "T26-v1", "A4": "T31-v1"}
ARM_SOURCE_AUDIT = {"A3": "T30-v1 57/57", "A2": "T27-v1 46/46", "A4": "T33-v1 62/62"}

print("\nCONF-F234-v1 JOB QUEUE (protocol SHA %s)" % PROTOCOL_SHA[:16])
_selected = None
for _i, _j in enumerate(JOB_QUEUE, start=1):
    _exists = (ROOT / "runs" / _j["dir"]).exists()
    print("  %d/9  %-3s fold %d  %-22s %s" %
          (_i, _j["arm"], _j["fold"], _j["dir"], "DONE (preserved)" if _exists else "pending"))
    if not _exists and _selected is None:
        _selected = dict(_j, index=_i)
if _selected is None:
    raise SystemExit("ALL 9 CONF-F234-v1 JOBS ALREADY EXIST. Nothing to train; nothing was changed. "
                     "Run the read-only confirmation audit/summary instead.")
JOB = _selected
ARM = JOB["arm"]
FOLD = JOB["fold"]
RUN = ROOT / "runs" / JOB["dir"]
print("\nSELECTED JOB %d/9: %s on fold %d -> %s" % (JOB["index"], ARM, FOLD, RUN))
print("  one-factor change: %s" % ARM_CHANGE[ARM])
print("  carried over unchanged from %s (%s, audited %s)" %
      (ARM_SOURCE_RUN[ARM], ARM_SOURCE_BUILD[ARM], ARM_SOURCE_AUDIT[ARM]))

# ------------------------------------------------- arm-specific settings (no retuning)
BACKBONE_LR = 3e-5 if ARM == "A2" else 1e-4
LABEL_SMOOTHING = 0.1 if ARM == "A4" else 0.0
VAL_LABEL_SMOOTHING = 0.0                      # validation is ALWAYS hard-label
FREEZE_P2 = (ARM == "A3")
EXPECTED_TRAINABLE_PARAMS = 26321750 if FREEZE_P2 else 27861236
EXPECTED_FROZEN_PARAMS = 1539486 if FREEZE_P2 else 0
EXPECTED_TRAINABLE_BACKBONE_TENSORS = 109 if FREEZE_P2 else 171
# A4 smoothed cross-entropy has a strictly positive floor; training loss must respect it.
if LABEL_SMOOTHING > 0.0:
    _pt = 1.0 - LABEL_SMOOTHING + LABEL_SMOOTHING / 14.0
    _po = LABEL_SMOOTHING / 14.0
    LS_FLOOR = -(_pt * math.log(_pt) + 13.0 * _po * math.log(_po))
else:
    LS_FLOOR = 0.0

# ------------------------------------------------- fold-specific pins
EXPECTED_TRAIN_CANDIDATES = FOLD_PINS[FOLD]["train_candidates"]
EXPECTED_VAL_CLIPS = FOLD_PINS[FOLD]["val_clips"]
EXPECTED_SHORT_POOLS = FOLD_PINS[FOLD]["short_pools"]
EXPECTED_VAL_FINGERPRINT = FOLD_PINS[FOLD]["val_fp"]
BASELINE_F1 = FOLD_PINS[FOLD]["baseline_f1"]
BASELINE_CORRECT = FOLD_PINS[FOLD]["baseline_correct"]

INDEX_SHA = "53c84499e9d870916fd16e3421038780e3601303eb7268e96d279b6ebcdda596"
SPEC_SHA = "e622591da2f27c0b2e30fb0518f786a4b8e1436902f81097fe55b0dd4af31f53"
LOCK_SHA = "a8c90cf59a0163baef74630dd57aee0da917952af31deb0cb20128de3a26ac7b"
GRID_MANIFEST_SHA = "788d9e1391c643c8ab150d430d3d27d566ceaf01e40a290da20407abab09c62b"
P2_MANIFEST_PREFIX = "4f4d402c"  # full hash is read from P2 state and cross-checked against the lock

CLASSES = sorted([
    "Abuse", "Arrest", "Arson", "Assault", "Burglary", "Explosion", "Fighting",
    "Normal_Videos_event", "RoadAccidents", "Robbery", "Shooting", "Shoplifting",
    "Stealing", "Vandalism",
])
CLASS_TO_IDX = {c: i for i, c in enumerate(CLASSES)}
N_CLASSES = 14
CLIP_SHAPE = (16, 224, 224, 3)  # cached THWC, uint8, OpenCV BGR
SHARD_SIZE = 256
N_PER_VIDEO = 8
BATCH_SIZE = 4
VAL_BATCH_SIZE = 4
ACCUMULATION = 1
EPOCHS = 50
WARMUP_EPOCHS = 3
PATIENCE = 10
HEAD_LR = 1e-3
WEIGHT_DECAY = 0.05
WEIGHTS_TAG = "KINETICS400_V1"
KINETICS_SHA = "7615ae035996b65eb38dad437ae533d2dfcd36f9f89d28c0f0fa7bfb8e6b3130"
EXPECTED_TRAIN_VIDEOS = 476
EXPECTED_VAL_VIDEOS = 56
EXPECTED_DRAWS = EXPECTED_TRAIN_VIDEOS * N_PER_VIDEO  # 3808
EXPECTED_STEPS = EXPECTED_DRAWS // BATCH_SIZE         # 952
MIN_FREE_VRAM_GIB = 8.0
MIN_FREE_DISK_GIB = 1.0

INDEX_COLS = ["video", "class", "policy", "clip_idx", "lattice_k", "start_frame", "end_frame",
              "start_sec", "n_full", "clips_in_policy", "nb_frames", "duration_sec",
              "role_f1", "role_f2", "role_f3", "role_f4"]
MANI_COLS = ["shard", "slot", "video", "class", "clip_idx", "start_frame", "end_frame", "n_full",
             "clips_in_policy", "role_f1", "role_f2", "role_f3", "role_f4", "sha256"]


# ------------------------------------------------------------------ small utilities
def sha_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def sha_obj(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def atomic_json(path, obj):
    tmp = Path(str(path) + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, sort_keys=True, allow_nan=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def require(cond, message):
    if not cond:
        raise RuntimeError("REFUSED: " + message)


def read_index():
    with open(INDEX, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        require(rd.fieldnames == INDEX_COLS, "frozen index header changed")
        return list(rd)


def verify_cache(cache_dir, manifest_name, expected_build, expected_policy, expected_n,
                 expected_shards, expected_total_bytes, expected_manifest_bytes,
                 index_rows, manifest_pin=None, manifest_prefix=None):
    """Read-only integrity check. Whole shard files are hashed; no test clip is tensorized."""
    state_path = cache_dir / "state.json"
    manifest_path = cache_dir / manifest_name
    require(state_path.is_file() and manifest_path.is_file(), "missing state/manifest in %s" % cache_dir)
    state = read_json(state_path)
    require(state.get("build") == expected_build and state.get("complete") is True,
            "unexpected/incomplete state in %s" % cache_dir)
    require(state.get("policy") == expected_policy, "wrong policy in %s" % cache_dir)
    require(state.get("index_sha256") == INDEX_SHA and state.get("spec_sha256") == SPEC_SHA,
            "cache frozen-input pins differ in %s" % cache_dir)
    require(state.get("n_clips") == expected_n and state.get("n_shards") == expected_shards,
            "clip/shard count differs in %s" % cache_dir)
    require(tuple(state.get("clip_shape", [])) == CLIP_SHAPE and state.get("dtype") == "uint8",
            "clip shape/dtype differs in %s" % cache_dir)
    require(state.get("shard_size") == SHARD_SIZE and state.get("interpolation") == "INTER_AREA",
            "shard size/interpolation differs in %s" % cache_dir)
    require(manifest_path.stat().st_size == expected_manifest_bytes, "manifest byte size differs in %s" % cache_dir)
    manifest_sha = sha_file(manifest_path)
    require(manifest_sha == state.get("manifest_sha256"), "manifest SHA differs from state in %s" % cache_dir)
    if manifest_pin is not None:
        require(manifest_sha == manifest_pin, "manifest SHA differs from pinned audit in %s" % cache_dir)
    if manifest_prefix is not None:
        require(manifest_sha.startswith(manifest_prefix), "manifest SHA prefix differs in %s" % cache_dir)

    policy_index = {}
    for r in index_rows:
        if r["policy"] != expected_policy:
            continue
        key = (r["video"], int(r["clip_idx"]))
        require(key not in policy_index, "duplicate frozen index key in %s" % expected_policy)
        policy_index[key] = r
    require(len(policy_index) == expected_n, "frozen index count differs for %s" % expected_policy)

    shards = state.get("shards", [])
    require(len(shards) == expected_shards, "shard record count differs in %s" % cache_dir)
    total_bytes = 0
    total_clips = 0
    for k, rec in enumerate(shards):
        name = "shard_%04d.npy" % k
        path = cache_dir / name
        n_here = min(SHARD_SIZE, expected_n - k * SHARD_SIZE)
        require(rec.get("file") == name and path.is_file(), "missing/out-of-order shard %s" % name)
        require(path.stat().st_size == rec.get("bytes") and rec.get("n_clips") == n_here,
                "shard size/count differs: %s" % name)
        require(sha_file(path) == rec.get("sha256"), "shard SHA mismatch: %s" % name)
        arr = np.load(path, mmap_mode="r", allow_pickle=False)
        require(tuple(arr.shape) == (n_here,) + CLIP_SHAPE and arr.dtype == np.uint8,
                "shard shape/dtype mismatch: %s" % name)
        del arr
        total_bytes += path.stat().st_size
        total_clips += n_here
    require(total_clips == expected_n and total_bytes == expected_total_bytes == state.get("total_bytes"),
            "total clips/bytes differ in %s" % cache_dir)
    require(sum(int(r.get("frames_short", 0)) for r in shards) == 0, "short clips recorded in %s" % cache_dir)

    rows = []
    seen = set()
    with open(manifest_path, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        require(rd.fieldnames == MANI_COLS, "cache manifest header changed in %s" % cache_dir)
        for i, m in enumerate(rd):
            key = (m["video"], int(m["clip_idx"]))
            require(key not in seen and key in policy_index, "duplicate/unmatched manifest key in %s" % cache_dir)
            seen.add(key)
            ix = policy_index[key]
            for col in ("class", "start_frame", "end_frame", "n_full", "clips_in_policy",
                        "role_f1", "role_f2", "role_f3", "role_f4"):
                require(str(m[col]) == str(ix[col]), "manifest/index mismatch %s in %s" % (col, cache_dir))
            k, slot = divmod(i, SHARD_SIZE)
            require(m["shard"] == "shard_%04d.npy" % k and int(m["slot"]) == slot,
                    "manifest slot ordering differs in %s" % cache_dir)
            require(int(m["end_frame"]) - int(m["start_frame"]) == 16, "non-16-frame row in %s" % cache_dir)
            require(len(m["sha256"]) == 64, "bad per-clip SHA field in %s" % cache_dir)
            m["clip_idx"] = int(m["clip_idx"])
            m["slot"] = slot
            m["n_full"] = int(m["n_full"])
            m["clips_in_policy"] = int(m["clips_in_policy"])
            m["cache_key"] = expected_policy
            rows.append(m)
    require(len(rows) == expected_n and seen == set(policy_index), "manifest coverage differs in %s" % cache_dir)
    print("  VERIFIED %-8s %5d clips | %2d shards | %14s B | manifest %s" %
          (expected_policy, expected_n, expected_shards, "{:,}".format(total_bytes), manifest_sha[:16]))
    return state, manifest_sha, rows


def build_pools(grid_rows, p2_rows):
    train = defaultdict(list)
    val = defaultdict(list)
    train_class = {}
    val_class = {}
    for r in grid_rows:
        if r["role_f%d" % FOLD] != "train":
            continue
        train[r["video"]].append(r)
        prior = train_class.setdefault(r["video"], r["class"])
        require(prior == r["class"], "inconsistent train class")
    for r in p2_rows:
        if r["role_f%d" % FOLD] != "val":
            continue
        val[r["video"]].append(r)
        prior = val_class.setdefault(r["video"], r["class"])
        require(prior == r["class"], "inconsistent val class")
    for v in train:
        train[v].sort(key=lambda r: r["clip_idx"])
    for v in val:
        val[v].sort(key=lambda r: r["clip_idx"])
    require(len(train) == EXPECTED_TRAIN_VIDEOS and len(val) == EXPECTED_VAL_VIDEOS, "fold-%d video counts differ" % FOLD)
    require(sum(map(len, train.values())) == EXPECTED_TRAIN_CANDIDATES, "fold-%d grid16 train candidate count differs" % FOLD)
    require(sum(map(len, val.values())) == EXPECTED_VAL_CLIPS, "fold-%d eval_P2 val clip count differs" % FOLD)
    require(not (set(train) & set(val)), "fold-%d train/val video overlap" % FOLD)
    require(Counter(train_class.values()) == Counter({c: 34 for c in CLASSES}), "train class balance differs")
    require(Counter(val_class.values()) == Counter({c: 4 for c in CLASSES}), "val class balance differs")
    for v, rs in train.items():
        require(len(rs) == min(16, rs[0]["n_full"]), "grid16 cap differs for %s" % v)
        require(len({r["clip_idx"] for r in rs}) == len(rs), "duplicate grid16 candidate")
    for v, rs in val.items():
        require(len(rs) == min(8, rs[0]["n_full"]), "eval_P2 cap differs for %s" % v)
        require(len({r["clip_idx"] for r in rs}) == len(rs), "duplicate eval_P2 candidate")
    return dict(train), dict(val), train_class, val_class


def sample_epoch(train_by_video, seed):
    """Exact T14-v1 selection rule. Returns metadata records, not pixels."""
    rng = np.random.default_rng(seed)
    picked = []
    for video in sorted(train_by_video):
        pool = train_by_video[video]
        replace = len(pool) < N_PER_VIDEO
        ix = rng.choice(len(pool), size=N_PER_VIDEO, replace=replace)
        picked.extend(pool[int(j)] for j in ix)
    return picked


def audit_epoch_draws(draws, train_by_video, train_class, val_videos, epoch, previous_draws=None):
    require(len(draws) == EXPECTED_DRAWS, "wrong epoch draw count")
    per_video = defaultdict(list)
    per_class = Counter()
    for r in draws:
        v, c = r["video"], r["clip_idx"]
        require(v in train_by_video and v not in val_videos, "non-train video sampled")
        require(any(p["clip_idx"] == c for p in train_by_video[v]), "sample outside candidate pool")
        per_video[v].append(c)
        per_class[train_class[v]] += 1
    require(set(per_video) == set(train_by_video), "not every train video sampled")
    require(per_class == Counter({c: 272 for c in CLASSES}), "class exposure is not 272/video-epoch")
    duplicates = 0
    short = 0
    for v, vals in per_video.items():
        pool = train_by_video[v]
        require(len(vals) == N_PER_VIDEO, "not exactly 8 draws for %s" % v)
        if len(pool) >= N_PER_VIDEO:
            require(len(set(vals)) == N_PER_VIDEO, "replacement used for a pool >=8")
        else:
            short += 1
            duplicates += N_PER_VIDEO - len(set(vals))
    require(short == EXPECTED_SHORT_POOLS, "fold-%d short-pool count changed" % FOLD)
    changed_long = 0
    if previous_draws is not None:
        prev = defaultdict(list)
        for r in previous_draws:
            prev[r["video"]].append(r["clip_idx"])
        for v, pool in train_by_video.items():
            if len(pool) >= N_PER_VIDEO and per_video[v] != prev[v]:
                changed_long += 1
        require(changed_long > 0, "sampler did not change between epochs")
    return {
        "epoch": epoch, "seed": SEED + epoch, "draws": len(draws), "short_videos": short,
        "duplicate_draws": duplicates, "changed_long_videos_vs_previous": changed_long,
        "selection_sha256": sha_obj([(r["video"], r["clip_idx"]) for r in draws]),
    }


def open_mmaps(cache_dir, state, cache_key, holder):
    holder[cache_key] = {}
    for rec in state["shards"]:
        holder[cache_key][rec["file"]] = np.load(cache_dir / rec["file"], mmap_mode="r", allow_pickle=False)


def close_mmaps(holder):
    for maps in holder.values():
        maps.clear()
    holder.clear()
    gc.collect()


def make_batch(records, mmaps, mean, std, device):
    """Per-batch BGR->RGB, THWC->CTHW, /255 and Kinetics normalization. No spatial resize/crop."""
    raw = np.stack([np.asarray(mmaps[r["cache_key"]][r["shard"]][r["slot"]]) for r in records])
    require(raw.shape == (len(records),) + CLIP_SHAPE and raw.dtype == np.uint8, "bad cached batch shape/dtype")
    x = torch.from_numpy(raw).permute(0, 4, 1, 2, 3).flip(1).contiguous().float().div_(255.0)
    x.sub_(mean).div_(std)
    return x.to(device, non_blocking=False)


def video_metrics(y_true, y_pred, n_classes=N_CLASSES):
    cm = np.zeros((n_classes, n_classes), dtype=np.int64)
    np.add.at(cm, (np.asarray(y_true), np.asarray(y_pred)), 1)
    tp = np.diag(cm)
    fp = cm.sum(axis=0) - tp
    fn = cm.sum(axis=1) - tp
    per_class = []
    for i in range(n_classes):
        p = float(tp[i] / (tp[i] + fp[i])) if tp[i] + fp[i] else 0.0
        r = float(tp[i] / (tp[i] + fn[i])) if tp[i] + fn[i] else 0.0
        f = float(2 * p * r / (p + r)) if p + r else 0.0
        per_class.append({"class": CLASSES[i], "precision": p, "recall": r, "f1": f,
                          "support": int(cm[i].sum())})
    return {
        "macro_f1": float(np.mean([r["f1"] for r in per_class])),
        "accuracy": float(tp.sum() / cm.sum()),
        "correct": int(tp.sum()), "n_videos": int(cm.sum()),
        "per_class": per_class, "confusion_matrix": cm.tolist(),
    }


def lr_factor(step, total_steps=EXPECTED_STEPS * EPOCHS, warmup_steps=EXPECTED_STEPS * WARMUP_EPOCHS):
    """Per-step linear warmup, then cosine to exactly zero at the final planned step."""
    if step < warmup_steps:
        return float((step + 1) / warmup_steps)
    denom = max(1, total_steps - warmup_steps - 1)
    progress = float(step - warmup_steps) / float(denom)
    return float(0.5 * (1.0 + math.cos(math.pi * min(1.0, progress))))


def load_pretrained_model(device):
    weights = Swin3D_T_Weights.KINETICS400_V1
    ckpt_name = Path(weights.url).name
    ckpt_path = Path(torch.hub.get_dir()) / "checkpoints" / ckpt_name
    require(ckpt_path.is_file(), "cached Kinetics checkpoint missing: %s (no download attempted)" % ckpt_path)
    require(ckpt_path.stat().st_size == 127447114, "Kinetics checkpoint byte size differs")
    ckpt_sha = sha_file(ckpt_path)
    require(ckpt_sha == KINETICS_SHA, "Kinetics checkpoint SHA mismatch")
    tf = weights.transforms()
    mean = tuple(float(x) for x in tf.mean)
    std = tuple(float(x) for x in tf.std)
    require(np.allclose(mean, (0.485, 0.456, 0.406), atol=1e-9) and
            np.allclose(std, (0.229, 0.224, 0.225), atol=1e-9),
            "unexpected Kinetics-400 normalization constants")
    model = swin3d_t(weights=None)
    model.head = nn.Linear(model.head.in_features, N_CLASSES)
    sd = torch.load(ckpt_path, map_location="cpu", weights_only=True)
    backbone_sd = {k: v for k, v in sd.items() if not k.startswith("head.")}
    result = model.load_state_dict(backbone_sd, strict=False)
    require(set(result.missing_keys) == {"head.weight", "head.bias"} and not result.unexpected_keys,
            "pretrained load was not clean: missing=%s unexpected=%s" % (result.missing_keys, result.unexpected_keys))
    require(len(backbone_sd) == 183, "expected 183 backbone tensors")
    require(len(model.features) == 7, "A3-P2-v1 requires the confirmed 7-child swin3d_t feature map")
    if FREEZE_P2:
        frozen_modules = [model.patch_embed, model.features[0], model.features[1],
                          model.features[2], model.features[3]]
        for module in frozen_modules:
            for p in module.parameters():
                p.requires_grad = False
    head_params = [p for p in model.head.parameters() if p.requires_grad]
    backbone_params = [p for n, p in model.named_parameters() if p.requires_grad and not n.startswith("head.")]
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    frozen_params = total_params - trainable_params
    require(total_params == EXPECTED_TOTAL_PARAMS, "%s total parameter count changed" % ARM)
    require(trainable_params == EXPECTED_TRAINABLE_PARAMS, "%s trainable parameter count changed" % ARM)
    require(frozen_params == EXPECTED_FROZEN_PARAMS, "%s frozen parameter count changed" % ARM)
    require(len(backbone_params) == EXPECTED_TRAINABLE_BACKBONE_TENSORS,
            "%s trainable backbone tensor count changed" % ARM)
    require(len(head_params) == EXPECTED_HEAD_TENSORS, "%s head tensor count changed" % ARM)
    require(sum(1 for p in model.parameters() if not p.requires_grad) == (62 if FREEZE_P2 else 0),
            "%s frozen tensor count changed" % ARM)
    optimizer = torch.optim.AdamW([
        {"params": backbone_params, "lr": BACKBONE_LR},
        {"params": head_params, "lr": HEAD_LR},
    ], weight_decay=WEIGHT_DECAY)
    optimizer_param_ids = {id(p) for group in optimizer.param_groups for p in group["params"]}
    require(all(p.requires_grad for group in optimizer.param_groups for p in group["params"]),
            "%s optimizer contains a frozen parameter" % ARM)
    require(all(id(p) in optimizer_param_ids for p in model.parameters() if p.requires_grad),
            "%s optimizer is missing a trainable parameter" % ARM)
    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda=lr_factor)
    model.to(device)
    print("  pretrained %s | 183 backbone tensors CLEAN | fresh 14-way head | params %s" %
          (WEIGHTS_TAG, "{:,}".format(total_params)))
    if FREEZE_P2:
        print("  A3-P2-v1 freeze: %s | trainable %s | frozen %s" %
              (", ".join(A3_FROZEN_MODULES), "{:,}".format(trainable_params), "{:,}".format(frozen_params)))
    else:
        print("  %s: no freeze, all %s parameters trainable | backbone_lr %g | label_smoothing %.2f" %
              (ARM, "{:,}".format(trainable_params), BACKBONE_LR, LABEL_SMOOTHING))
    if LABEL_SMOOTHING > 0.0:
        print("  A4 smoothed-CE floor %.6f nats (training only); validation stays hard-label" % LS_FLOOR)
    print("  normalization RGB mean=%s std=%s | cache already 224x224; no second resize/crop" % (mean, std))
    return model, optimizer, scheduler, mean, std, sha_file(ckpt_path)


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    print("CONSENT=%s | fold=%d | output=%s" % (CONSENT, FOLD, RUN))
    print("Read-only preflight first. Training writes only after every gate passes.")
    require(not RUN.exists(), "run directory already exists; preserved, not overwritten: %s" % RUN)
    for p, pin, label in ((INDEX, INDEX_SHA, "index"), (SPEC, SPEC_SHA, "spec"), (LOCK, LOCK_SHA, "batch lock")):
        require(p.is_file(), "missing %s: %s" % (label, p))
        got = sha_file(p)
        require(got == pin, "%s SHA mismatch" % label)
        print("  PIN OK %-10s %s" % (label, got[:16]))
    lock = read_json(LOCK)
    index_rows = read_index()
    grid_state, grid_manifest_sha, grid_rows = verify_cache(
        GRID, "clips_grid16_v1_manifest.csv", "12-v1", "grid16", 8783, 35,
        21153403264, 1422997, index_rows, manifest_pin=GRID_MANIFEST_SHA)
    p2_state, p2_manifest_sha, p2_rows = verify_cache(
        P2, "clips_P2_v1_manifest.csv", "8-v1", "eval_P2", 5146, 21,
        12393876096, 827869, index_rows, manifest_prefix=P2_MANIFEST_PREFIX)
    require(lock.get("cache", {}).get("manifest_sha256") == p2_manifest_sha,
            "batch lock is not bound to the verified eval_P2 manifest")
    train, val, train_class, val_class = build_pools(grid_rows, p2_rows)
    val_list = [r for v in sorted(val) for r in val[v]]
    val_fingerprint = sha_obj([(r["video"], r["clip_idx"], r["shard"], r["slot"]) for r in val_list])
    print("  fold-%d train: %d videos / %d grid16 candidates / %d short pools" %
          (FOLD, len(train), sum(map(len, train.values())), sum(len(p) < 8 for p in train.values())))
    print("  fold-%d val:   %d videos / %d fixed eval_P2 clips | fingerprint %s" %
          (FOLD, len(val), len(val_list), val_fingerprint[:16]))
    require(val_fingerprint.startswith(EXPECTED_VAL_FINGERPRINT),
            "fold-%d validation fingerprint does not match the audited D2 fold" % FOLD)
    print("  PIN OK fold-%d validation fingerprint matches the audited D2 baseline fold" % FOLD)
    print("  per epoch: %d draws | %d batches of %d | accumulation %d" %
          (EXPECTED_DRAWS, EXPECTED_STEPS, BATCH_SIZE, ACCUMULATION))
    print("  test-role clips tensorized: 0 | test metrics computed: none")

    require(torch.cuda.is_available(), "CUDA is required; CPU training is not authorised")
    require(torch.cuda.is_bf16_supported(), "bf16 is not supported on this GPU")
    free_b, total_b = torch.cuda.mem_get_info()
    require(free_b >= MIN_FREE_VRAM_GIB * 2**30, "free VRAM below %.1f GiB" % MIN_FREE_VRAM_GIB)
    require(shutil.disk_usage(ROOT).free >= MIN_FREE_DISK_GIB * 2**30, "insufficient disk for checkpoints")
    device = torch.device("cuda")
    print("  GPU %s | free %.2f GiB / total %.2f GiB | torch %s | torchvision %s" %
          (torch.cuda.get_device_name(0), free_b / 2**30, total_b / 2**30, torch.__version__, torchvision.__version__))

    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)
    torch.cuda.manual_seed_all(SEED)
    torch.backends.cudnn.benchmark = True
    torch.backends.cudnn.deterministic = False
    model, optimizer, scheduler, mean_np, std_np, kinetics_sha = load_pretrained_model(device)
    mean = torch.tensor(mean_np, dtype=torch.float32).view(1, 3, 1, 1, 1)
    std = torch.tensor(std_np, dtype=torch.float32).view(1, 3, 1, 1, 1)
    mmaps = {}
    open_mmaps(GRID, grid_state, "grid16", mmaps)
    open_mmaps(P2, p2_state, "eval_P2", mmaps)

    config = {
        "build": BUILD, "fold": FOLD, "seed": SEED, "status": "preflight_passed",
        "protocol_id": "CONF-F234-v1", "protocol_sha256": PROTOCOL_SHA,
        "confirmation_job": JOB["index"], "confirmation_queue_size": len(JOB_QUEUE),
        "arm_id": ARM, "ablation_id": ARM, "ablation_name": ARM_NAME[ARM],
        "source_ablation_protocol": "ABL-F1-v1", "source_ablation_sha256": SOURCE_ABL_SHA,
        "source_fold1_run": ARM_SOURCE_RUN[ARM], "source_fold1_build": ARM_SOURCE_BUILD[ARM],
        "source_fold1_audit": ARM_SOURCE_AUDIT[ARM],
        "clarification_id": ("A3-P2-v1" if FREEZE_P2 else None),
        "clarification_sha256": (CLARIFICATION_SHA if FREEZE_P2 else None),
        "baseline_run": "runs/fold%d_d2_v1" % FOLD, "baseline_build": {2: "T17-v1", 3: "T19-v1", 4: "T21-v1"}[FOLD],
        "baseline_val_video_macro_f1": BASELINE_F1, "baseline_val_correct": BASELINE_CORRECT,
        "one_factor_change": ARM_CHANGE[ARM],
        "label_smoothing": LABEL_SMOOTHING, "validation_label_smoothing": VAL_LABEL_SMOOTHING,
        "label_smoothing_floor_nats": LS_FLOOR,
        "frozen_modules": (A3_FROZEN_MODULES if FREEZE_P2 else []),
        "trainable_modules": (A3_TRAINABLE_MODULES if FREEZE_P2 else ["all"]),
        "total_parameters": sum(p.numel() for p in model.parameters()),
        "trainable_parameters": sum(p.numel() for p in model.parameters() if p.requires_grad),
        "frozen_parameters": sum(p.numel() for p in model.parameters() if not p.requires_grad),
        "optimizer_contains_only_trainable_parameters": True,
        "train_cache": "clips_grid16_v1", "train_policy": "grid16",
        "val_cache": "clips_P2_v1", "val_policy": "eval_P2", "test_used": False,
        "train_videos": len(train), "train_candidates": sum(map(len, train.values())),
        "val_videos": len(val), "val_clips": len(val_list), "val_fingerprint_sha256": val_fingerprint,
        "draws_per_video_per_epoch": N_PER_VIDEO, "draws_per_epoch": EXPECTED_DRAWS,
        "sampler_seed_rule": "42 + epoch", "shuffle_seed_rule": "42 + 100000 + epoch",
        "replacement_rule": "without replacement if pool>=8; with replacement if pool<8",
        "batch_size": BATCH_SIZE, "val_batch_size": VAL_BATCH_SIZE, "grad_accumulation": ACCUMULATION,
        "precision": "bf16_autocast_fp32_master_weights", "gradient_checkpointing": False,
        "optimizer": "AdamW", "head_lr": HEAD_LR, "backbone_lr": BACKBONE_LR,
        "weight_decay": WEIGHT_DECAY, "adamw_betas": [0.9, 0.999], "adamw_eps": 1e-8,
        "scheduler": "per-step linear warmup 3 epochs, then cosine over remaining planned steps",
        "max_epochs": EPOCHS, "warmup_epochs": WARMUP_EPOCHS, "patience": PATIENCE,
        "select_on": "val_video_macro_f1", "tie_rule": "keep earlier epoch",
        "classes": CLASSES, "class_to_idx": CLASS_TO_IDX,
        "input_layout": "NCTHW RGB float32 normalized; autocast bf16 inside model",
        "cache_layout": "NTHWC uint8 BGR", "normalization_mean_rgb": mean_np,
        "normalization_std_rgb": std_np, "spatial_rule": "frozen anisotropic 224x224 already cached; no resize/crop",
        "temporal_augmentation": "D2 seeded 8-of-grid16 draws per video per epoch only",
        "loss": "unweighted clip cross-entropy; equal 8 draws/video gives equal video exposure per epoch",
        "validation_aggregation": "clip softmax -> arithmetic mean per video -> argmax -> video macro-F1",
        "initialization": "cached KINETICS400_V1 backbone + fresh 14-way head; no exploratory checkpoint",
        "kinetics_checkpoint_sha256": kinetics_sha,
        "index_sha256": INDEX_SHA, "spec_sha256": SPEC_SHA, "batch_lock_sha256": LOCK_SHA,
        "grid16_manifest_sha256": grid_manifest_sha, "eval_P2_manifest_sha256": p2_manifest_sha,
        "torch_version": torch.__version__, "torchvision_version": torchvision.__version__,
        "gpu_name": torch.cuda.get_device_name(0), "vram_total_bytes": total_b, "vram_free_at_start_bytes": free_b,
        "cudnn_benchmark": True, "cudnn_deterministic": False,
        "comparison_caveat": "CONF-F234-v1 confirmation of an audited ABL-F1-v1 recipe on a fold that took no part in selection; validation-only; not a test estimate; no retuning",
        "sampler_bitwise_reproducible": True, "whole_training_bitwise_reproducible": False,
    }
    print("\nPREFLIGHT PASSED. No test clip tensorized or scored.")
    if not CONSENT:
        close_mmaps(mmaps)
        print("VERDICT: T37 PREFLIGHT ONLY - CONSENT=False; nothing trained, nothing written")
        return

    RUN.mkdir(parents=True, exist_ok=False)
    atomic_json(RUN / "run_config.json", config)
    with open(RUN / "epoch_metrics.csv", "x", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(["epoch", "train_loss", "val_video_loss", "val_clip_loss", "val_video_macro_f1",
                                "val_video_accuracy", "val_correct", "val_videos", "head_lr_start",
                                "backbone_lr_start", "seconds", "peak_allocated_gib", "peak_reserved_gib", "is_best"])
    with open(RUN / "sampler_audit.csv", "x", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(["epoch", "seed", "draws", "short_videos", "duplicate_draws",
                                "changed_long_videos_vs_previous", "selection_sha256", "batch_order_sha256"])
    run_state = {"build": BUILD, "status": "running", "epochs_completed": 0, "best_epoch": None,
                 "best_val_video_macro_f1": None, "early_stopped": False}
    atomic_json(RUN / "run_state.json", run_state)
    print("WROTE new run directory: %s" % RUN)
    print("Training starts. Do not interrupt. Early stop may end well before 50 epochs.\n")

    best_f1 = -1.0
    best_epoch = None
    bad_epochs = 0
    previous_draws = None
    epochs_completed = 0
    try:
        for epoch in range(1, EPOCHS + 1):
            ep_t0 = time.time()
            torch.manual_seed(SEED + epoch)
            torch.cuda.manual_seed_all(SEED + epoch)
            draws = sample_epoch(train, SEED + epoch)
            audit = audit_epoch_draws(draws, train, train_class, set(val), epoch, previous_draws)
            previous_draws = draws
            shuffle_rng = np.random.default_rng(SEED + 100000 + epoch)
            order = shuffle_rng.permutation(len(draws))
            batch_order_sha = sha_obj([(draws[int(i)]["video"], draws[int(i)]["clip_idx"]) for i in order])
            head_lr_start = optimizer.param_groups[1]["lr"]
            backbone_lr_start = optimizer.param_groups[0]["lr"]
            model.train()
            torch.cuda.reset_peak_memory_stats()
            loss_sum = 0.0
            seen_draws = 0
            for start in range(0, len(draws), BATCH_SIZE):
                idx = order[start:start + BATCH_SIZE]
                records = [draws[int(i)] for i in idx]
                require(len(records) == BATCH_SIZE, "unexpected partial training batch")
                x = make_batch(records, mmaps, mean, std, device)
                y = torch.tensor([CLASS_TO_IDX[r["class"]] for r in records], dtype=torch.long, device=device)
                optimizer.zero_grad(set_to_none=True)
                with torch.autocast(device_type="cuda", dtype=torch.bfloat16):
                    logits = model(x)
                loss = F.cross_entropy(logits.float(), y, label_smoothing=LABEL_SMOOTHING)
                require(torch.isfinite(loss).item(), "non-finite training loss")
                loss.backward()
                optimizer.step()
                scheduler.step()
                loss_sum += float(loss.item()) * len(records)
                seen_draws += len(records)
                if seen_draws == BATCH_SIZE:
                    torch.cuda.synchronize()
                    require(torch.cuda.max_memory_reserved() <= total_b * 1.02,
                            "VRAM reservation exceeds physical VRAM: paging suspected; stopping, not changing batch")
            require(seen_draws == EXPECTED_DRAWS, "not all epoch draws consumed")
            train_loss = loss_sum / seen_draws
            require(train_loss + 1e-6 >= LS_FLOOR,
                    "training loss below the label-smoothing floor; loss is not the declared objective")

            model.eval()
            sums = {v: np.zeros(N_CLASSES, dtype=np.float64) for v in val}
            counts = Counter()
            val_clip_loss_sum = 0.0
            val_clips_seen = 0
            with torch.no_grad():
                for start in range(0, len(val_list), VAL_BATCH_SIZE):
                    records = val_list[start:start + VAL_BATCH_SIZE]
                    x = make_batch(records, mmaps, mean, std, device)
                    y = torch.tensor([CLASS_TO_IDX[r["class"]] for r in records], dtype=torch.long, device=device)
                    with torch.autocast(device_type="cuda", dtype=torch.bfloat16):
                        logits = model(x)
                    logits = logits.float()
                    val_clip_loss_sum += float(F.cross_entropy(logits, y, reduction="sum").item())
                    probs = torch.softmax(logits, dim=1).cpu().numpy()
                    for r, p in zip(records, probs):
                        sums[r["video"]] += p
                        counts[r["video"]] += 1
                    val_clips_seen += len(records)
            require(val_clips_seen == EXPECTED_VAL_CLIPS, "validation clip count changed")
            require(all(counts[v] == len(val[v]) for v in val), "validation did not use every fixed clip exactly once")
            require(sha_obj([(r["video"], r["clip_idx"], r["shard"], r["slot"]) for r in val_list]) == val_fingerprint,
                    "validation fingerprint changed")
            y_true, y_pred, predictions = [], [], []
            video_loss_sum = 0.0
            for v in sorted(val):
                mean_prob = sums[v] / counts[v]
                require(abs(float(mean_prob.sum()) - 1.0) < 1e-5, "video probabilities do not sum to 1")
                true = CLASS_TO_IDX[val_class[v]]
                pred = int(mean_prob.argmax())
                y_true.append(true)
                y_pred.append(pred)
                video_loss_sum += -math.log(max(float(mean_prob[true]), 1e-12))
                predictions.append({"video": v, "true_class": val_class[v], "pred_class": CLASSES[pred],
                                    "n_clips": counts[v], "true_class_prob": float(mean_prob[true]),
                                    "probabilities": mean_prob.tolist()})
            metrics = video_metrics(y_true, y_pred)
            val_video_loss = video_loss_sum / len(val)
            val_clip_loss = val_clip_loss_sum / val_clips_seen
            seconds = time.time() - ep_t0
            peak_alloc = torch.cuda.max_memory_allocated() / 2**30
            peak_reserved = torch.cuda.max_memory_reserved() / 2**30
            require(peak_reserved <= total_b / 2**30 * 1.02, "VRAM paging suspected at epoch end")
            is_best = metrics["macro_f1"] > best_f1 + 1e-12
            epochs_completed = epoch
            with open(RUN / "epoch_metrics.csv", "a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([epoch, train_loss, val_video_loss, val_clip_loss, metrics["macro_f1"],
                                        metrics["accuracy"], metrics["correct"], metrics["n_videos"],
                                        head_lr_start, backbone_lr_start, seconds, peak_alloc, peak_reserved, int(is_best)])
                f.flush()
                os.fsync(f.fileno())
            with open(RUN / "sampler_audit.csv", "a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([audit["epoch"], audit["seed"], audit["draws"], audit["short_videos"],
                                        audit["duplicate_draws"], audit["changed_long_videos_vs_previous"],
                                        audit["selection_sha256"], batch_order_sha])
                f.flush()
                os.fsync(f.fileno())
            if is_best:
                best_f1 = metrics["macro_f1"]
                best_epoch = epoch
                bad_epochs = 0
                payload = {
                    "build": BUILD, "fold": FOLD, "epoch": epoch, "model_state_dict": model.state_dict(),
                    "optimizer_state_dict": optimizer.state_dict(), "scheduler_state_dict": scheduler.state_dict(),
                    "classes": CLASSES, "class_to_idx": CLASS_TO_IDX, "config": config,
                    "val_video_macro_f1": best_f1, "val_video_accuracy": metrics["accuracy"],
                    "val_correct": metrics["correct"], "val_videos": metrics["n_videos"],
                    "python_rng_state": random.getstate(), "numpy_rng_state": np.random.get_state(),
                    "torch_rng_state": torch.get_rng_state(), "cuda_rng_states": torch.cuda.get_rng_state_all(),
                }
                tmp = RUN / "best.pt.tmp"
                torch.save(payload, tmp)
                os.replace(tmp, RUN / "best.pt")
                atomic_json(RUN / "best_val_per_class.json", metrics["per_class"])
                atomic_json(RUN / "best_val_confusion_matrix.json", metrics["confusion_matrix"])
                atomic_json(RUN / "best_val_predictions.json", predictions)
            else:
                bad_epochs += 1
            run_state.update({"epochs_completed": epoch, "best_epoch": best_epoch,
                              "best_val_video_macro_f1": best_f1, "last_epoch": epoch})
            atomic_json(RUN / "run_state.json", run_state)
            print("epoch %02d/%d | train %.4f | val F1 %.4f | val acc %.4f (%d/%d) | %.1f s | "
                  "peak %.2f/%.2f GiB | dup %d | %s" %
                  (epoch, EPOCHS, train_loss, metrics["macro_f1"], metrics["accuracy"], metrics["correct"],
                   metrics["n_videos"], seconds, peak_alloc, peak_reserved, audit["duplicate_draws"],
                   "BEST" if is_best else "no improvement %d/%d" % (bad_epochs, PATIENCE)))
            if bad_epochs >= PATIENCE:
                run_state["early_stopped"] = True
                break
        run_state["status"] = "complete"
        run_state["total_seconds"] = time.time() - t0
        atomic_json(RUN / "run_state.json", run_state)
        summary = {
            "build": BUILD, "status": "complete", "fold": FOLD, "epochs_completed": epochs_completed,
            "early_stopped": run_state["early_stopped"], "best_epoch": best_epoch,
            "best_val_video_macro_f1": best_f1, "best_checkpoint": str(RUN / "best.pt"),
            "best_checkpoint_bytes": (RUN / "best.pt").stat().st_size,
            "best_checkpoint_sha256": sha_file(RUN / "best.pt"),
            "test_clips_tensorized": 0, "test_metrics_computed": False,
            "total_seconds": time.time() - t0,
            "arm_id": ARM, "confirmation_job": JOB["index"],
            "protocol_id": "CONF-F234-v1", "protocol_sha256": PROTOCOL_SHA,
            "baseline_val_video_macro_f1": BASELINE_F1, "baseline_val_correct": BASELINE_CORRECT,
            "delta_vs_fold_baseline": best_f1 - BASELINE_F1,
            "interpretation": "validation-selected CONF-F234-v1 confirmation result; not a test estimate; no improvement claim",
        }
        atomic_json(RUN / "run_summary.json", summary)
        print("\nVERDICT: CONF-F234-v1 JOB %d/9 COMPLETE - %s on fold %d" % (JOB["index"], ARM, FOLD))
        print("  best epoch %s | val video macro-F1 %.6f | epochs completed %d | early stop %s" %
              (best_epoch, best_f1, epochs_completed, run_state["early_stopped"]))
        print("  checkpoint %s (%s B)" % (RUN / "best.pt", "{:,}".format(summary["best_checkpoint_bytes"])))
        _d = best_f1 - BASELINE_F1
        print("  fold-%d D2 baseline %.6f (%d/56) | this run %.6f (%d/56) | delta %+.6f" %
              (FOLD, BASELINE_F1, BASELINE_CORRECT, best_f1, metrics["correct"], _d))
        print("  NOTE: a single fold decides nothing. CONF-F234-v1 requires the mean over folds 2-4")
        print("        AND a win on at least 2 of 3 folds. Do not interpret this number alone.")
        print("  test clips tensorized 0 | official test remains sealed")
        _pending = [j for j in JOB_QUEUE if not (ROOT / "runs" / j["dir"]).exists()]
        print("  remaining jobs after this one: %d" % len(_pending))
        if _pending:
            print("  NEXT JOB: %s fold %d -> %s" % (_pending[0]["arm"], _pending[0]["fold"], _pending[0]["dir"]))
        print("  NEXT: paste this output. Audit this run read-only before its number is used.")
    except KeyboardInterrupt:
        run_state.update({"status": "interrupted", "epochs_completed": epochs_completed,
                          "best_epoch": best_epoch, "best_val_video_macro_f1": best_f1})
        atomic_json(RUN / "run_state.json", run_state)
        print("INTERRUPTED: partial run preserved at %s; do not overwrite it." % RUN)
        raise
    except Exception as e:
        run_state.update({"status": "failed", "epochs_completed": epochs_completed,
                          "best_epoch": best_epoch, "best_val_video_macro_f1": best_f1, "error": str(e)})
        atomic_json(RUN / "run_state.json", run_state)
        print("FAILED: partial run preserved at %s; no automatic retry/overwrite." % RUN)
        raise
    finally:
        close_mmaps(mmaps)
    print("\ntotal wall time %.1f s | build %s" % (time.time() - t0, BUILD))


if __name__ == "__main__":
    main()
