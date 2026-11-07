#!/usr/bin/env python3
"""
Thesis architecture figures — hand-authored SVG, exact labels.
Build: THESIS-FIG-01-v1

Every number and name in these figures is taken from the verified project record
(HANDOFF_NEW_CHAT_v6, THESIS_RESULTS_AND_CLAIMS_v2, THESIS_MASTER_CONTEXT_V7).
Nothing is invented. Findings are annotated so a reader cannot mistake the
rule-based tiers for ground-truth risk, or the weapon channel for a proven gain.

Outputs: SVG (vector, for LaTeX / modern Word) + PNG @2x (for any Word version).
"""
from pathlib import Path
import html

OUT = Path(__file__).parent
FONT = "DejaVu Sans, Arial, Helvetica, sans-serif"

# restrained, print-safe palette: one accent per module
C = {
    "data":   ("#F1F5F9", "#475569"),   # slate
    "m1":     ("#FEF3C7", "#B45309"),   # amber
    "m2":     ("#DBEAFE", "#1D4ED8"),   # blue
    "m3":     ("#D1FAE5", "#047857"),   # green
    "warn":   ("#FEE2E2", "#B91C1C"),   # red
    "neutral":("#FFFFFF", "#94A3B8"),
    "ink":    "#0F172A",
    "muted":  "#475569",
    "line":   "#334155",
}


def esc(s):
    return html.escape(str(s), quote=True)


class Fig:
    def __init__(self, w, h, title, subtitle=""):
        self.w, self.h = w, h
        self.parts = []
        self.defs()
        self.parts.append(
            f'<rect width="{w}" height="{h}" fill="#FFFFFF"/>')
        self.text(w / 2, 44, title, 27, "700", "middle", C["ink"])
        if subtitle:
            self.text(w / 2, 72, subtitle, 14.5, "400", "middle", C["muted"])

    def defs(self):
        self.parts.append(f'''<defs>
<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"
        markerHeight="7" orient="auto-start-reverse">
  <path d="M 0 0 L 10 5 L 0 10 z" fill="{C["line"]}"/>
</marker>
<marker id="ahr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"
        markerHeight="7" orient="auto-start-reverse">
  <path d="M 0 0 L 10 5 L 0 10 z" fill="{C["warn"][1]}"/>
</marker>
<marker id="ahg" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"
        markerHeight="7" orient="auto-start-reverse">
  <path d="M 0 0 L 10 5 L 0 10 z" fill="{C["m3"][1]}"/>
</marker>
</defs>''')

    def text(self, x, y, s, size=13, weight="400", anchor="start",
             fill=None, style="normal"):
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}" font-style="{style}" text-anchor="{anchor}" '
            f'fill="{fill or C["ink"]}">{esc(s)}</text>')

    def box(self, x, y, w, h, kind="neutral", title=None, lines=(),
            dash=None, rx=10, tsize=15.5, bsize=12.8, lh=17.5, sw=2):
        fill, stroke = C[kind]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        lines = list(lines)
        # Reserve a title strip, then vertically centre the body inside what is left,
        # so text can never spill past the bottom edge of the box.
        title_strip = (tsize + 13) if title else 0
        if title:
            self.text(x + w / 2, y + tsize + 6, title, tsize, "700", "middle", stroke)
        n = len(lines)
        if n:
            avail = h - title_strip
            block = n * lh
            top = y + title_strip + max(0.0, (avail - block) / 2)
            for i, ln in enumerate(lines):
                # baseline sits ~0.78 of a line below the top of its own line slot
                by = top + i * lh + lh * 0.78
                txt, bold = (ln[0], ln[1]) if isinstance(ln, tuple) else (ln, False)
                self.text(x + w / 2, by, txt, bsize,
                          "700" if bold else "400", "middle", C["ink"])
        return (x, y, w, h)

    def pill(self, cx, cy, label, kind="neutral", size=10.5, padx=9, h=19):
        fill, stroke = C[kind]
        w = len(label) * size * 0.60 + padx * 2
        self.parts.append(
            f'<rect x="{cx-w/2:.1f}" y="{cy-h/2:.1f}" width="{w:.1f}" height="{h}" '
            f'rx="{h/2}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
        self.text(cx, cy + 3.6, label, size, "700", "middle", stroke)

    def arrow(self, x1, y1, x2, y2, label=None, kind="line", dash=None,
              lsize=11.8, lside="above", curve=None, loff=0):
        col = C["line"] if kind == "line" else C[kind][1]
        mk = "ah" if kind == "line" else ("ahr" if kind == "warn" else "ahg")
        d = f' stroke-dasharray="{dash}"' if dash else ""
        if curve:
            cx, cy = curve
            path = f"M {x1} {y1} Q {cx} {cy} {x2} {y2}"
        else:
            path = f"M {x1} {y1} L {x2} {y2}"
        self.parts.append(
            f'<path d="{path}" fill="none" stroke="{col}" stroke-width="2.1" '
            f'marker-end="url(#{mk})"{d}/>')
        if label:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            if curve:
                mx, my = (x1 + 2 * curve[0] + x2) / 4, (y1 + 2 * curve[1] + y2) / 4
            dy = -8 if lside == "above" else 16
            self.text(mx + loff, my + dy, label, lsize, "600", "middle", col)

    def band(self, x, y, w, h, label, kind="neutral"):
        fill, stroke = C[kind]
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="1.6" stroke-dasharray="6 4" opacity="0.55"/>')
        self.text(x + 12, y + 19, label, 12.5, "700", "start", stroke)

    def note(self, x, y, lines, size=11.8, fill=None, lh=16):
        for i, ln in enumerate(lines):
            self.text(x, y + i * lh, ln, size, "400", "start",
                      fill or C["muted"], "italic")

    def save(self, name):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" '
               f'height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
               + "".join(self.parts) + "</svg>")
        p = OUT / f"{name}.svg"
        p.write_text(svg, encoding="utf-8")
        import cairosvg
        cairosvg.svg2png(bytestring=svg.encode("utf-8"),
                         write_to=str(OUT / f"{name}.png"), scale=2.0)
        print(f"  {name}.svg  {p.stat().st_size:>7,} B   + PNG @2x")
        return p


