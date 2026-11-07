# ============================================================================
# UCA TEMPORAL ANNOTATION — LABEL-NOISE FEASIBILITY ANALYSIS
# ============================================================================
# Build : UCA-NOISE-FEASIBILITY-01-v1
# Input : UCFCrime_Train.json  (UCA / CVPR 2024, TRAIN SPLIT ONLY)
#         Source: https://github.com/Xuange923/Surveillance-Video-Understanding
#         File  : UCF Annotation/json/UCFCrime_Train.json
#
# SAFETY
#   Only the TRAIN annotation file is used. UCFCrime_Test.json was NEVER
#   downloaded. No sealed test split is read. No video is decoded. No GPU.
#   This script trains nothing and produces NO performance metric.
#
# QUESTION
#   Would UCA temporal annotation reduce the weak-label noise in UCF-Crime
#   enough to justify re-training Module 2 under a new protocol?
#
# METHOD
#   Three candidate labelling routes are measured on the real annotation file.
#   All keyword lists below are CRUDE and are declared as such. The numbers are
#   an upper-bound style feasibility probe, NOT a validated labelling method and
#   NOT a result to report as model performance.
# ============================================================================
import json
import re
import statistics as st
from pathlib import Path

BUILD = "UCA-NOISE-FEASIBILITY-01-v1"
SRC = Path(__file__).parent / "uca_source" / "UCFCrime_Train.json"

# --- Route A/C: words that might name the labelled crime ---------------------
CRIME_KW = {
    "Abuse":         ["abuse", "beat", "slap", "mistreat", "whip", "kick"],
    "Arrest":        ["arrest", "handcuff", "police", "officer", "patrol car"],
    "Arson":         ["fire", "burn", "flame", "gasoline", "ignit", "lighter", "blaze", "smoke"],
    "Assault":       ["assault", "attack", "punch", "beat", "hit", "kick", "stab"],
    "Burglary":      ["break into", "broke", "pry", "crowbar", "lock", "window", "climb", "sneak", "intrud"],
    "Explosion":     ["explo", "blast", "blew", "blow up", "detonat"],
    "Fighting":      ["fight", "brawl", "scuffle", "punch", "wrestl", "tussle"],
    "RoadAccidents": ["collid", "collision", "crash", "accident", "knock down", "ran over", "overturn"],
    "Robbery":       ["rob", "threat", "knife", "gun", "cashier", "money", "demand", "hostage"],
    "Shooting":      ["shoot", "shot", "gunshot", "firearm", "rifle", "pistol", "fired", "firing"],
    "Shoplifting":   ["shoplift", "shelf", "pocket", "conceal", "hide the", "steal"],
    "Stealing":      ["steal", "stole", "theft", "thief", "snatch", "take away", "took the"],
    "Vandalism":     ["vandal", "smash", "damage", "destroy", "spray", "graffiti", "scratch", "broke"],
}
# Fairness re-test for Shooting: a broader list including the bare word "gun".
SHOOTING_BROAD = ["shoot", "shot", "gun", "firearm", "rifle", "pistol", "fire", "bullet", "weapon"]

# --- Route B: clearly innocuous background ----------------------------------
INNOCUOUS = [
    "passing by", "passed by", "passes by", "pass by", "passing a", "walking on the road",
    "walked on the road", "walking along", "standing on", "standing at", "are talking",
    "talking to each other", "talking with", "is empty", "was empty", "no one", "nobody",
    "nothing happens", "parked on", "parked in", "drove into", "drove past", "driving on the road",
    "sitting on", "sitting in", "a car passes", "cars passing", "two cars passing",
    "walked into the frame", "walks into the frame", "looking around", "leaving the frame",
    "gradually dispersed", "pedestrian", "cyclist passed", "dog", "cat ",
]
CRIME_ISH = [
    "fight", "beat", "hit", "punch", "attack", "rob", "steal", "stole", "shoot", "shot", "gun",
    "knife", "fire", "burn", "explo", "blast", "smash", "damage", "destroy", "arrest", "handcuff",
    "stab", "kick", "threat", "chase", "chased", "ran away", "snatch", "broke", "blood", "fell", "fall",
]


