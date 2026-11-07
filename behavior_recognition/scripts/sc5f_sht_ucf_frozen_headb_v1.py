# Cell 31: UCF + ShanghaiTech normal training, frozen Swin, binary head only.
# Five folds serial in ONE GPU job. Real training + dev-heldout binary inference.
# No ShanghaiTech test, no UCF sealed test, no Head-A changes, no overwrite.
# On any failure, do not rerun: inspect exclusive source/protocol/output files.
from common import *
from pathlib import Path
from collections import defaultdict
import csv, gc, hashlib, json, os, platform, subprocess, sys, time, types, warnings
import numpy as np
import sklearn, torch, torchvision
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import roc_auc_score, average_precision_score, accuracy_score, balanced_accuracy_score, confusion_matrix, precision_recall_fscore_support

BUILD='SC5F-31-SHT-UCF-FROZEN-HEADB-v1'
ROOT=Path(MODULE_DIR).resolve();UCF=ROOT/'data'/'ucf_crime';SHT=ROOT/'data'/'shanghaitech_v1'
BASE=UCF/'manifests'/'swin_clip_exploratory_5fold_v1_frozen.json';TRAINPROTO=UCF/'manifests'/'swin_clip_normalbal_exploratory_v1.json'
NEWPROTO=UCF/'manifests'/'swin_clip_sht_ucf_frozen_headb_v1.json';SOURCE=ROOT/'scripts'/'sc5f_sht_ucf_frozen_headb_v1.py'
ENGINE=ROOT/'scripts'/'sc5f_normalbal_train_engine_v1.py';ENV=ROOT/'reports'/'swin_clip_exploratory_5fold_v1_training_environment.json'
AUDIT=ROOT/'reports'/'sc5f_normalbal_binary_sparse_eval_audit.json';PRIOR=ROOT/'runs'/'sc5f_normalbal_v1_oof_eval'
GRID=UCF/'clips_grid16_v1';P2=UCF/'clips_P2_v1';SHTGRID=SHT/'clips_grid16_v1';SHTM=SHT/'manifests'
P1=UCF/'features_ta_v1'/'fold1_train_grid16_clips.csv';P2I=UCF/'features_ta_v1'/'fold1_val_eval_p2_clips.csv'
OUT=ROOT/'runs'/'sc5f_sht_ucf_frozen_headb_v1'
PINS={BASE:(6769,'c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311'),TRAINPROTO:(1651,'889d7066789fc42ed6a1dd513f173d8310a52bc853d28b1f90407afeafa7fa14'),ENGINE:(16573,'e5f2ca9adab400120587683cabae1a1e092e9d21f3c59d83793f6bdaa3fe158f'),ENV:(908,'5125b8dd2319ee6875abb8994774180528cedb79d011f3c105954c03e4190299'),AUDIT:(37501,'24988672c04cb03fc06295ed1de02699d0a51551221c54bfd9d73ac30551040a'),P1:(528934,'49936ca5c21084830b971424c9e4759786f07f06a3c5c90db05053e35f652b4b'),P2I:(36721,'39bd87c79a6018ee8b52edc4d8f2928f63558faa0e894b7eebb75f49383cb830'),GRID/'clips_grid16_v1_manifest.csv':(1422997,'788d9e1391c643c8ab150d430d3d27d566ceaf01e40a290da20407abab09c62b'),P2/'clips_P2_v1_manifest.csv':(827869,'4f4d402cc09ce3e78e58e840c368060e2c9021c07e6cd84be514d7e25a1bae75')}
SHT_PINS={SHTM/'shanghaitech_headB_train_v1.csv':'bc4d5db90cc951efc5c296d158f464784221583a37601e442052a660ad98eb7e',SHTM/'shanghaitech_clip_index_v1.csv':'ef5e4ee74e7a36b78ff1bb666fba5fb0eb4b0b818f204f880b82ade6d63840bc',SHTGRID/'clips_grid16_v1_manifest.csv':'36e548ac2e9e8a10d9d1c3083cda8478967492a49181a0baa47449cb53d17649',SHTGRID/'state.json':'72c5f733e9e8a93900dd8254da28b3b278e1edae990bbae39ceac1d627140eac'}
CKPTS=['c358a449471ac7c47172ec35964cbf0bce85582a60f1a14a6dc989867ac0f127','8c99ffcf19684fdbf740e5479815f6b03cf28ac1ef36a86b462bfc331b79465e','c004f2277d1862e0c0e8067afd92d0d46615b64fa50de2503e1f22dfa9d8321a','2ae0bd3d9b47886f26b856774fcb150e58ebd48baf61b1d0d80a0db98d394a6a','8a58d5830df8e77c3f0715ce5ea3edf7c107eac239567db39725cc7bdb8ca05b']