# ===========================================================================
# FIGURE 1 — SYSTEM OVERVIEW
# ===========================================================================
def fig01():
    f = Fig(1700, 1150, "System Architecture — Three-Module Surveillance Pipeline",
            "Development set: 532 UCF-Crime videos · 38 per class × 14 classes · sealed test never opened")

    # ---- data ----
    f.box(560, 100, 580, 96, "data", "UCF-Crime development videos",
          [("532 videos = 38 per class × 14 classes", True),
           "494 abnormal + 38 normal · 5 frozen folds (107/107/106/106/106)"])

    # ---- Module 1 ----
    f.band(60, 232, 660, 300, "MODULE 1 — WEAPON DETECTION", "m1")
    f.box(88, 268, 288, 108, "m1", "YOLO11m detector",
          ["7 weapon classes", "val mAP50 0.9152", "trained on weapon photographs"],
          tsize=14.5, bsize=12.2, lh=16.5)
    f.pill(232, 392, "FROZEN CHECKPOINT", "m1")
    f.box(404, 268, 288, 108, "m1", "Applied to CCTV frames",
          ["64 frames / video · batch 16", "isotonic calibration", "ECE 0.1211 → 0.019"],
          tsize=14.5, bsize=12.2, lh=16.5)
    f.arrow(376, 322, 404, 322)
    f.box(88, 428, 604, 84, "warn", "Measured outcome — domain-transfer failure",
          [("any-weapon flag set on 532/532 videos, including all 38 normals", True),
           "near-chance semantic alignment → treated as a documented negative result"],
          tsize=14, bsize=12.2, lh=17)

    # ---- Module 2 ----
    f.band(980, 232, 660, 300, "MODULE 2 — BEHAVIOUR RECOGNITION", "m2")
    f.box(1008, 268, 288, 108, "m2", "Video Swin (swin3d_t)",
          ["768-D clip features", "Head A: 14-class", "classwise top-quarter pooling"],
          tsize=14.5, bsize=12.2, lh=16.5)
    f.box(1324, 268, 288, 108, "m2", "Frozen zero-shot CLIP",
          ["14-class text prompts", "complementary signal", "no fine-tuning"],
          tsize=14.5, bsize=12.2, lh=16.5)
    f.box(1008, 398, 604, 56, "m2", None,
          [("fixed 50 / 50 probability fusion  →  14 fused class probabilities", True)],
          bsize=13, lh=20)
    f.arrow(1152, 376, 1152, 398)
    f.arrow(1468, 376, 1468, 398)
    f.box(1008, 470, 604, 50, "warn", None,
          [("pooled OOF 14-class macro-F1 = 0.282549 · target 0.50–0.70 NOT MET", True)],
          bsize=12.6, lh=20)
    f.pill(1478, 251, "FROZEN · CLOSED", "m2")

    # ---- arrows from data to modules ----
    f.arrow(700, 196, 380, 268, "video frames", curve=(520, 224))
    f.arrow(1010, 196, 1420, 266, "video clips", curve=(1290, 210), loff=40)

    # ---- Module 3 ----
    f.band(430, 574, 840, 322, "MODULE 3 — RISK-TIER FUSION  (evaluation study)", "m3")
    f.box(460, 610, 780, 66, "m3", "Paired feature table — 532 rows × 66 columns",
          ["one-to-one join on video_id bare basename · versioned contract, hash-verified"],
          tsize=14.5, bsize=12.2, lh=18)
    f.box(460, 694, 374, 92, "m3", "Trained arms",
          ["B0: behaviour_fused[14]", "W1: behaviour_fused[14] + weapon_conf[7]",
           "MLP 32→16, ReLU, dropout 0.2 → 3 tiers"],
          tsize=14, bsize=12, lh=16.5)
    f.box(866, 694, 374, 92, "m3", "Parameter-free baseline",
          [("0 learned parameters · 0 training runs", True),
           "RULE 1: sum within tier → argmax",
           "RULE 2: tier of argmax class"],
          tsize=14, bsize=12, lh=16.5)
    f.box(460, 804, 780, 74, "warn", "Target is rule-based, not ground truth",
          [("LOW / MEDIUM / HIGH are a deterministic coarsening of the 14 classes", True),
           "tier sizes 76 / 190 / 266 — this is NOT risk-assessment performance"],
          tsize=14, bsize=12.2, lh=17)

    f.arrow(300, 540, 452, 643, "weapon_conf[7]", curve=(330, 648), kind="m1", loff=-72)
    f.arrow(1400, 540, 1248, 643, "behaviour_fused[14]", curve=(1392, 648), kind="m2", loff=86)

    # ---- results ----
    f.box(430, 928, 840, 128, "data", "What the evaluation established",
          [("1. Weapon gain +0.017968 at seed 42 did NOT replicate over 5 seeds (mean −0.002019)", False),
           ("2. A 0-parameter rule scored 0.495637 / 0.507525 — beating all ten trained runs", False),
           ("3. The fusion head was therefore never the bottleneck; the ceiling is upstream", False),
           ("4. Public UCA temporal annotations remove only 22.8% of label noise → not adopted", False)],
          tsize=15.5, bsize=12.6, lh=20)

    # ---- sealed test ----
    f.box(60, 610, 340, 128, "warn", "Sealed test — test_001",
          [("168 videos · 12 per class", True),
           "NEVER opened, scored,", "inspected or tuned on",
           "by any module"],
          dash="7 5", tsize=14.5, bsize=12.2, lh=17)

    # ---- legend ----
    f.box(1300, 610, 340, 128, "neutral", "Reading this figure",
          ["amber = Module 1 · blue = Module 2", "green = Module 3 · red = finding / caution",
           "dashed red = deliberately untouched", "all numbers are lab-verified"],
          tsize=14, bsize=11.8, lh=17)

    f.note(60, 1092, ["Every value shown was produced by a run on the lab machine and cross-checked. "
                      "No number is estimated or projected."], 12)
    f.note(60, 1114, ["Rule-based tiers must never be compared with the 14-class macro-F1 of 0.282549 — "
                      "they are different tasks."], 12)
    return f.save("fig01_system_overview")


