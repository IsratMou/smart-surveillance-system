# Cell 53: generic frozen Video Swin + weak-supervised temporal dual-head MIL.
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

BUILD='SC5F-53-TEMPORAL-MIL-DUALHEAD-v1'
ROOT=Path(MODULE_DIR).resolve();U=ROOT/'data'/'ucf_crime';S=ROOT/'data'/'shanghaitech_v1';GRID=U/'clips_grid16_v1';P2=U/'clips_P2_v1';SG=S/'clips_grid16_v1';FEAT=ROOT/'runs'/'sc5f_sht_ucf_frozen_headb_v1';EVAL=ROOT/'runs'/'sc5f_normalbal_v1_oof_eval'
A30=ROOT/'reports'/'sc5f_normalbal_binary_sparse_eval_audit.json';A32=ROOT/'reports'/'sc5f_sht_ucf_frozen_headb_v1_audit.json';A49=ROOT/'reports'/'sc5f_multiclass_regularized_head_v1_audit.json';A51=ROOT/'reports'/'sc5f_sparse_bag_multiclass_v1_audit.json';BASE=U/'manifests'/'swin_clip_exploratory_5fold_v1_frozen.json';ENV=ROOT/'reports'/'swin_clip_exploratory_5fold_v1_training_environment.json';ENGINE=ROOT/'scripts'/'sc5f_normalbal_train_engine_v1.py';P1=U/'features_ta_v1'/'fold1_train_grid16_clips.csv';P2I=U/'features_ta_v1'/'fold1_val_eval_p2_clips.csv';GM=GRID/'clips_grid16_v1_manifest.csv';EM=P2/'clips_P2_v1_manifest.csv';SM=SG/'clips_grid16_v1_manifest.csv';SS=SG/'state.json'
SOURCE=ROOT/'scripts'/'sc5f_temporal_mil_dualhead_v1.py';PROTO=U/'manifests'/'swin_clip_temporal_mil_dualhead_v1.json';OUT=ROOT/'runs'/'sc5f_temporal_mil_dualhead_v1'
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
 print(f'CELL BUILD: {BUILD} | Swin + BiGRU + weak bag labels; single serial job',flush=True)
 require(not SOURCE.exists() and not PROTO.exists() and not OUT.exists(),'source/protocol/run already exists; stop and inspect; no rerun')
 # Only use previously authorized development / ShanghaiTech training artifacts.
 for p in (A30,A32,BASE,ENV,ENGINE,P1,P2I,GM,SM,SS):require(p.is_file() and sha(p)==PINS[p],f'input pin mismatch: {p}')
 a30=json.loads(A30.read_text(encoding='utf-8'));a32=json.loads(A32.read_text(encoding='utf-8'));require(all(a['verdict']=='PASS' and a['test_opened']==0 for a in (a30,a32)),'prior audit scope mismatch');require(sha(FEAT/'complete.json')==a32['completion_sha256'],'prior split completion mismatch')
 env=json.loads(ENV.read_text(encoding='utf-8'));actual={'python':sys.version,'python_executable':sys.executable,'platform':platform.platform(),'torch':torch.__version__,'torchvision':torchvision.__version__,'numpy':np.__version__,'scikit_learn':sklearn.__version__,'torch_cuda':torch.version.cuda,'cudnn_version':torch.backends.cudnn.version()}
 for k,v in actual.items():require(env[k]==v,f'environment drift: {k}')
 nv=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total','--format=csv,noheader'],capture_output=True,text=True);require(nv.returncode==0 and nv.stdout.strip()==env['gpu_nvidia_smi'],'GPU or driver drift')
 init=Path(torch.hub.get_dir())/'checkpoints'/Path(Swin3D_T_Weights.KINETICS400_V1.url).name;require(init.is_file() and init.stat().st_size==127447114 and sha(init)==KINETICS_SHA,'Kinetics pin mismatch')
 e=types.ModuleType('normalbal_engine');exec(compile(ENGINE.read_bytes(),str(ENGINE),'exec'),e.__dict__)
 classes=json.loads(BASE.read_text(encoding='utf-8'))['classes'];normal=classes.index('Normal_Videos_event');aa=readlabels(P1,5893,classes);bb=readlabels(P2I,415,classes);require(not(set(aa)&set(bb)),'label source overlap');labels={**aa,**bb};names=sorted(labels);require(len(names)==532 and np.array_equal(np.bincount([labels[v] for v in names],minlength=14),np.full(14,38)),'wrong development set')
 splits=[];old={};oldb={}
 for fold in range(1,6):
  for root,name,info in ((FEAT,f'fold{fold}_video_features.npz',a32['artifact_files'][f'fold{fold}_video_features.npz']),(FEAT,f'fold{fold}_head_and_predictions.json',a32['artifact_files'][f'fold{fold}_head_and_predictions.json']),(EVAL,f'fold{fold}_predictions.json',a30['evaluation_files'][f'fold{fold}_predictions.json'])):
   p=root/name;require(p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256'],'pinned prior artifact mismatch')
  with np.load(FEAT/f'fold{fold}_video_features.npz',allow_pickle=False) as d:dom=d['train_domains'];vid=d['train_videos'].tolist();held=d['heldout_videos'].tolist()
  tr=[vid[i] for i in np.flatnonzero(dom=='ucf')];require(len(tr) in (425,426) and len(held) in (106,107) and len(set(tr))==len(tr) and len(set(held))==len(held) and set(tr).isdisjoint(held) and set(tr)|set(held)==set(names),'fold membership mismatch');splits.append((tr,held))
  z=json.loads((EVAL/f'fold{fold}_predictions.json').read_text(encoding='utf-8'));q=json.loads((FEAT/f'fold{fold}_head_and_predictions.json').read_text(encoding='utf-8'));require(z['fold']==q['fold']==fold and {r['video'] for r in z['rows']}=={r['video'] for r in q['rows']}==set(held),'baseline membership mismatch')
  for r in z['rows']:require(r['video'] not in old and r['class_idx']==labels[r['video']],'baseline class mismatch');old[r['video']]=r
  for r in q['rows']:require(r['video'] not in oldb and r['binary_label']==int(labels[r['video']]!=normal),'baseline binary mismatch');oldb[r['video']]=float(r['score'])
 require(sorted(v for tr,va in splits for v in va)==names,'OOF coverage mismatch')
 ub=defaultdict(list);sb=defaultdict(list)
 with GM.open('r',encoding='utf-8',newline='') as f:
  for r in csv.DictReader(f):
   if r['role_f1'] not in ('train','val'):continue
   v=r['video']
   if v not in labels:continue
   require(r['class']==classes[labels[v]],'UCF clip class mismatch');ub[v].append({'clip_idx':int(r['clip_idx']),'start_frame':int(r['start_frame']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['sha256'].lower()})
 with SM.open('r',encoding='utf-8',newline='') as f:
  for r in csv.DictReader(f):
   require(int(r['head_a_mask'])==0 and int(r['head_b_label'])==0,'SHT mask mismatch');sb[r['video_id']].append({'clip_idx':int(r['clip_idx']),'start_frame':int(r['start_frame']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['clip_sha256'].lower()})
 require(set(ub)==set(names) and len(sb)==329 and sum(map(len,sb.values()))==5264,'video bag coverage mismatch')
 for bags in (ub,sb):
  for v in bags:
   bags[v].sort(key=lambda r:r['start_frame']);rr=bags[v]
   require(1<=len(rr)<=16 and len({x['clip_idx'] for x in rr})==len(rr) and all(x['start_frame']>=0 for x in rr),'invalid clip bag')
   require(all(rr[i]['clip_idx']<rr[i+1]['clip_idx'] and rr[i]['start_frame']<=rr[i+1]['start_frame'] for i in range(len(rr)-1)),'clip order mismatch')
 # Repeated physical starts (short videos) count once, not as independent timesteps.
 for bags in (ub,sb):
  for v in bags:
   uniq={}
   for r in bags[v]:uniq.setdefault(r['start_frame'],r)
   bags[v]=list(uniq.values())
 checkshards(GRID,ub,35,8783);checkshards(SG,sb,21,5264)
 ulen=np.asarray([len(ub[v]) for v in names],dtype=np.int64);shtnames=sorted(sb);slen=np.asarray([len(sb[v]) for v in shtnames],dtype=np.int64);total=int(ulen.sum()+slen.sum());require(0<total<=13776,'clip count out of bounds')
 synthetic_test()
 protocol={'id':'SC5F-TEMPORAL-MIL-DUALHEAD-v1','status':'exploratory previously inspected development folds; not independent confirmation','reference':'Vosta & Yow 2022 ResNet + ConvLSTM inspired recurrent temporal modeling; this is a BiGRU on pooled Video Swin features, not a paper reproduction. Sultani weakly supervised video-bag idea.','backbone':'generic Kinetics-pretrained Video Swin frozen, shared across all folds; extract each allowed UCF dev and SHT original-training clip once; never fit on test or mirror','sampling':'all unique start-frame clips per video from existing grid16, sorted by start_frame; both training and validation use same grid policy, and no assumption that every short event is captured; deduplicate repeated starts. SHT original-training normal only','model':'BiGRU 1 layer hidden=32 each direction; input/output dropout .25; 14-class and 1 binary heads per clip. Per-video per-class top-ceil(n/4) mean logits; no individual anomalous clip labels, no pseudo-labels. Padding excluded from recurrence and loss.','optimization':'per-fold train-only UCF-feature scaler (all clips), normalized values clipped to +/-5; 8 fixed epochs AdamW lr=.0003 wd=.1 batch=16 gradient clip=1, random seeds 53000+fold, no validation early stopping. Head A loss UCF only CE label smoothing .1, Head B all training bags class-balanced BCE times .5; abnormal-only sparse loss .01 and mask-correct smoothness .01; SHT only normal Head B. Backbone frozen, no adaptation.','evaluation':'once per heldout fold with same grid policy; 14-class pooled and mean macro-F1 and fixed 50/50 old P2 CLIP fusion, previous P2 head/fusion reference reported but sampling differs; binary AUC/AP and .30/.50 confusion. .30 post-hoc, no trained routing or threshold calibration. Train metrics on training videos are in-sample.','limitations':'event may not be sampled; classwise pooling approximate, no precise localization labels. Prior folds repeatedly inspected, source disjointness not established, generic pretraining overlap unknown; no guarantee of generalization, 50-70% macro F1, 90% binary, or 2% abnormal miss.'}
 src=get_ipython().history_manager.input_hist_raw[-1];require("BUILD='SC5F-53-TEMPORAL-MIL-DUALHEAD-v1'" in src,'cell source capture mismatch')
 with SOURCE.open('xb') as f:f.write(src.encode('utf-8'));f.flush();os.fsync(f.fileno())
 require(SOURCE.read_bytes()==src.encode('utf-8'),'source write mismatch');save(PROTO,protocol);ssha=sha(SOURCE);psha=sha(PROTO);gc.collect();torch.cuda.empty_cache();free,_=e.sc5f_gpu_guard();print(f'  PASS pins, memberships, sorted valid timelines, padding/gradient smoke | clips={total} | GPU free={free/2**30:.2f} GiB | source={ssha} | protocol={psha}',flush=True)
 OUT.mkdir(parents=True,exist_ok=False);save(OUT/'config.json',{'build':BUILD,'source_sha256':ssha,'protocol_sha256':psha,'kinetics_sha256':KINETICS_SHA,'audit30_sha256':PINS[A30],'audit32_sha256':PINS[A32],'n_clips':total,'test_opened':0,'sht_test_opened':0,'mirror_used':0})
 start=time.time();mean=torch.tensor([.485,.456,.406]).view(1,3,1,1,1);std=torch.tensor([.229,.224,.225]).view(1,3,1,1,1);mmaps={}
 def encode(root,records,model):
  out=[]
  for i in range(0,len(records),4):
   batch=records[i:i+4];arr=[]
   for r in batch:
    key=(str(root),r['shard'])
    if key not in mmaps:
     mm=np.load(root/r['shard'],mmap_mode='r',allow_pickle=False);require(mm.ndim==5 and tuple(mm.shape[1:])==(16,224,224,3) and mm.dtype==np.uint8,'bad shard geometry');mmaps[key]=mm
    mm=mmaps[key];require(0<=r['slot']<len(mm),'bad shard slot');v=np.asarray(mm[r['slot']]);require(hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()==r['sha256'],'clip checksum mismatch');arr.append(v)
   x=torch.from_numpy(np.stack(arr)).permute(0,4,1,2,3).flip(1).contiguous().float().div_(255).sub_(mean).div_(std).to('cuda:0')
   with torch.inference_mode():
    with torch.autocast(device_type='cuda',dtype=torch.bfloat16):z=model.backbone(x)
   z=z.float().cpu().numpy();require(z.shape==(len(batch),768) and np.isfinite(z).all(),'backbone output invalid');out.append(z)
  return np.concatenate(out,axis=0)
 sd=torch.load(init,map_location='cpu',weights_only=True);sd={k:v for k,v in sd.items() if not k.startswith('head.')};require(len(sd)==183,'generic backbone tensor count mismatch');model=e.SC5FDualHead(sd).to('cuda:0').eval();del sd
 uf=encode(GRID,[r for v in names for r in ub[v]],model);print(f'  UCF generic ordered features: {len(names)} videos / {len(uf)} clips',flush=True)
 sf=encode(SG,[r for v in shtnames for r in sb[v]],model);print(f'  SHT generic ordered features: {len(shtnames)} videos / {len(sf)} clips',flush=True);del model;gc.collect();torch.cuda.empty_cache()
 require(uf.shape==(int(ulen.sum()),768) and sf.shape==(int(slen.sum()),768),'feature shape mismatch')
 def split_features(arr,lengths):
  off=0;result=[]
  for n in lengths:result.append(arr[off:off+int(n)]);off+=int(n)
  require(off==len(arr),'feature split mismatch');return result
 ufeat=split_features(uf,ulen);sfeat=split_features(sf,slen);by={v:i for i,v in enumerate(names)}
 with (OUT/'ordered_clip_features.npz').open('xb') as f:np.savez_compressed(f,ucf_videos=np.asarray(names),ucf_lengths=ulen,ucf_labels=np.asarray([labels[v] for v in names]),ucf_features=uf,ucf_start_frames=np.asarray([r['start_frame'] for v in names for r in ub[v]],dtype=np.int64),sht_videos=np.asarray(shtnames),sht_lengths=slen,sht_features=sf,sht_start_frames=np.asarray([r['start_frame'] for v in shtnames for r in sb[v]],dtype=np.int64));f.flush();os.fsync(f.fileno())
 def pad_batch(items,scaler):
  lengths=np.asarray([len(z) for z in items],dtype=np.int64);x=np.zeros((len(items),int(lengths.max()),768),dtype=np.float32)
  for i,z in enumerate(items):x[i,:len(z)]=np.clip(scaler.transform(z),-5,5).astype(np.float32)
  return torch.from_numpy(x).to('cuda:0'),torch.from_numpy(lengths)
 def predict(net,items,scaler):
  probs=[];bprobs=[]
  net.eval()
  with torch.inference_mode():
   for offset in range(0,len(items),32):
    x,l=pad_batch(items[offset:offset+32],scaler);a,b,_=net(x,l);probs.append(torch.softmax(a,dim=1).cpu().numpy());bprobs.append(torch.sigmoid(b).cpu().numpy())
  return np.concatenate(probs),np.concatenate(bprobs)
 allrows=[];folds=[]
 for fold,(train,held) in enumerate(splits,1):
  torch.manual_seed(53000+fold);torch.cuda.manual_seed_all(53000+fold);rng=np.random.default_rng(153000+fold);ti=[by[v] for v in train];vi=[by[v] for v in held];yt=np.asarray([labels[v] for v in train]);yv=np.asarray([labels[v] for v in held]);require(np.min(np.bincount(yt,minlength=14))>=30 and np.min(np.bincount(yv,minlength=14))>=7,'fold class support mismatch')
  scaler=StandardScaler().fit(np.concatenate([ufeat[i] for i in ti],axis=0));trainbags=[ufeat[i] for i in ti]+sfeat;targets=np.r_[yt,np.full(len(sfeat),-1,dtype=int)];btargets=np.r_[(yt!=normal).astype(int),np.zeros(len(sfeat),dtype=int)];pos=int(btargets.sum());neg=int(len(btargets)-pos);require(pos>0 and neg>0,'binary train classes missing');bw=np.where(btargets==1,len(btargets)/(2*pos),len(btargets)/(2*neg)).astype(np.float32)
  net=TemporalMIL().to('cuda:0');optim=torch.optim.AdamW(net.parameters(),lr=.0003,weight_decay=.1);losses=[]
  for epoch in range(1,9):
   net.train();order=rng.permutation(len(trainbags));loss_sum=0.;seen=0
   for offset in range(0,len(order),16):
    idx=order[offset:offset+16];x,l=pad_batch([trainbags[int(i)] for i in idx],scaler);ya=torch.from_numpy(targets[idx]).to('cuda:0');yb=torch.from_numpy(btargets[idx].astype(np.float32)).to('cuda:0');weights=torch.from_numpy(bw[idx]).to('cuda:0');a,b,seg=net(x,l);valid=ya>=0
    ce=F.cross_entropy(a[valid],ya[valid],label_smoothing=.1) if bool(valid.any().item()) else a.sum()*0
    bl=(F.binary_cross_entropy_with_logits(b,yb,reduction='none')*weights).mean();positions=torch.arange(seg.shape[1],device='cuda:0')[None,:];mask=positions<l.to('cuda:0')[:,None];p=torch.sigmoid(seg);sparse=(p*mask*(yb[:,None]==1)).sum()/((mask*(yb[:,None]==1)).sum().clamp(min=1));pair=mask[:,1:]&mask[:,:-1];smooth=(((p[:,1:]-p[:,:-1])**2)*pair).sum()/pair.sum().clamp(min=1)
    loss=ce+.5*bl+.01*sparse+.01*smooth;require(bool(torch.isfinite(loss).item()),'nonfinite loss');optim.zero_grad(set_to_none=True);loss.backward();torch.nn.utils.clip_grad_norm_(net.parameters(),1.0,error_if_nonfinite=True);optim.step();loss_sum+=float(loss.detach().cpu())*len(idx);seen+=len(idx)
   require(seen==len(trainbags),'epoch incomplete');losses.append(loss_sum/seen)
  trainp,_=predict(net,[ufeat[i] for i in ti],scaler);p,bp=predict(net,[ufeat[i] for i in vi],scaler);clip=np.asarray([old[v]['scores']['clip_only'] for v in held]);oldtop=np.asarray([old[v]['scores']['fusion_top_quarter'] for v in held]);oldfixed=np.asarray([old[v]['scores']['fusion_50_50'] for v in held]);arrays={'temporal_swin':p,'temporal_clip_fusion':(p+clip)/2,'baseline_p2_fixed':oldfixed,'baseline_p2_topquarter':oldtop};fm={m:multiclass(yv,arr) for m,arr in arrays.items()};tm=multiclass(yt,trainp);binaryy=(yv!=normal).astype(int);fb={f'{t:.2f}':binary(binaryy,bp,t) for t in (.3,.5)}
  rows=[{'fold':fold,'video':v,'class_idx':int(yv[i]),'binary_label':int(binaryy[i]),'binary_score':float(bp[i]),'baseline_binary_score':oldb[v],'scores':{m:arrays[m][i].tolist() for m in arrays}} for i,v in enumerate(held)];allrows.extend(rows);folds.append({'fold':fold,'train_grid':tm,'heldout_multiclass':fm,'heldout_binary':fb,'epoch_losses':losses})
  with (OUT/f'fold{fold}_temporal_head.pt').open('xb') as f:torch.save({'fold':fold,'model_state_dict':{k:v.detach().cpu() for k,v in net.state_dict().items()},'scaler_mean':scaler.mean_.tolist(),'scaler_scale':scaler.scale_.tolist(),'train_videos':train,'heldout_videos':held,'protocol_sha256':psha},f);f.flush();os.fsync(f.fileno())
  save(OUT/f'fold{fold}_predictions.json',{'fold':fold,'rows':rows,'train_grid_metrics':tm,'heldout_multiclass':fm,'heldout_binary':fb,'epoch_losses':losses})
  print(f"  fold {fold}: train F1={tm['macro_f1']:.4f} | heldout temporal={fm['temporal_swin']['macro_f1']:.4f} +CLIP={fm['temporal_clip_fusion']['macro_f1']:.4f} | B AUC={fb['0.30']['roc_auc']:.4f} | misses={fb['0.30']['abnormal_miss_count']}/{fb['0.30']['n_abnormal']}",flush=True);del net,optim;gc.collect();torch.cuda.empty_cache()
 require(len(allrows)==532 and len({r['video'] for r in allrows})==532,'OOF rows mismatch');yv=[r['class_idx'] for r in allrows];yb=[r['binary_label'] for r in allrows];bp=[r['binary_score'] for r in allrows];bb=[r['baseline_binary_score'] for r in allrows];methods=['temporal_swin','temporal_clip_fusion','baseline_p2_fixed','baseline_p2_topquarter'];pooled={m:multiclass(yv,[r['scores'][m] for r in allrows]) for m in methods};means={m:float(np.mean([f['heldout_multiclass'][m]['macro_f1'] for f in folds])) for m in methods};bnew={f'{t:.2f}':binary(yb,bp,t) for t in (.3,.5)};bold={f'{t:.2f}':binary(yb,bb,t) for t in (.3,.5)}
 summary={'build':BUILD,'classes':classes,'n_videos':532,'n_clips':total,'folds':folds,'pooled_multiclass':pooled,'fold_mean_macro_f1':means,'mean_train_grid_macro_f1':float(np.mean([f['train_grid']['macro_f1'] for f in folds])),'pooled_binary':bnew,'baseline_p2_binary':bold,'seconds':time.time()-start,'limitations':protocol['limitations'],'comparison_note':'Temporal uses UCF grid16; baseline and CLIP use P2 sampling: comparisons change backbone/head AND temporal sampling. Thresholds post-hoc, no calibration or routing.'};save(OUT/'summary.json',summary);files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()};save(OUT/'complete.json',{'build':BUILD,'source_sha256':ssha,'protocol_sha256':psha,'files':files,'complete':True,'test_opened':0,'sht_test_opened':0,'mirror_used':0})
 for m in methods:print(f"  {m}: pooled F1={pooled[m]['macro_f1']:.6f} | fold mean={means[m]:.6f}")
 for t in ('0.30','0.50'):
  n=bnew[t];o=bold[t];print(f"  B {t}: normal recall {o['normal_recall']:.6f} -> {n['normal_recall']:.6f} | abnormal misses {o['abnormal_miss_count']}/{o['n_abnormal']} -> {n['abnormal_miss_count']}/{n['n_abnormal']} | new AUC={n['roc_auc']:.6f}")
 print(f"  train-grid F1={summary['mean_train_grid_macro_f1']:.6f} (in-sample)");print(f'VERDICT: {BUILD} COMPLETE | exploratory | test_opened=0 | sht_test_opened=0 | mirror_used=0 | output={OUT}',flush=True)
main()