def require(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def objsha(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def save(path,obj):
 raw=(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('utf-8')
 with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 require(path.read_bytes()==raw,f'write readback failed: {path}')
def binary_metrics(y,s):
 y=np.asarray(y,dtype=int);s=np.asarray(s,dtype=float);pred=(s>=.5).astype(int)
 require(set(y.tolist())=={0,1} and np.isfinite(s).all() and (s>=0).all() and (s<=1).all(),'invalid binary data')
 p,r,f,n=precision_recall_fscore_support(y,pred,labels=[0,1],zero_division=0)
 return {'roc_auc':float(roc_auc_score(y,s)),'average_precision':float(average_precision_score(y,s)),'accuracy':float(accuracy_score(y,pred)),'balanced_accuracy':float(balanced_accuracy_score(y,pred)),'normal_precision_recall_f1':[float(p[0]),float(r[0]),float(f[0])],'abnormal_precision_recall_f1':[float(p[1]),float(r[1]),float(f[1])],'confusion_true_rows_normal_abnormal':confusion_matrix(y,pred,labels=[0,1]).tolist(),'n_normal':int(n[0]),'n_abnormal':int(n[1]),'threshold':.5,'all_abnormal_accuracy_baseline':float(np.mean(y))}
def shard_metadata(root,expected_shards,expected_clips,expected_state_sha=None):
 p=root/'state.json';require(p.is_file() and (expected_state_sha is None or sha(p)==expected_state_sha),'cache state pin mismatch')
 st=json.loads(p.read_text(encoding='utf-8'));require(st.get('complete') is True and st.get('n_shards')==expected_shards and st.get('n_clips')==expected_clips,'cache state mismatch')
 d={x['file']:int(x['bytes']) for x in st['shards']};require(len(d)==expected_shards,'duplicate/missing shards');return d
def check_shards(root,metadata,names):
 for name in names:require(Path(name).name==name and name in metadata and (root/name).is_file() and (root/name).stat().st_size==metadata[name],f'shard mismatch: {name}')

def main():
 print(f'CELL BUILD: {BUILD} | 5 folds, UCF + ShanghaiTech train normal, frozen Swin + new binary head',flush=True)
 require(not OUT.exists() and not SOURCE.exists() and not NEWPROTO.exists(),'output/source/protocol exists; stop, do not overwrite')
 for p,(size,h) in PINS.items():require(p.is_file() and p.stat().st_size==size and sha(p)==h,f'pin mismatch: {p}')
 for p,h in SHT_PINS.items():require(p.is_file() and sha(p)==h,f'ShanghaiTech pin mismatch: {p}')
 env=json.loads(ENV.read_text(encoding='utf-8'));actual={'python':sys.version,'python_executable':sys.executable,'platform':platform.platform(),'torch':torch.__version__,'torchvision':torchvision.__version__,'numpy':np.__version__,'scikit_learn':sklearn.__version__,'torch_cuda':torch.version.cuda,'cudnn_version':torch.backends.cudnn.version()}
 for k,v in actual.items():require(env[k]==v,f'environment drift: {k}')
 nv=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total','--format=csv,noheader'],capture_output=True,text=True);require(nv.returncode==0 and nv.stdout.strip()==env['gpu_nvidia_smi'],'GPU or driver drift')
 audit=json.loads(AUDIT.read_text(encoding='utf-8'));require(audit['verdict']=='PASS' and audit['n_videos']==532,'prior audit mismatch')
 prior_summary_path=PRIOR/'summary.json';inf=audit['evaluation_files']['summary.json'];require(prior_summary_path.is_file() and prior_summary_path.stat().st_size==inf['bytes'] and sha(prior_summary_path)==inf['sha256'],'prior summary pin mismatch');prior=json.loads(prior_summary_path.read_text(encoding='utf-8'))
 base=json.loads(BASE.read_text(encoding='utf-8'));classes=base['classes'];normal=classes.index('Normal_Videos_event')
 e=types.ModuleType('normalbal_engine');exec(compile(ENGINE.read_bytes(),str(ENGINE),'exec'),e.__dict__)
 a=e.sc5f_labels(P1,5893);b=e.sc5f_labels(P2I,415);require(not(set(a)&set(b)),'old partition overlap');labels={**a,**b};names=sorted(labels);y=np.array([labels[v] for v in names]);require(len(names)==532 and np.array_equal(np.bincount(y,minlength=14),np.full(14,38)),'UCF development corpus mismatch')
 splits=[]
 for i,(tr,va) in enumerate(StratifiedKFold(5,shuffle=True,random_state=42).split(np.zeros(532),y)):
  train=[names[int(j)] for j in tr];held=[names[int(j)] for j in va];require(objsha({'train':train,'validation':held})==base['splits']['partition_sha256'][i] and not(set(train)&set(held)),'fold membership mismatch');splits.append((train,held))
 require(sorted(v for _,held in splits for v in held)==names,'OOF membership mismatch')
 ubags=defaultdict(list);ebags=defaultdict(list);sbags=defaultdict(list)
 for root,filename,target in [(GRID,'clips_grid16_v1_manifest.csv',ubags),(P2,'clips_P2_v1_manifest.csv',ebags)]:
  with (root/filename).open('r',encoding='utf-8',newline='') as f:
   for r in csv.DictReader(f):
    v=r['video']
    if r['role_f1'] not in ('train','val') or v not in labels:continue
    require(r['class']==classes[labels[v]],'UCF cache label mismatch');target[v].append({'clip_idx':int(r['clip_idx']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['sha256'].lower()})
 with (SHTGRID/'clips_grid16_v1_manifest.csv').open('r',encoding='utf-8',newline='') as f:
  for r in csv.DictReader(f):
   require(int(r['head_a_mask'])==0 and int(r['head_b_label'])==0,'ShanghaiTech label/mask violation')
   sbags[r['video_id']].append({'clip_idx':int(r['clip_idx']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['clip_sha256'].lower()})
 require(set(ubags)==set(names) and set(ebags)==set(names) and sum(map(len,ebags.values()))==3895,'UCF coverage mismatch')
 require(len(sbags)==329 and sum(map(len,sbags.values()))==5264 and all(len(b)==16 for b in sbags.values()),'ShanghaiTech cache coverage mismatch')
 for bags,limit in ((ubags,16),(ebags,8),(sbags,16)):
  for v in bags:
   bags[v].sort(key=lambda r:r['clip_idx']);require(1<=len(bags[v])<=limit and len({r['clip_idx'] for r in bags[v]})==len(bags[v]),'duplicate/invalid clip candidates')
 for root,bags,nsh,nclips,state_sha in [(GRID,ubags,35,8783,None),(P2,ebags,21,5146,None),(SHTGRID,sbags,21,5264,SHT_PINS[SHTGRID/'state.json'])]:
  meta=shard_metadata(root,nsh,nclips,state_sha);check_shards(root,meta,{r['shard'] for bag in bags.values() for r in bag})
 for fold,h in enumerate(CKPTS,1):
  run=ROOT/'runs'/f'sc5f_normalbal_v1_fold{fold}_swin_b';cp=run/'epoch5.pt';require(cp.is_file() and sha(cp)==h,'fold checkpoint mismatch')
  comp=json.loads((run/'complete.json').read_text(encoding='utf-8'));require(comp['training_complete'] is True and comp['fold']==fold and comp['files']['epoch5.pt']['sha256']==h and comp['experiment_protocol_sha256']==PINS[TRAINPROTO][1],'fold completion mismatch')
  p=PRIOR/f'fold{fold}_predictions.json';info=audit['evaluation_files'][p.name];require(p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256'],'baseline prediction mismatch')
 print('  PASS audited source/data/splits, original train-only SHT cache and 5 checkpoint pins',flush=True)
 # Fixed new exploratory protocol; prior OOF results were already observed.
 protocol={'id':'SC5F-SHT-UCF-FROZEN-HEADB-v1','status':'post-hoc exploratory; development folds already observed','base_protocol_sha256':PINS[BASE][1],'baseline_audit_sha256':PINS[AUDIT][1],'backbone':'same-fold normal-balanced epoch5 checkpoint, frozen; Head A unchanged','ucf_train':'each fold training videos only: 4 grid16 clips/video sampled deterministically, without replacement if possible else with replacement; videos mean pooled; 0 normal and 1 abnormal','sht_train':'329 verified unique original-training normal videos; 1 grid16 clip/video sampled deterministically, Head B normal=0; no recognition labels; no test','feature':'Swin backbone 768-dim features; mean clip features per video; bf16 inference then float32','head_b':'train-only standard scaler and balanced sklearn LogisticRegression(C=0.01, max_iter=3000, solver=lbfgs, random_state=42), raw linear weights saved; fit only UCF fold-train + SHT training normals','validation':'same UCF fold-heldout eval_P2 videos, mean backbone features, sigmoid linear score, threshold 0.5; ROC-AUC, AP, balanced accuracy, per-class PRF and confusion','seed':'numpy default_rng(42+fold) for UCF samples, default_rng(500042+fold) for ShanghaiTech','scope':'UCF 50 raw normals include dev and sealed-test; only cached in-fold dev normals used. Extra 800 mirror normals excluded. No UCF test or ShanghaiTech test.','limitations':'not isolated SHT effect: new head and mean-feature aggregation also changed; source/pretraining overlap unknown; same dev folds already observed; no threshold tuning; one GPU job at a time'}
 # Synthetic training smoke demonstrates correct linear-fold transformation.
 X=np.array([[0.,0.],[0.,.1],[1.,1.],[1.,.9]]);Y=np.array([0,0,1,1]);sc=StandardScaler().fit(X);clf=LogisticRegression(C=.01,class_weight='balanced',max_iter=3000,solver='lbfgs',random_state=42).fit(sc.transform(X),Y);w=clf.coef_[0]/sc.scale_;bias=float(clf.intercept_[0]-np.dot(clf.coef_[0],sc.mean_/sc.scale_));require(np.allclose(clf.decision_function(sc.transform(X)),X@w+bias,atol=1e-10),'linear folding smoke mismatch')
 require(binary_metrics([0,1],[.2,.8])['roc_auc']==1.0,'binary metric smoke mismatch')
 src=get_ipython().history_manager.input_hist_raw[-1];require("BUILD='SC5F-31-SHT-UCF-FROZEN-HEADB-v1'" in src,'cannot capture executing source')
 with SOURCE.open('xb') as f:f.write(src.encode('utf-8'));f.flush();os.fsync(f.fileno())
 require(SOURCE.read_bytes()==src.encode('utf-8'),'source readback mismatch');save(NEWPROTO,protocol);source_sha=sha(SOURCE);protocol_sha=sha(NEWPROTO)
 gc.collect();torch.cuda.empty_cache();free,total=e.sc5f_gpu_guard();print(f'  PASS synthetic head/metric smoke | source={source_sha} | protocol={protocol_sha} | GPU free={free/2**30:.2f} GiB',flush=True)
 OUT.mkdir(parents=True,exist_ok=False);save(OUT/'config.json',{'build':BUILD,'source_sha256':source_sha,'protocol_sha256':protocol_sha,'base_protocol_sha256':PINS[BASE][1],'baseline_audit_sha256':PINS[AUDIT][1],'checkpoint_sha256':CKPTS,'test_opened':0})
 mean=torch.tensor([.485,.456,.406]).view(1,3,1,1,1);std=torch.tensor([.229,.224,.225]).view(1,3,1,1,1);mmaps={};allrows=[];foldmetrics=[];started=time.time()
 def encode_records(model,records):
  features=[]
  for start in range(0,len(records),4):
   batch=records[start:start+4];arr=[]
   for root,r in batch:
    key=(str(root),r['shard'])
    if key not in mmaps:
     mm=np.load(root/r['shard'],mmap_mode='r',allow_pickle=False);require(mm.ndim==5 and tuple(mm.shape[1:])==(16,224,224,3) and mm.dtype==np.uint8,'bad shard shape');mmaps[key]=mm
    mm=mmaps[key];require(0<=r['slot']<len(mm),'bad shard slot');v=np.asarray(mm[r['slot']]);require(hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()==r['sha256'],'clip checksum mismatch');arr.append(v)
   x=torch.from_numpy(np.stack(arr)).permute(0,4,1,2,3).flip(1).contiguous().float().div_(255).sub_(mean).div_(std).to('cuda:0')
   with torch.inference_mode():
    with torch.autocast(device_type='cuda',dtype=torch.bfloat16):z=model.backbone(x)
   z=z.float().cpu().numpy();require(z.shape==(len(batch),768) and np.isfinite(z).all(),'invalid backbone features');features.extend(z.tolist())
  return np.asarray(features,dtype=np.float64)
 for fold,(train,held) in enumerate(splits,1):
  cp=ROOT/'runs'/f'sc5f_normalbal_v1_fold{fold}_swin_b'/'epoch5.pt';payload=torch.load(cp,map_location='cpu',weights_only=True);require(payload['fold']==fold and payload['epoch']==5 and payload['experiment_protocol_sha256']==PINS[TRAINPROTO][1],'checkpoint metadata mismatch')
  state=payload['model_state_dict'];bs={k[len('backbone.'):]:v for k,v in state.items() if k.startswith('backbone.')};require(len(bs)==183,'bad backbone state count');model=e.SC5FDualHead(bs);model.load_state_dict(state,strict=True);model.to('cuda:0');model.eval();del payload,state,bs
  rng=np.random.default_rng(42+fold);srng=np.random.default_rng(500042+fold);groups=[];drawmeta=[]
  for v in sorted(train):
   pool=ubags[v];ix=rng.choice(len(pool),4,replace=len(pool)<4);sel=[pool[int(i)] for i in ix];groups.append(('ucf',v,int(labels[v]!=normal),[(GRID,r) for r in sel]));drawmeta.extend(('ucf',v,r['clip_idx']) for r in sel)
  for v in sorted(sbags):
   pool=sbags[v];r=pool[int(srng.integers(len(pool)))];groups.append(('sht',v,0,[(SHTGRID,r)]));drawmeta.append(('sht',v,r['clip_idx']))
  require(sum(d=='ucf' for d,v,lab,rr in groups)==len(train) and sum(d=='sht' for d,v,lab,rr in groups)==329 and all(v not in set(held) for d,v,lab,rr in groups if d=='ucf'),'training/heldout membership violation')
  flat=[x for domain,v,lab,records in groups for x in records];feat=encode_records(model,flat);trainX=[];trainY=[];i=0
  for domain,v,lab,records in groups:
   trainX.append(feat[i:i+len(records)].mean(axis=0));trainY.append(lab);i+=len(records)
  require(i==len(feat),'feature grouping mismatch');trainX=np.asarray(trainX);trainY=np.asarray(trainY);require(set(trainY.tolist())=={0,1},'training classes missing')
  scaler=StandardScaler().fit(trainX)
  with warnings.catch_warnings(record=True) as caught:
   warnings.simplefilter('always',ConvergenceWarning);head=LogisticRegression(C=.01,class_weight='balanced',max_iter=3000,solver='lbfgs',random_state=42).fit(scaler.transform(trainX),trainY)
  require(not any(issubclass(w.category,ConvergenceWarning) for w in caught) and head.classes_.tolist()==[0,1],'binary head did not converge or class ordering mismatch')
  w=head.coef_[0]/scaler.scale_;bias=float(head.intercept_[0]-np.dot(head.coef_[0],scaler.mean_/scaler.scale_));require(np.isfinite(w).all() and math_isfinite(bias),'nonfinite binary head')
  evaluation=[];evmeta=[]
  for v in held:
   evaluation.append((v,[(P2,r) for r in ebags[v]]));evmeta.extend((v,r['clip_idx']) for r in ebags[v])
  ef=encode_records(model,[x for v,rs in evaluation for x in rs]);testX=[];i=0
  for v,rs in evaluation:testX.append(ef[i:i+len(rs)].mean(axis=0));i+=len(rs)
  testX=np.asarray(testX);require(i==len(ef) and np.allclose(head.decision_function(scaler.transform(testX)),testX@w+bias,atol=1e-8,rtol=1e-8),'linear transformation mismatch')
  prob=head.predict_proba(scaler.transform(testX))[:,1];rows=[]
  for (v,rs),score in zip(evaluation,prob):rows.append({'fold':fold,'video':v,'class_idx':int(labels[v]),'class':classes[labels[v]],'binary_label':int(labels[v]!=normal),'score':float(score),'clip_indices':[r['clip_idx'] for root,r in rs]})
  require(len(rows)==len(held) and {r['video'] for r in rows}==set(held),'validation coverage mismatch');metrics=binary_metrics([r['binary_label'] for r in rows],[r['score'] for r in rows]);foldmetrics.append(metrics);allrows.extend(rows)
  # Persist train-only and heldout video features for independent CPU head audit.
  with (OUT/f'fold{fold}_video_features.npz').open('xb') as f:
   np.savez_compressed(f,train_features=trainX,train_labels=trainY,train_domains=np.asarray([g[0] for g in groups]),train_videos=np.asarray([g[1] for g in groups]),heldout_features=testX,heldout_videos=np.asarray([v for v,rs in evaluation]));f.flush();os.fsync(f.fileno())
  save(OUT/f'fold{fold}_head_and_predictions.json',{'fold':fold,'checkpoint_sha256':CKPTS[fold-1],'train_ucf_videos':len(train),'train_ucf_normal_videos':sum(labels[v]==normal for v in train),'train_sht_normal_videos':329,'train_positive_videos':int((trainY==1).sum()),'train_negative_videos':int((trainY==0).sum()),'train_draw_sha256':objsha(drawmeta),'eval_order_sha256':objsha(evmeta),'head_weight':w.tolist(),'head_bias':bias,'training_iterations':head.n_iter_.tolist(),'rows':rows,'metrics':metrics})
  print(f"  fold {fold}: train UCF normal={sum(labels[v]==normal for v in train)} SHT normal=329 | heldout={len(rows)} | ROC-AUC={metrics['roc_auc']:.6f} | normal recall={metrics['normal_precision_recall_f1'][1]:.6f} abnormal recall={metrics['abnormal_precision_recall_f1'][1]:.6f}",flush=True)
  del model,feat,trainX,trainY,testX,ef,scaler,head;gc.collect();torch.cuda.empty_cache()
 require(len(allrows)==532 and len({r['video'] for r in allrows})==532,'OOF coverage mismatch');pooled=binary_metrics([r['binary_label'] for r in allrows],[r['score'] for r in allrows]);require(pooled['n_normal']==38 and pooled['n_abnormal']==494,'binary support mismatch')
 old=prior['binary_pooled'];summary={'build':BUILD,'n_videos':532,'pooled_binary':pooled,'fold_binary':foldmetrics,'prior_normalbalanced_binary':old,'limitations':'Post-hoc exploratory dev folds; combined head refit, external normals, and mean feature aggregation; no causal isolation; no sealed test.','head_a':'Backbones and Head A frozen and unchanged; no new 14-class evaluation in this cell.','seconds':time.time()-started}
 save(OUT/'summary.json',summary);files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()};save(OUT/'complete.json',{'build':BUILD,'source_sha256':source_sha,'protocol_sha256':protocol_sha,'files':files,'test_opened':0,'sht_test_opened':0,'complete':True})
 print(f"  HEAD B pooled ROC-AUC={pooled['roc_auc']:.6f}, AP={pooled['average_precision']:.6f}, balanced accuracy={pooled['balanced_accuracy']:.6f}, accuracy={pooled['accuracy']:.6f} vs all-abnormal={pooled['all_abnormal_accuracy_baseline']:.6f}")
 print(f"  NORMAL recall {old['normal_precision_recall_f1'][1]:.6f} -> {pooled['normal_precision_recall_f1'][1]:.6f}; ABNORMAL recall {old['abnormal_precision_recall_f1'][1]:.6f} -> {pooled['abnormal_precision_recall_f1'][1]:.6f}; ROC-AUC {old['roc_auc']:.6f} -> {pooled['roc_auc']:.6f}")
 print(f"  confusion true rows/pred cols normal,abnormal: {pooled['confusion_true_rows_normal_abnormal']}; UCF 14-class head unchanged, not rescored")
 print(f'VERDICT: {BUILD} COMPLETE | exploratory dev only | test_opened=0 | sht_test_opened=0 | output={OUT}',flush=True)

def math_isfinite(x):
 return bool(np.isfinite(x))

main()