# ===========================================================================
# FIGURE 2 — MODULE 1
# ===========================================================================
def fig02():
    f = Fig(1500, 900, "Module 1 — Weapon Detection and its Application to CCTV",
            "A detector that is accurate on its own domain, applied out of domain")

    f.box(60, 110, 300, 92, "data", "Training domain",
          ["weapon photographs", "7 classes", "clean, centred, well lit"], bsize=12.4)
    f.box(60, 232, 300, 116, "m1", "YOLO11m training",
          [("validation mAP50 = 0.9152", True), "checkpoint md5-12 e8c1459f78b5",
           "authoritative weights, frozen"], bsize=12.4)
    f.arrow(210, 202, 210, 232)
    f.box(60, 378, 300, 104, "m1", "Isotonic calibration",
          ["on weapon validation split", ("ECE 0.1211 → 0.019", True),
           "n_val 6,530 · n_test 6,550"], bsize=12.4)
    f.arrow(210, 348, 210, 378)
    f.pill(210, 508, "FROZEN — NO RETRAINING", "m1")

    # application chain
    f.band(420, 100, 1020, 400, "APPLICATION TO UCF-CRIME (out of domain)", "m1")
    f.box(452, 140, 210, 96, "data", "CCTV video",
          ["532 development videos", "dark, blurry, crowded"], bsize=12.2, lh=17)
    f.box(700, 140, 210, 96, "m1", "Frame sampling",
          ["64 frames per video", "batch 16", "SEED = 42"], bsize=12.2, lh=17)
    f.box(948, 140, 210, 96, "m1", "Per-frame detection",
          ["raw_conf_min 0.001", "max_det 300", "7 class scores"], bsize=12.2, lh=17)
    f.box(1196, 140, 212, 96, "m1", "Calibrate + aggregate",
          ["isotonic on each score", "per-class MAX over frames", "AGG_THRESH = 0.10"],
          bsize=12.2, lh=17)
    for a, b in [(662, 700), (910, 948), (1158, 1196)]:
        f.arrow(a, 188, b, 188)

    f.box(452, 274, 956, 84, "m1", "Output per video",
          [("7 binary flags  +  7 calibrated confidences  +  detection-frame fraction", True),
           "NO_WEAPON = 7 · 532/532 videos exported in 914.4 s · CSV + NPZ, hash-verified"],
          tsize=14.5, bsize=12.4, lh=19)
    f.arrow(1302, 236, 1302, 274)

    f.box(452, 386, 956, 96, "warn", "Two measured problems",
          [("1. Saturation: the any-weapon flag is set on 532/532 videos — including all 38 normals", True),
           ("2. Semantic misalignment: max AUC vs normal/abnormal = 0.5622, CI [0.471, 0.653]", True),
           "per-class flags are NOT constant (0 of 7) — the aggregate flag is"],
          tsize=14.5, bsize=12.4, lh=18)

    # policy note + consequence
    f.box(60, 552, 660, 150, "warn", "A policy defect, recorded not hidden",
          ["raw_conf_min = 0.001 with max_det = 300 over 64 frames",
           "means a per-class MAX almost always clears AGG_THRESH = 0.10.",
           ("This inflates prevalence. It is a threshold-policy problem,", True),
           ("not proof that the channel carries no information.", True),
           "Re-export was not needed: the alignment check already showed no usable signal."],
          tsize=14.5, bsize=12.3, lh=18)
    f.box(760, 552, 680, 150, "data", "How this is used downstream",
          ["weapon_conf[7] enters Module 3 as the ablation arm W1.",
           "The 7 binary flags are kept for provenance only.",
           ("Correct term: out-of-fold-aligned applied detector scores.", True),
           "One frozen detector was used — never call these 'OOF weapon features'.",
           "M1-training-image ↔ UCF-source disjointness remains UNVERIFIED."],
          tsize=14.5, bsize=12.3, lh=18)

    f.box(60, 730, 1380, 92, "m3", "Conclusion for the thesis",
          [("A high in-domain detection score does not transfer to surveillance video.", True),
           "This is a measured cross-domain transfer failure, not an assumed one — and it is",
           "reported as a finding rather than removed from the pipeline."],
          tsize=15.5, bsize=12.8, lh=20)
    return f.save("fig02_module1_weapon")


