# Cell 29: audit five normal-balanced runs, then evaluate all folds serially.
# Real exploratory development-heldout inference; no training or sealed test.
# Writes a new protocol, source, and output directory. On failure DO NOT rerun.
from common import *
from pathlib import Path
from collections import defaultdict
import csv, gc, hashlib, json, math, os, platform, subprocess, sys, time, types
import numpy as np
import sklearn, torch, torchvision
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import f1_score, accuracy_score, balanced_accuracy_score, confusion_matrix, roc_auc_score, average_precision_score, precision_recall_fscore_support

BUILD='SC5F-29-NORMALBAL-EVAL-v1'
ROOT=Path(MODULE_DIR).resolve();UCF=ROOT/'data'/'ucf_crime'
BASEPROTO=UCF/'manifests'/'swin_clip_exploratory_5fold_v1_frozen.json'
TRAINPROTO=UCF/'manifests'/'swin_clip_normalbal_exploratory_v1.json'
EVALPROTO=UCF/'manifests'/'swin_clip_normalbal_binary_sparse_eval_v1.json'
SOURCE=ROOT/'scripts'/'sc5f_normalbal_binary_sparse_eval_v1.py'
ENGINE=ROOT/'scripts'/'sc5f_normalbal_train_engine_v1.py'
ENV=ROOT/'reports'/'swin_clip_exploratory_5fold_v1_training_environment.json'
AUDIT=ROOT/'reports'/'sc5f_exp_v1_oof_eval_audit.json';OLD=ROOT/'runs'/'sc5f_exp_v1_oof_eval'
OUT=ROOT/'runs'/'sc5f_normalbal_v1_oof_eval';GRID=UCF/'clips_grid16_v1';P2=UCF/'clips_P2_v1'
PRIOR5_AUDIT=ROOT/'reports'/'sc5f_5epoch_binary_sparse_eval_audit.json';PRIOR5=ROOT/'runs'/'sc5f_5epoch_v1_oof_eval'
P1=UCF/'features_ta_v1'/'fold1_train_grid16_clips.csv';P2I=UCF/'features_ta_v1'/'fold1_val_eval_p2_clips.csv'
PINS={BASEPROTO:(6769,'c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311'),TRAINPROTO:(1651,'889d7066789fc42ed6a1dd513f173d8310a52bc853d28b1f90407afeafa7fa14'),ENGINE:(16573,'e5f2ca9adab400120587683cabae1a1e092e9d21f3c59d83793f6bdaa3fe158f'),ENV:(908,'5125b8dd2319ee6875abb8994774180528cedb79d011f3c105954c03e4190299'),AUDIT:(3293,'ccfaa90d2b81de7c76c98824f3a30945ca0ce4d7669fd7c62e2f958d78e26035'),P1:(528934,'49936ca5c21084830b971424c9e4759786f07f06a3c5c90db05053e35f652b4b'),P2I:(36721,'39bd87c79a6018ee8b52edc4d8f2928f63558faa0e894b7eebb75f49383cb830'),GRID/'clips_grid16_v1_manifest.csv':(1422997,'788d9e1391c643c8ab150d430d3d27d566ceaf01e40a290da20407abab09c62b'),P2/'clips_P2_v1_manifest.csv':(827869,'4f4d402cc09ce3e78e58e840c368060e2c9021c07e6cd84be514d7e25a1bae75')}
CKPTS=['c358a449471ac7c47172ec35964cbf0bce85582a60f1a14a6dc989867ac0f127','8c99ffcf19684fdbf740e5479815f6b03cf28ac1ef36a86b462bfc331b79465e','c004f2277d1862e0c0e8067afd92d0d46615b64fa50de2503e1f22dfa9d8321a','2ae0bd3d9b47886f26b856774fcb150e58ebd48baf61b1d0d80a0db98d394a6a','8a58d5830df8e77c3f0715ce5ea3edf7c107eac239567db39725cc7bdb8ca05b']
METHODS=['swin_uniform','swin_logit_mean','clip_only','fusion_50_50','swin_top_quarter','fusion_top_quarter']

