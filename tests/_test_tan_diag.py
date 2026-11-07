"""Mock for M3_tan_diag.py. RANDOM DATA - NEVER RESULTS."""
import csv, json, shutil, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'/home/user')
from _test_seedrep_mock import mk, sha16, TAX, TIERS

M2_CLASSES=["Abuse","Arrest","Arson","Assault","Burglary","Explosion","Fighting",
            "Normal_Videos_event","RoadAccidents","Robbery","Shooting","Shoplifting",
            "Stealing","Vandalism"]
CELL=Path("/home/user/M3_tan_diag.py")

def prepare(root, corrupt=None):
    root=Path(root); mk(root)
    pair=root/"risk_assessment/runs/m3_paired_features_v1"
    pre=root/"risk_assessment/runs/m3_prereg_v1"
    fit=root/"risk_assessment/runs/m3_fit_prereg_v1"
    npz=pair/"m3_paired_features_v1.npz"
    z=dict(np.load(npz,allow_pickle=True))
    cns=list(z["class_name"]); N=len(cns)
    # rebuild bf in M2_CLASSES column order so the contract mapping is meaningful
    rng=np.random.default_rng(1)
    bf=rng.random((N,14)).astype(np.float32)
    # make bf weakly informative so the diagnostic is not degenerate
    for i,c in enumerate(cns):
        bf[i,M2_CLASSES.index(c)] += 0.35
    bf/=bf.sum(1,keepdims=True)
    z["behaviour_fused"]=bf
    np.savez(npz,**z)
    # CSV header must carry bf_* columns in the same order
    csvp=pair/"m3_paired_features_v1.csv"
    rows=list(csv.DictReader(csvp.open(encoding="utf-8-sig")))
    hdr=["video_id","class_name","fold"]+[f"bf_{c}" for c in M2_CLASSES]
    with csvp.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f); w.writerow(hdr)
        for i,r in enumerate(rows):
            w.writerow([r["video_id"],r["class_name"],r["fold"],*[f"{v:.8f}" for v in bf[i]]])
    # contract: real structure
    cp=pair/"m3_feature_contract_v1.json"
    con=json.loads(cp.read_text())
    con["blocks"]={"behaviour_fused":{"dim":14,"columns":[f"bf_{c}" for c in M2_CLASSES],
                                      "row_sum":1.0}}
    con["outputs_sha256_16"]={"csv":sha16(csvp),"npz":sha16(npz)}
    cp.write_text(json.dumps(con,indent=2))
    # prereg taxonomy uses M2 class names
    pp=pre/"M3_PREREGISTRATION_v1.json"; pr=json.loads(pp.read_text())
    pr["target"]["taxonomy"]=TAX; pr["status"]="FROZEN_BEFORE_ANY_FITTING"
    pp.write_text(json.dumps(pr,indent=2))
    # labels CSV already written by mk with matching taxonomy
    lab=list(csv.DictReader((pre/"m3_rule_based_labels_v1.csv").open(encoding="utf-8-sig")))
    y=np.array([int(r["rule_based_risk_idx"]) for r in lab])
    fold=z["fold"]
    # OOF predictions: derive from bf with noise so B0/W1 are plausible but not identical
    tidx=np.array([TIERS.index([t for t,cs in TAX.items() if c in cs][0]) for c in M2_CLASSES])
    zt=np.stack([bf[:,tidx==k].sum(1) for k in range(3)],1)
    b0=zt.argmax(1).copy(); w1=zt.argmax(1).copy()
    flip=rng.random(N)<0.25; b0[flip]=rng.integers(0,3,flip.sum())
    flip2=rng.random(N)<0.22; w1[flip2]=rng.integers(0,3,flip2.sum())
    def mf1(yt,yp):
        out=[]
        for k in range(3):
            tp=((yt==k)&(yp==k)).sum(); fp=((yt!=k)&(yp==k)).sum(); fn=((yt==k)&(yp!=k)).sum()
            p=tp/(tp+fp) if tp+fp else 0; r=tp/(tp+fn) if tp+fn else 0
            out.append(2*p*r/(p+r) if p+r else 0)
        return float(np.mean(out))
    fb,fw=mf1(y,b0),mf1(y,w1)
    oof=fit/"m3_oof_predictions_prereg_v1.csv"
    with oof.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f)
        w.writerow(["video_id","class_name","fold","rule_based_risk_tier_true",
                    "B0_pred_tier","W1_pred_tier","B0_p_LOW","B0_p_MEDIUM","B0_p_HIGH",
                    "W1_p_LOW","W1_p_MEDIUM","W1_p_HIGH"])
        for i in range(N):
            w.writerow([cns[i] and z["video_id"][i],cns[i],int(fold[i]),TIERS[y[i]],
                        TIERS[b0[i]],TIERS[w1[i]],*[f"{v:.8f}" for v in zt[i]],
                        *[f"{v:.8f}" for v in zt[i]]])
    (fit/"M3_FIT_RESULTS_v1.json").write_text(json.dumps({"arms":{
        "B0_behaviour_fused":{"pooled_oof_macro_f1":round(fb,6)},
        "W1_behaviour_fused_plus_weapon_conf":{"pooled_oof_macro_f1":round(fw,6)}}},indent=2))
    if corrupt=="hash":
        z["behaviour_fused"]=bf*1.0
        z["weapon_conf"]=z["weapon_conf"]*2
        np.savez(npz,**z)
    elif corrupt=="colorder":
        con["blocks"]["behaviour_fused"]["columns"]=list(reversed(con["blocks"]["behaviour_fused"]["columns"]))
        cp.write_text(json.dumps(con,indent=2))
    elif corrupt=="rowsum":
        z["behaviour_fused"]=bf*0.5; np.savez(npz,**z)
        con["outputs_sha256_16"]["npz"]=sha16(npz); cp.write_text(json.dumps(con,indent=2))
    return root, fb, fw