# ===========================================================================
# FIGURE 3 — MODULE 2
# ===========================================================================
def fig03():
    f = Fig(1620, 1010, "Module 2 — Behaviour Recognition (14 classes)",
            "Video Swin + frozen zero-shot CLIP, fixed 50/50 probability fusion · CLOSED and hash-pinned")

    f.box(60, 108, 250, 100, "data", "Input video",
          ["532 development videos", "14 classes, 38 each", "5 frozen folds"], bsize=12.3, lh=17)
    f.box(354, 108, 250, 100, "data", "Clip sampling",
          ["grid16 cache (frozen)", "8 draws per video", "temporal jitter"], bsize=12.3, lh=17)
    f.arrow(310, 158, 354, 158)

    # Swin branch
    f.band(650, 96, 920, 250, "HEAD A BRANCH — 14-CLASS RECOGNITION", "m2")
    f.box(680, 134, 268, 92, "m2", "Video Swin swin3d_t",
          ["768-D clip representation", "normal-balanced, 5 epochs", "trained per fold"],
          bsize=12.2, lh=16.5)
    f.box(982, 134, 268, 92, "m2", "Clip class probabilities",
          ["14 scores per clip", "sw_* block in the export"], bsize=12.2, lh=16.5)
    f.box(1284, 134, 256, 92, "m2", "Classwise pooling",
          [("top-quarter per class", True), "keeps the strongest clips",
           "for each class separately"], bsize=12.2, lh=16.5)
    f.arrow(948, 180, 982, 180)
    f.arrow(1250, 180, 1284, 180)
    f.arrow(604, 158, 680, 158)

    f.box(680, 250, 860, 74, "neutral", "Frozen zero-shot CLIP (parallel branch)",
          ["14 text prompts · no fine-tuning · cl_* block in the export",
           "supplies complementary visual-language evidence"],
          tsize=14, bsize=12.2, lh=18)

    # fusion
    f.box(650, 384, 920, 78, "m2", "Fixed 50 / 50 probability fusion",
          [("p = 0.5 × swin_top_quarter  +  0.5 × clip_only", True),
           "reference variant nb5ep / fusion_top_quarter → the p_* block, used as behaviour_fused[14]"],
          tsize=15.5, bsize=12.6, lh=19)
    f.arrow(1470, 226, 1470, 384, curve=(1600, 302))
    f.arrow(1110, 324, 1110, 384)

    # Head B
    f.box(60, 384, 540, 152, "m2", "Head B — binary abnormal vs normal",
          ["logistic head on video features", "per-fold frozen UCF-trained Swin backbone",
           "ShanghaiTech original-training normals permitted here only",
           ("ROC-AUC 0.896388 · AP 0.990043", True),
           "completeness only — AP is NOT a headline result"],
          tsize=14.5, bsize=12.2, lh=18)
    f.arrow(310, 208, 310, 384)

    # export + results
    f.box(650, 500, 920, 88, "data", "Frozen export — 532 rows × 53 columns",
          ["11 meta + p_* (14 fused) + sw_* (14 Swin) + cl_* (14 CLIP)",
           "hash-pinned · never regenerated · the single input source for Module 3"],
          tsize=15, bsize=12.5, lh=19)
    f.arrow(1110, 462, 1110, 500)

    f.box(60, 620, 740, 176, "warn", "Authoritative result",
          [("pooled OOF 14-class macro-F1 = 0.282549", True),
           "95% CI [0.2443, 0.3168] · accuracy 0.295113 (157/532)",
           "target 0.50–0.70 → NOT MET · Holm correction: 0 of 6 survive",
           "weakest classes: Shooting F1 0.11, Assault F1 0.08",
           ("fold-mean macro-F1 0.266176 is a DIFFERENT estimand — never mix them", True)],
          tsize=15, bsize=12.4, lh=19)

    f.box(830, 620, 740, 176, "data", "Why the ceiling is here",
          ["weak video-level labels: the crime occupies a small part of each video",
           "only 38 independent videos per class — no new scenes can be synthesised",
           "large train / held-out gap; sparse sampling can miss short events",
           ("independent evidence: 8 of 31 videos labelled Shooting have no weapon", True),
           ("mentioned in any human caption of the public UCA annotation", True)],
          tsize=15, bsize=12.4, lh=19)

    f.box(60, 826, 1510, 108, "m3", "Status and boundaries",
          [("Module 2 is CLOSED. No further experiments. The export and grid16 cache are never regenerated.", True),
           "Reopening it would invalidate the whole Module 3 chain, so the UCA temporal-annotation route was",
           "measured and rejected instead. The 3-tier scores in Module 3 are a coarsening of these same 14 classes",
           "and must never be compared with 0.282549 as if they were a separate risk result."],
          tsize=15.5, bsize=12.6, lh=19)
    return f.save("fig03_module2_behaviour")


