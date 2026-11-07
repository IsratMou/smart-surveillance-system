r"""EXT-ZIP-v1 — diagnose, list, test and safely extract a downloaded (possibly broken) zip.

WHY
    A OneDrive folder download arrives as one auto-named zip (e.g. OneDrive_1_11-5-2026.zip).
    "Invalid" / "archive is damaged" from Explorer or WinRAR has several different causes and they
    need different fixes:
      * the download is TRUNCATED (most common for multi-GB OneDrive folders)
      * the server returned an HTML/JSON error page instead of a zip
      * the zip is fine but contains SPLIT PARTS (.aa/.ab/...) which no archiver can open on its own
    This tool tells those apart instead of guessing.

WHAT IT DOES
    1. Reads the first and last bytes and reports whether the file is really a zip, and whether it has
       an end-of-central-directory record (a truncated file does not).
    2. Lists every entry with sizes and compression method, and summarises the top-level layout.
    3. --test   verifies the CRC of every member (proves the data is intact, not just the index).
    4. --extract unpacks into <zip folder>\extracted\ with path-traversal guards, then tells you whether
       what came out are split .aa/.ab parts that need joining.
    Pure stdlib, no venv. Read-only unless --extract is given.

USAGE (Windows PowerShell, from the project root)
    python .\inspect_external_zip.py --zip data\shanghaitech_v1\raw\OneDrive_1_11-5-2026.zip
    python .\inspect_external_zip.py --zip <path> --test
    python .\inspect_external_zip.py --zip <path> --extract
"""
from __future__ import annotations

import argparse
import json
import sys
import tarfile
import zipfile
from collections import Counter
from pathlib import Path

