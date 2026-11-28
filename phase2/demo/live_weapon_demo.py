# live_weapon_demo.py | PC-M1-LIVEDEMO-33-v1
# A live demonstration of WHERE the detector works and where it stops working.
#
# This is a DEMONSTRATION, not a measurement. It produces no thesis number and
# no claim. The recorded constraint stands: no production-readiness and no
# reliable random-CCTV or webcam performance claim (V7 lines 5008, 5095).
#
# What makes it worth showing: the overlay reports the detected object's width
# in pixels and as a fraction of the frame, against the thresholds measured in
# master_v2 5.25. Walk backwards from the camera and the detection dies on
# camera, at the scale the thesis says it should.
#
# Run from a terminal, not from Jupyter:
#     python phase2\demo\live_weapon_demo.py
# Keys:  q quit  ·  s save a snapshot  ·  [ / ] lower or raise the threshold

import os, sys, time, argparse, logging
from pathlib import Path
import numpy as np
import cv2

CELL_BUILD = "PC-M1-LIVEDEMO-33-v1"

ROOT  = Path(os.environ.get("THESIS_ROOT", r"D:/mou-129/thesis_project"))
CKPT  = ROOT / "phase2" / "stage2_m1_yolo" / "runs_clean_v1" / "train_v1" / "weights" / "best.pt"
CKPT_SHA = "7e49c8b92d15144e6dfc87514541b9031f616007bfc046828c99988a6ef749e4"
SHOTS = ROOT / "phase2" / "demo" / "snapshots"

# measured in master_v2 5.25, on the scene-disjoint validation split
W_STRONG, W_MARGINAL = 96, 48      # px: recall 0.8346 at 96, 0.3786 at 48
CCTV_FRAC = 0.0367                 # real UCF-Crime CCTV median, 5.20
TRAIN_FRAC = 0.3267                # the detector's own training data, 5.20

ap = argparse.ArgumentParser()
ap.add_argument("--cam", type=int, default=0)
ap.add_argument("--conf", type=float, default=0.35)
ap.add_argument("--imgsz", type=int, default=640)
ap.add_argument("--width", type=int, default=1280)
ap.add_argument("--height", type=int, default=720)
args = ap.parse_args()

print(f"[BUILD] {CELL_BUILD}")
if not CKPT.is_file():
    sys.exit(f"checkpoint not found: {CKPT}\n"
             f"copy best.pt there, or set THESIS_ROOT")

import hashlib
h = hashlib.sha256()
with open(CKPT, "rb") as fh:
    for b in iter(lambda: fh.read(1 << 20), b""):
        h.update(b)
got = h.hexdigest()
print(f"[CKPT ] {CKPT}")
print(f"[CKPT ] sha256 {got}")
print(f"[CKPT ] {'matches the thesis pin' if got == CKPT_SHA else 'DOES NOT MATCH THE PIN'}")

logging.getLogger("ultralytics").setLevel(logging.ERROR)
import torch
from ultralytics import YOLO
DEVICE = 0 if torch.cuda.is_available() else "cpu"
print(f"[DEV  ] {'cuda: ' + torch.cuda.get_device_name(0) if DEVICE == 0 else 'cpu'}")
model = YOLO(str(CKPT))
NAMES = dict(model.names)
print(f"[CLASS] {NAMES}")

cap = cv2.VideoCapture(args.cam, cv2.CAP_DSHOW if os.name == "nt" else 0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH,  args.width)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, args.height)
if not cap.isOpened():
    sys.exit(f"could not open camera {args.cam}")

GREEN, AMBER, RED, GREY = (80, 220, 100), (0, 190, 255), (60, 60, 240), (190, 190, 190)
conf_t = args.conf
fps, t_prev = 0.0, time.time()
print("\nq quit · s snapshot · [ lower threshold · ] raise threshold\n")

def band(px):
    if px >= W_STRONG:
        return GREEN, "strong regime"
    if px >= W_MARGINAL:
        return AMBER, "marginal"
    return RED, "below the measured cliff"