# ===========================================================================
# FIGURE 4 — MODULE 3
# ===========================================================================
def fig04():
    f = Fig(1660, 1080, "Module 3 — Risk-Tier Fusion and the Parameter-Free Baseline",
            "A pre-registered evaluation study, not a deployed risk system")

    # inputs
    f.box(60, 108, 380, 96, "m2", "behaviour_fused[14]",
          ["from the frozen Module 2 export", "p_* block, 50/50 Swin + CLIP"],
          bsize=12.4, lh=18)
    f.box(60, 226, 380, 96, "m1", "weapon_conf[7]",
          ["from the frozen Module 1 export", "isotonic-calibrated per-class max"],
          bsize=12.4, lh=18)
    f.box(490, 152, 360, 128, "m3", "Paired feature table",
          [("532 rows × 66 columns", True),
           "join on video_id bare basename",
           "bf 14 · bs 14 · bc 14 · wc 7 · wf 7",
           "+ 5 derived + 5 meta"],
          bsize=12.3, lh=17.5)
    f.arrow(440, 156, 490, 190)
    f.arrow(440, 274, 490, 242)

    # taxonomy
    f.box(900, 108, 700, 214, "warn", "Target: rule-based tiers (NOT ground-truth risk)",
          [("tier = f(class_name), fixed a priori and frozen before any fitting", True),
           "HIGH (7 classes): Abuse, Arson, Assault, Explosion, RoadAccidents, Robbery, Shooting → 266",
           "MEDIUM (5): Arrest, Burglary, Fighting, Stealing, Vandalism → 190",
           "LOW (2): Normal_Videos_event, Shoplifting → 76",
           ("This is a deterministic coarsening of the 14-class problem.", True),
           ("Never compare its macro-F1 with Module 2's 0.282549.", True)],
          tsize=15, bsize=12.3, lh=19)

    # two arms
    f.band(60, 350, 780, 300, "TRAINED ARMS — pre-registered, one outer pass", "m3")
    f.box(88, 390, 340, 96, "m3", "B0 — behaviour only",
          [("input 14-D", True), "1,059 parameters"], bsize=12.4, lh=18)
    f.box(470, 390, 342, 96, "m3", "W1 — behaviour + weapon",
          [("input 21-D", True), "1,283 parameters"], bsize=12.4, lh=18)
    f.box(88, 506, 724, 122, "m3", "Identical frozen recipe for both arms",
          ["MLP 32 → 16, ReLU, dropout 0.2, output 3 · AdamW lr 1e-3, wd 1e-4 · batch 16",
           "epochs_max 200, early stopping on inner-validation macro-F1, patience 20",
           "class weights cnt.sum() / (3 × cnt) · 5 frozen M2 folds · inner stratified 20% selects the epoch only",
           "leakage guard: class_name, class_idx, y_binary and fold never enter the model"],
          tsize=14.5, bsize=12.1, lh=18)
    f.arrow(670, 280, 450, 390, curve=(560, 330))

    # analytic
    f.band(880, 350, 720, 300, "PARAMETER-FREE BASELINE", "m3")
    f.box(908, 390, 664, 96, "m3", "No learning at all",
          [("0 fitted parameters · 0 training runs · 0.02 s CPU · zero seed variance", True),
           "uses the same frozen taxonomy and the same behaviour probabilities"],
          bsize=12.4, lh=18)
    f.box(908, 506, 322, 122, "m3", "RULE 1 — declared PRIMARY",
          ["sum the 14 probabilities", "inside each tier,", "take the argmax tier",
           ("macro-F1 0.495637", True)], bsize=12.3, lh=18)
    f.box(1250, 506, 322, 122, "m3", "RULE 2 — declared SECONDARY",
          ["take the argmax class,", "use its tier",
           ("macro-F1 0.507525", True), "must NOT be promoted to 'our method'"],
          bsize=12.3, lh=18)
    f.arrow(1120, 322, 1120, 388, kind="m3")
    f.arrow(980, 322, 700, 388, "same target", curve=(860, 350), kind="m3", loff=-30)

    # results table
    f.box(60, 678, 1540, 168, "data", "Head-to-head result",
          [("B0 five-seed mean 0.488585   ·   W1 five-seed mean 0.486566   ·   best single trained run 0.500289", True),
           ("RULE 1 beats 3 of 5 seeds in each arm.   RULE 2 beats all ten trained runs.", True),
           "seed SD across the replication = 0.015042, larger than the weapon effect being estimated",
           "RULE 2 leads the best trained run by +0.007236  (+1.39 seed SD above the W1 mean)",
           ("Conclusion: the fusion head was never the bottleneck — added capacity has no headroom.", True),
           "A 944-parameter taxonomy-aware attention head (M3-TAN) was therefore proposed, audited, and NOT built."],
          tsize=15.5, bsize=12.5, lh=19)

    f.box(60, 866, 760, 164, "warn", "Weapon ablation outcome",
          ["seed 42 delta +0.017968 looked positive",
           "bootstrap CI [−0.023398, +0.059039] spans zero · sign p = 1.000 · McNemar p = 0.3351",
           "five-seed mean delta −0.002019 · positive in only 2 of 5 seeds",
           ("seed 42 was the MAXIMUM of the five → the gain did not replicate", True),
           "real weapon scores still scored above both noise controls, so the claim",
           ("'the weapon channel carries zero information' is NOT permitted", True)],
          tsize=14.5, bsize=12.1, lh=18)

    f.box(850, 866, 750, 164, "m3", "What may be claimed",
          ["a reproducible, hash-pinned, pre-registered fusion evaluation",
           "a measured cross-domain detector transfer failure",
           "a non-robust apparent gain, and a concrete single-seed risk demonstration",
           ("a parameter-free baseline that beats the trained head, locating the", True),
           ("bottleneck in upstream feature quality rather than fusion capacity", True),
           "no safety, deployability or guaranteed-accuracy claim is made"],
          tsize=14.5, bsize=12.1, lh=18)
    return f.save("fig04_module3_fusion")


