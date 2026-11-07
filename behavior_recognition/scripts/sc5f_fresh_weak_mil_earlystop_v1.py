# Cell 5 of 09: fresh Kinetics Swin + temporal dual-head weak MIL, one fold.
# One serial GPU job; fold 1 only; never rerun after any partial failure.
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

BUILD='SC5F-55B-FRESH-WEAK-MIL-EARLYSTOP-v1'
ROOT=Path(MODULE_DIR).resolve();U=ROOT/'data'/'ucf_crime';S=ROOT/'data'/'shanghaitech_v1';GRID=U/'clips_grid16_v1';P2=U/'clips_P2_v1';SG=S/'clips_grid16_v1';FEAT=ROOT/'runs'/'sc5f_sht_ucf_frozen_headb_v1';EVAL=ROOT/'runs'/'sc5f_normalbal_v1_oof_eval'
A30=ROOT/'reports'/'sc5f_normalbal_binary_sparse_eval_audit.json';A32=ROOT/'reports'/'sc5f_sht_ucf_frozen_headb_v1_audit.json';A49=ROOT/'reports'/'sc5f_multiclass_regularized_head_v1_audit.json';A51=ROOT/'reports'/'sc5f_sparse_bag_multiclass_v1_audit.json';BASE=U/'manifests'/'swin_clip_exploratory_5fold_v1_frozen.json';ENV=ROOT/'reports'/'swin_clip_exploratory_5fold_v1_training_environment.json';ENGINE=ROOT/'scripts'/'sc5f_normalbal_train_engine_v1.py';P1=U/'features_ta_v1'/'fold1_train_grid16_clips.csv';P2I=U/'features_ta_v1'/'fold1_val_eval_p2_clips.csv';GM=GRID/'clips_grid16_v1_manifest.csv';EM=P2/'clips_P2_v1_manifest.csv';SM=SG/'clips_grid16_v1_manifest.csv';SS=SG/'state.json'
SOURCE=ROOT/'scripts'/'sc5f_fresh_weak_mil_earlystop_v1.py';PROTO=U/'manifests'/'swin_clip_fresh_weak_mil_earlystop_v1.json';OUT=ROOT/'runs'/'sc5f_fresh_weak_mil_earlystop_v1'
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

import math
from sklearn.model_selection import StratifiedShuffleSplit
from torch import nn
import torch.nn.functional as F
from torch.nn.utils.rnn import pack_padded_sequence, pad_packed_sequence

class FreshTemporal(nn.Module):
 def __init__(self,backbone):
  super().__init__();self.backbone=backbone;self.dropout=nn.Dropout(.30);self.temporal=nn.GRU(768,32,batch_first=True,bidirectional=True);self.head_a=nn.Linear(64,14);self.head_b=nn.Linear(64,1)
 def pool(self,features,lengths):
  z=self.dropout(features);packed=pack_padded_sequence(z,lengths.cpu(),batch_first=True,enforce_sorted=False);z,_=self.temporal(packed);z,_=pad_packed_sequence(z,batch_first=True,total_length=features.shape[1]);z=self.dropout(z);a=self.head_a(z);b=self.head_b(z).squeeze(-1);aa=[];bb=[]
  for i,n in enumerate(lengths.tolist()):
   k=max(1,math.ceil(n/4));aa.append(a[i,:n].topk(k,dim=0).values.mean(0));bb.append(b[i,:n].topk(k).values.mean())
  return torch.stack(aa),torch.stack(bb),b

