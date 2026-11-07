# Cell 54: reuse audited same-fold Swin features + temporal dual-head weak MIL.
# New exploratory experiment; five serial CPU fold fits, no GPU work.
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

BUILD='SC5F-54-TUNED-SWIN-TEMPORAL-MIL-v1'
ROOT=Path(MODULE_DIR).resolve();U=ROOT/'data'/'ucf_crime';S=ROOT/'data'/'shanghaitech_v1';GRID=U/'clips_grid16_v1';P2=U/'clips_P2_v1';SG=S/'clips_grid16_v1';FEAT=ROOT/'runs'/'sc5f_sht_ucf_frozen_headb_v1';EVAL=ROOT/'runs'/'sc5f_normalbal_v1_oof_eval'
A30=ROOT/'reports'/'sc5f_normalbal_binary_sparse_eval_audit.json';A32=ROOT/'reports'/'sc5f_sht_ucf_frozen_headb_v1_audit.json';A49=ROOT/'reports'/'sc5f_multiclass_regularized_head_v1_audit.json';A51=ROOT/'reports'/'sc5f_sparse_bag_multiclass_v1_audit.json';BASE=U/'manifests'/'swin_clip_exploratory_5fold_v1_frozen.json';ENV=ROOT/'reports'/'swin_clip_exploratory_5fold_v1_training_environment.json';ENGINE=ROOT/'scripts'/'sc5f_normalbal_train_engine_v1.py';P1=U/'features_ta_v1'/'fold1_train_grid16_clips.csv';P2I=U/'features_ta_v1'/'fold1_val_eval_p2_clips.csv';GM=GRID/'clips_grid16_v1_manifest.csv';EM=P2/'clips_P2_v1_manifest.csv';SM=SG/'clips_grid16_v1_manifest.csv';SS=SG/'state.json'
SOURCE=ROOT/'scripts'/'sc5f_tuned_swin_temporal_mil_v1.py';PROTO=U/'manifests'/'swin_clip_tuned_swin_temporal_mil_v1.json';OUT=ROOT/'runs'/'sc5f_tuned_swin_temporal_mil_v1'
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

# Paper-inspired BiGRU (not ConvLSTM): shared temporal representation, separate
# recognition and abnormality heads, only video-level labels.
import math, ast
from torch import nn
import torch.nn.functional as F
from torch.nn.utils.rnn import pack_padded_sequence, pad_packed_sequence

class TemporalMIL(nn.Module):
 def __init__(self):
  super().__init__()
  self.drop=nn.Dropout(.25)
  self.rnn=nn.GRU(input_size=768,hidden_size=32,num_layers=1,bidirectional=True,batch_first=True)
  self.a=nn.Linear(64,14);self.b=nn.Linear(64,1)
 def forward(self,x,lengths):
  require(x.ndim==3 and x.shape[2]==768 and lengths.ndim==1 and len(lengths)==len(x),'bad temporal input')
  require(bool(torch.all((lengths>=1)&(lengths<=x.shape[1])).item()),'bad sequence length')
  p=pack_padded_sequence(self.drop(x),lengths.detach().cpu(),batch_first=True,enforce_sorted=False)
  packed,_=self.rnn(p);z,_=pad_packed_sequence(packed,batch_first=True,total_length=x.shape[1]);z=self.drop(z)
  a=self.a(z);b=self.b(z).squeeze(-1)
  # Each video has variable valid lengths, so pool valid top-quarter logits only.
  av=[];bv=[]
  for i,n0 in enumerate(lengths.detach().cpu().tolist()):
   n=int(n0);k=max(1,math.ceil(n/4));av.append(a[i,:n].topk(k,dim=0).values.mean(dim=0));bv.append(b[i,:n].topk(k).values.mean())
  return torch.stack(av),torch.stack(bv),b

def synthetic_test():
 torch.manual_seed(77);net=TemporalMIL().eval();x=torch.randn(3,6,768);length=torch.tensor([6,4,1]);x2=x.clone();x2[1,4:]=1000;x2[2,1:]=-1000
 a,b,z=net(x,length);a2,b2,z2=net(x2,length)
 require(torch.allclose(a,a2,atol=1e-6) and torch.allclose(b,b2,atol=1e-6),'padding leaked into sequence output')
 loss=F.cross_entropy(a,torch.tensor([0,1,2]))+F.binary_cross_entropy_with_logits(b,torch.tensor([0.,1.,1.]));loss.backward()
 require(bool(torch.isfinite(loss).item()) and all(p.grad is not None and bool(torch.isfinite(p.grad).all().item()) for p in net.parameters()),'temporal synthetic gradient failed')
 # Order-sensitive sanity: recurrent inference must respond to a reversed sequence.
 with torch.no_grad():ar,br,_=net(x.flip(1),length)
 require(not torch.allclose(a[0],ar[0],atol=1e-7),'temporal sequence ignored ordering')


