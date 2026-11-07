"""End-to-end mock for the seedrep chain. RANDOM DATA - NEVER RESULTS."""
import json, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from _test_seedrep_mock import mk, sha16

PRE_CELL = Path("/home/user/M3_seedrep_prereg.py")
FIT_CELL = Path("/home/user/M3_seedrep_fit.py")
B0 = "B0_behaviour_fused"; W1 = "W1_behaviour_fused_plus_weapon_conf"
CP = "W1perm_weapon_rows_permuted"; CR = "W1rand_gaussian_noise_7d"


def run(cell, root, subs=()):
    src = cell.read_text(encoding="utf-8").replace(r"D:\mou-129\thesis_project", str(root))
    for a, b in subs:
        assert a in src, f"substitution target missing: {a}"
        src = src.replace(a, b)
    tmp = root / f"_{cell.stem}.py"; tmp.write_text(src, encoding="utf-8")
    r = subprocess.run([sys.executable, str(tmp)], capture_output=True, text=True, timeout=1800)
    return r.returncode, r.stdout + r.stderr


def parse_scores(out):
    """Read the four seed-42 arm scores printed by the fit cell."""
    vals = {}
    for key, arm in (("B0_beh", B0), ("W1_beh", W1), ("W1perm", CP), ("W1rand", CR)):
        m = re.search(rf"{key}\s+pooled=([0-9.]+)", out)
        assert m, f"could not parse {key}\n{out[-3000:]}"
        vals[arm] = float(m.group(1))
    return vals


def plant(root, vals):
    """Put the mock's own seed-42 numbers into the frozen results/controls files."""
    fit = root / "risk_assessment/runs/m3_fit_prereg_v1/M3_FIT_RESULTS_v1.json"
    aud = root / "risk_assessment/runs/m3_fit_audit_v1/M3_NEGATIVE_CONTROLS_v1.json"
    fit.write_text(json.dumps({"arms": {
        B0: {"pooled_oof_macro_f1": vals[B0]}, W1: {"pooled_oof_macro_f1": vals[W1]}}}, indent=2))
    aud.write_text(json.dumps({"controls": {
        CP: {"pooled_oof_macro_f1": vals[CP], "delta_vs_b0": vals[CP] - vals[B0]},
        CR: {"pooled_oof_macro_f1": vals[CR], "delta_vs_b0": vals[CR] - vals[B0]}}}, indent=2))


base = Path("/home/user/_seedrep_e2e")
if base.exists():
    shutil.rmtree(base)

print("=" * 74)
import os
if os.environ.get("SKIP_TO_6"): pass
print("STEP 1: prereg on clean mock -> SUCCEED")
r1 = base / "s1"; mk(r1)
rc, out = run(PRE_CELL, r1)
assert rc == 0 and "READ-BACK PASS" in out, out[-2500:]
print("  OK")

print("\nSTEP 2: fit with REAL anchors on RANDOM data -> anchor gate must REJECT")
rc, out = run(FIT_CELL, r1)
assert rc != 0, "anchor gate did NOT reject mismatched values"
assert "ANCHOR MISMATCH" in out, out[-2500:]
print("  " + [l for l in out.splitlines() if "RuntimeError" in l][-1][:150])
rep = r1 / "risk_assessment/runs/m3_seedrep_v1"
assert not (rep / "M3_SEEDREP_RESULTS_v1.json").exists(), "results written despite anchor failure"
print("  REJECTED, no results written")
mock_vals = parse_scores(out)
print(f"  mock seed-42 scores: { {k[:6]: round(v,6) for k,v in mock_vals.items()} }")

print("\nSTEP 3: plant mock anchors, rerun full chain -> SUCCEED")
r2 = base / "s2"; mk(r2); plant(r2, mock_vals)
subs = [(f"ANCHOR_B0 = 0.482321", f"ANCHOR_B0 = {mock_vals[B0]!r}"),
        (f"ANCHOR_W1 = 0.500289", f"ANCHOR_W1 = {mock_vals[W1]!r}")]