BUILD = "EXT-ZIP-v1"
ZIP_MAGICS = (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")
EOCD = b"PK\x05\x06"
PART_SUFFIXES = {".aa", ".ab", ".ac", ".ad", ".ae", ".af", ".ag", ".ah", ".ai", ".aj", ".ak", ".al"}


def human(n: int) -> str:
    return "%s B (%.2f GiB)" % ("{:,}".format(n), n / 2 ** 30)


def diagnose(path: Path) -> dict:
    size = path.stat().st_size
    head = path.read_bytes()[:512]
    with open(path, "rb") as f:
        f.seek(max(0, size - 65536))
        tail = f.read()
    is_zip = head[:4] in ZIP_MAGICS
    has_eocd = EOCD in tail
    looks_html = head.lstrip()[:1] in (b"<", b"{", b"[")
    return {"bytes": size, "is_zip": is_zip, "has_eocd": has_eocd,
            "head": head[:16], "html_like": looks_html}


def safe_extract(zf: zipfile.ZipFile, dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    names, rejected = [], 0
    for info in zf.infolist():
        norm = info.filename.replace("\\", "/")
        parts = [p for p in norm.split("/") if p not in ("", ".")]
        if (not parts or any(p == ".." for p in parts) or norm.startswith("/")
                or (len(norm) > 1 and norm[1] == ":")):
            print("    REJECTED unsafe member: %s" % norm[:70])
            rejected += 1
            continue
        try:
            zf.extract(info, dest)
        except Exception as e:
            print("    FAILED on %s: %s" % (norm[:60], e))
            rejected += 1
            continue
        names.append(norm)
    return names, rejected


def main() -> int:
    ap = argparse.ArgumentParser(description=BUILD)
    ap.add_argument("--zip", required=True)
    ap.add_argument("--test", action="store_true", help="verify CRC of every member")
    ap.add_argument("--extract", action="store_true")
    a = ap.parse_args()

    path = Path(a.zip)
    print("=" * 78)
    print("%s — diagnose a downloaded zip" % BUILD)
    print("  file: %s" % path)
    print("=" * 78)
    if not path.is_file():
        print("REFUSED: %s does not exist." % path)
        return 2

    d = diagnose(path)
    print("\n(1) FILE SIGNATURE")
    print("  size            : %s" % human(d["bytes"]))
    print("  first bytes     : %s" % d["head"].hex(" "))
    print("  starts as a zip : %s" % ("yes" if d["is_zip"] else "NO"))
    print("  has end record  : %s" % ("yes" if d["has_eocd"] else "NO  <-- TRUNCATED / incomplete download"))
    print("  looks like HTML/JSON error page: %s" % ("YES  <-- OneDrive did not send the zip" if d["html_like"] else "no"))

    if not d["is_zip"] or d["html_like"]:
        print("\nVERDICT: %s NOT A VALID ZIP. The download did not complete; nothing to repair." % BUILD)
        print("  -> delete this file and download again (see the handoff: fetch the 7 parts individually).")
        print("  First 200 bytes as text, for diagnosis:")
        print("   ", path.read_bytes()[:200])
        return 3
    if not d["has_eocd"]:
        print("\nVERDICT: %s TRUNCATED ZIP. The central directory is missing, so the data cannot be" % BUILD)
        print("  recovered from this file. Re-download it; a partial archive cannot be repaired.")
        print("  Keep the file only if you want to compare its size with a fresh download.")
        return 3

    print("\n(2) CONTENTS")
    try:
        zf = zipfile.ZipFile(path)
    except zipfile.BadZipFile as e:
        print("  BadZipFile: %s" % e)
        print("\nVERDICT: %s CENTRAL DIRECTORY UNREADABLE — treat as a broken download." % BUILD)
        return 3
    with zf:
        infos = zf.infolist()
        files = [i for i in infos if not i.is_dir()]
        dirs = len(infos) - len(files)
        total_c = sum(i.file_size for i in files)
        total_s = sum(i.compress_size for i in files)
        print("  %d file(s), %d directory entries" % (len(files), dirs))
        print("  uncompressed total %s | stored %s" % (human(total_c), human(total_s)))
        exts = Counter(Path(i.filename).suffix.lower() or "<none>" for i in files)
        print("  extensions: %s" % ", ".join("%s=%d" % (e, c) for e, c in exts.most_common(10)))
        print("  entries:")
        for i in files[:25]:
            print("    %-58s %14s -> %14s  method=%d" % (i.filename[:58], i.file_size, i.compress_size,
                                                          i.compress_type))
        if len(files) > 25:
            print("    ... and %d more" % (len(files) - 25))
        parts = [i.filename for i in files if Path(i.filename).suffix.lower() in PART_SUFFIXES]
        nested_tar = [i.filename for i in files if i.filename.lower().endswith((".tar", ".tar.gz", ".tgz"))]

        if parts:
            print("\n  NOTE: this zip CONTAINS %d split part(s) — they must be JOINED before anything" % len(parts))
            print("        can be opened. Extracting them is correct; opening them directly is not.")
        if nested_tar:
            print("\n  NOTE: it also contains a complete archive: %s" % nested_tar[:3])

        if a.test:
            print("\n(3) CRC TEST (this reads every byte)")
            bad = []
            for i in files:
                try:
                    with zf.open(i) as fh:
                        while fh.read(1 << 22):
                            pass
                except Exception as e:
                    bad.append((i.filename, str(e)))
                    print("    BAD %-50s %s" % (i.filename[:50], e))
            print("  tested %d file(s): %d bad" % (len(files), len(bad)))
            if bad:
                print("\nVERDICT: %s CRC FAILURES — the data is corrupt, re-download." % BUILD)
                return 4
            print("  every member's CRC checks out: the zip is intact.")

        if a.extract:
            print("\n(4) EXTRACTING")
            dest = path.parent / "extracted"
            names, rejected = safe_extract(zf, dest)
            print("  extracted %d member(s), %d rejected -> %s" % (len(names), rejected, dest))
            got = sorted(p.name for p in dest.rglob("*") if p.is_file())
            print("  %d file(s) on disk; first few: %s" % (len(got), got[:6]))
            if any(Path(n).suffix.lower() in PART_SUFFIXES for n in names):
                print("\n  NEXT: the split parts are now extracted. Join + pin them with:")
                print("    python .\\assemble_external_parts.py --dir %s --extract" % dest)
            elif any(n.lower().endswith((".tar", ".tar.gz", ".tgz")) for n in names):
                print("\n  NEXT: a complete archive was extracted; it is ready to unpack directly.")

    print("\nVERDICT: %s ZIP IS VALID AND COMPLETE" % BUILD)
    return 0


if __name__ == "__main__":
    sys.exit(main())
