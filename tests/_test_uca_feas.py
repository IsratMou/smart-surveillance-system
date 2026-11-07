"""Mock for M2_uca_feasibility.py. SYNTHETIC - NOT RESULTS."""
import csv, json, shutil, subprocess, sys
from pathlib import Path
import numpy as np
CELL=Path("/home/user/M2_uca_feasibility.py")
CLASSES=["Abuse","Arrest","Arson","Assault","Burglary","Explosion","Fighting",
         "Normal_Videos_event","RoadAccidents","Robbery","Shooting","Shoplifting",
         "Stealing","Vandalism"]
def mk(root, coverage=1.0, fmt="json", timing=True, poison=False):
    root=Path(root); m2=root/"behavior_recognition"; runs=m2/"runs"
    clo=runs/"mod2_closeout_v1"; clo.mkdir(parents=True,exist_ok=True)
    vids=[]; rows=[]
    for c in CLASSES:
        for i in range(1,39):
            v=f"{c}{i:03d}_x264.mp4"; vids.append(v); rows.append((v,c))
    with (clo/"mod2_oof_predictions_v1.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f); w.writerow(["video_id","class_name","fold"])
        for i,(v,c) in enumerate(rows): w.writerow([v,c,(i%5)+1])
    # cache npz
    cache=m2/"cache"; cache.mkdir(exist_ok=True)
    keys={"swin_clip_logits":np.zeros((532,8,14),dtype=np.float32)}
    if timing: keys["clip_start_sec"]=np.zeros((532,8),dtype=np.float32)
    np.savez(cache/"grid16_feats.npz",**keys)
    # UCA
    uca_dir=root/"external"/"uca"; uca_dir.mkdir(parents=True,exist_ok=True)
    n=int(len(vids)*coverage)
    sel=vids[:n]
    if fmt=="json":
        obj={v:{"duration":100.0,"timestamps":[[10.0,20.0],[40.0,55.0]],
                "sentences":["a person enters","an event occurs"]} for v in sel}
        if poison:
            obj["Testing_Normal_Videos001_x264.mp4"]={"timestamps":[[1.0,2.0]],"sentences":["x"]}
            obj["Abuse999_x264.mp4"]={"timestamps":[[1.0,2.0]],"sentences":["outside dev"]}
        p=uca_dir/"uca_annotation.json"; p.write_text(json.dumps(obj),encoding="utf-8")
    else:
        lines=[f"{v} 10.0 20.0 ##a person enters\n{v} 40.0 55.0 ##an event occurs" for v in sel]
        if poison: lines.append("Testing_Normal_Videos001_x264.mp4 1.0 2.0 ##x")
        p=uca_dir/"uca_annotation.txt"; p.write_text("\n".join(lines),encoding="utf-8")
    return root,p
def run(root,uca):
    root=Path(root)
    src=CELL.read_text().replace(r"D:\mou-129\thesis_project",str(root))
    src=src.replace('UCA_PATH = ROOT / "external" / "uca" / "uca_annotation.json"',
                    f'UCA_PATH = Path(r"{uca}")')
    t=root/"_c.py"; t.write_text(src)
    r=subprocess.run([sys.executable,str(t)],capture_output=True,text=True,timeout=300)
    return r.returncode,r.stdout+r.stderr
if __name__=="__main__":
    base=Path("/home/user/_uca_mock")
    if base.exists(): shutil.rmtree(base)
    tests=[("full coverage + timing","FEASIBLE_WITH_EXISTING_CACHE",dict(coverage=1.0,timing=True,poison=True)),
           ("full coverage, no timing","OVERLAP_GOOD_BUT_TIMING_UNKNOWN",dict(coverage=1.0,timing=False)),
           ("low coverage","PARTIAL_OVERLAP_LOW",dict(coverage=0.3)),
           ("zero coverage","NO_OVERLAP",dict(coverage=0.0)),
           ("txt format","FEASIBLE_WITH_EXISTING_CACHE",dict(coverage=1.0,fmt="txt",poison=True))]
    for i,(name,expect,kw) in enumerate(tests,1):
        r,p=mk(base/f"t{i}",**kw); rc,out=run(r,p)
        if rc: print(out[-2500:])
        assert rc==0, name
        assert expect in out, f"{name}: expected {expect}"
        res=json.loads((r/"behavior_recognition/runs/m2_uca_feasibility_v1/M2_UCA_FEASIBILITY_v1.json").read_text())
        assert res["training_runs"]==0 and res["sealed_test_touched"] is False
        if kw.get("poison"):
            assert res["rows_discarded_forbidden"]>=1, "forbidden row not discarded"
            assert res["matched"]<=532
        print(f"TEST {i}: {name:<28} -> {res['verdict']:<34} matched={res['matched']}/532 "
              f"forbidden_dropped={res['rows_discarded_forbidden']}")
    print("\nTEST 6: missing UCA file -> must fail cleanly, write nothing")
    r,p=mk(base/"t6"); p.unlink(); rc,out=run(r,p)
    assert rc!=0 and "not found" in out
    assert not (r/"behavior_recognition/runs/m2_uca_feasibility_v1").exists()
    print("  REJECTED, no dir")
    print("\nTEST 7: rerun -> refuse overwrite")
    r,p=mk(base/"t7"); rc,_=run(r,p); assert rc==0
    rc,out=run(r,p); assert rc!=0 and "refusing to overwrite" in out
    print("  REFUSED")
    print("\nALL 7 TESTS PASSED")
