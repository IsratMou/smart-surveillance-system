# Cell 52: independent-Kinetics frozen backbone, paired video-level A+B heads.
# New exploratory experiment; one GPU job then five serial CPU fold fits.
# UCF development and ShanghaiTech original training only. No mirror/test.
# No overwrite, resume, Run All or duplicate GPU jobs. On failure inspect first.
from common import *
from pathlib import Path
from collections import defaultdict
import csv, gc, hashlib, json, os, platform, subprocess, sys, time, types, warnings
import numpy as np
import torch, torchvision, sklearn
from torchvision.models.video import Swin3D_T_Weights
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import f1_score, accuracy_score, confusion_matrix, roc_auc_score, average_precision_score, precision_recall_fscore_support

BUILD='SC5F-52-KINETICS-FROZEN-DUALHEAD-v1'
ROOT=Path(MODULE_DIR).resolve();U=ROOT/'data'/'ucf_crime';S=ROOT/'data'/'shanghaitech_v1';GRID=U/'clips_grid16_v1';P2=U/'clips_P2_v1';SG=S/'clips_grid16_v1';FEAT=ROOT/'runs'/'sc5f_sht_ucf_frozen_headb_v1';EVAL=ROOT/'runs'/'sc5f_normalbal_v1_oof_eval'
A30=ROOT/'reports'/'sc5f_normalbal_binary_sparse_eval_audit.json';A32=ROOT/'reports'/'sc5f_sht_ucf_frozen_headb_v1_audit.json';A49=ROOT/'reports'/'sc5f_multiclass_regularized_head_v1_audit.json';A51=ROOT/'reports'/'sc5f_sparse_bag_multiclass_v1_audit.json';BASE=U/'manifests'/'swin_clip_exploratory_5fold_v1_frozen.json';ENV=ROOT/'reports'/'swin_clip_exploratory_5fold_v1_training_environment.json';ENGINE=ROOT/'scripts'/'sc5f_normalbal_train_engine_v1.py';P1=U/'features_ta_v1'/'fold1_train_grid16_clips.csv';P2I=U/'features_ta_v1'/'fold1_val_eval_p2_clips.csv';GM=GRID/'clips_grid16_v1_manifest.csv';EM=P2/'clips_P2_v1_manifest.csv';SM=SG/'clips_grid16_v1_manifest.csv';SS=SG/'state.json'
SOURCE=ROOT/'scripts'/'sc5f_kinetics_frozen_dualhead_v1.py';PROTO=U/'manifests'/'swin_clip_kinetics_frozen_dualhead_v1.json';OUT=ROOT/'runs'/'sc5f_kinetics_frozen_dualhead_v1'
PINS={A30:'24988672c04cb03fc06295ed1de02699d0a51551221c54bfd9d73ac30551040a',A32:'aea1617dca12e95ce3ceb80a8d47d5beb4be6176ddf50e302939ec03f6cf322e',A49:'da2836b859772079d5a617de33c8e156eddd007d37d17476b54be2dd4ac43a16',A51:'605a2ae7f0364975011ad7743d32a518d983ab57d449f78a52e9d063f8313c43',BASE:'c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311',ENV:'5125b8dd2319ee6875abb8994774180528cedb79d011f3c105954c03e4190299',ENGINE:'e5f2ca9adab400120587683cabae1a1e092e9d21f3c59d83793f6bdaa3fe158f',P1:'49936ca5c21084830b971424c9e4759786f07f06a3c5c90db05053e35f652b4b',P2I:'39bd87c79a6018ee8b52edc4d8f2928f63558faa0e894b7eebb75f49383cb830',GM:'788d9e1391c643c8ab150d430d3d27d566ceaf01e40a290da20407abab09c62b',EM:'4f4d402cc09ce3e78e58e840c368060e2c9021c07e6cd84be514d7e25a1bae75',SM:'36e548ac2e9e8a10d9d1c3083cda8478967492a49181a0baa47449cb53d17649',SS:'72c5f733e9e8a93900dd8254da28b3b278e1edae990bbae39ceac1d627140eac'}
KINETICS_SHA='7615ae035996b65eb38dad437ae533d2dfcd36f9f89d28c0f0fa7bfb8e6b3130';METHODS=['new_swin','new_fusion','baseline_swin','baseline_fusion','baseline_top_quarter_fusion']
def require(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def objsha(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def save(path,obj):
 raw=(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n').encode('utf-8')
 with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 require(path.read_bytes()==raw,'write readback mismatch')
def readlabels(p,n,classes):
 out={};count=0
 with p.open('r',encoding='utf-8',newline='') as f:
  for count,r in enumerate(csv.DictReader(f),1):
   i=int(r['class_idx']);v=r['video'];require(int(r['row_idx'])==count-1 and 0<=i<14 and r['class']==classes[i] and (v not in out or out[v]==i),'label CSV mismatch');out[v]=i
 require(count==n,'label count mismatch');return out
def checkshards(root,bags,nsh,nclip):
 st=json.loads((root/'state.json').read_text(encoding='utf-8'));require(st.get('complete') is True and st.get('n_shards')==nsh and st.get('n_clips')==nclip,'cache state mismatch');meta={s['file']:int(s['bytes']) for s in st['shards']};require(len(meta)==nsh,'shard record count mismatch')
 for name in {r['shard'] for bag in bags.values() for r in bag}:require(Path(name).name==name and name in meta and (root/name).is_file() and (root/name).stat().st_size==meta[name],f'shard mismatch: {name}')
def fit(x,y,c,balanced):
 model=LogisticRegression(C=c,class_weight='balanced' if balanced else None,solver='lbfgs',max_iter=3000,random_state=42)
 with warnings.catch_warnings(record=True) as ws:
  warnings.simplefilter('always',ConvergenceWarning);model.fit(x,y)
 require(not any(issubclass(w.category,ConvergenceWarning) for w in ws),'head fitting failed to converge');return model
def fold_head(model,scaler):
 w=model.coef_/scaler.scale_[None,:];b=model.intercept_-np.sum(model.coef_*(scaler.mean_/scaler.scale_)[None,:],axis=1);return w,b
def multiclass(y,p):
 y=np.asarray(y,int);p=np.asarray(p,float);require(p.shape==(len(y),14) and np.isfinite(p).all() and (p>=0).all() and np.allclose(p.sum(axis=1),1,atol=1e-6,rtol=0),'invalid multiclass scores');z=np.argmax(p,axis=1);return {'macro_f1':float(f1_score(y,z,labels=list(range(14)),average='macro',zero_division=0)),'accuracy':float(accuracy_score(y,z)),'n_videos':len(y),'per_class_f1':[float(x) for x in f1_score(y,z,labels=list(range(14)),average=None,zero_division=0)],'confusion_true_rows_pred_cols':confusion_matrix(y,z,labels=list(range(14))).tolist()}
def binary(y,p,t):
 y=np.asarray(y,int);p=np.asarray(p,float);require(set(y.tolist())=={0,1} and np.isfinite(p).all() and (p>=0).all() and (p<=1).all(),'invalid binary scores');z=(p>=t).astype(int);pr,re,f,n=precision_recall_fscore_support(y,z,labels=[0,1],zero_division=0);cm=confusion_matrix(y,z,labels=[0,1]);return {'roc_auc':float(roc_auc_score(y,p)),'average_precision':float(average_precision_score(y,p)),'threshold':t,'normal_recall':float(re[0]),'abnormal_recall':float(re[1]),'normal_precision':float(pr[0]),'abnormal_miss_count':int(cm[1,0]),'abnormal_miss_rate':float(cm[1,0]/n[1]),'n_normal':int(n[0]),'n_abnormal':int(n[1]),'confusion_true_rows_normal_abnormal':cm.tolist()}
def main():
 print(f'CELL BUILD: {BUILD} | frozen generic Kinetics Swin, 2 trained heads, 5 serial folds',flush=True)
 require(not SOURCE.exists() and not PROTO.exists() and not OUT.exists(),'source/protocol/run exists; inspect and do not rerun')
 for p,h in PINS.items():require(p.is_file() and sha(p)==h,f'input pin mismatch: {p}')
 a30=json.loads(A30.read_text(encoding='utf-8'));a32=json.loads(A32.read_text(encoding='utf-8'));a49=json.loads(A49.read_text(encoding='utf-8'));a51=json.loads(A51.read_text(encoding='utf-8'));require(all(a['verdict']=='PASS' and a['test_opened']==0 for a in (a30,a32,a49,a51)),'previous audit scope mismatch');require(sha(FEAT/'complete.json')==a32['completion_sha256'],'prior feature completion mismatch')
 env=json.loads(ENV.read_text(encoding='utf-8'));actual={'python':sys.version,'python_executable':sys.executable,'platform':platform.platform(),'torch':torch.__version__,'torchvision':torchvision.__version__,'numpy':np.__version__,'scikit_learn':sklearn.__version__,'torch_cuda':torch.version.cuda,'cudnn_version':torch.backends.cudnn.version()}
 for k,v in actual.items():require(env[k]==v,f'environment drift: {k}')
 nv=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total','--format=csv,noheader'],capture_output=True,text=True);require(nv.returncode==0 and nv.stdout.strip()==env['gpu_nvidia_smi'],'GPU or driver drift')
 init=Path(torch.hub.get_dir())/'checkpoints'/Path(Swin3D_T_Weights.KINETICS400_V1.url).name;require(init.is_file() and init.stat().st_size==127447114 and sha(init)==KINETICS_SHA,'generic Kinetics checkpoint pin mismatch');e=types.ModuleType('normalbal_engine');exec(compile(ENGINE.read_bytes(),str(ENGINE),'exec'),e.__dict__)
 classes=json.loads(BASE.read_text(encoding='utf-8'))['classes'];normal=classes.index('Normal_Videos_event');a=readlabels(P1,5893,classes);b=readlabels(P2I,415,classes);require(not(set(a)&set(b)),'old label overlap');labels={**a,**b};names=sorted(labels);require(len(names)==532 and np.array_equal(np.bincount([labels[v] for v in names],minlength=14),np.full(14,38)),'development corpus mismatch')
 splits=[];old={};binaryold={}
 for fold in range(1,6):
  for root,name,info in ((FEAT,f'fold{fold}_video_features.npz',a32['artifact_files'][f'fold{fold}_video_features.npz']),(FEAT,f'fold{fold}_head_and_predictions.json',a32['artifact_files'][f'fold{fold}_head_and_predictions.json']),(EVAL,f'fold{fold}_predictions.json',a30['evaluation_files'][f'fold{fold}_predictions.json'])):
   p=root/name;require(p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256'],'prior artifact pin mismatch')
  with np.load(FEAT/f'fold{fold}_video_features.npz',allow_pickle=False) as d:domains=d['train_domains'];vids=d['train_videos'].tolist();held=d['heldout_videos'].tolist()
  train=[vids[i] for i in np.flatnonzero(domains=='ucf')];require(len(train) in (425,426) and set(train).isdisjoint(held) and set(train)|set(held)==set(names),'fold membership mismatch');splits.append((train,held))
  x=json.loads((EVAL/f'fold{fold}_predictions.json').read_text(encoding='utf-8'));bb=json.loads((FEAT/f'fold{fold}_head_and_predictions.json').read_text(encoding='utf-8'));require(x['fold']==bb['fold']==fold and {r['video'] for r in x['rows']}=={r['video'] for r in bb['rows']}==set(held),'prior prediction mismatch')
  for r in x['rows']:require(r['video'] not in old and r['class_idx']==labels[r['video']],'prior class mismatch');old[r['video']]=r
  for r in bb['rows']:require(r['video'] not in binaryold and r['binary_label']==int(labels[r['video']]!=normal),'prior binary mismatch');binaryold[r['video']]=r['score']
 require(sorted(v for tr,va in splits for v in va)==names and len(old)==len(binaryold)==532,'OOF baseline coverage mismatch')
 ub=defaultdict(list);eb=defaultdict(list);sb=defaultdict(list)
 for p,target in ((GM,ub),(EM,eb)):
  with p.open('r',encoding='utf-8',newline='') as f:
   for r in csv.DictReader(f):
    if r['role_f1'] not in ('train','val'):continue
    v=r['video']
    if v not in labels:continue
    require(r['class']==classes[labels[v]],'UCF clip class mismatch');target[v].append({'clip_idx':int(r['clip_idx']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['sha256'].lower()})
 with SM.open('r',encoding='utf-8',newline='') as f:
  for r in csv.DictReader(f):
   require(int(r['head_a_mask'])==0 and int(r['head_b_label'])==0,'SHT training mask mismatch');sb[r['video_id']].append({'clip_idx':int(r['clip_idx']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['clip_sha256'].lower()})
 require(set(ub)==set(eb)==set(names) and sum(map(len,eb.values()))==3895 and len(sb)==329 and sum(map(len,sb.values()))==5264 and all(len(x)==16 for x in sb.values()),'clip source coverage mismatch')
 for bags,cap in ((ub,16),(eb,8),(sb,16)):
  for v in bags:bags[v].sort(key=lambda r:r['clip_idx']);require(1<=len(bags[v])<=cap and len({r['clip_idx'] for r in bags[v]})==len(bags[v]),'invalid clip candidate group')
 for root,bags,nsh,nclips in ((GRID,ub,35,8783),(P2,eb,21,5146),(SG,sb,21,5264)):checkshards(root,bags,nsh,nclips)
 rng=np.random.default_rng(52042);srng=np.random.default_rng(552042);ugroups=[];sgroups=[];draw=[]
 for v in names:
  pool=ub[v];ix=rng.choice(len(pool),4,replace=len(pool)<4);selected=[pool[int(i)] for i in ix];ugroups.append(selected);draw.extend(('ucf',v,r['clip_idx']) for r in selected)
 for v in sorted(sb):
  r=sb[v][int(srng.integers(len(sb[v])))];sgroups.append([r]);draw.append(('sht',v,r['clip_idx']))
 require(sum(map(len,ugroups))==2128 and len(sgroups)==329 and len(draw)==2457,'training draw geometry mismatch');total=2128+329+3895
 # Synthetic tests before GPU/data forwards.
 rngs=np.random.default_rng(3);sx=rngs.normal(size=(56,20));sy=np.tile(np.arange(14),4);sc=StandardScaler().fit(sx);sm=fit(sc.transform(sx),sy,.001,False);w,bias=fold_head(sm,sc);require(sm.classes_.tolist()==list(range(14)) and np.allclose(sm.decision_function(sc.transform(sx)),sx@w.T+bias,atol=1e-9),'14-way synthetic folding mismatch');yy=np.arange(56)%2;bm=fit(sc.transform(sx),yy,.01,True);bw,bb=fold_head(bm,sc);require(bm.classes_.tolist()==[0,1] and np.allclose(bm.decision_function(sc.transform(sx)),(sx@bw.T+bb).ravel(),atol=1e-9),'binary synthetic folding mismatch')
 protocol={'id':'SC5F-KINETICS-FROZEN-DUALHEAD-v1','status':'post-hoc exploratory on repeatedly observed development folds, not independent confirmation','hypothesis':'avoid backbone already fine-tuned on each train video by freezing generic pinned Kinetics-400 Swin, and fit small regularized fold-specific heads on train-only pooled features','feature_extraction':'same generic Swin backbone, no UCF fine-tuning; 4 deterministic grid16 clips per UCF dev video seed 52042, replacement only if needed; 1 ShanghaiTech original-training normal clip/video seed 552042; all UCF eval-P2 clips. Average 768-d raw features per video. 6352 clips in one serial GPU extraction. No mirror or test. Generic pretraining source overlap is unverified.','head_a':'each fold train-only UCF development video feature + class label; StandardScaler fit only UCF train; 14-class logistic C=.001, lbfgs, max_iter=3000 random_state42, no class weights. No SHT labels/features for Head A.','head_b':'each fold train-only UCF training video features and all 329 SHT original-training normal features; separate scaler fit on this training set; binary normal=0 abnormal=1, logistic C=.01, balanced class weights, lbfgs max_iter3000 seed42. A and B fold linear weights folded into same generic backbone feature space.','evaluation':'fixed same UCF heldout folds, P2 video mean features, frozen previously audited CLIP 50/50 14-class fusion, pooled and mean-fold macro-F1 and heldout train-P2 comparison. Binary ROC-AUC/AP and .30/.50 confusion/misses vs audited Cell31. .30 previously chosen post-hoc, not independently selected.','limits':'No fine-tuning backbone; 14class head and B independently trained not joint optimization. Training clip draws changed vs prior experiment, so differences not purely caused by backbone. Same observed folds and known potential source overlap; no test or mirror, no statistical confirmation, no guarantee 2% miss or 50-70% F1.'}
 src=get_ipython().history_manager.input_hist_raw[-1];require("BUILD='SC5F-52-KINETICS-FROZEN-DUALHEAD-v1'" in src,'source capture mismatch')
 with SOURCE.open('xb') as f:f.write(src.encode('utf-8'));f.flush();os.fsync(f.fileno())
 require(SOURCE.read_bytes()==src.encode('utf-8'),'source readback mismatch');save(PROTO,protocol);ssha=sha(SOURCE);psha=sha(PROTO);gc.collect();torch.cuda.empty_cache();free,_=e.sc5f_gpu_guard();print(f'  PASS pinned source, split, synthetic two-head smoke | clips={total} | GPU free={free/2**30:.2f} GiB | source={ssha} | protocol={psha}',flush=True)
 OUT.mkdir(parents=True,exist_ok=False);save(OUT/'config.json',{'build':BUILD,'source_sha256':ssha,'protocol_sha256':psha,'kinetics_sha256':KINETICS_SHA,'audit30_sha256':PINS[A30],'audit32_sha256':PINS[A32],'audit49_sha256':PINS[A49],'audit51_sha256':PINS[A51],'train_draw_sha256':objsha(draw),'expected_clips':total,'test_opened':0,'sht_test_opened':0,'mirror_used':0})
 mean=torch.tensor([.485,.456,.406]).view(1,3,1,1,1);std=torch.tensor([.229,.224,.225]).view(1,3,1,1,1);mmaps={};start=time.time()
 def encode(model,root,records):
  out=[]
  for i in range(0,len(records),4):
   batch=records[i:i+4];arr=[]
   for r in batch:
    key=(str(root),r['shard'])
    if key not in mmaps:
     mm=np.load(root/r['shard'],mmap_mode='r',allow_pickle=False);require(mm.ndim==5 and tuple(mm.shape[1:])==(16,224,224,3) and mm.dtype==np.uint8,'bad cache shape');mmaps[key]=mm
    mm=mmaps[key];require(0<=r['slot']<len(mm),'bad cache slot');v=np.asarray(mm[r['slot']]);require(hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()==r['sha256'],'clip checksum mismatch');arr.append(v)
   x=torch.from_numpy(np.stack(arr)).permute(0,4,1,2,3).flip(1).contiguous().float().div_(255).sub_(mean).div_(std).to('cuda:0')
   with torch.inference_mode():
    with torch.autocast(device_type='cuda',dtype=torch.bfloat16):z=model.backbone(x)
   z=z.float().cpu().numpy();require(z.shape==(len(batch),768) and np.isfinite(z).all(),'bad backbone output');out.extend(z.tolist())
  return np.asarray(out,dtype=np.float64)
 def grouped(model,root,groups):
  flat=[r for g in groups for r in g];feat=encode(model,root,flat);out=[];i=0
  for group in groups:out.append(feat[i:i+len(group)].mean(axis=0));i+=len(group)
  require(i==len(feat),'feature group mismatch');return np.asarray(out)
 sd=torch.load(init,map_location='cpu',weights_only=True);sd={k:v for k,v in sd.items() if not k.startswith('head.')};require(len(sd)==183,'generic backbone state count mismatch');model=e.SC5FDualHead(sd);model.to('cuda:0');model.eval();del sd
 ug=grouped(model,GRID,ugroups);print(f'  encoded UCF train-policy features: {len(ug)} videos / 2128 clips',flush=True)
 ep=grouped(model,P2,[eb[v] for v in names]);print(f'  encoded UCF heldout-policy features: {len(ep)} videos / 3895 clips',flush=True)
 sh=grouped(model,SG,sgroups);print(f'  encoded SHT training-normal features: {len(sh)} videos / 329 clips',flush=True)
 require(ug.shape==ep.shape==(532,768) and sh.shape==(329,768),'feature geometry mismatch');del model;gc.collect();torch.cuda.empty_cache()
 with (OUT/'generic_video_features.npz').open('xb') as f:np.savez_compressed(f,ucf_videos=np.asarray(names),ucf_labels=np.asarray([labels[v] for v in names]),ucf_grid_features=ug,ucf_p2_features=ep,sht_videos=np.asarray(sorted(sb)),sht_normal_features=sh);f.flush();os.fsync(f.fileno())
 by={v:i for i,v in enumerate(names)};allrows=[];folds=[]
 for fold,(train,held) in enumerate(splits,1):
  ti=np.asarray([by[v] for v in train]);vi=np.asarray([by[v] for v in held]);yt=np.asarray([labels[v] for v in train]);yv=np.asarray([labels[v] for v in held]);require(np.min(np.bincount(yt,minlength=14))>=30 and np.min(np.bincount(yv,minlength=14))>=7,'fold class support mismatch')
  sa=StandardScaler().fit(ug[ti]);ha=fit(sa.transform(ug[ti]),yt,.001,False);require(ha.classes_.tolist()==list(range(14)),'head A class order mismatch');wa,ba=fold_head(ha,sa);p=ha.predict_proba(sa.transform(ep[vi]));train_p=ha.predict_proba(sa.transform(ep[ti]));require(np.allclose(ha.decision_function(sa.transform(ep[vi])),ep[vi]@wa.T+ba,atol=1e-8,rtol=1e-8),'head A fold mismatch')
  xb=np.concatenate([ug[ti],sh],axis=0);yb=np.concatenate([(yt!=normal).astype(int),np.zeros(len(sh),dtype=int)]);sc=StandardScaler().fit(xb);hb=fit(sc.transform(xb),yb,.01,True);require(hb.classes_.tolist()==[0,1],'head B class order mismatch');wb,bb=fold_head(hb,sc);bp=hb.predict_proba(sc.transform(ep[vi]))[:,1];require(np.allclose(hb.decision_function(sc.transform(ep[vi])),(ep[vi]@wb.T+bb).ravel(),atol=1e-8,rtol=1e-8),'head B fold mismatch')
  clip=np.asarray([old[v]['scores']['clip_only'] for v in held]);swin=np.asarray([old[v]['scores']['swin_logit_mean'] for v in held]);fusion=np.asarray([old[v]['scores']['fusion_50_50'] for v in held]);top=np.asarray([old[v]['scores']['fusion_top_quarter'] for v in held]);arrays={'new_swin':p,'new_fusion':(p+clip)/2,'baseline_swin':swin,'baseline_fusion':fusion,'baseline_top_quarter_fusion':top};fm={m:multiclass(yv,arr) for m,arr in arrays.items()};tm=multiclass(yt,train_p);binaryy=(yv!=normal).astype(int);fb={f'{t:.2f}':binary(binaryy,bp,t) for t in (.3,.5)}
  rows=[{'fold':fold,'video':v,'class_idx':int(labels[v]),'binary_label':int(binaryy[i]),'binary_score':float(bp[i]),'baseline_binary_score':float(binaryold[v]),'scores':{m:arrays[m][i].tolist() for m in METHODS}} for i,v in enumerate(held)];allrows.extend(rows);folds.append({'fold':fold,'train_p2_head_a':tm,'heldout_multiclass':fm,'heldout_binary':fb})
  save(OUT/f'fold{fold}_heads_and_predictions.json',{'fold':fold,'train_videos':train,'head_a_weights':wa.tolist(),'head_a_bias':ba.tolist(),'head_a_iterations':ha.n_iter_.tolist(),'head_b_weight':wb[0].tolist(),'head_b_bias':float(bb[0]),'head_b_iterations':hb.n_iter_.tolist(),'rows':rows,'train_p2_head_a_metrics':tm,'heldout_multiclass':fm,'heldout_binary':fb})
  print(f"  fold {fold}: train-P2 F1={tm['macro_f1']:.4f} | heldout A F1={fm['new_swin']['macro_f1']:.4f} +CLIP={fm['new_fusion']['macro_f1']:.4f} | B AUC={fb['0.30']['roc_auc']:.4f} | B misses={fb['0.30']['abnormal_miss_count']}/{fb['0.30']['n_abnormal']}",flush=True)
 require(len(allrows)==532 and len({r['video'] for r in allrows})==532,'OOF coverage mismatch');yv=[r['class_idx'] for r in allrows];by=[r['binary_label'] for r in allrows];bp=[r['binary_score'] for r in allrows];bprev=[r['baseline_binary_score'] for r in allrows];pooled={m:multiclass(yv,[r['scores'][m] for r in allrows]) for m in METHODS};means={m:float(np.mean([f['heldout_multiclass'][m]['macro_f1'] for f in folds])) for m in METHODS};binary_new={f'{t:.2f}':binary(by,bp,t) for t in (.3,.5)};binary_old={f'{t:.2f}':binary(by,bprev,t) for t in (.3,.5)}
 summary={'build':BUILD,'n_videos':532,'n_clips_processed':total,'classes':classes,'folds':folds,'pooled_multiclass':pooled,'fold_mean_macro_f1':means,'mean_train_p2_head_a_macro_f1':float(np.mean([f['train_p2_head_a']['macro_f1'] for f in folds])),'pooled_binary':binary_new,'baseline_binary':binary_old,'seconds':time.time()-start,'limitations':'Post-hoc exploratory, 0.30 previously inspected, shared backbone is generic Kinetics frozen; UCF clip sample selection differs from previous. No safety/generalization guarantee, source group independence, or 14class 50-70% guarantee. No sealed test, SHT test or mirror.'}
 save(OUT/'summary.json',summary);files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()};save(OUT/'complete.json',{'build':BUILD,'source_sha256':ssha,'protocol_sha256':psha,'files':files,'complete':True,'test_opened':0,'sht_test_opened':0,'mirror_used':0})
 for name in METHODS:print(f"  {name}: pooled macro-F1={pooled[name]['macro_f1']:.6f} | fold mean={means[name]:.6f}")
 for t in ('.30','.50'):
  key='0'+t;n=binary_new[key];o=binary_old[key];print(f"  B threshold={key}: normal recall {o['normal_recall']:.6f} -> {n['normal_recall']:.6f} | abnormal misses {o['abnormal_miss_count']}/{o['n_abnormal']} -> {n['abnormal_miss_count']}/{n['n_abnormal']} | AUC={n['roc_auc']:.6f}")
 print(f"  train-P2 A head fold-mean F1={summary['mean_train_p2_head_a_macro_f1']:.6f} (in-sample)")
 print(f'VERDICT: {BUILD} COMPLETE | exploratory only | test_opened=0 | sht_test_opened=0 | mirror_used=0 | output={OUT}',flush=True)
main()