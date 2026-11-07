"""Synthetic harness for M3_seedrep_prereg.py. RANDOM VALUES - NEVER RESULTS."""
import csv, hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np

TAX = {"HIGH": ["Abuse", "Arson", "Assault", "Explosion", "RoadAccidents", "Robbery", "Shooting"],
       "MEDIUM": ["Arrest", "Burglary", "Fighting", "Stealing", "Vandalism"],
       "LOW": ["Normal_Videos_event", "Shoplifting"]}
TIERS = ["LOW", "MEDIUM", "HIGH"]; TIDX = {t: i for i, t in enumerate(TIERS)}
CELL = Path("/home/user/M3_seedrep_prereg.py")


def sha16(p):
    h = hashlib.sha256()
    h.update(Path(p).read_bytes())
    return h.hexdigest()[:16]


def mk(root, corrupt=None):
    root = Path(root); m3 = root / "risk_assessment"; runs = m3 / "runs"
    pair = runs / "m3_paired_features_v1"; pre = runs / "m3_prereg_v1"
    fit = runs / "m3_fit_prereg_v1"; aud = runs / "m3_fit_audit_v1"
    clo = runs / "m3_closeout_v1"
    for d in (pair, pre, fit, aud, clo):
        d.mkdir(parents=True, exist_ok=True)
    (clo / "placeholder.json").write_text("{}", encoding="utf-8")

    rng = np.random.default_rng(0)
    vids, cns = [], []
    for t, classes in TAX.items():
        for c in classes:
            for i in range(1, 39):
                vids.append(f"{c}{i:03d}_x264.mp4"); cns.append(c)
    N = len(vids)
    # Stratified folds: interleave classes, then cycle 1..5 -> 107/107/106/106/106
    by_cls = {}
    for i, c in enumerate(cns):
        by_cls.setdefault(c, []).append(i)
    classes = sorted(by_cls)
    order = [by_cls[c][k] for k in range(38) for c in classes]
    fold = np.zeros(N, dtype=np.int64)
    for pos, i in enumerate(order):
        fold[i] = (pos % 5) + 1
    bf = rng.random((N, 14)).astype(np.float32); bf /= bf.sum(1, keepdims=True)
    wc = rng.random((N, 7)).astype(np.float32)
    y = np.array([TIDX[[t for t, cs in TAX.items() if c in cs][0]] for c in cns], dtype=np.int64)

    npz = pair / "m3_paired_features_v1.npz"
    np.savez(npz, video_id=np.array(vids, dtype=object), class_name=np.array(cns, dtype=object),
             fold=fold, behaviour_fused=bf, weapon_conf=wc)
    csvp = pair / "m3_paired_features_v1.csv"
    with csvp.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["video_id", "class_name", "fold"])
        for i in range(N): w.writerow([vids[i], cns[i], int(fold[i])])

    labels = pre / "m3_rule_based_labels_v1.csv"
    with labels.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["video_id", "class_name", "rule_based_risk_tier", "rule_based_risk_idx"])
        for i in range(N): w.writerow([vids[i], cns[i], TIERS[y[i]], int(y[i])])

    prereg = {"seed": 42, "cv_protocol": {"outer_passes": 1},
              "status": "FROZEN_BEFORE_ANY_FITTING",
              "honesty": {"training_performed_by_this_cell": False},
              "target": {"taxonomy": TAX, "tier_counts": np.bincount(y).tolist()},
              "model": {"hidden_layers": [32, 16], "activation": "ReLU", "dropout": 0.2,
                        "output_dim": 3, "optimizer": "AdamW", "lr": 0.001,
                        "weight_decay": 0.0001, "epochs_max": 200, "batch_size": 16,
                        "early_stopping": "inner-val macro-F1, patience 20",
                        "class_weighting": "inverse inner-train frequency"},
              "arms": [{"arm_id": "B0_behaviour_fused", "input_dim": 14, "weapon_used": False},
                       {"arm_id": "W1_behaviour_fused_plus_weapon_conf", "input_dim": 21, "weapon_used": True}]}
    prep = pre / "M3_PREREGISTRATION_v1.json"
    prep.write_text(json.dumps(prereg, indent=2), encoding="utf-8")

    res = fit / "M3_FIT_RESULTS_v1.json"
    res.write_text(json.dumps({"arms": {
        "B0_behaviour_fused": {"pooled_oof_macro_f1": 0.482321},
        "W1_behaviour_fused_plus_weapon_conf": {"pooled_oof_macro_f1": 0.500289}}}, indent=2), encoding="utf-8")
    unc = aud / "M3_RESULT_UNCERTAINTY_v1.json"
    unc.write_text(json.dumps({"paired_bootstrap": {
        "n_boot": 10000, "seed": 42, "delta_ci95": [-0.023398, 0.059039],
        "p_delta_gt_0": 0.8046, "ci_includes_zero": True}}, indent=2), encoding="utf-8")
    ctrl = aud / "M3_NEGATIVE_CONTROLS_v1.json"
    ctrl.write_text(json.dumps({"controls": {
        "W1perm_weapon_rows_permuted": {"pooled_oof_macro_f1": 0.463302,
                                        "delta_vs_b0": 0.463302 - 0.482321},
        "W1rand_gaussian_noise_7d": {"pooled_oof_macro_f1": 0.436668,
                                     "delta_vs_b0": 0.436668 - 0.482321}}}, indent=2), encoding="utf-8")

    contract = pair / "m3_feature_contract_v1.json"
    contract.write_text(json.dumps({"outputs_sha256_16": {
        "csv": sha16(csvp), "npz": sha16(npz)}}, indent=2), encoding="utf-8")

    if corrupt == "npz":
        np.savez(npz, video_id=np.array(vids, dtype=object), class_name=np.array(cns, dtype=object),
                 fold=fold, behaviour_fused=bf, weapon_conf=wc * 2.0)
    elif corrupt == "recipe":
        prereg["model"]["lr"] = 0.01
        prep.write_text(json.dumps(prereg, indent=2), encoding="utf-8")
    elif corrupt == "anchor":
        res.write_text(json.dumps({"arms": {
            "B0_behaviour_fused": {"pooled_oof_macro_f1": 0.400000},
            "W1_behaviour_fused_plus_weapon_conf": {"pooled_oof_macro_f1": 0.500289}}}, indent=2), encoding="utf-8")
    elif corrupt == "labels":
        with labels.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f); w.writerow(["video_id", "class_name", "rule_based_risk_tier", "rule_based_risk_idx"])
            for i in range(N): w.writerow([vids[i], cns[i], TIERS[(y[i]+1) % 3], int((y[i]+1) % 3)])
    elif corrupt == "tiercount":
        np.savez(npz, video_id=np.array(vids[:500], dtype=object), class_name=np.array(cns[:500], dtype=object),
                 fold=fold[:500], behaviour_fused=bf[:500], weapon_conf=wc[:500])
        c2 = json.loads(contract.read_text()); c2["outputs_sha256_16"]["npz"] = sha16(npz)
        contract.write_text(json.dumps(c2, indent=2), encoding="utf-8")
    return root