def run(root, fb=None, fw=None):
    root=Path(root)
    src=CELL.read_text().replace(r"D:\mou-129\thesis_project",str(root))
    if fb is not None:
        src=src.replace("B0_REC, W1_REC = 0.482321, 0.500289",
                        f"B0_REC, W1_REC = {round(fb,6)!r}, {round(fw,6)!r}")
    t=root/"_cell.py"; t.write_text(src)
    r=subprocess.run([sys.executable,str(t)],capture_output=True,text=True,timeout=300)
    return r.returncode,r.stdout+r.stderr

if __name__=="__main__":
    base=Path("/home/user/_tan_mock")
    if base.exists(): shutil.rmtree(base)
    print("TEST 1: clean -> SUCCEED")
    r,fb,fw=prepare(base/"t1"); rc,out=run(r,fb,fw)
    if rc: print(out[-3000:])
    assert rc==0 and "READ-BACK PASS" in out
    print(out[out.index("[4] Comparison"):out.index("[5] Interpretation")])
    print(out[out.index("[5] Interpretation"):out.index("[6] Per-fold")])
    res=json.loads((r/"risk_assessment/runs/m3_tan_diag_v1/M3_ANALYTIC_BASELINE_v1.json").read_text())
    assert res["parameters_fitted"]==0 and res["training_runs"]==0
    assert abs(res["results"]["B0_trained_seed42"]["pooled_oof_macro_f1"]-fb)<1e-6
    print("  >>> PASS; 0 params fitted confirmed\n")
    for i,(kind,expect) in enumerate([("hash","hash does not match"),
                                      ("colorder","do not match the paired CSV header"),
                                      ("rowsum","do not sum to 1")],start=2):
        print(f"TEST {i}: corrupt={kind} -> must REJECT")
        r,fb2,fw2=prepare(base/f"t{i}",corrupt=kind); rc,out=run(r,fb2,fw2)
        assert rc!=0, f"{kind} not rejected"
        assert expect in out, f"{kind}: expected '{expect}'\n{out[-1200:]}"
        assert not (r/"risk_assessment/runs/m3_tan_diag_v1").exists()
        print("  "+[l for l in out.splitlines() if "RuntimeError" in l][-1][:130])
        print("  >>> REJECTED, no dir\n")
    print("TEST 5: rerun -> must REFUSE overwrite")
    rc,out=run(base/"t1",fb,fw); assert rc!=0 and "refusing to overwrite" in out
    print("  >>> REFUSED\n")
    print("ALL 5 TESTS PASSED")
