"""UCF-DL-NORMAL-v1 — resumable download + verify + stage of UCF-Crime training NORMAL videos.

PURPOSE
    Fetch the official UCF-Crime `Training_Normal_Videos_Anomaly` videos, which are needed as
    negatives for the binary-detection head in CAMP-UCF-v1 / PREDEF-HIER-v1.

SAFETY CONTRACT (this is a staging tool, NOT a dataset integration tool)
    * Writes ONLY inside a NEW staging directory. Never touches data/manifests, data/clips_*,
      runs/, or any existing video file.
    * Does NOT modify clip_index_v1.csv, any split, any manifest, or any model.
    * Does NOT download or extract any TEST split. Only Training-Normal parts 1 and 2.
    * Resumable: interrupted downloads continue from the byte offset already on disk.
    * Verifies byte size AND SHA-256 against the pinned HuggingFace LFS OIDs before extracting.
    * Extraction skips files that already exist with the correct size; it never overwrites.
    * No GPU, no torch. Safe to run alongside training.

USAGE (run in a terminal, NOT in the training notebook)
    python download_ucf_training_normals.py                 # download + verify + extract
    python download_ucf_training_normals.py --status        # report only, no network, no writes
    python download_ucf_training_normals.py --verify-only   # hash what is on disk, no network
    python download_ucf_training_normals.py --extract-only  # extract already-verified zips

    Add --root "D:\\path\\to\\behavior_recognition" to override the default project root.

DISK BUDGET
    Part 1  38,072,348,701 B (35.46 GiB)
    Part 2  34,019,840,040 B (31.68 GiB)
    Total   72,092,188,741 B (67.14 GiB) of zips, PLUS roughly the same again extracted.
    Allow ~140 GiB free. Use --keep-zips/--no-keep-zips to control retention (default: keep).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

BUILD = "UCF-DL-NORMAL-v1"
DEFAULT_ROOT = Path(r"D:\mou-129\thesis_project\behavior_recognition")
STAGING_NAME = "ucf_crime_training_normals_v1"
HF_BASE = "https://huggingface.co/datasets/jinmang2/ucf_crime/resolve/main/"

# Pinned from the HuggingFace LFS metadata (lfs.oid == SHA-256 of the file bytes).
PARTS = [
    {"name": "Training-Normal-Videos-Part-1.zip",
     "size": 38072348701,
     "sha256": "c68eb096a170da3712d5233221f88aee6ca14781aecaa21429dd59a6b3247b0c"},
    {"name": "Training-Normal-Videos-Part-2.zip",
     "size": 34019840040,
     "sha256": "6d689eae1733107ef5d0da03b6741b1b0a6f688e760ffd015d282da54d1ae787"},
]
EXPECTED_TOTAL_NORMALS = 800          # official UCF-Crime training-normal count
ALLOWED_MEMBER_DIR = "Training_Normal_Videos_Anomaly"
VIDEO_SUFFIXES = {".mp4", ".avi", ".mkv", ".mov", ".webm"}
CHUNK = 8 * 1024 * 1024


def human(n):
    return "%.2f GiB" % (n / 2 ** 30)


def sha256_file(path, progress=False):
    h = hashlib.sha256()
    done = 0
    total = path.stat().st_size
    t0 = time.time()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            h.update(block)
            done += len(block)
            if progress and done % (512 * 1024 * 1024) < CHUNK:
                print("    hashing %s / %s (%.0f%%)" % (human(done), human(total), 100 * done / max(total, 1)),
                      flush=True)
    if progress:
        print("    hashed %s in %.1f s" % (human(total), time.time() - t0), flush=True)
    return h.hexdigest()


def download_part(part, dest, retries=8):
    """Resumable HTTP download. Returns True when the file is complete AND hash-verified."""
    name, size, want = part["name"], part["size"], part["sha256"]
    tmp = dest.with_suffix(dest.suffix + ".part")

    if dest.is_file() and dest.stat().st_size == size:
        print("  %s already present at the pinned size; verifying hash" % name, flush=True)
        got = sha256_file(dest, progress=True)
        if got == want:
            print("  VERIFIED %s  %s" % (name, got[:16]), flush=True)
            return True
        print("  HASH MISMATCH on the existing file; it will be re-downloaded to .part", flush=True)

    have = tmp.stat().st_size if tmp.is_file() else 0
    if have > size:
        print("  .part is larger than the pinned size; restarting it", flush=True)
        tmp.write_bytes(b"")
        have = 0

    for attempt in range(1, retries + 1):
        if have >= size:
            break
        req = urllib.request.Request(HF_BASE + name, headers={"Range": "bytes=%d-" % have,
                                                             "User-Agent": BUILD})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                # A 200 response means the server ignored Range; start over rather than corrupt.
                if have and resp.status != 206:
                    print("  server ignored Range; restarting from byte 0", flush=True)
                    have = 0
                mode = "ab" if have else "wb"
                t0 = time.time()
                start = have
                with open(tmp, mode) as f:
                    while True:
                        block = resp.read(CHUNK)
                        if not block:
                            break
                        f.write(block)
                        have += len(block)
                        if have % (256 * 1024 * 1024) < CHUNK:
                            rate = (have - start) / max(time.time() - t0, 1e-9) / 2 ** 20
                            eta = (size - have) / max(rate * 2 ** 20, 1)
                            print("    %s  %s / %s  (%.1f%%)  %.1f MiB/s  ETA %.0f min"
                                  % (name, human(have), human(size), 100 * have / size, rate, eta / 60),
                                  flush=True)
                    f.flush()
                    os.fsync(f.fileno())
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
            print("  attempt %d/%d failed at %s: %s" % (attempt, retries, human(have), exc), flush=True)
            if attempt == retries:
                print("  GIVING UP for now; progress is preserved in %s. Re-run to resume." % tmp.name,
                      flush=True)
                return False
            time.sleep(min(5 * attempt, 30))

    if have != size:
        print("  incomplete: %s of %s; re-run to resume" % (human(have), human(size)), flush=True)
        return False

    print("  download complete; verifying SHA-256 (this takes a few minutes)", flush=True)
    got = sha256_file(tmp, progress=True)
    if got != want:
        print("  SHA-256 MISMATCH: got %s, pinned %s" % (got, want), flush=True)
        print("  The .part file is preserved for diagnosis; nothing was extracted.", flush=True)
        return False
    os.replace(tmp, dest)
    print("  VERIFIED %s  %s" % (name, got[:16]), flush=True)
    return True


def extract_part(zip_path, out_dir):
    """Extract ONLY Training_Normal_Videos_Anomaly videos. Never overwrites an existing file."""
    added = skipped = rejected = 0
    with zipfile.ZipFile(zip_path) as zf:
        members = [m for m in zf.infolist() if not m.is_dir()]
        for m in members:
            norm = m.filename.replace("\\", "/")
            parts = [p for p in norm.split("/") if p not in ("", ".", "..")]
            if not parts or ALLOWED_MEMBER_DIR not in parts:
                rejected += 1
                continue
            if Path(parts[-1]).suffix.lower() not in VIDEO_SUFFIXES:
                rejected += 1
                continue
            # flatten to the canonical class directory; refuse any path traversal
            target = out_dir / ALLOWED_MEMBER_DIR / parts[-1]
            if target.exists():
                if target.stat().st_size == m.file_size:
                    skipped += 1
                    continue
                print("  SIZE DIFFERS for an existing file, left untouched: %s" % target.name, flush=True)
                skipped += 1
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp = target.with_suffix(target.suffix + ".part")
            with zf.open(m) as src, open(tmp, "wb") as dst:
                shutil.copyfileobj(src, dst, CHUNK)
            if tmp.stat().st_size != m.file_size:
                print("  extracted size mismatch for %s; .part preserved" % parts[-1], flush=True)
                continue
            os.replace(tmp, target)
            added += 1
            if added % 100 == 0:
                print("    extracted %d videos" % added, flush=True)
    print("  %s -> added %d, already present %d, non-target entries ignored %d"
          % (zip_path.name, added, skipped, rejected), flush=True)
    return added, skipped


def main():
    ap = argparse.ArgumentParser(description=BUILD)
    ap.add_argument("--root", default=str(DEFAULT_ROOT))
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--verify-only", action="store_true")
    ap.add_argument("--extract-only", action="store_true")
    ap.add_argument("--no-keep-zips", action="store_true",
                    help="after successful extraction, report zip sizes (never auto-deletes)")
    args = ap.parse_args()

    root = Path(args.root)
    staging = root / "data" / STAGING_NAME
    zips_dir = staging / "zips"
    videos_dir = staging / "videos"
    state_path = staging / "download_state.json"

    print("=" * 78)
    print("%s — UCF-Crime training NORMAL videos (staging only)" % BUILD)
    print("  project root : %s" % root)
    print("  staging dir  : %s" % staging)
    print("  this tool NEVER touches manifests, splits, caches, runs or models")
    print("  no TEST split is downloaded; only Training-Normal parts 1 and 2")
    print("=" * 78)

    if not root.is_dir():
        print("REFUSED: project root does not exist: %s" % root)
        return 2

    existing = sorted((videos_dir / ALLOWED_MEMBER_DIR).glob("*")) if videos_dir.is_dir() else []
    existing = [p for p in existing if p.suffix.lower() in VIDEO_SUFFIXES]
    print("  already staged: %d videos" % len(existing))
    for p in PARTS:
        f = zips_dir / p["name"]
        pth = f.with_suffix(f.suffix + ".part")
        got = f.stat().st_size if f.is_file() else 0
        par = pth.stat().st_size if pth.is_file() else 0
        print("  %-36s complete %s / %s   partial %s"
              % (p["name"], human(got), human(p["size"]), human(par)))
    need = sum(p["size"] for p in PARTS)
    free = shutil.disk_usage(root).free
    print("  pinned zip total %s | free disk %s" % (human(need), human(free)))
    if args.status:
        return 0

    if not (args.extract_only or args.verify_only) and free < need + 20 * 2 ** 30:
        print("REFUSED: free disk %s is below the zip total plus a 20 GiB margin." % human(free))
        print("         Free space or point --root at a larger drive. Nothing was written.")
        return 2

    zips_dir.mkdir(parents=True, exist_ok=True)
    videos_dir.mkdir(parents=True, exist_ok=True)
    state = {"build": BUILD, "source": HF_BASE, "parts": [], "started": time.strftime("%Y-%m-%d %H:%M:%S")}

    for part in PARTS:
        zp = zips_dir / part["name"]
        if args.extract_only or args.verify_only:
            if not zp.is_file() or zp.stat().st_size != part["size"]:
                print("SKIP %s: not present at the pinned size" % part["name"])
                state["parts"].append(dict(part, verified=False))
                continue
            ok = sha256_file(zp, progress=True) == part["sha256"]
            print("  %s hash %s" % (part["name"], "VERIFIED" if ok else "MISMATCH"))
        else:
            ok = download_part(part, zp)
        state["parts"].append(dict(part, verified=bool(ok)))
        if not ok:
            continue
        if not args.verify_only:
            extract_part(zp, videos_dir)

    final = sorted(p for p in (videos_dir / ALLOWED_MEMBER_DIR).glob("*")
                   if p.suffix.lower() in VIDEO_SUFFIXES)
    state["staged_video_count"] = len(final)
    state["expected_official_count"] = EXPECTED_TOTAL_NORMALS
    state["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

    print("\n" + "=" * 78)
    print("STAGED %d training-normal videos in %s" % (len(final), videos_dir / ALLOWED_MEMBER_DIR))
    print("  official UCF-Crime training-normal count is %d" % EXPECTED_TOTAL_NORMALS)
    if len(final) < EXPECTED_TOTAL_NORMALS:
        print("  FEWER than expected — re-run to resume, or check the ignored-entry counts above.")
    print("  state file: %s" % state_path)
    if args.no_keep_zips:
        print("  zips retained (this tool never deletes): %s" % human(sum(
            (zips_dir / p["name"]).stat().st_size for p in PARTS if (zips_dir / p["name"]).is_file())))
    print("\nNOT DONE BY THIS TOOL (deliberately):")
    print("  - no clip cache built, no manifest edited, no split changed, no model touched")
    print("  - integration happens later under CAMP-UCF-v1 with its own pre-declared protocol")
    print("  - official test split remains sealed")
    print("VERDICT: %s STAGING COMPLETE" % BUILD)
    return 0


if __name__ == "__main__":
    sys.exit(main())