rc, out = run(PRE_CELL, r2, subs)
assert rc == 0, out[-2500:]
rc, out = run(FIT_CELL, r2)
assert rc == 0, out[-4000:]
assert "ANCHOR PASS" in out and "READ-BACK PASS" in out
assert "MULTI-SEED REPLICATION COMPLETE" in out
print(out[out.index("[6] AGGREGATE"):out.index("[7] Writing")])
res = json.loads((r2 / "risk_assessment/runs/m3_seedrep_v1/M3_SEEDREP_RESULTS_v1.json").read_text())
agg = res["aggregate"]
print(f"  mean={agg['mean_delta_across_seeds']:+.6f} std={agg['std_delta_across_seeds_ddof1']:.6f} "
      f"pos={agg['n_seeds_delta_positive']}/5")

print("\nSTEP 4: verify aggregate arithmetic independently")
ds = np.array([res["per_seed"][str(s)]["delta_w1_minus_b0"] for s in res["seeds"]])
assert abs(ds.mean() - agg["mean_delta_across_seeds"]) < 1e-12
assert abs(ds.std(ddof=1) - agg["std_delta_across_seeds_ddof1"]) < 1e-12
assert int((ds > 0).sum()) == agg["n_seeds_delta_positive"]
for s in res["seeds"]:
    ps = res["per_seed"][str(s)]["pooled_oof_macro_f1"]
    assert abs((ps[W1] - ps[B0]) - res["per_seed"][str(s)]["delta_w1_minus_b0"]) < 1e-12
print("  arithmetic OK; per-seed deltas consistent with arm scores")

print("\nSTEP 5: determinism — refit into a fresh dir, compare")
r3 = base / "s3"; mk(r3); plant(r3, mock_vals)
rc, _ = run(PRE_CELL, r3, subs); assert rc == 0
rc, out3 = run(FIT_CELL, r3); assert rc == 0, out3[-3000:]
res3 = json.loads((r3 / "risk_assessment/runs/m3_seedrep_v1/M3_SEEDREP_RESULTS_v1.json").read_text())
for s in res["seeds"]:
    a = res["per_seed"][str(s)]["pooled_oof_macro_f1"]
    b = res3["per_seed"][str(s)]["pooled_oof_macro_f1"]
    for arm in a:
        assert abs(a[arm] - b[arm]) < 1e-12, f"non-deterministic: seed {s} {arm}"
print("  identical across independent runs -> deterministic")

print("\nSTEP 6: tamper an input AFTER prereg -> fit must REJECT")
r5 = base / "s5"; mk(r5); plant(r5, mock_vals)
rc, _ = run(PRE_CELL, r5, subs); assert rc == 0
npz = r5 / "risk_assessment/runs/m3_paired_features_v1/m3_paired_features_v1.npz"
z = dict(np.load(npz, allow_pickle=True)); z["weapon_conf"] = z["weapon_conf"] * 1.5
np.savez(npz, **z)
rc, out = run(FIT_CELL, r5)
assert rc != 0 and "changed since pre-registration" in out, out[-2000:]
print("  " + [l for l in out.splitlines() if "RuntimeError" in l][-1][:140])

print("\nSTEP 7: rerun fit over existing outputs -> must REFUSE overwrite")
r4 = base / "s4"; mk(r4); plant(r4, mock_vals)
rc, _ = run(PRE_CELL, r4, subs); assert rc == 0
rc, _ = run(FIT_CELL, r4); assert rc == 0
rc, out = run(FIT_CELL, r4)
assert rc != 0 and "refusing to overwrite" in out
print("  " + [l for l in out.splitlines() if "RuntimeError" in l][-1][:140])

print("\n" + "=" * 74)
print("ALL 7 E2E STEPS PASSED")
print("=" * 74)