def run(root):
    root = Path(root)
    src = CELL.read_text(encoding="utf-8").replace(r"D:\mou-129\thesis_project", str(root))
    tmp = root / "_cell.py"; tmp.write_text(src, encoding="utf-8")
    r = subprocess.run([sys.executable, str(tmp)], capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout + r.stderr


if __name__ == "__main__":
    base = Path("/home/user/_seedrep_mock")
    print("=" * 70)
    print("TEST 1: clean inputs -> must SUCCEED")
    rc, out = run(mk(base / "t1"))
    print(out[-1800:]); print(f"rc={rc}"); assert rc == 0, "clean run failed"
    assert "READ-BACK PASS" in out and "NOTHING TRAINED YET" in out
    print(">>> PASS\n")

    guards = [("npz", "hash"), ("recipe", "lr changed"), ("anchor", "recorded B0"),
              ("labels", "taxonomy"), ("tiercount", "532")]
    for i, (kind, expect) in enumerate(guards, start=2):
        print("=" * 70); print(f"TEST {i}: corrupt={kind} -> must REJECT")
        rc, out = run(mk(base / f"t{i}", corrupt=kind))
        tail = [l for l in out.splitlines() if "RuntimeError" in l or "Error" in l]
        print("  " + (tail[-1] if tail else out[-300:]))
        assert rc != 0, f"{kind} was NOT rejected"
        assert expect in out, f"{kind}: expected '{expect}' in output"
        assert not (base / f"t{i}" / "risk_assessment" / "runs" / "m3_seedrep_v1").exists(), \
            f"{kind}: output dir created despite rejection"
        print(">>> REJECTED, no dir written\n")

    print("=" * 70); print("TEST 7: rerun into existing dir -> must REFUSE overwrite")
    rc, out = run(base / "t1")
    assert rc != 0 and "refusing to overwrite" in out
    print("  " + [l for l in out.splitlines() if "RuntimeError" in l][-1])
    print(">>> REFUSED\n")
    print("=" * 70); print("ALL 7 TESTS PASSED")