def main():
 print(f'CELL BUILD: {BUILD} | saved same-fold Swin clip features + BiGRU weak MIL | CPU only',flush=True)
 require(not SOURCE.exists() and not PROTO.exists() and not OUT.exists(),'output/source/protocol exists; inspect first; no rerun')
 for p in (A30,A32,A51,BASE,P1,P2I,GM,EM):require(p.is_file() and sha(p)==PINS[p],f'prior artifact pin mismatch: {p}')
 a30=json.loads(A30.read_text(encoding='utf-8'));a32=json.loads(A32.read_text(encoding='utf-8'));a51=json.loads(A51.read_text(encoding='utf-8'));require(all(x['verdict']=='PASS' and x['test_opened']==0 for x in (a30,a32,a51)),'prior audit scope mismatch')
 run=ROOT/'runs'/'sc5f_sparse_bag_multiclass_v1';require(sha(run/'complete.json')==a51['completion_sha256'] and sha(FEAT/'complete.json')==a32['completion_sha256'],'pinned completion mismatch')
 for folder,artifacts in ((run,a51['artifact_files']),(FEAT,a32['artifact_files']),(EVAL,a30['evaluation_files'])):
  for fold in range(1,6):
   name=(f'fold{fold}_clip_features.npz' if folder==run else f'fold{fold}_video_features.npz' if folder==FEAT else f'fold{fold}_predictions.json');p=folder/name;info=artifacts[name];require(p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256'],f'feature or prediction pin mismatch: {p}')
 for fold in range(1,6):
  for folder,name,info in ((run,f'fold{fold}_head_and_predictions.json',a51['artifact_files'][f'fold{fold}_head_and_predictions.json']),(FEAT,f'fold{fold}_head_and_predictions.json',a32['artifact_files'][f'fold{fold}_head_and_predictions.json'])):
   p=folder/name;require(p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256'],'saved prediction pin mismatch')
 classes=json.loads(BASE.read_text(encoding='utf-8'))['classes'];normal=classes.index('Normal_Videos_event');aa=readlabels(P1,5893,classes);bb=readlabels(P2I,415,classes);require(not(set(aa)&set(bb)),'UCF label overlap');labels={**aa,**bb};names=sorted(labels);require(len(names)==532 and np.array_equal(np.bincount([labels[v] for v in names],minlength=14),np.full(14,38)),'dev corpus mismatch')
 ub=defaultdict(list);eb=defaultdict(list)
 for path,target in ((GM,ub),(EM,eb)):
  with path.open('r',encoding='utf-8',newline='') as f:
   for r in csv.DictReader(f):
    if r['role_f1'] not in ('train','val'):continue
    v=r['video']
    if v not in labels:continue
    require(r['class']==classes[labels[v]],'clip class mismatch');target[v].append((int(r['clip_idx']),int(r['start_frame'])))
 require(set(ub)==set(eb)==set(names) and sum(map(len,eb.values()))==3895,'UCF clips coverage mismatch')
 for bags in (ub,eb):
  for v in bags:
   bags[v].sort();seq=bags[v];require(len(seq)>0 and len({x[0] for x in seq})==len(seq) and all(x[1]>=0 for x in seq) and all(seq[i][1]<=seq[i+1][1] for i in range(len(seq)-1)),'invalid timeline ordering')
 torch.set_num_threads(min(4,os.cpu_count() or 1));synthetic_test()
 protocol={'id':'SC5F-TUNED-SWIN-TEMPORAL-MIL-v1','status':'post-hoc exploratory; development folds repeatedly inspected','purpose':'test shared same-fold UCF-trained Video Swin + recurrent weak-video-label training with greater normal-UCF weight, using existing audited features. Does not add data or claim independent final validation.','backbone':'frozen audited per-fold normal-balanced Video Swin; train UCF clip features were produced by a backbone already trained on those videos, so overfitting is a risk and inner validation would not be independent','training':'8 previously drawn training grid16 clips per UCF video, re-ordered by start_frame and duplicate starts removed; 329 SHT train normal single-clip features. Fit UCF-only training-clip StandardScaler in each fold, clamp standardized features +/-5. 1 layer bidirectional GRU hidden 32, dropout .25, per-clip A and B logits, top-ceil(n/4) pooled; weak video labels only. 8 fixed CPU epochs AdamW lr=.0003 weight_decay=.1 batch16 grad norm1, fixed seed per fold. UCF14class CE label smoothing .1 only UCF. B weighted BCE x .5: 50% total positive weight, 25% UCF known normal, 25% SHT known normal; positive-video sparsity .01, all-video smoothness .01. Known normal bags only as negatives; no pseudo labels.','evaluation':'heldout P2 clip features chronological; fixed 50/50 existing P2 CLIP video probabilities, compare same P2 earlier top-quarter fusion; B .30/.50 confusion/misses and AUC/AP vs Cell31. Threshold .30 posthoc, no calibration or deployment routing. Full fixed training set no heldout early stop. Train clips sampled 8 and heldout P2 varies; no matched train/heldout sampling.','limits':'train videos already seen by UCF-finetuned backbone, so large gap likely; train and validation have different clip selection and density. Sparse clips can miss event. Known SHT training normals only; SHT source overlap and near-duplicates not fully proven; no independent UCF extra data, no final independent validation, no causal or safety or target F1 guarantee. No mirror, test, SHT test or pseudo labels.'}
 src=get_ipython().history_manager.input_hist_raw[-1];require("BUILD='SC5F-54-TUNED-SWIN-TEMPORAL-MIL-v1'" in src,'cell source capture mismatch')
 with SOURCE.open('xb') as f:f.write(src.encode('utf-8'));f.flush();os.fsync(f.fileno())
 require(SOURCE.read_bytes()==src.encode('utf-8'),'source write mismatch');save(PROTO,protocol);ssha=sha(SOURCE);psha=sha(PROTO);OUT.mkdir(parents=True,exist_ok=False);save(OUT/'config.json',{'build':BUILD,'source_sha256':ssha,'protocol_sha256':psha,'audit30_sha256':PINS[A30],'audit32_sha256':PINS[A32],'audit51_sha256':PINS[A51],'gpu_used':0,'test_opened':0,'sht_test_opened':0,'mirror_used':0});print(f'  PASS pins, timelines, synthetic mask/gradient smoke | source={ssha} | protocol={psha}',flush=True)
 start=time.time();allrows=[];folds=[]
 def pad(items,scaler):
  lengths=np.asarray([len(z) for z in items],dtype=np.int64);require((lengths>0).all(),'empty bag');x=np.zeros((len(items),int(lengths.max()),768),dtype=np.float32)
  for i,z in enumerate(items):x[i,:len(z)]=np.clip(scaler.transform(z),-5,5).astype(np.float32)
  return torch.from_numpy(x),torch.from_numpy(lengths)
 def predict(net,items,scaler):
  ap=[];bp=[];net.eval()
  with torch.inference_mode():
   for pos in range(0,len(items),32):
    x,l=pad(items[pos:pos+32],scaler);a,b,_=net(x,l);ap.append(torch.softmax(a,dim=1).numpy());bp.append(torch.sigmoid(b).numpy())
  return np.concatenate(ap),np.concatenate(bp)
 for fold in range(1,6):
  with np.load(run/f'fold{fold}_clip_features.npz',allow_pickle=False) as z:X=z['train_features'];train=z['train_videos'].tolist();y=z['train_labels'];V=z['eval_features'];held=z['eval_videos'].tolist();vy=z['eval_labels'];lengths=z['eval_lengths']
  with np.load(FEAT/f'fold{fold}_video_features.npz',allow_pickle=False) as z:tf=z['train_features'];td=z['train_domains'];tv=z['train_videos'].tolist();ty=z['train_labels'];prevheld=z['heldout_videos'].tolist()
  d=json.loads((run/f'fold{fold}_head_and_predictions.json').read_text(encoding='utf-8'));old=json.loads((EVAL/f'fold{fold}_predictions.json').read_text(encoding='utf-8'));bo=json.loads((FEAT/f'fold{fold}_head_and_predictions.json').read_text(encoding='utf-8'));lookup={r['video']:r for r in old['rows']};baseb={r['video']:float(r['score']) for r in bo['rows']};ucfidx=np.flatnonzero(td=='ucf');sidx=np.flatnonzero(td=='sht')
  require(train==[tv[i] for i in ucfidx] and held==prevheld and set(train).isdisjoint(held) and set(train)|set(held)==set(names) and set(lookup)==set(baseb)==set(held) and len(sidx)==329,'fold membership mismatch')
  require(X.shape==(len(train),8,768) and V.shape==(int(sum(lengths)),768) and tf.shape==(len(train)+329,768) and np.array_equal(y,[labels[v] for v in train]) and np.array_equal(vy,[labels[v] for v in held]) and np.isfinite(X).all() and np.isfinite(V).all() and np.isfinite(tf).all(),'feature geometry mismatch');require(np.all(ty[sidx]==0),'SHT label mismatch')
  rng=np.random.default_rng(42+fold);drawmeta=[];trainbags=[]
  for i,v in enumerate(train):
   pool=ub[v];chosen=rng.choice(len(pool),8,replace=len(pool)<8);rec=[pool[int(j)] for j in chosen];drawmeta.extend((v,x[0]) for x in rec);order=sorted(range(8),key=lambda j:(rec[j][1],rec[j][0]));keep=[];seen=set()
   for j in order:
    if rec[j][1] not in seen:keep.append(j);seen.add(rec[j][1])
   trainbags.append(X[i,keep,:])
  require(objsha(drawmeta)==d['train_draw_sha256'],'training draw reconstruction mismatch')
  valbags=[];offset=0
  for v,n0 in zip(held,lengths):
   n=int(n0);rec=eb[v];require(n==len(rec),'heldout length mismatch');order=sorted(range(n),key=lambda j:(rec[j][1],rec[j][0]));keep=[];seen=set()
   for j in order:
    if rec[j][1] not in seen:keep.append(j);seen.add(rec[j][1])
   valbags.append(V[offset:offset+n][keep]);offset+=n
  require(offset==len(V),'heldout clip grouping mismatch');shtbags=[tf[int(i):int(i)+1] for i in sidx];scaler=StandardScaler().fit(np.concatenate(trainbags,axis=0));bags=trainbags+shtbags;ya=np.r_[y,np.full(len(shtbags),-1,dtype=int)];yb=np.r_[(y!=normal).astype(int),np.zeros(len(shtbags),dtype=int)];N=len(bags);pos=int(np.sum(yb==1));un=int(np.sum(y==normal));sn=len(shtbags);require(pos+un==len(train) and un>0 and pos>0,'wrong binary supports');weights=np.r_[np.where(y!=normal,N*.5/pos,N*.25/un),np.full(sn,N*.25/sn)].astype(np.float32);require(abs(float(weights.sum())-N)<1e-3,'binary weight normalization mismatch')
  torch.manual_seed(54000+fold);rng2=np.random.default_rng(154000+fold);net=TemporalMIL();opt=torch.optim.AdamW(net.parameters(),lr=.0003,weight_decay=.1);losses=[]
  for epoch in range(8):
   net.train();order=rng2.permutation(N);total=0.;seen=0
   for posi in range(0,N,16):
    idx=order[posi:posi+16];x,l=pad([bags[int(i)] for i in idx],scaler);aa=torch.from_numpy(ya[idx]);bb=torch.from_numpy(yb[idx].astype(np.float32));w=torch.from_numpy(weights[idx]);a,b,seg=net(x,l);valid=aa>=0;ce=F.cross_entropy(a[valid],aa[valid],label_smoothing=.1) if bool(valid.any().item()) else a.sum()*0;bl=(F.binary_cross_entropy_with_logits(b,bb,reduction='none')*w).mean();mask=torch.arange(seg.shape[1])[None,:]<l[:,None];p=torch.sigmoid(seg);positive=mask*(bb[:,None]==1);sparse=(p*positive).sum()/positive.sum().clamp(min=1);pair=mask[:,1:]&mask[:,:-1];smooth=(((p[:,1:]-p[:,:-1])**2)*pair).sum()/pair.sum().clamp(min=1);loss=ce+.5*bl+.01*sparse+.01*smooth;require(bool(torch.isfinite(loss).item()),'nonfinite loss');opt.zero_grad(set_to_none=True);loss.backward();torch.nn.utils.clip_grad_norm_(net.parameters(),1.0,error_if_nonfinite=True);opt.step();total+=float(loss.detach())*len(idx);seen+=len(idx)
   require(seen==N,'epoch sample count mismatch');losses.append(total/seen)
  trainp,_=predict(net,trainbags,scaler);p,bp=predict(net,valbags,scaler);clip=np.asarray([lookup[v]['scores']['clip_only'] for v in held]);arrays={'temporal':p,'temporal_clip_fusion':(p+clip)/2,'baseline_fixed':np.asarray([lookup[v]['scores']['fusion_50_50'] for v in held]),'baseline_top_quarter':np.asarray([lookup[v]['scores']['fusion_top_quarter'] for v in held])};fm={m:multiclass(vy,a) for m,a in arrays.items()};tm=multiclass(y,trainp);binaryy=(vy!=normal).astype(int);bmetrics={f'{t:.2f}':binary(binaryy,bp,t) for t in (.3,.5)}
  rows=[{'fold':fold,'video':v,'class_idx':int(vy[i]),'binary_label':int(binaryy[i]),'binary_score':float(bp[i]),'old_binary_score':baseb[v],'scores':{m:arrays[m][i].tolist() for m in arrays}} for i,v in enumerate(held)];allrows.extend(rows);folds.append({'fold':fold,'train_grid':tm,'heldout_multiclass':fm,'heldout_binary':bmetrics,'epoch_losses':losses})
  with (OUT/f'fold{fold}_temporal_head.pt').open('xb') as f:torch.save({'fold':fold,'model_state_dict':{k:v.detach().cpu() for k,v in net.state_dict().items()},'scaler_mean':scaler.mean_.tolist(),'scaler_scale':scaler.scale_.tolist(),'train_videos':train,'heldout_videos':held,'protocol_sha256':psha},f);f.flush();os.fsync(f.fileno())
  save(OUT/f'fold{fold}_predictions.json',{'fold':fold,'rows':rows,'train_metrics':tm,'heldout_multiclass':fm,'heldout_binary':bmetrics,'epoch_losses':losses});print(f"  fold {fold}: train A={tm['macro_f1']:.4f} | heldout A={fm['temporal']['macro_f1']:.4f} +CLIP={fm['temporal_clip_fusion']['macro_f1']:.4f} | B AUC={bmetrics['0.30']['roc_auc']:.4f} | miss={bmetrics['0.30']['abnormal_miss_count']}/{bmetrics['0.30']['n_abnormal']}",flush=True)
 require(len(allrows)==532 and len({r['video'] for r in allrows})==532,'OOF coverage mismatch');yy=[r['class_idx'] for r in allrows];yb=[r['binary_label'] for r in allrows];bs=[r['binary_score'] for r in allrows];bsold=[r['old_binary_score'] for r in allrows];methods=['temporal','temporal_clip_fusion','baseline_fixed','baseline_top_quarter'];pooled={m:multiclass(yy,[r['scores'][m] for r in allrows]) for m in methods};means={m:float(np.mean([f['heldout_multiclass'][m]['macro_f1'] for f in folds])) for m in methods};newb={f'{t:.2f}':binary(yb,bs,t) for t in (.3,.5)};oldb={f'{t:.2f}':binary(yb,bsold,t) for t in (.3,.5)}
 summary={'build':BUILD,'classes':classes,'n_videos':532,'folds':folds,'pooled_multiclass':pooled,'fold_mean_macro_f1':means,'mean_train_grid_macro_f1':float(np.mean([f['train_grid']['macro_f1'] for f in folds])),'pooled_binary':newb,'baseline_binary':oldb,'seconds':time.time()-start,'limits':protocol['limits'],'note':'all baseline same P2 eval clips; random/deduplicated train grid differs. 0.30 was inspected post-hoc. No threshold calibration, no data added, no independent performance claim.'};save(OUT/'summary.json',summary);files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()};save(OUT/'complete.json',{'build':BUILD,'source_sha256':ssha,'protocol_sha256':psha,'files':files,'complete':True,'gpu_used':0,'test_opened':0,'sht_test_opened':0,'mirror_used':0})
 for m in methods:print(f"  {m}: pooled F1={pooled[m]['macro_f1']:.6f} | fold mean={means[m]:.6f}")
 for t in ('0.30','0.50'):
  a=oldb[t];b=newb[t];print(f"  B {t}: normal recall {a['normal_recall']:.6f} -> {b['normal_recall']:.6f} | abnormal misses {a['abnormal_miss_count']}/{a['n_abnormal']} -> {b['abnormal_miss_count']}/{b['n_abnormal']} | new AUC={b['roc_auc']:.6f}")
 print(f"  train-grid F1={summary['mean_train_grid_macro_f1']:.6f} (in-sample)");print(f'VERDICT: {BUILD} COMPLETE | exploratory | GPU=0 | test_opened=0 | sht_test_opened=0 | mirror_used=0 | output={OUT}',flush=True)
main()