def video_class(name):
    m = re.match(r"^([A-Za-z_]+?)(\d+)_x264", name)
    return m.group(1) if m else name


def union_len(intervals):
    """Total length of the union, so overlapping intervals are not double counted."""
    iv = sorted([list(x) for x in intervals])
    out = []
    for s, e in iv:
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return sum(e - s for s, e in out)


def main():
    d = json.loads(SRC.read_text(encoding="utf-8"))
    print("=" * 78)
    print(f"BUILD = {BUILD}")
    print("UCA label-noise feasibility. NO TRAINING. NO PERFORMANCE METRIC.")
    print("=" * 78)
    print(f"\nsource file : {SRC.name}  (TRAIN split only; Test file never downloaded)")
    print(f"videos      : {len(d)}")
    print(f"key format  : bare basename, no .mp4 suffix "
          f"({any(k.endswith('.mp4') for k in d)} have suffix)")

    nint = [len(v["timestamps"]) for v in d.values()]
    seg = [e - s for v in d.values() for s, e in v["timestamps"]]
    print(f"intervals   : {sum(nint)} total, mean {st.mean(nint):.1f}/video, "
          f"median {st.median(nint)}, max {max(nint)}")
    print(f"interval len: mean {st.mean(seg):.2f}s, median {st.median(seg):.2f}s")
    print(f"non-positive length intervals: {sum(1 for x in seg if x <= 0)}")

    abnormal = {k: v for k, v in d.items() if "Normal" not in video_class(k)}
    normal = {k: v for k, v in d.items() if "Normal" in video_class(k)}
    print(f"\nabnormal {len(abnormal)}   normal {len(normal)}")

    # ---------------- ROUTE A: inside any interval = crime -----------------
    print("\n" + "-" * 78)
    print("ROUTE A — label every clip inside ANY UCA interval as the crime")
    print("-" * 78)
    covA = [union_len(v["timestamps"]) / v["duration"]
            for v in abnormal.values() if v["duration"] > 0]
    ovl = []
    for v in abnormal.values():
        u = union_len(v["timestamps"])
        tot = sum(e - s for s, e in v["timestamps"])
        ovl.append(tot / u if u > 0 else 1.0)
    print(f"  mean timeline still labelled crime : {st.mean(covA)*100:.1f}%")
    print(f"  (current weak label = 100%, so noise removed = {(1-st.mean(covA))*100:.1f}%)")
    print(f"  videos with overlapping intervals  : {sum(1 for o in ovl if o > 1.01)}/{len(ovl)}")
    print(f"  mean overlap factor                : {st.mean(ovl):.2f}x")
    print("  VERDICT: UCA is dense captioning, not anomaly localisation. It annotates")
    print("           nearly the whole video, so this route removes very little noise.")

    # ---------------- ROUTE C: keyword-name the crime ----------------------
    print("\n" + "-" * 78)
    print("ROUTE C — keep only intervals whose sentence names the labelled crime")
    print("-" * 78)
    print(f"  {'class':<16}{'n':>4}{'has match':>11}{'match %':>9}{'matched timeline':>18}")
    n_tot = h_tot = 0
    weighted = []
    for c in sorted(CRIME_KW):
        sel = [(k, v) for k, v in abnormal.items() if video_class(k) == c]
        if not sel:
            continue
        hit = 0
        um = []
        for k, v in sel:
            dur = v["duration"]
            if dur <= 0:
                continue
            m = [[s, e] for (s, e), t in zip(v["timestamps"], v["sentences"])
                 if any(w in t.lower() for w in CRIME_KW[c])]
            if m:
                hit += 1
                um.append(union_len(m) / dur)
        mean_um = st.mean(um) if um else 0.0
        print(f"  {c:<16}{len(sel):>4}{hit:>11}{hit/len(sel)*100:>8.0f}%{mean_um*100:>17.1f}%")
        n_tot += len(sel); h_tot += hit; weighted += um
    print(f"\n  videos with >=1 match : {h_tot}/{n_tot} ({h_tot/n_tot*100:.1f}%)")
    print(f"  videos with NO match  : {n_tot-h_tot}/{n_tot} ({(n_tot-h_tot)/n_tot*100:.1f}%)")
    print(f"  mean matched timeline on matched videos: {st.mean(weighted)*100:.1f}%")
    print("  VERDICT: real noise reduction where it works, but coverage is poor and")
    print("           intent-defined classes fail. The mapper itself adds new noise.")

    # ---------------- ROUTE B: subtract innocuous background ---------------
    print("\n" + "-" * 78)
    print("ROUTE B — mark only clearly innocuous segments as NOT-crime")
    print("-" * 78)
    inn_all, cr_all, am_all = [], [], []
    for k, v in abnormal.items():
        dur = v["duration"]
        if dur <= 0:
            continue
        pure, crime = [], []
        for (s, e), t in zip(v["timestamps"], v["sentences"]):
            tl = t.lower()
            if any(w in tl for w in CRIME_ISH):
                crime.append([s, e])
            elif any(w in tl for w in INNOCUOUS):
                pure.append([s, e])
        i = union_len(pure) / dur
        c = union_len(crime) / dur
        inn_all.append(i); cr_all.append(c); am_all.append(max(0.0, 1 - i - c))
    print(f"  clearly innocuous background : {st.mean(inn_all)*100:5.1f}%")
    print(f"  contains a crime-ish word    : {st.mean(cr_all)*100:5.1f}%")
    print(f"  ambiguous / unlabelled       : {st.mean(am_all)*100:5.1f}%")
    print("  VERDICT: safest route semantically, but removes only a small fraction.")
    print("           Ambiguous segments must be IGNORED in the loss, never called normal.")

    # ---------------- Label-vs-caption disagreement ------------------------
    print("\n" + "-" * 78)
    print("SIDE FINDING — do UCF video-level labels agree with the human captions?")
    print("-" * 78)
    sh = [k for k in abnormal if video_class(k) == "Shooting"]
    narrow_miss = [k for k in sh if not any(
        any(w in t.lower() for w in CRIME_KW["Shooting"]) for t in abnormal[k]["sentences"])]
    broad_miss = [k for k in sh if not any(
        any(w in t.lower() for w in SHOOTING_BROAD) for t in abnormal[k]["sentences"])]
    print(f"  Shooting videos                       : {len(sh)}")
    print(f"  no match, narrow list                 : {len(narrow_miss)}/{len(sh)}")
    print(f"  no match, BROAD list (includes 'gun') : {len(broad_miss)}/{len(sh)}")
    print(f"  -> use the BROAD number. The narrow list overstated the disagreement.")
    print(f"  examples: {broad_miss[:5]}")
    print("  These captions describe walking, talking or fighting, with no weapon mentioned.")
    print("  This is independent evidence that some UCF-Crime video-level labels are noisy.")

    print("\n" + "=" * 78)
    print("SUMMARY — measured on the real UCA TRAIN file")
    print("=" * 78)
    print(f"  noise removed, Route A (naive)          : {(1-st.mean(covA))*100:.1f}%")
    print(f"  noise removed, Route B (safe background): {st.mean(inn_all)*100:.1f}%")
    print(f"  Route C, ON THE {h_tot/n_tot*100:.0f}% OF VIDEOS THAT MATCH: timeline kept "
          f"{st.mean(weighted)*100:.1f}% (down from 100%)")
    print(f"  Route C, averaged over ALL abnormal videos, scoring no-match as zero:")
    print(f"           {st.mean(weighted)*h_tot/n_tot*100:.1f}%  <- NOT a noise-reduction figure;")
    print(f"           the {n_tot-h_tot} unmatched videos would receive NO positive label at all")
    print(f"           and would have to be dropped or handled by a separate rule.")
    print("\n  All keyword lists are crude. A semantic sentence-to-class mapper could do")
    print("  better, but it is unvalidated here and its errors become NEW label noise.")
    print("  No route was trained or evaluated. These are feasibility numbers only.")
    print("=" * 78)


if __name__ == "__main__":
    main()
