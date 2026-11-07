#!/usr/bin/env python3
"""
Figure 4b — Module 3, in the banner-and-icon style, with CORRECT facts.
Build: THESIS-FIG-04B-v1

Why this exists: a restyled copy of Figure 4 circulated with three defects —
  (1) the 66-column breakdown was written as "14 + 7 + 5", which sums to 26;
  (2) the ablation box said "Bootstrap CI, p-value, etc." instead of the results;
  (3) the parameter-free scores, the decisive finding, were absent entirely.
This version keeps the visual style and fixes all three.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from make_figures import Fig, C, FONT, esc   # reuse verified text-centring logic

OUT = Path(__file__).parent

# palette matched to the requested style
P = {
    "navy":   "#0B1F5C",
    "blue":   ("#DBEAFE", "#1D4ED8"),
    "orange": ("#FDE9C8", "#C2740B"),
    "purple": ("#E9E3FB", "#6D28D9"),
    "green":  ("#D7F5E3", "#0E8A50"),
    "red":    ("#FDDDDD", "#C81E1E"),
}


def banner(f, x, y, w, h, text):
    f.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{P["navy"]}"/>')
    f.text(x + w / 2, y + h / 2 + 11, text, 30, "700", "middle", "#FFFFFF")


def panel(f, x, y, w, h, key, title, lines=(), tsize=17, bsize=13.2, lh=19, sw=2.4):
    fill, stroke = P[key]
    f.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" '
                   f'stroke="{stroke}" stroke-width="{sw}"/>')
    ty = y + tsize + 10
    if title:
        f.text(x + w / 2, ty, title, tsize, "700", "middle", stroke)
    n = len(lines)
    if n:
        strip = (tsize + 20) if title else 0
        top = y + strip + max(0.0, (h - strip - n * lh) / 2)
        for i, ln in enumerate(lines):
            txt, bold = (ln[0], ln[1]) if isinstance(ln, tuple) else (ln, False)
            f.text(x + w / 2, top + i * lh + lh * 0.78, txt, bsize,
                   "700" if bold else "400", "middle", "#0F172A")


def sub(f, x, y, w, h, key, title, lines=(), tsize=15.5, bsize=12.8, lh=18):
    fill, stroke = P[key]
    f.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="11" fill="{fill}" '
                   f'stroke="{stroke}" stroke-width="2"/>')
    f.text(x + w / 2, y + tsize + 8, title, tsize, "700", "middle", "#0F172A")
    strip = tsize + 20
    top = y + strip + max(0.0, (h - strip - len(lines) * lh) / 2)
    for i, ln in enumerate(lines):
        txt, bold = (ln[0], ln[1]) if isinstance(ln, tuple) else (ln, False)
        f.text(x + w / 2, top + i * lh + lh * 0.78, txt, bsize,
               "700" if bold else "400", "middle", "#0F172A")


# --- simple inline icons, drawn as paths so no external asset is needed -----
def icon_grid(f, cx, cy, s, col):
    u = s / 3
    f.parts.append(f'<g stroke="{col}" stroke-width="2.2" fill="none">'
                   f'<rect x="{cx-s/2}" y="{cy-s/2}" width="{s}" height="{s}" rx="3"/>'
                   f'<line x1="{cx-s/2}" y1="{cy-u/2}" x2="{cx+s/2}" y2="{cy-u/2}"/>'
                   f'<line x1="{cx-s/2}" y1="{cy+u/2}" x2="{cx+s/2}" y2="{cy+u/2}"/>'
                   f'<line x1="{cx-u/2}" y1="{cy-s/2}" x2="{cx-u/2}" y2="{cy+s/2}"/>'
                   f'<line x1="{cx+u/2}" y1="{cy-s/2}" x2="{cx+u/2}" y2="{cy+s/2}"/></g>')


def icon_target(f, cx, cy, r, col):
    f.parts.append(f'<g stroke="{col}" stroke-width="2.6" fill="none">'
                   f'<circle cx="{cx}" cy="{cy}" r="{r}"/>'
                   f'<circle cx="{cx}" cy="{cy}" r="{r*0.55}"/>'
                   f'<circle cx="{cx}" cy="{cy}" r="{r*0.16}" fill="{col}"/>'
                   f'<line x1="{cx-r-6}" y1="{cy}" x2="{cx-r+3}" y2="{cy}"/>'
                   f'<line x1="{cx+r-3}" y1="{cy}" x2="{cx+r+6}" y2="{cy}"/>'
                   f'<line x1="{cx}" y1="{cy-r-6}" x2="{cx}" y2="{cy-r+3}"/>'
                   f'<line x1="{cx}" y1="{cy+r-3}" x2="{cx}" y2="{cy+r+6}"/></g>')


def icon_gear(f, cx, cy, r, col):
    import math
    pts = []
    for i in range(16):
        a = i * math.pi / 8
        rr = r if i % 2 == 0 else r * 0.72
        pts.append(f"{cx+rr*math.cos(a):.1f},{cy+rr*math.sin(a):.1f}")
    f.parts.append(f'<polygon points="{" ".join(pts)}" fill="{col}"/>'
                   f'<circle cx="{cx}" cy="{cy}" r="{r*0.34}" fill="#E9E3FB"/>')


def icon_bars(f, cx, cy, s, col):
    bw = s / 4.2
    for i, hh in enumerate([0.42, 0.68, 1.0]):
        x = cx - s / 2 + i * (bw + bw * 0.35)
        f.parts.append(f'<rect x="{x:.1f}" y="{cy+s/2-s*hh:.1f}" width="{bw:.1f}" '
                       f'height="{s*hh:.1f}" rx="2" fill="{col}"/>')
    f.parts.append(f'<line x1="{cx-s/2-3}" y1="{cy+s/2+3}" x2="{cx+s/2+3}" '
                   f'y2="{cy+s/2+3}" stroke="{col}" stroke-width="2.4"/>')


def icon_check(f, cx, cy, r, col):
    f.parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}"/>'
                   f'<path d="M {cx-r*0.45} {cy} L {cx-r*0.1} {cy+r*0.38} '
                   f'L {cx+r*0.5} {cy-r*0.4}" stroke="#FFFFFF" stroke-width="3.4" '
                   f'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def arrow(f, x1, y1, x2, y2, col=None, label=None, curve=None, loff=0, lside="above"):
    col = col or P["navy"]
    d = (f"M {x1} {y1} Q {curve[0]} {curve[1]} {x2} {y2}" if curve
         else f"M {x1} {y1} L {x2} {y2}")
    f.parts.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2.6" '
                   f'marker-end="url(#ah)"/>')
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if curve:
            mx, my = (x1 + 2*curve[0] + x2)/4, (y1 + 2*curve[1] + y2)/4
        f.text(mx + loff, my + (-9 if lside == "above" else 17), label, 12.4, "600",
               "middle", col)


def build():
    f = Fig(1720, 1340, "", "")
    f.parts = [p for p in f.parts if "<text" not in p]      # drop default title
    banner(f, 170, 22, 1380, 74,
           "Module 3 — Risk-Tier Fusion and the Parameter-Free Baseline")
    f.text(860, 122, "A pre-registered evaluation study, not a deployed risk system",
           15, "400", "middle", "#475569")

    # ---------------- inputs ----------------
    panel(f, 55, 152, 350, 104, "blue", "behaviour_fused[14]",
          ["from the frozen Module 2 export", "p_* block, 50/50 Swin + CLIP"],
          tsize=16.5, bsize=12.8, lh=18)
    panel(f, 55, 274, 350, 104, "orange", "weapon_conf[7]",
          ["from the frozen Module 1 export", "isotonic-calibrated per-class max"],
          tsize=16.5, bsize=12.8, lh=18)

    # ---------------- paired table (CORRECT breakdown) ----------------
    panel(f, 470, 176, 470, 178, "purple", "Paired Feature Table",
          [("532 rows × 66 columns", True),
           "bf 14 + bs 14 + bc 14",
           "wc 7 + wf 7 + derived 5 + meta 5",
           "one-to-one join on video_id basename",
           "versioned contract, hash-verified"],
          tsize=18, bsize=12.9, lh=19)
    icon_grid(f, 512, 208, 30, P["purple"][1])
    arrow(f, 405, 204, 470, 240)
    arrow(f, 405, 326, 470, 290)

    # ---------------- target ----------------
    panel(f, 1000, 152, 665, 226, "red", "Target: Rule-Based Tiers",
          [("NOT ground-truth risk", True),
           "fixed a priori, frozen before any fitting",
           "HIGH (7 classes) → 266 videos",
           "MEDIUM (5 classes) → 190 videos",
           "LOW (2 classes) → 76 videos",
           ("a deterministic coarsening of the 14 classes", True),
           ("never compare with Module 2's 0.282549", True)],
          tsize=18, bsize=12.9, lh=20)
    icon_target(f, 1046, 190, 19, P["red"][1])
    arrow(f, 940, 272, 1000, 272)
    f.text(970, 258, "defines", 11.8, "600", "middle", P["navy"])
    f.text(970, 244, "target", 11.8, "600", "middle", P["navy"])

    # ---------------- trained arms ----------------
    panel(f, 55, 420, 780, 214, "green", "Trained Arms — Pre-registered, One Outer Pass",
          [], tsize=17.5)
    sub(f, 80, 470, 355, 140, "green", "B0 — Behaviour Only",
        [("input 14-D", True), "1,059 parameters", "five-seed mean 0.488585"], bsize=13)
    sub(f, 455, 470, 355, 140, "green", "W1 — Behaviour + Weapon",
        [("input 21-D", True), "1,283 parameters", "five-seed mean 0.486566"], bsize=13)
    f.text(445, 626, "MLP 32→16, ReLU, dropout 0.2 → 3 tiers · epochs_max 200, patience 20",
           12.2, "400", "middle", "#0F172A")

    # ---------------- parameter-free ----------------
    panel(f, 875, 420, 790, 214, "green", "Parameter-Free Baseline", [], tsize=17.5)
    sub(f, 900, 470, 355, 140, "green", "RULE 1 — declared PRIMARY",
        ["sum within tier → argmax", ("macro-F1 0.495637", True), "beats 3 of 5 seeds per arm"],
        bsize=13)
    sub(f, 1280, 470, 360, 140, "green", "RULE 2 — declared SECONDARY",
        ["tier of the argmax class", ("macro-F1 0.507525", True), "beats all ten trained runs"],
        bsize=13)
    f.text(1270, 626, "0 fitted parameters · 0 training runs · 0.02 s CPU · zero seed variance",
           12.2, "400", "middle", "#0F172A")

    arrow(f, 705, 354, 445, 420, curve=(560, 392))
    arrow(f, 705, 354, 1270, 420, curve=(1010, 392))

    # ---------------- evaluation ----------------
    panel(f, 330, 672, 1060, 96, "purple", "Head-to-Head Evaluation",
          ["5 frozen folds · pooled out-of-fold macro-F1 · one outer scoring pass"],
          tsize=18, bsize=13, lh=20)
    icon_gear(f, 378, 720, 22, P["navy"])
    arrow(f, 445, 634, 700, 672)
    arrow(f, 1270, 634, 1020, 672)

    # ---------------- results ----------------
    panel(f, 55, 812, 780, 214, "red", "Weapon Ablation Outcome",
          ["seed 42 delta +0.017968 looked positive",
           "95% bootstrap CI for the delta: [−0.023398, +0.059039]",
           "sign test p = 1.000 · McNemar p = 0.3351",
           ("five-seed mean delta −0.002019 · positive in 2 of 5", True),
           ("seed 42 was the MAXIMUM → did not replicate", True),
           "real weapon still beat both noise controls, so"],
          tsize=17.5, bsize=12.9, lh=19)
    icon_bars(f, 100, 848, 30, P["red"][1])
    f.text(445, 1014, "'the weapon channel carries zero information' is NOT permitted",
           12.6, "700", "middle", P["red"][1])

    panel(f, 875, 812, 790, 214, "green", "The Decisive Finding",
          [("best trained run anywhere = 0.500289", True),
           ("RULE 2 = 0.507525 beats all ten trained runs", True),
           "seed SD across the replication = 0.015042",
           "larger than the weapon effect being estimated",
           ("the fusion head was never the bottleneck", True),
           "a 944-param attention head was therefore NOT built"],
          tsize=17.5, bsize=12.9, lh=19)
    icon_check(f, 920, 848, 17, P["green"][1])
    f.text(1270, 1014, "RULE 2 stays SECONDARY — promoting it now is post-hoc selection",
           12.6, "700", "middle", P["green"][1])

    arrow(f, 700, 768, 445, 812)
    arrow(f, 1020, 768, 1270, 812)

    # ---------------- claim boundary ----------------
    panel(f, 55, 1064, 1610, 128, "green", "What May Be Claimed",
          ["a reproducible, hash-pinned, pre-registered evaluation of whether weapon and behaviour fuse reliably",
           "a measured cross-domain detector transfer failure · a non-robust apparent gain · a single-seed risk demonstration",
           ("a parameter-free baseline that beats the trained head, locating the bottleneck in upstream feature quality", True),
           "no safety, deployability or guaranteed-accuracy claim · the 168-video sealed test was never opened"],
          tsize=17.5, bsize=12.9, lh=20)
    icon_check(f, 100, 1098, 17, P["green"][1])

    f.note(55, 1234, ["Every number traces to a lab run whose output was pasted back and cross-checked, "
                      "or to the recorded five-seed replication."], 12.2)
    f.note(55, 1256, ["Column breakdown corrected: an earlier restyled copy said '14 behaviour + 7 weapon + 5 meta', "
                      "which sums to 26, not 66."], 12.2)
    f.note(55, 1278, ["The three tier scores are NOT risk-assessment performance and must never be compared "
                      "with the 14-class macro-F1 of 0.282549."], 12.2)
    return f.save("fig04b_module3_styled")


if __name__ == "__main__":
    print("THESIS-FIG-04B-v1 — banner/icon style, corrected facts")
    build()