while True:
    ok, frame = cap.read()
    if not ok:
        break
    H, W = frame.shape[:2]
    res = model.predict(frame, imgsz=args.imgsz, conf=conf_t, iou=0.5,
                        max_det=20, device=DEVICE, verbose=False)[0]

    hits = []
    b = res.boxes
    if b is not None and int(b.shape[0]):
        xy = b.xyxy.cpu().numpy()
        cf = b.conf.cpu().numpy()
        cl = b.cls.cpu().numpy().astype(int)
        for j in np.argsort(-cf):
            x1, y1, x2, y2 = (float(v) for v in xy[j])
            bw = x2 - x1
            if bw <= 1:
                continue
            frac = bw / W
            col, tag = band(bw)
            hits.append((NAMES.get(int(cl[j]), "?"), float(cf[j]), bw, frac, tag))
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), col, 2)
            lab = f"{NAMES.get(int(cl[j]), '?')} {cf[j]:.2f}"
            sub = f"{bw:.0f}px  {frac:.3f} of frame  [{tag}]"
            cv2.rectangle(frame, (int(x1), int(y1) - 38), (int(x1) + 330, int(y1)),
                          (25, 25, 25), -1)
            cv2.putText(frame, lab, (int(x1) + 6, int(y1) - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.62, col, 2)
            cv2.putText(frame, sub, (int(x1) + 6, int(y1) - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, GREY, 1)

    # ---- the scale ruler: where this detection sits between the two regimes
    rx, ry, rw, rh = 20, H - 70, W - 40, 14
    cv2.rectangle(frame, (rx, ry), (rx + rw, ry + rh), (45, 45, 45), -1)
    def xof(f):                      # log scale from 0.01 to 1.0 of frame width
        f = min(max(f, 0.01), 1.0)
        return int(rx + rw * (np.log10(f) - np.log10(0.01)) / (0 - np.log10(0.01)))
    cv2.line(frame, (xof(CCTV_FRAC), ry - 6), (xof(CCTV_FRAC), ry + rh + 6), RED, 2)
    cv2.putText(frame, "real CCTV 0.037", (xof(CCTV_FRAC) - 54, ry - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.42, RED, 1)
    cv2.line(frame, (xof(TRAIN_FRAC), ry - 6), (xof(TRAIN_FRAC), ry + rh + 6),
             GREEN, 2)
    cv2.putText(frame, "training 0.327", (xof(TRAIN_FRAC) - 48, ry - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.42, GREEN, 1)
    if hits:
        f0 = hits[0][3]
        cv2.circle(frame, (xof(f0), ry + rh // 2), 7, (255, 255, 255), -1)
        cv2.circle(frame, (xof(f0), ry + rh // 2), 7, (20, 20, 20), 2)

    # ---- HUD
    now = time.time()
    fps = 0.9 * fps + 0.1 / max(now - t_prev, 1e-6)
    t_prev = now
    cv2.rectangle(frame, (0, 0), (W, 56), (22, 22, 22), -1)
    cv2.putText(frame, f"M1 weapon detector  |  conf {conf_t:.2f}  |  {fps:4.1f} fps"
                f"  |  {'GPU' if DEVICE == 0 else 'CPU'}",
                (14, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (230, 230, 230), 1)
    cv2.putText(frame, "DEMONSTRATION ONLY - not a performance measurement. "
                "Trained on 150x150 images; recall falls below ~48 px object width.",
                (14, 44), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (150, 150, 150), 1)

    if hits and hits[0][1] >= conf_t:
        name, c, bw, frac, tag = hits[0]
        col, _ = band(bw)
        cv2.rectangle(frame, (0, 56), (W, 96), col, -1)
        cv2.putText(frame, f"ALERT  {name.upper()}  conf {c:.2f}  "
                    f"width {bw:.0f}px ({frac:.3f} of frame)  -  {tag}",
                    (14, 84), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (15, 15, 15), 2)

    cv2.imshow("M1 live demo - q quit, s snapshot, [ ] threshold", frame)
    k = cv2.waitKey(1) & 0xFF
    if k == ord("q"):
        break
    if k == ord("s"):
        SHOTS.mkdir(parents=True, exist_ok=True)
        p = SHOTS / f"demo_{time.strftime('%Y%m%d_%H%M%S')}.png"
        cv2.imwrite(str(p), frame)
        print(f"saved {p}")
    if k == ord("["):
        conf_t = max(0.05, conf_t - 0.05)
    if k == ord("]"):
        conf_t = min(0.95, conf_t + 0.05)

cap.release()
cv2.destroyAllWindows()
print("\nclosed. Nothing was written except any snapshots you saved.")