# ===========================================================================
# FIGURE 5 — EVALUATION PROTOCOL
# ===========================================================================
def fig05():
    f = Fig(1520, 900, "Evaluation Protocol — Nested Cross-Validation on Frozen Folds",
            "One outer scoring pass · inner split selects the epoch only · no sweeps, no test-based selection")

    f.box(60, 108, 1400, 74, "data", "532 development videos · 5 folds frozen by Module 2 and reused unchanged",
          ["fold sizes 107 / 107 / 106 / 106 / 106 · 38 normal + 494 abnormal · the same folds for every arm and every seed"],
          tsize=15.5, bsize=12.6, lh=20)

    # outer loop illustration
    f.text(60, 224, "Outer loop — each fold is held out exactly once", 15, "700", "start", C["ink"])
    x0, y0, bw, bh, gap = 60, 244, 262, 62, 22
    for i in range(5):
        x = x0 + i * (bw + gap)
        held = i == 0
        f.box(x, y0, bw, bh, "m3" if held else "neutral", None,
              [(f"Fold {i+1}", True), "OUTER TEST" if held else "outer train"],
              bsize=12.5, lh=18)
    f.note(x0, y0 + bh + 26,
           ["Exactly five outer passes. Each held-out fold is scored once; predictions are "
            "then pooled across all 532 videos."], 12.3)

    # inner split
    f.box(60, 348, 680, 150, "m3", "Inside each outer-training set (~425 videos)",
          ["stratified 20% inner-validation split (~85 videos)",
           "inner-train ~340 videos, of which only ~48 are LOW tier",
           ("the inner split selects the stopping epoch ONLY", True),
           "it never selects architecture, features, thresholds or hyperparameters",
           "inner_seed = seed×1000 + fold · refit_seed = seed×2000 + fold"],
          tsize=15, bsize=12.3, lh=18)

    f.box(780, 348, 680, 150, "m2", "Leakage guards",
          ["class_name, class_idx, y_binary and fold are never model inputs",
           "the taxonomy is fixed a priori, before any fitting",
           "weapon scores come from one frozen detector, aligned out-of-fold",
           ("correct term: out-of-fold-aligned applied detector scores", True),
           "no fusion-alpha sweep, no post-hoc threshold tuning"],
          tsize=15, bsize=12.3, lh=18)

    f.box(60, 530, 680, 132, "data", "Uncertainty and controls",
          ["paired bootstrap, 10,000 resamples, on the same videos",
           "fold-stability, sign test, McNemar exact test",
           "two post-hoc controls: permuted weapon rows, and 7-D Gaussian noise",
           ("controls are diagnostic only — never used to re-select a model", True)],
          tsize=15, bsize=12.3, lh=18)

    f.box(780, 530, 680, 132, "m3", "Replication and the analytic check",
          ["seeds 42–46 declared before running · 100 fits · anchor on seed 42 PASSED",
           "all five seeds reported; none added or removed after seeing results",
           ("the parameter-free rules need no fitting and have zero seed variance", True),
           "any future gain must exceed the measured seed SD of 0.015042"],
          tsize=15, bsize=12.3, lh=18)

    f.box(60, 706, 1400, 146, "warn", "What this protocol does and does not license",
          [("It licenses: a pre-registered, reproducible comparison with honest uncertainty.", True),
           ("It does not license: a risk-assessment claim, a safety claim, or any use of the sealed test.", True),
           "The 168-video sealed test was never opened, scored or inspected. The 532 development videos have been",
           "examined repeatedly, so results on them are nominal. Any newly fitted decision rule on these same folds",
           "is nominal unless it is pre-registered before fitting."],
          tsize=15.5, bsize=12.5, lh=19)
    return f.save("fig05_evaluation_protocol")


if __name__ == "__main__":
    print("THESIS-FIG-01-v1 — generating architecture figures")
    for fn in (fig01, fig02, fig03, fig04, fig05):
        fn()
    print("done. SVG = vector for LaTeX/Word; PNG = 2x raster for any editor.")