def synthetic():
 torch.manual_seed(991);net=FreshTemporal(nn.Identity()).eval();x=torch.randn(2,5,768);lengths=torch.tensor([5,2]);x2=x.clone();x2[1,2:]=1000;a,b,_=net.pool(x,lengths);a2,b2,_=net.pool(x2,lengths);require(torch.allclose(a,a2,atol=1e-6) and torch.allclose(b,b2,atol=1e-6),'padding masking failed');loss=F.cross_entropy(a,torch.tensor([1,2]))+F.binary_cross_entropy_with_logits(b,torch.tensor([0.,1.]));loss.backward();require(bool(torch.isfinite(loss).item()) and all(p.grad is not None and bool(torch.isfinite(p.grad).all().item()) for p in list(net.temporal.parameters())+list(net.head_a.parameters())+list(net.head_b.parameters())),'loss or gradient smoke failed')

def main():
 print(f'CELL BUILD: {BUILD} | fresh Kinetics Swin, weak video MIL, inner early stop, single fold',flush=True)
 require(not SOURCE.exists() and not PROTO.exists() and not OUT.exists(),'source/protocol/run already exists; inspect first, no rerun')
 for p in (A30,A32,BASE,ENV,ENGINE,P1,P2I,GM,EM,SM,SS):require(p.is_file() and sha(p)==PINS[p],f'input pin mismatch: {p}')
 a30=json.loads(A30.read_text(encoding='utf-8'));a32=json.loads(A32.read_text(encoding='utf-8'));require(all(a['verdict']=='PASS' and a['test_opened']==0 for a in (a30,a32)),'prior artifact audit scope mismatch');require(sha(FEAT/'complete.json')==a32['completion_sha256'],'fold membership artifact completion mismatch')
 env=json.loads(ENV.read_text(encoding='utf-8'));actual={'python':sys.version,'python_executable':sys.executable,'platform':platform.platform(),'torch':torch.__version__,'torchvision':torchvision.__version__,'numpy':np.__version__,'scikit_learn':sklearn.__version__,'torch_cuda':torch.version.cuda,'cudnn_version':torch.backends.cudnn.version()}
 for k,v in actual.items():require(env[k]==v,f'environment drift: {k}')
 nv=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total','--format=csv,noheader'],capture_output=True,text=True);require(nv.returncode==0 and nv.stdout.strip()==env['gpu_nvidia_smi'],'GPU or driver drift')
 init=Path(torch.hub.get_dir())/'checkpoints'/Path(Swin3D_T_Weights.KINETICS400_V1.url).name;require(init.is_file() and init.stat().st_size==127447114 and sha(init)==KINETICS_SHA,'generic Kinetics checkpoint pin mismatch')
 # Engine module is used only to instantiate the generic backbone and GPU guard; no old UCF checkpoint is loaded.
 e=types.ModuleType('normalbal_engine_for_fresh_backbone');exec(compile(ENGINE.read_bytes(),str(ENGINE),'exec'),e.__dict__)
 classes=json.loads(BASE.read_text(encoding='utf-8'))['classes'];normal=classes.index('Normal_Videos_event');aa=readlabels(P1,5893,classes);bb=readlabels(P2I,415,classes);require(not(set(aa)&set(bb)),'label overlap');labels={**aa,**bb};names=sorted(labels);require(len(names)==532 and np.array_equal(np.bincount([labels[v] for v in names],minlength=14),np.full(14,38)),'development set mismatch')
 feat=FEAT/'fold1_video_features.npz';info=a32['artifact_files'][feat.name];require(feat.is_file() and feat.stat().st_size==info['bytes'] and sha(feat)==info['sha256'],'fold membership pin mismatch')
 with np.load(feat,allow_pickle=False) as d:dom=d['train_domains'];vids=d['train_videos'].tolist();held=d['heldout_videos'].tolist()
 train=[vids[i] for i in np.flatnonzero(dom=='ucf')];require(len(train)==425 and len(held)==107 and len(set(train))==len(train) and len(set(held))==len(held) and set(train).isdisjoint(held) and set(train)|set(held)==set(names),'fold1 split mismatch')
 # Inner split is constructed before supervised training: heldout never influences stopping.
 inner_y=np.asarray([labels[v] for v in train]);si,vi=next(StratifiedShuffleSplit(n_splits=1,test_size=.2,random_state=55001).split(np.zeros(len(train)),inner_y));fit_names=[train[int(i)] for i in si];inner=[train[int(i)] for i in vi];require(len(fit_names)==340 and len(inner)==85 and set(fit_names).isdisjoint(inner) and set(fit_names)|set(inner)==set(train) and set(inner).isdisjoint(held),'inner validation split mismatch')
 basep=EVAL/'fold1_predictions.json';info=a30['evaluation_files'][basep.name];require(basep.is_file() and basep.stat().st_size==info['bytes'] and sha(basep)==info['sha256'],'baseline prediction pin mismatch');old=json.loads(basep.read_text(encoding='utf-8'));lookup={r['video']:r for r in old['rows']};require(old['fold']==1 and set(lookup)==set(held) and all(lookup[v]['class_idx']==labels[v] for v in held),'baseline membership mismatch')
 binaryfile=FEAT/'fold1_head_and_predictions.json';info=a32['artifact_files'][binaryfile.name];require(binaryfile.is_file() and binaryfile.stat().st_size==info['bytes'] and sha(binaryfile)==info['sha256'],'binary reference pin mismatch');oldb=json.loads(binaryfile.read_text(encoding='utf-8'));oldbmap={r['video']:float(r['score']) for r in oldb['rows']};require(oldb['fold']==1 and set(oldbmap)==set(held),'binary reference coverage mismatch')
 ub=defaultdict(list);eb=defaultdict(list);sb=defaultdict(list)
 for path,target,allowed in ((GM,ub,set(fit_names)),(EM,eb,set(inner)|set(held))):
  with path.open('r',encoding='utf-8',newline='') as f:
   for r in csv.DictReader(f):
    if r['role_f1'] not in ('train','val'):continue
    v=r['video']
    if v not in allowed:continue
    require(r['class']==classes[labels[v]],'UCF clip label mismatch');target[v].append({'clip_idx':int(r['clip_idx']),'start_frame':int(r['start_frame']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['sha256'].lower()})
 with SM.open('r',encoding='utf-8',newline='') as f:
  for r in csv.DictReader(f):
   require(int(r['head_a_mask'])==0 and int(r['head_b_label'])==0,'SHT training mask mismatch');sb[r['video_id']].append({'clip_idx':int(r['clip_idx']),'start_frame':int(r['start_frame']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['clip_sha256'].lower()})
 require(set(ub)==set(fit_names) and set(eb)==set(inner)|set(held) and len(sb)==329 and sum(map(len,sb.values()))==5264,'clip membership mismatch')
 for bags in (ub,eb,sb):
  for v in bags:
   bags[v].sort(key=lambda r:(r['start_frame'],r['clip_idx']));rs=bags[v];require(1<=len(rs)<=16 and len({r['clip_idx'] for r in rs})==len(rs) and all(r['start_frame']>=0 for r in rs) and all(rs[i]['clip_idx']<rs[i+1]['clip_idx'] and rs[i]['start_frame']<=rs[i+1]['start_frame'] for i in range(len(rs)-1)),'invalid timeline');bags[v]=list({r['start_frame']:r for r in reversed(rs)}.values())[::-1]
 for root,bags,ns,nc in ((GRID,ub,35,8783),(P2,eb,21,5146),(SG,sb,21,5264)):checkshards(root,bags,ns,nc)
 require(np.min(np.bincount([labels[v] for v in fit_names],minlength=14))>=24 and np.min(np.bincount([labels[v] for v in inner],minlength=14))>=6 and np.min(np.bincount([labels[v] for v in held],minlength=14))>=7,'class support mismatch');synthetic()
 protocol={'id':'SC5F-FRESH-WEAK-MIL-EARLYSTOP-v1','status':'single post-hoc exploratory development fold; not independent validation','purpose':'Fresh generic Kinetics Video Swin, no earlier UCF checkpoint/optimizer, weak video labels, modest regularization; try once without promising performance','data':'340 UCF inner-fit, 85 UCF inner-validation, 329 pinned SHT original-training normals; 107 UCF outer-heldout used once after training/early stopping; no mirror/test. UCF Head A recognition labels only, SHT Head B normal only. 4 sampled distinct chronological grid clips per train bag; all valid P2 clips at heldout. Sampling differs.','architecture':'torchvision swin3d_t Kinetics400 pretrained generic checkpoint, pretrained classification head removed, freshly initialized shared BiGRU 32 per direction, dropout .30, freshly initialized 14-way A and binary B. Top-ceil(n/4) pooling of per-clip logits per class, weak bag labels only.','optimization':'Maximum 4 epochs; epoch1 frozen backbone, epochs2-4 only final torchvision backbone features block and final norm unfrozen, earlier layers remain frozen. Evaluate UCF inner validation after each epoch; select highest video 14-class macro F1 with min_delta 0.001, patience 1, minimum 2 epochs; outer-heldout is never used to stop. AdamW lr 3e-5 backbone, 3e-4 temporal and heads, weight decay .1, gradient clip 1, batch2 videos, bf16 autocast, manual seed 55001; fit and inner-validation only, no outer-heldout model selection. UCF class CE label smoothing .1; binary BCE loss times .5 with equal total weights for UCF normal and SHT normal, positive total .5; positive bag sparsity .01 and smoothness .01.','evaluation':'single heldout fold, training-grid in-sample classification gap, inner-validation early stopping, P2 classification with cached fixed CLIP 50/50 and prior fold1 reference; binary AUC/AP, normal recall and abnormal misses at .30/.50, .30 chosen in prior exploratory data. No calibrated alert or inference gate.','limits':'fold1 already observed many times and not independent; there are only 7 heldout normal videos, making safety conclusions impossible. Generic pretraining source overlap unknown, source/near duplicate separation not proved, source domain SHT differs. Limited temporal coverage can miss events; more data not added. No guarantee of no overfitting, target 50-70%, 90% binary, 2% miss, or <=2-hour runtime. No sealed test/mirror/test annotations.'}
 src=get_ipython().history_manager.input_hist_raw[-1];require("BUILD='SC5F-55B-FRESH-WEAK-MIL-EARLYSTOP-v1'" in src,'source capture mismatch')
 with SOURCE.open('xb') as f:f.write(src.encode('utf-8'));f.flush();os.fsync(f.fileno())
 require(SOURCE.read_bytes()==src.encode('utf-8'),'source readback mismatch');save(PROTO,protocol);ssha=sha(SOURCE);psha=sha(PROTO);gc.collect();torch.cuda.empty_cache();free,_=e.sc5f_gpu_guard();print(f'  PASS pins, outer/inner splits, temporal mask/loss smoke | GPU free={free/2**30:.2f} GiB | source={ssha} | protocol={psha}',flush=True)
 OUT.mkdir(parents=True,exist_ok=False);save(OUT/'config.json',{'build':BUILD,'source_sha256':ssha,'protocol_sha256':psha,'kinetics_sha256':KINETICS_SHA,'n_ucf_train':len(fit_names),'n_ucf_inner_validation':len(inner),'n_ucf_heldout':len(held),'inner_fit_videos':fit_names,'inner_validation_videos':inner,'outer_heldout_videos':held,'n_sht_train_normal':329,'old_ucf_weights_loaded':False,'test_opened':0,'sht_test_opened':0,'mirror_used':0})
 # Initialize backbone ONLY from pinned generic Kinetics and freshly initialize heads.
 torch.manual_seed(55001);torch.cuda.manual_seed_all(55001);sd=torch.load(init,map_location='cpu',weights_only=True);sd={k:v for k,v in sd.items() if not k.startswith('head.')};require(len(sd)==183,'unexpected generic backbone tensors');backbone=e.SC5FDualHead(sd).backbone;del sd;net=FreshTemporal(backbone).to('cuda:0');allback=list(net.backbone.parameters());last=list(net.backbone.features[-1].parameters())+list(net.backbone.norm.parameters());require(len(last)>0 and len({id(p) for p in last})==len(last) and len(last)<len(allback),'cannot isolate final backbone block')
 for p in allback:p.requires_grad_(False)
 temporal=list(net.temporal.parameters())+list(net.head_a.parameters())+list(net.head_b.parameters());require(not(set(map(id,last))&set(map(id,temporal))),'parameter group overlap');opt=torch.optim.AdamW([{'params':last,'lr':.00003},{'params':temporal,'lr':.0003}],weight_decay=.1)
 mean=torch.tensor([.485,.456,.406]).view(1,3,1,1,1);std=torch.tensor([.229,.224,.225]).view(1,3,1,1,1);mmaps={};start=time.time()
 def encode_inputs(root,rs):
  arr=[]
  for r in rs:
   key=(str(root),r['shard'])
   if key not in mmaps:
    mm=np.load(root/r['shard'],mmap_mode='r',allow_pickle=False);require(mm.ndim==5 and tuple(mm.shape[1:])==(16,224,224,3) and mm.dtype==np.uint8,'cache geometry mismatch');mmaps[key]=mm
   mm=mmaps[key];require(0<=r['slot']<len(mm),'bad clip slot');v=np.asarray(mm[r['slot']]);require(hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()==r['sha256'],'clip checksum mismatch');arr.append(v)
  return torch.from_numpy(np.stack(arr)).permute(0,4,1,2,3).flip(1).contiguous().float().div_(255).sub_(mean).div_(std).to('cuda:0')
 def feature_bags(groups,gradient):
  # Each group is (root, ordered unique records); concat and split, preserving order.
  counts=[len(rs) for root,rs in groups];require(all(1<=n<=8 for n in counts),'invalid bag sizes');x=torch.cat([encode_inputs(root,rs) for root,rs in groups],dim=0)
  with torch.set_grad_enabled(gradient):
   with torch.autocast(device_type='cuda',dtype=torch.bfloat16):z=net.backbone(x)
  z=z.float();require(tuple(z.shape)==(sum(counts),768) and bool(torch.isfinite(z).all().item()),'bad backbone feature');parts=torch.split(z,counts);return nn.utils.rnn.pad_sequence(parts,batch_first=True),torch.tensor(counts,dtype=torch.long)
 def draw(pool,rng):
  sel=rng.choice(len(pool),size=min(4,len(pool)),replace=False);return sorted([pool[int(i)] for i in sel],key=lambda r:(r['start_frame'],r['clip_idx']))
 trainitems=[('ucf',v) for v in fit_names]+[('sht',v) for v in sorted(sb)];N=len(trainitems);pos=sum(labels[v]!=normal for v in fit_names);un=sum(labels[v]==normal for v in fit_names);sn=len(sb);require(pos+un==len(fit_names) and un>0 and pos>0 and sn==329,'binary support mismatch')
 weights=np.asarray([N*.5/pos if domain=='ucf' and labels[v]!=normal else N*.25/un if domain=='ucf' else N*.25/sn for domain,v in trainitems],dtype=np.float32);require(abs(float(weights.sum())-N)<1e-3,'binary weighting mismatch');rng=np.random.default_rng(155001);losses=[];inner_history=[];best_score=-1.;best_epoch=0;best_state=None;stale=0
 for epoch in range(1,5):
  if epoch==2:
   for p in last:p.requires_grad_(True)
  net.train()
  # Keep generic pretrained trunk in evaluation mode; only final block/norm change after warm-up.
  net.backbone.eval();order=rng.permutation(N);loss_total=0.;seen=0
  for off in range(0,N,2):
   idx=order[off:off+2];groups=[];ya=[];yb=[]
   for j in idx:
    domain,v=trainitems[int(j)];groups.append((GRID,draw(ub[v],rng)) if domain=='ucf' else (SG,draw(sb[v],rng)));ya.append(labels[v] if domain=='ucf' else -1);yb.append(int(labels[v]!=normal) if domain=='ucf' else 0)
   z,l=feature_bags(groups,gradient=epoch>=2);a,b,seg=net.pool(z,l);ya=torch.tensor(ya,dtype=torch.long,device='cuda:0');yb=torch.tensor(yb,dtype=torch.float32,device='cuda:0');w=torch.from_numpy(weights[idx]).to('cuda:0');valid=ya>=0
   ce=F.cross_entropy(a[valid],ya[valid],label_smoothing=.1) if bool(valid.any().item()) else a.sum()*0;bl=(F.binary_cross_entropy_with_logits(b,yb,reduction='none')*w).mean();mask=torch.arange(seg.shape[1],device='cuda:0')[None,:]<l.to('cuda:0')[:,None];p=torch.sigmoid(seg);positive=mask*(yb[:,None]==1);sparse=(p*positive).sum()/positive.sum().clamp(min=1);pair=mask[:,1:]&mask[:,:-1];smooth=(((p[:,1:]-p[:,:-1])**2)*pair).sum()/pair.sum().clamp(min=1);loss=ce+.5*bl+.01*sparse+.01*smooth;require(bool(torch.isfinite(loss).item()),'nonfinite loss');opt.zero_grad(set_to_none=True);loss.backward();torch.nn.utils.clip_grad_norm_([p for p in net.parameters() if p.requires_grad],1.,error_if_nonfinite=True);opt.step();loss_total+=float(loss.detach())*len(idx);seen+=len(idx)
  require(seen==N,'training epoch incomplete');losses.append(loss_total/seen)
  # Inner validation is never used in model fitting, and is distinct from outer heldout.
  net.eval();ip=[];iy=[];ib=[]
  for v in inner:
   with torch.inference_mode():
    z,l=feature_bags([(P2,eb[v])],gradient=False);a,b,_=net.pool(z,l);ip.append(torch.softmax(a,dim=1)[0].cpu().numpy().astype(float));ib.append(float(torch.sigmoid(b)[0].cpu()));iy.append(labels[v])
  im=multiclass(iy,ip);ibt={f'{t:.2f}':binary([int(y!=normal) for y in iy],ib,t) for t in (.3,.5)};score=im['macro_f1'];improved=score>best_score+.001
  if improved:best_score=score;best_epoch=epoch;best_state={k:v.detach().cpu().clone() for k,v in net.state_dict().items()};stale=0
  else:stale+=1
  inner_history.append({'epoch':epoch,'loss':losses[-1],'inner_multiclass':im,'inner_binary':ibt,'improved':improved})
  print(f"  epoch {epoch}/4 | train loss={losses[-1]:.6f} | inner A F1={score:.6f} | inner B normal recall @.30={ibt['0.30']['normal_recall']:.4f} misses={ibt['0.30']['abnormal_miss_count']}/{ibt['0.30']['n_abnormal']} | best epoch={best_epoch} | seconds={time.time()-start:.1f}",flush=True)
  if epoch>=2 and stale>=1:print('  early stop: inner validation did not improve by 0.001',flush=True);break
 require(best_state is not None and best_epoch in range(1,5),'no inner-validation checkpoint');net.load_state_dict(best_state,strict=True);del best_state;net.to('cuda:0').eval();print(f'  selected epoch={best_epoch} using inner validation only',flush=True)
 # In-sample train-video diagnostic, with fixed new train-grid draws; not an independent evaluation.
 net.eval();train_probs=[];train_labels=[];diagnostic_rng=np.random.default_rng(255001)
 for v in fit_names:
  with torch.inference_mode():
   z,l=feature_bags([(GRID,draw(ub[v],diagnostic_rng))],gradient=False);a,_,_=net.pool(z,l);train_probs.append(torch.softmax(a,dim=1)[0].cpu().numpy().astype(float));train_labels.append(labels[v])
 train_metrics=multiclass(train_labels,train_probs)
 print(f"  in-sample train-grid video macro-F1={train_metrics['macro_f1']:.6f} (heldout sampling differs)",flush=True)
 # Inner-selected model only: no outer-heldout selection or threshold tuning; score each outer heldout once.
 rows=[]
 for v in held:
  with torch.inference_mode():
   z,l=feature_bags([(P2,eb[v])],gradient=False);a,b,_=net.pool(z,l);p=torch.softmax(a,dim=1)[0].cpu().numpy().astype(float);bp=float(torch.sigmoid(b)[0].cpu())
  clip=np.asarray(lookup[v]['scores']['clip_only']);base=np.asarray(lookup[v]['scores']['fusion_top_quarter']);require(p.shape==clip.shape==base.shape==(14,) and np.isfinite(p).all() and np.isfinite(bp),'bad heldout score');rows.append({'video':v,'class_idx':int(labels[v]),'binary_label':int(labels[v]!=normal),'binary_score':bp,'old_binary_score':oldbmap[v],'scores':{'fresh':p.tolist(),'fresh_clip_fusion':((p+clip)/2).tolist(),'old_topquarter_clip_fusion':base.tolist()}})
 require(len(rows)==107 and {r['video'] for r in rows}==set(held),'heldout coverage mismatch');yv=[r['class_idx'] for r in rows];by=[r['binary_label'] for r in rows];binary_new={f'{t:.2f}':binary(by,[r['binary_score'] for r in rows],t) for t in (.3,.5)};binary_old={f'{t:.2f}':binary(by,[r['old_binary_score'] for r in rows],t) for t in (.3,.5)};metrics={m:multiclass(yv,[r['scores'][m] for r in rows]) for m in ('fresh','fresh_clip_fusion','old_topquarter_clip_fusion')}
 with (OUT/'best_inner_fresh_model.pt').open('xb') as f:torch.save({'build':BUILD,'epoch':best_epoch,'model_state_dict':{k:v.detach().cpu() for k,v in net.state_dict().items()},'protocol_sha256':psha,'generic_kinetics_sha256':KINETICS_SHA,'fold':1},f);f.flush();os.fsync(f.fileno())
 save(OUT/'predictions.json',{'fold':1,'rows':rows});summary={'build':BUILD,'train_grid_in_sample':train_metrics,'heldout':metrics,'binary_new':binary_new,'binary_old_reference':binary_old,'epochs':losses,'best_epoch':best_epoch,'inner_history':inner_history,'seconds':time.time()-start,'limits':protocol['limits']};save(OUT/'summary.json',summary);files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()};save(OUT/'complete.json',{'build':BUILD,'source_sha256':ssha,'protocol_sha256':psha,'files':files,'complete':True,'old_ucf_weights_loaded':False,'test_opened':0,'sht_test_opened':0,'mirror_used':0})
 for m in metrics:print(f"  {m}: heldout fold1 video macro-F1={metrics[m]['macro_f1']:.6f}")
 for t in ('0.30','0.50'):
  n=binary_new[t];o=binary_old[t];print(f"  B {t}: normal recall {o['normal_recall']:.6f} -> {n['normal_recall']:.6f} | abnormal misses {o['abnormal_miss_count']}/{o['n_abnormal']} -> {n['abnormal_miss_count']}/{n['n_abnormal']} | new AUC={n['roc_auc']:.6f}")
 print(f'VERDICT: {BUILD} COMPLETE | one exploratory fold only | no old UCF weights | test=0 | mirror=0 | output={OUT}',flush=True)
main()