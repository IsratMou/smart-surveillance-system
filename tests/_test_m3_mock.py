"""Synthetic mock harness for M3 chain tests. NOT lab data. All values random."""
import json, hashlib, tempfile, subprocess, sys
from pathlib import Path
import numpy as np

M2C = ["Abuse","Arrest","Arson","Assault","Burglary","Explosion","Fighting",
       "Normal_Videos_event","RoadAccidents","Robbery","Shooting","Shoplifting",
       "Stealing","Vandalism"]
HOME = Path("/home/user")


def sha16(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()[:16]


def mk(root, corrupt=None):
    pair = root / "risk_assessment" / "runs" / "m3_paired_features_v1"
    pair.mkdir(parents=True, exist_ok=True)
    plan = root / "risk_assessment" / "runs" / "m3_plan_v1"
    plan.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(11)
    N = 532
    cn_list = [M2C[i % 14] for i in range(N)]
    vid = np.array([f"{cn_list[i]}{i:03d}_x264.mp4" for i in range(N)], dtype=object)
    cn = np.array(cn_list, dtype=object)
    fold = (np.arange(N) % 5) + 1
    yb = (cn != "Normal_Videos_event").astype(int)
    bf = rng.dirichlet(np.ones(14), size=N)
    wc = rng.uniform(0, 1, size=(N, 7))
    wf = (wc >= 0.1).astype(int)
    npz = pair / "m3_paired_features_v1.npz"
    np.savez_compressed(npz, video_id=vid, class_name=cn, class_idx=np.arange(N) % 14,
                        fold=fold, y_binary=yb, behaviour_fused=bf,
                        weapon_conf=wc, weapon_flag=wf)
    csvp = pair / "m3_paired_features_v1.csv"
    csvp.write_text("video_id\n" + "\n".join(vid))
    cp = pair / "m3_feature_contract_v1.json"
    cp.write_text(json.dumps({"n_videos": N, "outputs_sha256_16":
                              {"csv": sha16(csvp), "npz": sha16(npz)}}))
    (pair / "m3_pairing_audit_v1.json").write_text(json.dumps({"self_audit_pass": True}))
    (pair / "m3_contract_addendum_v1.json").write_text(
        json.dumps({"original_contract_sha256_16": sha16(cp)}))
    (plan / "M3_READINESS_AUDIT_v1.json").write_text(
        json.dumps({"supervisor_approval": "PENDING"}))
    return root


def run_chain(root, upto="M3_closeout.py", skip=()):
    order = ["M3_prereg_freeze.py", "M3_fit_prereg.py", "M3_fit_audit.py", "M3_closeout.py"]
    logs = {}
    for script in order:
        if script in skip:
            continue
        s = (HOME / script).read_text().replace(r"D:\mou-129\thesis_project", str(root))
        p = root / script
        p.write_text(s)
        o = subprocess.run([sys.executable, str(p)], capture_output=True, text=True)
        logs[script] = o
        if "COMPLETE" not in o.stdout:
            return logs, script
        if script == upto:
            break
    return logs, None
