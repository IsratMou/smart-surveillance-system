#!/usr/bin/env python3
r"""Join the official ShanghaiTech split archive parts, verify gzip CRC, and safely extract.

Usage (PowerShell, from the project root):
  python .\assemble_external_parts.py --dir .\data\shanghaitech_v1\raw --check --extract

This is a standalone replacement helper. It does not download data or access model/test data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tarfile
import gzip
from pathlib import Path, PurePosixPath, PureWindowsPath

PART_RE = re.compile(r"^shanghaitech\.tar\.gz\.([a-z]{2})$", re.IGNORECASE)
ARCHIVE_NAME = "shanghaitech.tar.gz"
CHUNK = 8 * 1024 * 1024


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def part_index(label: str) -> int:
    label = label.lower()
    return (ord(label[0]) - 97) * 26 + ord(label[1]) - 97


def find_parts(folder: Path) -> list[Path]:
    found: list[tuple[int, Path]] = []
    for p in folder.iterdir():
        if not p.is_file():
            continue
        m = PART_RE.match(p.name)
        if m:
            found.append((part_index(m.group(1)), p))
    found.sort(key=lambda x: x[0])
    if not found:
        raise RuntimeError(f"No shanghaitech.tar.gz.aa-style parts found in: {folder}")
    indices = [x[0] for x in found]
    expected = list(range(indices[0], indices[-1] + 1))
    if indices != expected:
        labels = [p.name for _, p in found]
        raise RuntimeError(f"Part sequence has a gap or duplicate: {labels}")
    if len(found) < 2:
        raise RuntimeError("Only one part found; expected the split archive parts.")
    return [p for _, p in found]


def validate_part_sizes(parts: list[Path]) -> list[dict]:
    records = []
    sizes = [p.stat().st_size for p in parts]
    if any(n <= 0 for n in sizes):
        raise RuntimeError("At least one archive part is empty.")
    # For a fixed-size split, every part except the last should have the same size.
    if len(set(sizes[:-1])) != 1:
        raise RuntimeError(
            "Non-final parts have unequal sizes; at least one may be truncated. "
            f"Sizes: {sizes}"
        )
    if sizes[-1] > sizes[0]:
        raise RuntimeError(f"Final part is larger than the preceding parts: {sizes}")
    for p in parts:
        records.append({"name": p.name, "bytes": p.stat().st_size, "sha256": sha256_file(p)})
    return records


def join_parts(parts: list[Path], out: Path) -> tuple[int, str]:
    tmp = out.with_name(out.name + ".assembling.tmp")
    if tmp.exists():
        raise RuntimeError(f"Temporary output already exists; inspect before removing: {tmp}")
    total = 0
    h = hashlib.sha256()
    try:
        with tmp.open("xb") as dst:
            for p in parts:
                print(f"Joining {p.name} ({p.stat().st_size:,} bytes)")
                with p.open("rb") as src:
                    for block in iter(lambda: src.read(CHUNK), b""):
                        dst.write(block)
                        h.update(block)
                        total += len(block)
            dst.flush()
            os.fsync(dst.fileno())
        os.replace(tmp, out)
    except Exception:
        # Keep a partial temp file for diagnosis; never mistake it for the final archive.
        raise
    return total, h.hexdigest()


def check_gzip(path: Path) -> None:
    print("Checking gzip stream and CRC through EOF (this reads the full archive)...")
    count = 0
    with gzip.open(path, "rb") as f:
        while True:
            block = f.read(CHUNK)
            if not block:
                break
            count += len(block)
    print(f"GZIP CRC / EOF check: PASS ({count:,} uncompressed bytes read)")


def safe_extract(archive: Path, raw_dir: Path) -> Path:
    dest = raw_dir / "extracted"
    if dest.exists() and any(dest.iterdir()):
        raise RuntimeError(f"Extraction directory already exists and is not empty: {dest}")
    dest.mkdir(parents=True, exist_ok=True)
    root = dest.resolve()
    with tarfile.open(archive, mode="r:gz") as tf:
        members = tf.getmembers()
        for m in members:
            # Refuse links and special files to avoid traversal and link-based writes.
            if not (m.isfile() or m.isdir()):
                raise RuntimeError(f"Refusing non-regular tar member: {m.name!r} (type={m.type!r})")
            name = m.name.replace("\\", "/")
            posix = PurePosixPath(name)
            win = PureWindowsPath(name)
            if posix.is_absolute() or win.is_absolute() or win.drive:
                raise RuntimeError(f"Refusing absolute tar path: {m.name!r}")
            if ".." in posix.parts:
                raise RuntimeError(f"Refusing parent traversal in tar path: {m.name!r}")
            target = (root / Path(*posix.parts)).resolve()
            try:
                target.relative_to(root)
            except ValueError:
                raise RuntimeError(f"Refusing path outside extraction folder: {m.name!r}")
        print(f"Extracting {len(members):,} checked tar members to: {dest}")
        # Every member was checked above; links/special files were rejected.
        tf.extractall(path=dest, members=members, filter="data")
    print("Extraction: PASS")
    return dest


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dir", required=True, type=Path, help="Folder containing .aa ... .ag and readme.txt")
    ap.add_argument("--check", action="store_true", help="Read the joined gzip stream to EOF and verify CRC")
    ap.add_argument("--extract", action="store_true", help="Safely extract to <dir>\\extracted after validation")
    args = ap.parse_args()
    raw_dir = args.dir.resolve()
    if not raw_dir.is_dir():
        ap.error(f"Not a directory: {raw_dir}")
    try:
        parts = find_parts(raw_dir)
        print("Parts in order:", " | ".join(p.name for p in parts))
        part_records = validate_part_sizes(parts)
        archive = raw_dir / ARCHIVE_NAME
        if archive.exists():
            raise RuntimeError(f"Refusing to overwrite existing archive: {archive}")
        total, archive_sha = join_parts(parts, archive)
        print(f"Joined archive: {archive}")
        print(f"Joined bytes: {total:,}")
        print(f"Joined SHA-256: {archive_sha}")
        if args.check or args.extract:
            check_gzip(archive)
        pins = {
            "tool": "assemble_external_parts_local_v1",
            "parts": part_records,
            "archive": {"name": archive.name, "bytes": total, "sha256": archive_sha},
            "gzip_crc_checked": bool(args.check or args.extract),
        }
        pin_path = raw_dir / "external_archive_pins.json"
        if pin_path.exists():
            raise RuntimeError(f"Refusing to overwrite existing pin file: {pin_path}")
        pin_path.write_text(json.dumps(pins, indent=2) + "\n", encoding="utf-8")
        print(f"Provenance pins written: {pin_path}")
        if args.extract:
            safe_extract(archive, raw_dir)
        print("DONE")
        return 0
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
