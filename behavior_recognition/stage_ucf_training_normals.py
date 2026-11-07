r"""UCF-STAGE-NORMAL-v2 — inspect + stage the UCF-Crime training-NORMAL videos from the pinned zips.

WHY THIS EXISTS
    UCF-DL-NORMAL-v1 downloaded and SHA-verified both pinned HuggingFace zips, but its extractor only
    accepted members whose path contained the literal directory "Training_Normal_Videos_Anomaly".
    The repacked archives use a different internal folder name, so every video was counted as a
    "non-target entry" and 0 videos were staged (Part 2: "added 0, already present 0, non-target
    entries ignored 370").

WHAT IT DOES
    1. INSPECT (read-only): prints each zip's real internal layout - entry count, top-level folders,
       file-extension counts, and a few sample names - so the discrepancy is on the record.
    2. STAGE: extracts every regular video file from the two pinned zips into
       <root>/data/ucf_crime_training_normals_v1/videos/Training_Normal_Videos_Anomaly/
       flattening the internal folders to one canonical directory.

SAFETY
    * Reads the zips; never deletes or modifies them.
    * Never overwrites a staged file. A same-name file with a different size is reported, not replaced.
    * Refuses any entry whose path would escape the staging directory (no "..", no absolute paths).
    * Skips macOS resource forks ("__MACOSX", entries starting with "._").
    * Only the two pinned Training-Normal zips are opened by name. No TEST split, no manifests,
      no clip caches, no runs, no models.
    * Optional --verify re-checks each zip's SHA-256 against the pinned LFS OID before extracting.

USAGE (Windows PowerShell, from the project root; no venv needed, pure stdlib)
    python .\stage_ucf_training_normals.py                    # inspect + stage
    python .\stage_ucf_training_normals.py --inspect-only     # layout report only, writes nothing
    python .\stage_ucf_training_normals.py --verify           # re-check SHAs first, then stage
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import zipfile
from collections import Counter
from pathlib import Path

BUILD = "UCF-STAGE-NORMAL-v2"
DEFAULT_ROOT = Path(r"D:\mou-129\thesis_project\behavior_recognition")
STAGE_SUBDIR = Path("data") / "ucf_crime_training_normals_v1"
ZIPS_SUBDIR = STAGE_SUBDIR / "zips"
VIDEOS_SUBDIR = STAGE_SUBDIR / "videos"
CLASS_DIR = "Training_Normal_Videos_Anomaly"
EXPECTED_VIDEOS = 800
VIDEO_SUFFIXES = {".mp4", ".avi", ".mkv", ".mov", ".webm", ".m4v"}
CHUNK = 1 << 20
PARTS = [
    {"name": "Training-Normal-Videos-Part-1.zip", "sha256":
     "c68eb096a170da3712d5233221f88aee6ca14781aecaa21429dd59a6b3247b0c", "size": 38072348701},
    {"name": "Training-Normal-Videos-Part-2.zip", "sha256":
     "6d689eae1733107ef5d0da03b6741b1b0a6f688e760ffd015d282da54d1ae787", "size": 34019840040},
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(CHUNK), b""):
            h.update(b)
    return h.hexdigest()


def is_junk(name: str) -> bool:
    norm = name.replace("\\", "/")
    parts = norm.split("/")
    if any(p == "__MACOSX" for p in parts):
        return True
    return any(p.startswith("._") for p in parts)


def safe_name(member_name: str):
    """Basename only, after rejecting traversal. Returns None if the entry is unsafe."""
    norm = member_name.replace("\\", "/")
    parts = [p for p in norm.split("/") if p not in ("", ".")]
    if not parts or any(p == ".." for p in parts):
        return None
    if norm.startswith("/") or (len(norm) > 1 and norm[1] == ":"):
        return None
    base = parts[-1]
    if Path(base).suffix.lower() not in VIDEO_SUFFIXES:
        return None
    return base


def inspect(zip_path: Path):
    top = Counter()
    exts = Counter()
    samples = []
    n_files = n_dirs = 0
    with zipfile.ZipFile(zip_path) as zf:
        for m in zf.infolist():
            if m.is_dir():
                n_dirs += 1
                continue
            n_files += 1
            norm = m.filename.replace("\\", "/")
            top[norm.split("/")[0] if "/" in norm else "<root file>"] += 1
            exts[Path(norm).suffix.lower() or "<none>"] += 1
            if len(samples) < 8 and not is_junk(m.filename):
                samples.append((m.filename, m.file_size))
    return dict(files=n_files, dirs=n_dirs, top=top, exts=exts, samples=samples)


def report(name: str, info: dict) -> None:
    print("  %s" % name, flush=True)
    print("    %d files, %d directory entries" % (info["files"], info["dirs"]), flush=True)
    print("    top-level folders (entry counts):", flush=True)
    for folder, count in info["top"].most_common(8):
        print("      %-46s %d" % (folder, count), flush=True)
    print("    extensions: %s" % ", ".join("%s=%d" % (e, c) for e, c in info["exts"].most_common(8)),
          flush=True)
    print("    sample entries:", flush=True)
    for nm, size in info["samples"]:
        print("      %-72s %d B" % (nm[:72], size), flush=True)


def stage_zip(zip_path: Path, out_dir: Path, seen: dict, keep_zips: bool):
    """Extract every regular video file to out_dir/<basename>. Never overwrites."""
    added = skipped = rejected = collided = 0
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        members = [m for m in zf.infolist() if not m.is_dir()]
        for m in members:
            if is_junk(m.filename):
                rejected += 1
                continue
            base = safe_name(m.filename)
            if base is None:
                rejected += 1
                continue
            target = out_dir / base
            if base in seen and seen[base] != m.file_size:
                print("    NAME COLLISION, kept the first copy: %s (%d B vs %d B)"
                      % (base, seen[base], m.file_size), flush=True)
                collided += 1
                continue
            if target.exists():
                if target.stat().st_size == m.file_size:
                    skipped += 1
                    seen.setdefault(base, m.file_size)
                    continue
                print("    SIZE DIFFERS for existing file, left untouched: %s" % base, flush=True)
                skipped += 1
                continue
            tmp = target.with_name(target.name + ".part")
            with zf.open(m) as src, open(tmp, "wb") as dst:
                shutil.copyfileobj(src, dst, CHUNK)
            if tmp.stat().st_size != m.file_size:
                print("    size mismatch after copy, .part kept: %s" % base, flush=True)
                continue
            os.replace(tmp, target)
            seen[base] = m.file_size
            added += 1
            if added % 100 == 0:
                print("    staged %d videos" % added, flush=True)
    print("  %s -> added %d, already present %d, rejected %d, collisions %d"
          % (zip_path.name, added, skipped, rejected, collided), flush=True)
    return added, skipped


def main() -> int:
    ap = argparse.ArgumentParser(description=BUILD)
    ap.add_argument("--root", default=str(DEFAULT_ROOT))
    ap.add_argument("--inspect-only", action="store_true")
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args()

    root = Path(a.root)
    zips_dir = root / ZIPS_SUBDIR
    out_dir = root / VIDEOS_SUBDIR / CLASS_DIR
    print("=" * 78)
    print("%s — UCF-Crime training NORMAL videos: inspect + stage" % BUILD)
    print("  project root : %s" % root)
    print("  zips         : %s" % zips_dir)
    print("  staging      : %s" % out_dir)
    print("  never touches manifests, splits, clip caches, runs or models; no TEST split is touched")
    print("=" * 78)

    present, missing = [], []
    for p in PARTS:
        zp = zips_dir / p["name"]
        (present if zp.is_file() else missing).append(zp)
    if missing:
        print("MISSING zips: %s" % ", ".join(m.name for m in missing))
        print("Run download_ucf_training_normals.py first; nothing was changed.")
        return 2
    for zp, p in zip(present, [p for p in PARTS if (zips_dir / p["name"]).is_file()]):
        if zp.stat().st_size != p["size"]:
            print("REFUSED: %s is %d B, pinned %d B" % (zp.name, zp.stat().st_size, p["size"]))
            return 3

    print("\n(1) INTERNAL LAYOUT (read-only)")
    infos = {}
    for zp in present:
        infos[zp.name] = inspect(zp)
        report(zp.name, infos[zp.name])

    total_videos = sum(infos[n]["exts"].get(e, 0) for n in infos for e in VIDEO_SUFFIXES)
    legacy = [zp.name for zp in present
              if "Training_Normal_Videos_Anomaly" in json.dumps(infos[zp.name]["top"])]
    print("\n  video-typed entries across both zips: %d (expected %d)" % (total_videos, EXPECTED_VIDEOS))
    print("  zips whose top-level layout contains the old expected folder: %s"
          % (", ".join(legacy) if legacy else "none — that is why v1 staged 0"))

    if a.inspect_only:
        print("\n--inspect-only: nothing written.")
        return 0

    if a.verify:
        print("\n(2) RE-VERIFYING ZIP SHA-256 (several minutes)")
        for zp, p in zip(present, [p for p in PARTS if (zips_dir / p["name"]).is_file()]):
            got = sha256_file(zp)
            ok = got == p["sha256"]
            print("  %s %s  %s" % ("VERIFIED" if ok else "MISMATCH", zp.name, got[:16]))
            if not ok:
                print("  REFUSED: pinned %s. Nothing extracted." % p["sha256"])
                return 4
    else:
        print("\n(2) zip SHA-256 not re-checked (use --verify to re-check); sizes match the pins.")

    print("\n(3) STAGING into %s" % out_dir)
    seen, added_total, skipped_total = {}, 0, 0
    for zp in present:
        added, skipped = stage_zip(zp, out_dir, seen, True)
        added_total += added
        skipped_total += skipped

    staged = sorted(p for p in out_dir.glob("*") if p.suffix.lower() in VIDEO_SUFFIXES)
    leftover = sorted(out_dir.glob("*.part"))
    print("\n" + "=" * 78)
    print("  STAGED %d training-normal videos in %s" % (len(staged), out_dir))
    print("  this run: added %d, already present %d" % (added_total, skipped_total))
    if leftover:
        print("  INCOMPLETE .part files (re-run to retry): %d" % len(leftover))
    if len(staged) == EXPECTED_VIDEOS:
        print("  count matches the official UCF-Crime training-normal count of %d" % EXPECTED_VIDEOS)
    else:
        print("  count is %+d vs the official %d — re-run to resume if .part files remain,"
              % (len(staged) - EXPECTED_VIDEOS, EXPECTED_VIDEOS))
        print("  otherwise report this line and the layout above.")
    state = {"build": BUILD, "staged": len(staged), "expected": EXPECTED_VIDEOS,
             "dir": str(out_dir), "added_this_run": added_total,
             "already_present_this_run": skipped_total}
    (root / STAGE_SUBDIR / "stage_v2_state.json").write_text(
        json.dumps(state, indent=2, sort_keys=True), encoding="utf-8")
    print("  state file: %s" % (root / STAGE_SUBDIR / "stage_v2_state.json"))
    print("\nNOT DONE BY THIS TOOL (deliberately):")
    print("  - no clip cache built, no manifest edited, no split changed, no model touched")
    print("  - integration happens later under CAMP-UCF-v1 with its own pre-declared protocol")
    print("  - official test split remains sealed")
    print("VERDICT: %s STAGING COMPLETE" % BUILD)
    return 0


if __name__ == "__main__":
    sys.exit(main())