def require(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def objsha(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def save(path,obj):
 raw=(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('utf-8')
 with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 require(path.read_bytes()==raw,f'write readback mismatch: {path}')
def softmax(x):
 x=np.asarray(x,dtype=np.float64);z=np.exp(x-np.max(x,axis=-1,keepdims=True));return z/z.sum(axis=-1,keepdims=True)
def aggregate(logits,clipvideo):
 a=np.asarray(logits,dtype=np.float64);c=np.asarray(clipvideo,dtype=np.float64)
 require(a.ndim==2 and a.shape[1]==14 and a.shape[0]>0 and c.shape==(14,) and np.isfinite(a).all() and np.isfinite(c).all() and (c>=0).all() and abs(c.sum()-1)<1e-5,'invalid multiclass scores')
 probs=softmax(a);u=probs.mean(0);v=softmax(a.mean(0));k=max(1,math.ceil(len(a)/4));t=np.sort(probs,axis=0)[-k:].mean(0);t=t/t.sum()
 return {name:x.tolist() for name,x in zip(METHODS,[u,v,c,.5*v+.5*c,t,.5*t+.5*c])}
def multiclass(rows,classes):
 y=[r['class_idx'] for r in rows];d={}
 for m in METHODS:
  pred=[int(np.argmax(r['scores'][m])) for r in rows]
  d[m]={'macro_f1':float(f1_score(y,pred,labels=list(range(14)),average='macro',zero_division=0)),'accuracy':float(accuracy_score(y,pred)),'per_class_f1':dict(zip(classes,[float(x) for x in f1_score(y,pred,labels=list(range(14)),average=None,zero_division=0)])),'confusion_matrix':confusion_matrix(y,pred,labels=list(range(14))).tolist()}
 return d
def binary(rows):
 y=np.asarray([r['binary_label'] for r in rows],dtype=int);s=np.asarray([r['binary_score'] for r in rows],dtype=float);pred=(s>=.5).astype(int)
 require(set(y.tolist())=={0,1} and np.isfinite(s).all() and (s>=0).all() and (s<=1).all(),'binary inputs invalid')
 p,r,f,n=precision_recall_fscore_support(y,pred,labels=[0,1],zero_division=0)
 return {'roc_auc':float(roc_auc_score(y,s)),'average_precision_pr_auc':float(average_precision_score(y,s)),'accuracy':float(accuracy_score(y,pred)),'balanced_accuracy':float(balanced_accuracy_score(y,pred)),'normal_precision_recall_f1':[float(p[0]),float(r[0]),float(f[0])],'abnormal_precision_recall_f1':[float(p[1]),float(r[1]),float(f[1])],'confusion_matrix_true_rows_0normal_1abnormal':confusion_matrix(y,pred,labels=[0,1]).tolist(),'n_normal':int(n[0]),'n_abnormal':int(n[1]),'all_abnormal_accuracy_baseline':float(np.mean(y)),'threshold':0.5}

def main():
 print(f'CELL BUILD: {BUILD} | normal-balanced OOF + binary + sparse pooling',flush=True)
 require(not OUT.exists() and not SOURCE.exists() and not EVALPROTO.exists(),'candidate outputs exist; stop and inspect')
 for p,(size,h) in PINS.items():require(p.is_file() and p.stat().st_size==size and sha(p)==h,f'pin mismatch: {p}')
 env=json.loads(ENV.read_text(encoding='utf-8'));actual={'python':sys.version,'python_executable':sys.executable,'platform':platform.platform(),'torch':torch.__version__,'torchvision':torchvision.__version__,'numpy':np.__version__,'scikit_learn':sklearn.__version__,'torch_cuda':torch.version.cuda,'cudnn_version':torch.backends.cudnn.version()}
 for k,v in actual.items():require(env[k]==v,f'environment mismatch: {k}')
 nv=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total','--format=csv,noheader'],capture_output=True,text=True);require(nv.returncode==0 and nv.stdout.strip()==env['gpu_nvidia_smi'],'GPU or driver changed')
 base=json.loads(BASEPROTO.read_text(encoding='utf-8'));classes=base['classes'];normal=classes.index('Normal_Videos_event');require(len(classes)==14,'bad class mapping')
 e=types.ModuleType('sc5f_5epoch_engine');exec(compile(ENGINE.read_bytes(),str(ENGINE),'exec'),e.__dict__)
 a=e.sc5f_labels(P1,5893);b=e.sc5f_labels(P2I,415);require(not(set(a)&set(b)),'old split overlap');labels={**a,**b};names=sorted(labels);y=np.array([labels[v] for v in names]);require(len(names)==532 and np.array_equal(np.bincount(y,minlength=14),np.full(14,38)),'corpus mismatch')
 splits=[]
 for i,(tr,va) in enumerate(StratifiedKFold(5,shuffle=True,random_state=42).split(np.zeros(532),y)):
  train=[names[int(j)] for j in tr];held=[names[int(j)] for j in va];require(objsha({'train':train,'validation':held})==base['splits']['partition_sha256'][i] and not(set(train)&set(held)),'fold membership mismatch');splits.append((train,held))
 require(sorted(v for tr,held in splits for v in held)==names,'OOF coverage mismatch')
 trainbags=defaultdict(list);evalbags=defaultdict(list)
 with (GRID/'clips_grid16_v1_manifest.csv').open('r',encoding='utf-8',newline='') as f:
  for r in csv.DictReader(f):
   v=r['video']
   if r['role_f1'] not in ('train','val') or v not in labels:continue
   require(r['class']==classes[labels[v]],'grid label mismatch');trainbags[v].append({'clip_idx':int(r['clip_idx'])})
 with (P2/'clips_P2_v1_manifest.csv').open('r',encoding='utf-8',newline='') as f:
  for r in csv.DictReader(f):
   v=r['video']
   if r['role_f1'] not in ('train','val') or v not in labels:continue
   require(r['class']==classes[labels[v]],'P2 label mismatch');evalbags[v].append({'clip_idx':int(r['clip_idx']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['sha256'].lower()})
 require(set(trainbags)==set(names) and set(evalbags)==set(names) and sum(map(len,evalbags.values()))==3895,'candidate pool coverage mismatch')
 for bags,cap in ((trainbags,16),(evalbags,8)):
  for v in bags:
   bags[v].sort(key=lambda x:x['clip_idx']);require(1<=len(bags[v])<=cap and len({r['clip_idx'] for r in bags[v]})==len(bags[v]),'candidate pool invalid')
 prev=json.loads(AUDIT.read_text(encoding='utf-8'));require(prev['verdict']=='PASS' and prev['n_videos']==532,'baseline audit mismatch')
 require(PRIOR5_AUDIT.is_file() and PRIOR5_AUDIT.stat().st_size==33462 and sha(PRIOR5_AUDIT)=='856c26e3b1a3e8a82ceb8b74781d325e2948719eae2685b577ec6ed233b507d4','prior 5-epoch audit pin mismatch')
 prev5audit=json.loads(PRIOR5_AUDIT.read_text(encoding='utf-8'));require(prev5audit['verdict']=='PASS' and prev5audit['n_videos']==532,'prior 5-epoch audit mismatch')
 p5=PRIOR5/'summary.json';p5info=prev5audit['evaluation_files']['summary.json'];require(p5.is_file() and p5.stat().st_size==p5info['bytes'] and sha(p5)==p5info['sha256'],'prior 5-epoch summary pin mismatch')
 prev5=json.loads(p5.read_text(encoding='utf-8'))
 old_summary_path=OLD/'summary.json';oldinfo=prev['evaluation_files']['summary.json']
 require(old_summary_path.is_file() and old_summary_path.stat().st_size==oldinfo['bytes'] and sha(old_summary_path)==oldinfo['sha256'],'baseline summary pin mismatch')
 old_summary=json.loads(old_summary_path.read_text(encoding='utf-8'))
 oldrows={}
 for fold,(train,held) in enumerate(splits,1):
  p=OLD/f'fold{fold}_predictions.json';info=prev['evaluation_files'][p.name];require(p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256'],'old prediction pin mismatch')
  data=json.loads(p.read_text(encoding='utf-8'));require(data['fold']==fold and {r['video'] for r in data['rows']}==set(held),'old OOF membership mismatch')
  for r in data['rows']:
   v=r['video'];require(v not in oldrows and r['label']==labels[v] and r['clip_indices']==[x['clip_idx'] for x in evalbags[v]],'old prediction mismatch');oldrows[v]=r
 require(len(oldrows)==532,'old CLIP OOF missing')
 # Independent pre-forward audit of all 5 new run files and sampling fingerprints.
 for fold,(train,held) in enumerate(splits,1):
  run=ROOT/'runs'/f'sc5f_normalbal_v1_fold{fold}_swin_b';require(run.is_dir() and {p.name for p in run.iterdir()}=={'run_config.json','train_log.json','epoch5.pt','complete.json'},f'fold {fold} run incomplete')
  complete=json.loads((run/'complete.json').read_text(encoding='utf-8'));cfg=json.loads((run/'run_config.json').read_text(encoding='utf-8'));log=json.loads((run/'train_log.json').read_text(encoding='utf-8'))
  require(complete['training_complete'] is True and complete['fold']==fold and complete['test_opened']==0 and complete['heldout_clip_reads']==0 and complete['engine_sha256']==PINS[ENGINE][1] and complete['experiment_protocol_sha256']==PINS[TRAINPROTO][1] and complete['protocol_sha256']==PINS[BASEPROTO][1],'run completion mismatch')
  require(set(complete['files'])=={'run_config.json','train_log.json','epoch5.pt'},'run file inventory mismatch')
  for name,info in complete['files'].items():
   p=run/name;require(p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256'],f'run artifact hash mismatch {fold}/{name}')
  require(complete['files']['epoch5.pt']['sha256']==CKPTS[fold-1] and cfg['fold']==fold and cfg['epochs_fixed']==5 and cfg['steps_per_epoch']==len(train)*2 and cfg['train_videos']==len(train) and cfg['heldout_videos']==len(held) and cfg['experiment_protocol_sha256']==PINS[TRAINPROTO][1],'training geometry mismatch')
  nc=sum(labels[v]==normal for v in train);ac=len(train)-nc
  require(cfg['head_b_normal_train_videos']==nc and cfg['head_b_abnormal_train_videos']==ac and abs(cfg['head_b_normal_weight']-ac/nc)<1e-12 and abs(cfg['head_b_weight_normalizer']-2*ac/len(train))<1e-12,'normal-balanced loss config mismatch')
  require(len(log['epochs'])==5 and log['heldout_clip_reads']==0 and log['test_opened']==0,'training log mismatch')
  for epoch in range(1,6):
   draw,order=e.sc5f_draws(train,trainbags,epoch);pair=[objsha(draw),objsha([draw[int(i)] for i in order])];row=log['epochs'][epoch-1]
   require(row['epoch']==epoch and pair==cfg['sample_hashes'][epoch-1] and pair==[row['selection_sha256'],row['order_sha256']] and math.isfinite(row['train_loss']) and row['seconds']>0,'draw or log mismatch')
   if epoch<=2:require(tuple(pair)==e.SC5F_DRAW_HASHES[fold][epoch-1],'first two epoch fingerprints mismatch')
  ckpt=torch.load(run/'epoch5.pt',map_location='cpu',weights_only=True);state=ckpt['model_state_dict'];require(ckpt['fold']==fold and ckpt['epoch']==5 and ckpt['build']=='SC5F-NORMALBAL-TRAIN-v1' and ckpt['experiment_protocol_sha256']==PINS[TRAINPROTO][1] and ckpt['engine_sha256']==PINS[ENGINE][1] and len(state)==187,'checkpoint metadata/tensor count mismatch')
  for k,t in state.items():require(isinstance(t,torch.Tensor) and (not(t.is_floating_point() or t.is_complex()) or bool(torch.isfinite(t).all().item())),f'nonfinite checkpoint {fold}/{k}')
  del ckpt,state
  print(f'  PASS fold {fold} artifact hashes, 5 epoch logs and recomputed sample order',flush=True)
 st=json.loads((P2/'state.json').read_text(encoding='utf-8'));require(st.get('complete') is True and st.get('n_shards')==21 and st.get('n_clips')==5146,'P2 state mismatch');shards={x['file']:x['bytes'] for x in st['shards']}
 for name in {r['shard'] for bag in evalbags.values() for r in bag}:require(Path(name).name==name and name in shards and (P2/name).is_file() and (P2/name).stat().st_size==shards[name],'P2 shard mismatch')
 # Synthetic tests for constant-input, fusion, top-k normalization and binary.
 z=np.zeros((4,14));c=np.full(14,1/14);ss=aggregate(z,c);require(all(np.allclose(ss[m],c) for m in METHODS),'aggregation smoke mismatch')
 br=[{'binary_label':0,'binary_score':.2},{'binary_label':1,'binary_score':.8}];bt=binary(br);require(bt['roc_auc']==1 and bt['accuracy']==1 and bt['confusion_matrix_true_rows_0normal_1abnormal']==[[1,0],[0,1]],'binary smoke mismatch')
 protocol={'id':'SC5F-NORMALBAL-BINARY-SPARSE-EVAL-v1','status':'post-hoc exploratory; not untouched validation','base_protocol_sha256':PINS[BASEPROTO][1],'training_protocol_sha256':PINS[TRAINPROTO][1],'baseline_oof_audit_sha256':PINS[AUDIT][1],'prior_5epoch_audit_sha256':'856c26e3b1a3e8a82ceb8b74781d325e2948719eae2685b577ec6ed233b507d4','folds':'same stratified five-fold development splits','swin':'epoch5 fixed, Head A logits and Head B sigmoid','clip':'reuse previously audited fixed CLIP video probabilities; no CLIP re-forward','binary':'video mean of sigmoid(Head B clip logit); abnormal=1 normal=0; threshold fixed 0.5, ROC-AUC and average precision, balanced accuracy, confusion, per-class F1','sparse':'k=max(1,ceil(n_clips/4)); top k clip softmax probabilities independently per class, average, normalize across classes; no temporal order','fusion':'0.5 Swin probability + 0.5 cached CLIP video probability','primary':'14-class video macro-F1, fold mean and pooled OOF separately','tie_break':'lowest class index','constraints':'one GPU job at a time, no test, no ShanghaiTech, no tuning or overwrite'}
 # Freeze exact source and this predeclared evaluation protocol before GPU forward.
 src=get_ipython().history_manager.input_hist_raw[-1];require("BUILD='SC5F-29-NORMALBAL-EVAL-v1'" in src,'cannot capture executing source')
 with SOURCE.open('xb') as f:f.write(src.encode('utf-8'));f.flush();os.fsync(f.fileno())
 require(SOURCE.read_bytes()==src.encode('utf-8'),'source readback failed');save(EVALPROTO,protocol);source_sha=sha(SOURCE);eval_sha=sha(EVALPROTO)
 gc.collect();torch.cuda.empty_cache()
 free,total=e.sc5f_gpu_guard();print(f'  PASS synthetic aggregation and binary smoke | source={source_sha} | eval protocol={eval_sha} | GPU free={free/2**30:.2f} GiB',flush=True)
 OUT.mkdir(parents=True,exist_ok=False);save(OUT/'config.json',{'build':BUILD,'source_sha256':source_sha,'eval_protocol_sha256':eval_sha,'train_protocol_sha256':PINS[TRAINPROTO][1],'base_protocol_sha256':PINS[BASEPROTO][1],'baseline_audit_sha256':PINS[AUDIT][1],'prior_5epoch_audit_sha256':'856c26e3b1a3e8a82ceb8b74781d325e2948719eae2685b577ec6ed233b507d4','engine_sha256':PINS[ENGINE][1],'checkpoint_sha256':CKPTS,'test_opened':0})
 mmaps={};allrows=[];foldmulti=[];foldbinary=[];started=time.time()
 mean=torch.tensor([.485,.456,.406]).view(1,3,1,1,1);std=torch.tensor([.229,.224,.225]).view(1,3,1,1,1)
 for fold,(train,held) in enumerate(splits,1):
  run=ROOT/'runs'/f'sc5f_normalbal_v1_fold{fold}_swin_b';payload=torch.load(run/'epoch5.pt',map_location='cpu',weights_only=True);sd=payload['model_state_dict'];backbone={k[len('backbone.'):]:v for k,v in sd.items() if k.startswith('backbone.')};require(len(backbone)==183,'backbone count mismatch')
  model=e.SC5FDualHead(backbone);model.load_state_dict(sd,strict=True);model.to('cuda:0');model.eval();del payload,sd,backbone
  rows=[]
  for v in held:
   logits=[];binary_probs=[];bag=evalbags[v]
   for start in range(0,len(bag),4):
    batch=bag[start:start+4];arrays=[]
    for r in batch:
     name=r['shard']
     if name not in mmaps:
      mm=np.load(P2/name,mmap_mode='r',allow_pickle=False);require(mm.ndim==5 and tuple(mm.shape[1:])==(16,224,224,3) and mm.dtype==np.uint8,'P2 shard shape mismatch');mmaps[name]=mm
     mm=mmaps[name];require(0<=r['slot']<len(mm),'P2 slot invalid');arr=np.asarray(mm[r['slot']]);require(hashlib.sha256(np.ascontiguousarray(arr).tobytes()).hexdigest()==r['sha256'],'P2 clip checksum mismatch');arrays.append(arr)
    raw=np.stack(arrays);x=torch.from_numpy(raw).permute(0,4,1,2,3).flip(1).contiguous().float().div_(255).sub_(mean).div_(std).to('cuda:0')
    with torch.inference_mode():
     with torch.autocast(device_type='cuda',dtype=torch.bfloat16):la,lb=model(x)
    aa=la.float().cpu().numpy();bb=torch.sigmoid(lb.float()).cpu().numpy();require(aa.shape==(len(batch),14) and bb.shape==(len(batch),) and np.isfinite(aa).all() and np.isfinite(bb).all(),'invalid inference output')
    logits.extend(aa.tolist());binary_probs.extend(bb.tolist())
   clipvideo=oldrows[v]['scores']['clip_only'];scores=aggregate(logits,clipvideo);require(len(binary_probs)==len(bag),'binary clip count mismatch')
   rows.append({'fold':fold,'video':v,'class_idx':int(labels[v]),'class':classes[labels[v]],'binary_label':int(labels[v]!=normal),'clip_indices':[r['clip_idx'] for r in bag],'swin_clip_logits':logits,'head_b_clip_probabilities':binary_probs,'binary_score':float(np.mean(binary_probs)),'scores':scores})
  require(len(rows)==len(held) and {r['video'] for r in rows}==set(held),'fold coverage mismatch')
  fm=multiclass(rows,classes);fb=binary(rows);foldmulti.append(fm);foldbinary.append(fb);allrows.extend(rows)
  save(OUT/f'fold{fold}_predictions.json',{'fold':fold,'rows':rows,'multiclass_metrics':fm,'binary_metrics':fb})
  print(f"  fold {fold}: macro-F1 "+str({m:round(fm[m]['macro_f1'],6) for m in METHODS})+f" | binary ROC-AUC={fb['roc_auc']:.6f} AP={fb['average_precision_pr_auc']:.6f}",flush=True)
  del model,x,la,lb;gc.collect();torch.cuda.empty_cache()
 require(len(allrows)==532 and len({r['video'] for r in allrows})==532 and sum(len(r['clip_indices']) for r in allrows)==3895,'OOF coverage mismatch')
 pooled=multiclass(allrows,classes);bp=binary(allrows);summary_by_method={}
 for m in METHODS:
  vals=[f[m]['macro_f1'] for f in foldmulti];summary_by_method[m]={'fold_macro_f1':vals,'fold_mean':float(np.mean(vals)),'fold_std_population':float(np.std(vals,ddof=0)),'pooled':pooled[m]}
 require(bp['n_normal']==38 and bp['n_abnormal']==494,'binary support mismatch')
 comparisons={}
 for oldmethod,newmethod in [('swin_uniform','swin_uniform'),('swin_logit_mean','swin_logit_mean'),('fixed_50_50_fusion','fusion_50_50')]:
  old=old_summary['aggregate'][oldmethod];new=summary_by_method[newmethod]
  comparisons[newmethod]={'baseline_2epoch_fold_mean':old['fold_mean'],'new_5epoch_fold_mean':new['fold_mean'],'delta_fold_mean':new['fold_mean']-old['fold_mean'],'baseline_2epoch_pooled_f1':old['pooled']['macro_f1'],'new_5epoch_pooled_f1':new['pooled']['macro_f1'],'delta_pooled_f1':new['pooled']['macro_f1']-old['pooled']['macro_f1'],'paired_fold_deltas':[a-b for a,b in zip(new['fold_macro_f1'],old['fold_macro_f1'])]}
 comparison5={}
 for m in METHODS:
  old5=prev5['multiclass'][m];new=summary_by_method[m]
  comparison5[m]={'prior_unweighted_fold_mean':old5['fold_mean'],'normal_balanced_fold_mean':new['fold_mean'],'fold_mean_delta':new['fold_mean']-old5['fold_mean'],'prior_unweighted_pooled_f1':old5['pooled']['macro_f1'],'normal_balanced_pooled_f1':new['pooled']['macro_f1'],'pooled_f1_delta':new['pooled']['macro_f1']-old5['pooled']['macro_f1'],'paired_fold_deltas':[a-b for a,b in zip(new['fold_macro_f1'],old5['fold_macro_f1'])]}
 prior_binary=prev5['binary_pooled']
 summary={'build':BUILD,'n_videos':532,'n_clips':3895,'multiclass':summary_by_method,'binary_pooled':bp,'binary_per_fold':foldbinary,'comparisons_to_unweighted_5epoch':comparison5,'prior_unweighted_binary':prior_binary,'comparisons_to_2epoch':comparisons,'baseline_2epoch_audit_sha256':PINS[AUDIT][1],'interpretation':'post-hoc exploratory development folds; no test, no claim of statistical significance','seconds':time.time()-started}
 save(OUT/'summary.json',summary);files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()};save(OUT/'complete.json',{'build':BUILD,'source_sha256':source_sha,'eval_protocol_sha256':eval_sha,'complete':True,'test_opened':0,'files':files})
 for m in METHODS:print(f"  {m}: fold mean={summary_by_method[m]['fold_mean']:.6f}, pooled macro-F1={pooled[m]['macro_f1']:.6f}")
 for m,v in comparisons.items():print(f"  5 vs 2 epochs {m}: fold-mean delta={v['delta_fold_mean']:+.6f}, pooled delta={v['delta_pooled_f1']:+.6f}")
 print(f"  VS prior unweighted: normal recall {prior_binary['normal_precision_recall_f1'][1]:.6f} -> {bp['normal_precision_recall_f1'][1]:.6f}; abnormal recall {prior_binary['abnormal_precision_recall_f1'][1]:.6f} -> {bp['abnormal_precision_recall_f1'][1]:.6f}; ROC-AUC {prior_binary['roc_auc']:.6f} -> {bp['roc_auc']:.6f}")
 for m,v in comparison5.items():print(f"  VS prior unweighted {m}: fold mean delta={v['fold_mean_delta']:+.6f}, pooled F1 delta={v['pooled_f1_delta']:+.6f}")
 print(f"  HEAD B pooled ROC-AUC={bp['roc_auc']:.6f}, average precision={bp['average_precision_pr_auc']:.6f}, balanced accuracy={bp['balanced_accuracy']:.6f}, accuracy={bp['accuracy']:.6f}; all-abnormal accuracy baseline={bp['all_abnormal_accuracy_baseline']:.6f}")
 print(f"  HEAD B confusion (true rows/pred cols normal,abnormal)={bp['confusion_matrix_true_rows_0normal_1abnormal']} | normal={bp['n_normal']} abnormal={bp['n_abnormal']}")
 print(f'VERDICT: {BUILD} COMPLETE | exploratory development only | test_opened=0 | output={OUT}',flush=True)

main()