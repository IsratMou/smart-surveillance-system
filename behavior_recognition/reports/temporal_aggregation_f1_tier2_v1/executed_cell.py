# Tier-2 training; run this cell only once, after Cell 4 and 5 PASS.
import os
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')
from common import *
from pathlib import Path
import csv, hashlib, json, platform, random, shutil, subprocess, sys, time
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
from sklearn.model_selection import StratifiedKFold
import sklearn

BUILD = 'TA-F1-06'
class TA05MIL(nn.Module):
    def __init__(self, arm, temporal):
        super().__init__()
        assert arm in ('A', 'B')
        d = 768 + (2 if arm == 'B' else 0) + int(temporal)
        self.temporal = temporal
        self.proj = nn.Sequential(nn.LayerNorm(d), nn.Dropout(0.5), nn.Linear(d,128), nn.GELU(), nn.Dropout(0.5))
        if temporal:
            self.depth = nn.Conv1d(128,128,3,padding=1,groups=128,bias=True)
            self.point = nn.Conv1d(128,128,1,bias=True)
        self.av = nn.Linear(128,64)
        self.au = nn.Linear(128,64)
        self.att = nn.Linear(64,1)
        self.delta = nn.Linear(128,14)
        nn.init.zeros_(self.att.weight); nn.init.zeros_(self.att.bias)
        nn.init.zeros_(self.delta.weight); nn.init.zeros_(self.delta.bias)

    def forward(self, feats, za, mask, zb=None):
        if feats.ndim != 3 or za.shape != (*feats.shape[:2],14) or mask.shape != feats.shape[:2]:
            raise ValueError('invalid input shape')
        if not mask.any(dim=1).all(): raise ValueError('empty bag')
        # All valid clips must be a contiguous prefix, as produced by the collator.
        if (mask[:,1:] & ~mask[:,:-1]).any(): raise ValueError('non-prefix mask')
        parts = [feats]
        if zb is not None:
            parts.extend([zb.unsqueeze(-1),torch.sigmoid(zb).unsqueeze(-1)])
        if self.temporal:
            lengths = mask.sum(1)
            pos = torch.arange(mask.shape[1],device=mask.device,dtype=feats.dtype)[None,:]
            pos = pos / (lengths-1).clamp(min=1).to(feats.dtype)[:,None]
            parts.append(pos.unsqueeze(-1))
        x = torch.cat(parts,dim=-1)
        h = self.proj(x)
        m = mask.unsqueeze(-1).to(h.dtype)
        h = h*m
        if self.temporal:
            t = self.depth(h.transpose(1,2))
            t = self.point(F.gelu(t)).transpose(1,2)
            h = (h+t)*m
        a = self.att(torch.tanh(self.av(h))*torch.sigmoid(self.au(h))).squeeze(-1)
        a = a.masked_fill(~mask, float('-inf'))
        alpha = torch.softmax(a,dim=1)
        out = (alpha.unsqueeze(-1)*(za+self.delta(h))).sum(dim=1)
        return out,alpha

ROOT = Path(MODULE_DIR).resolve()
DATA = ROOT/'data'/'ucf_crime'
FEAT = DATA/'features_ta_v1'
OUT = ROOT/'reports'/'temporal_aggregation_f1_tier2_v1'
CLASSES = sorted(['Abuse','Arrest','Arson','Assault','Burglary','Explosion','Fighting','Normal_Videos_event','RoadAccidents','Robbery','Shooting','Shoplifting','Stealing','Vandalism'])
PINS = {
 DATA/'manifests'/'temporal_aggregation_protocol_v1_frozen.json':(6808,'614fa3e26fd847b0cfeb74b9e447bf8ea41347b1311e3d0c236c30e1f7946924'),
 ROOT/'reports'/'temporal_aggregation_protocol_v1_freeze_record.md':(955,'b86c0a63a3ba8e125b1f3f82511737cfa9a806f8eb7db25a3f91a468f29c63d4'),
 FEAT/'fold1_train_grid16_clips.csv':(528934,'49936ca5c21084830b971424c9e4759786f07f06a3c5c90db05053e35f652b4b'),
 FEAT/'fold1_val_eval_p2_clips.csv':(36721,'39bd87c79a6018ee8b52edc4d8f2928f63558faa0e894b7eebb75f49383cb830'),
 FEAT/'fold1_arm_a_features.npz':(19776042,'c1af7d9957e7e74a558590a047313471f074fc428d02492abcbc9167902c8108'),
 FEAT/'fold1_arm_b_features.npz':(19805378,'943f40a7d4059ffaefc335e818d57566254011898bb0c8d88b30f584e325f89d'),
 FEAT/'state.json':(1605,'89e4e790274b32ac4683cf2e5f113bdcf84c4f40f3f635e51b0b42b6ad8fbe5a'),
 ROOT/'reports'/'temporal_aggregation_f1_tier1_v1.json':(635115,'d0339ab707b36f7fcd678bedadfe2c46a05112f76f228c6e2529ea9ff0d31664'),
}

def require(ok, msg):
 if not ok: raise RuntimeError(msg)
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 return h.hexdigest()
def atomic_bytes(p,content):
 require(not p.exists(),f'Already exists: {p}')
 tmp=p.with_name(p.name+'.tmp'); require(not tmp.exists(),f'Temporary path already exists: {tmp}')
 with tmp.open('xb') as f: f.write(content); f.flush(); os.fsync(f.fileno())
 os.replace(tmp,p)
 require(p.read_bytes()==content, f'Readback mismatch {p}')
def save_json(p,obj):
 atomic_bytes(p,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('utf-8'))
def seeds():
 random.seed(42); np.random.seed(42); torch.manual_seed(42); torch.cuda.manual_seed_all(42)

def bags_from_csv(path,nrows,nvideos,maxclips):
 with path.open('r',encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
 require(len(rows)==nrows,'Wrong row count')
 bags={}
 for i,r in enumerate(rows):
  require(int(r['row_idx'])==i,'row index mismatch')
  c=int(r['class_idx']); require(0<=c<14 and r['class']==CLASSES[c],'class mismatch')
  bags.setdefault(r['video'],[]).append(i)
 require(len(bags)==nvideos,'Wrong video count')
 out=[]
 for name,inds in sorted(bags.items()):
  starts=[int(rows[i]['start_frame']) for i in inds]
  require(1<=len(inds)<=maxclips and all(a<b for a,b in zip(starts,starts[1:])),f'Invalid bag {name}')
  require(len({rows[i]['class_idx'] for i in inds})==1,'Inconsistent bag label')
  out.append({'video':name,'y':int(rows[inds[0]]['class_idx']),'indices':inds})
 return out

def make_batch(bags, inds, feat, za, zb, device):
 chosen=[bags[int(i)] for i in inds]; n=len(chosen); m=max(len(v['indices']) for v in chosen)
 x=np.zeros((n,m,768),np.float32); z=np.zeros((n,m,14),np.float32); b=np.zeros((n,m),np.float32); mask=np.zeros((n,m),bool)
 for j,bag in enumerate(chosen):
  ii=bag['indices']; l=len(ii); x[j,:l]=feat[ii]; z[j,:l]=za[ii]; mask[j,:l]=True
  if zb is not None: b[j,:l]=zb[ii]
 return (torch.from_numpy(x).to(device),torch.from_numpy(z).to(device),torch.from_numpy(mask).to(device),torch.from_numpy(b).to(device) if zb is not None else None,torch.tensor([v['y'] for v in chosen],dtype=torch.long,device=device))

def train_one_epoch(model,opt,bags,ids,feat,za,zb,device,generator):
 model.train(); order=np.asarray(ids)[torch.randperm(len(ids),generator=generator).numpy()]
 for start in range(0,len(order),16):
  x,z,m,b,y=make_batch(bags,order[start:start+16],feat,za,zb,device)
  opt.zero_grad(set_to_none=True); out,_=model(x,z,m,b); loss=F.cross_entropy(out,y,label_smoothing=0.05)
  require(bool(torch.isfinite(loss).item()),'Nonfinite loss'); loss.backward()
  require(all(p.grad is None or bool(torch.isfinite(p.grad).all().item()) for p in model.parameters()),'Nonfinite gradient')
  opt.step()

def evaluate(model,bags,ids,feat,za,zb,device):
 model.eval(); truth=[]; pred=[]; probs=[]
 with torch.no_grad():
  for start in range(0,len(ids),16):
   x,z,m,b,y=make_batch(bags,ids[start:start+16],feat,za,zb,device)
   out,_=model(x,z,m,b); require(bool(torch.isfinite(out).all().item()),'Nonfinite evaluation logits')
   pr=torch.softmax(out,dim=1).cpu().numpy(); probs.extend(pr.tolist()); pred.extend(np.argmax(pr,axis=1).tolist()); truth.extend(y.cpu().tolist())
 cm=np.zeros((14,14),dtype=np.int64); np.add.at(cm,(truth,pred),1)
 den=cm.sum(0)+cm.sum(1); per=np.divide(2*np.diag(cm),den,out=np.zeros(14,dtype=float),where=den!=0)
 return {'macro_f1':float(per.mean()),'per_class_f1':per.tolist(),'confusion_matrix':cm.tolist(),'predictions':[{'video':bags[int(k)]['video'],'true':int(t),'pred':int(p),'probabilities':q} for k,t,p,q in zip(ids,truth,pred,probs)]}

def make_model(arm, temporal, device):
 seeds(); model=TA05MIL(arm,temporal).to(device)
 opt=torch.optim.AdamW(model.parameters(),lr=5e-4,weight_decay=1e-2)
 gen=torch.Generator(device='cpu'); gen.manual_seed(42)
 return model,opt,gen

def gpu_guard():
 require(torch.cuda.is_available(),'CUDA unavailable')
 nv=shutil.which('nvidia-smi'); require(nv is not None,'nvidia-smi unavailable')
 p=subprocess.run([nv,'--query-compute-apps=pid,process_name,used_memory','--format=csv,noheader'],capture_output=True,text=True)
 require(p.returncode==0,'GPU process query failed')
 for line in p.stdout.splitlines():
  parts=[v.strip() for v in line.split(',')]
  if len(parts)>=2 and parts[0].isdigit() and int(parts[0])!=os.getpid():
   used=int(parts[2].split()[0]) if len(parts)>2 and parts[2].split() and parts[2].split()[0].isdigit() else 0
   require(not any(s in parts[1].lower() for s in ('python','conda','pytorch')) and used<1024,f'Other GPU process: {line}')
 free,total=torch.cuda.mem_get_info(0); require(free>=8*1024**3,'Insufficient free GPU memory')
 print(f'GPU: {torch.cuda.get_device_name(0)}, free={free/1024**3:.2f}/{total/1024**3:.2f} GiB')

def main():
 print(f'CELL BUILD: {BUILD} | Tier-2 Fold-1 only')
 require(not OUT.exists(),f'Output exists; refuse rerun: {OUT}')
 require(OUT.parent.is_dir(),'reports directory missing')
 for p,(size,h) in PINS.items(): require(p.is_file() and p.stat().st_size==size and digest(p)==h,f'Pin mismatch: {p}')
 require(os.environ.get('CUBLAS_WORKSPACE_CONFIG') in (':4096:8',':16:8'),'CUBLAS_WORKSPACE_CONFIG invalid')
 gpu_guard(); torch.use_deterministic_algorithms(True); torch.backends.cudnn.benchmark=False
 train=bags_from_csv(FEAT/'fold1_train_grid16_clips.csv',5893,476,16)
 y=np.asarray([b['y'] for b in train]); require(np.array_equal(np.bincount(y,minlength=14),np.full(14,34)),'Train class counts invalid')
 splits=list(StratifiedKFold(n_splits=5,shuffle=True,random_state=42).split(np.zeros(len(y)),y))
 seen=np.zeros(len(y),int)
 for tr,ho in splits:
  require(len(set(tr)&set(ho))==0 and len(tr)+len(ho)==len(y),'CV split invalid'); seen[ho]+=1
 require(np.all(seen==1),'CV heldout coverage invalid')
 # Freeze the exact executed cell and implementation record before training.
 ip=get_ipython(); source=ip.history_manager.input_hist_raw[-1]
 require("BUILD = 'TA-F1-06'" in source,'Cannot capture executing notebook source')
 record=IMPLEMENTATION_RECORD.encode('utf-8')
 require(hashlib.sha256(record).hexdigest()=='e60eb9beb05b45e82d9a18df1760dee40ae25fa88f13d35ce734d99c518ffbf6','Embedded record mismatch')
 OUT.mkdir()
 atomic_bytes(OUT/'implementation_record.md',record)
 atomic_bytes(OUT/'executed_cell.py',source.encode('utf-8'))
 save_json(OUT/'environment.json',{'build':BUILD,'python':platform.python_version(),'numpy':np.__version__,'torch':torch.__version__,'sklearn':sklearn.__version__,'cuda':torch.version.cuda,'device':torch.cuda.get_device_name(0),'record_sha256':hashlib.sha256(record).hexdigest(),'source_sha256':hashlib.sha256(source.encode('utf-8')).hexdigest(),'cublas_workspace_config':os.environ['CUBLAS_WORKSPACE_CONFIG'],'deterministic_algorithms':True})
 save_json(OUT/'inner_splits.json',[{'fold':i+1,'train':[train[int(x)]['video'] for x in tr],'heldout':[train[int(x)]['video'] for x in ho]} for i,(tr,ho) in enumerate(splits)])
 print('PASS pins and CV splits; implementation and executed source recorded before training')
 device=torch.device('cuda:0'); all_summary=[]
 for arm,temporal in [('A',False),('A',True),('B',False),('B',True)]:
  name=f"arm_{arm.lower()}_t2_0{2 if temporal else 1}"; cd=OUT/name; cd.mkdir()
  with np.load(FEAT/f'fold1_arm_{arm.lower()}_features.npz',allow_pickle=False) as d:
   feat=np.asarray(d['train_feats'],dtype=np.float32); za=np.asarray(d['train_logits_a'],dtype=np.float32); zb=np.asarray(d['train_logits_b'],dtype=np.float32) if arm=='B' else None
  require(feat.shape==(5893,768) and za.shape==(5893,14) and np.isfinite(feat).all() and np.isfinite(za).all(),'Invalid train arrays')
  if arm=='B': require(zb.shape==(5893,) and np.isfinite(zb).all(),'Invalid B logits')
  cv=[]; print(f'\n{name}: inner CV (5 x 40 epochs)',flush=True)
  for fold,(tr,ho) in enumerate(splits,1):
   model,opt,gen=make_model(arm,temporal,device); epochs=[]
   for ep in range(1,41):
    train_one_epoch(model,opt,train,tr,feat,za,zb,device,gen)
    metric=evaluate(model,train,ho,feat,za,zb,device); metric.pop('predictions'); epochs.append(metric)
   cv.append(epochs); print(f'  fold {fold}/5 complete',flush=True)
   del model,opt; torch.cuda.empty_cache()
  means=[float(np.mean([cv[f][e]['macro_f1'] for f in range(5)])) for e in range(40)]
  estar=int(np.argmax(means))+1
  save_json(cd/'inner_cv.json',{'fold_epochs':cv,'mean_macro_f1_by_epoch':means,'selected_epoch':estar,'rule':'highest unweighted mean 14-class macro-F1, earliest exact tie'})
  print(f'  Selected E*={estar}, inner mean F1={means[estar-1]:.6f}',flush=True)
  model,opt,gen=make_model(arm,temporal,device)
  for ep in range(estar): train_one_epoch(model,opt,train,np.arange(len(train)),feat,za,zb,device,gen)
  # Load validation only after E* and the full-training refit are complete.
  val=bags_from_csv(FEAT/'fold1_val_eval_p2_clips.csv',415,56,8)
  with np.load(FEAT/f'fold1_arm_{arm.lower()}_features.npz',allow_pickle=False) as d:
   vf=np.asarray(d['val_feats'],dtype=np.float32); vz=np.asarray(d['val_logits_a'],dtype=np.float32); vb=np.asarray(d['val_logits_b'],dtype=np.float32) if arm=='B' else None
  require(vf.shape==(415,768) and vz.shape==(415,14) and np.isfinite(vf).all() and np.isfinite(vz).all(),'Invalid val arrays')
  if arm=='B': require(vb.shape==(415,) and np.isfinite(vb).all(),'Invalid val B logits')
  result=evaluate(model,val,np.arange(len(val)),vf,vz,vb,device)
  tmp=cd/'model.pt.tmp'; require(not tmp.exists() and not (cd/'model.pt').exists(),'Model file exists')
  with tmp.open('xb') as f:
   torch.save({'state_dict':{k:v.detach().cpu() for k,v in model.state_dict().items()},'arm':arm,'temporal':temporal,'selected_epoch':estar},f); f.flush(); os.fsync(f.fileno())
  os.replace(tmp,cd/'model.pt')
  check=torch.load(cd/'model.pt',map_location='cpu',weights_only=True)
  require(check['selected_epoch']==estar and set(check['state_dict'])==set(model.state_dict()),'Model readback failed')
  require(all(torch.equal(check['state_dict'][k],v.detach().cpu()) for k,v in model.state_dict().items()),'Model tensor readback mismatch')
  save_json(cd/'validation.json',result)
  files={p.name:{'bytes':p.stat().st_size,'sha256':digest(p)} for p in (cd/'inner_cv.json',cd/'model.pt',cd/'validation.json')}
  save_json(cd/'complete.json',{'arm':arm,'temporal':temporal,'selected_epoch':estar,'validation_macro_f1':result['macro_f1'],'files':files})
  all_summary.append({'candidate':name,'selected_epoch':estar,'validation_macro_f1':result['macro_f1'],'complete_sha256':digest(cd/'complete.json')})
  print(f"  validation macro-F1={result['macro_f1']:.6f}; complete",flush=True)
  del model,opt,feat,za,zb,vf,vz,vb; torch.cuda.empty_cache()
 save_json(OUT/'summary.json',{'build':BUILD,'results':all_summary,'test_opened':0,'folds_2_4_opened':0,'claim_limit':'Fold-1 validation screening only'})
 print(f'VERDICT: {BUILD} COMPLETE | {OUT} | test_opened=0')
 print(f"summary.json: { (OUT/'summary.json').stat().st_size } B | sha256 {digest(OUT/'summary.json')}")
 print('Promotion decision awaits independent audit.')

IMPLEMENTATION_RECORD = '# CAMP-TA-v1 — Tier-2 implementation record v1\n\n**Status:** User-authorized implementation decisions; established after Tier-1 Fold-1 validation results were visible, before any Tier-2 training. This is an implementation addendum, NOT part of the original predeclared protocol. Do not edit or replace the original frozen JSON (`6,808 B`, SHA-256 `614fa3e26fd847b0cfeb74b9e447bf8ea41347b1311e3d0c236c30e1f7946924`). All subsequent artifacts should pin this record and disclose its timing. These decisions do not use Folds 2–4 or sealed test results.\n\n## Inputs and scope\n\nPin and verify all seven Cell-2 artifacts and the Cell-3 Tier-1 result (`635,115 B`, SHA-256 `d0339ab707b36f7fcd678bedadfe2c46a05112f76f228c6e2529ea9ff0d31664`). Train only on 476 official Fold-1 training videos (5,893 grid16 clips). Evaluate only on the 56 Fold-1 eval_P2 validation videos (415 clips), once per completed model. No test, Folds 2–4, external data, video decoding, or backbone training. Cache features and logits are frozen. Train four separate candidates, in order A/T2_01, A/T2_02, B/T2_01, B/T2_02; never more than one GPU job.\n\n## Inner CV and E*\n\nUse `sklearn.model_selection.StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` on deterministically video-sorted training bags. Store exact train and held-out video identifiers per fold. Verify complete, disjoint, stratified partitions, with each video held out exactly once. For each candidate and each inner fold, fit on its four training partitions for the full 40 epochs and evaluate its held-out partition at each epoch, with dropout disabled. Compute macro-F1 separately in each fold over the fixed 14-class order with zero for an undefined class F1, then use the unweighted arithmetic mean of the five fold macro-F1s. E* is the earliest epoch having the numerically maximal mean. Record all fold-epoch predictions or confusion matrices and scores and E*. The 56 Fold-1 validation bags must not be loaded for epoch selection, training or early stopping. Reinitialize a model and optimizer, train once on all 476 training bags for exactly E* epochs, then evaluate that candidate once on the Fold-1 validation bags. No validation-based retraining, epoch adjustments or changes to this record.\n\n## Model details\n\nFor each arm use frozen clip Head-A logits as the residual baseline; Arm B input is the 768 embedding values concatenated with its Head-B logit and sigmoid probability. Float32 throughout; no automatic mixed precision. Inputs are padded with zeros to the longest bag in the batch and accompanied by a boolean validity mask. Use the original ordered clip sequence; ensure padded clips have exactly zero attention.\n\nT2_01: `LayerNorm(D) -> Dropout(0.5) -> Linear(D,128) -> GELU -> Dropout(0.5)`. Gated attention is `Linear(128,64)` followed by tanh, multiplied elementwise by a separate `Linear(128,64)` followed by sigmoid; `Linear(64,1)` maps to attention logits, initialized with zero weights and bias. Mask invalid logits before a softmax across clips. The residual `Linear(128,14)` has zero weights and bias at initialization. Bag logits are the attention-weighted sum of frozen Head-A logits plus residual clip logits. Use standard PyTorch initializers for all other layers.\n\nT2_02: the same architecture except append one relative-position scalar to each clip input before LayerNorm; position is the ordinal in its ordered bag divided by `M-1` for `M>1`, or zero for `M=1`. Thus its input dimension is 769 for A and 771 for B. Following the feature projection, mask invalid positions to zero, apply a depthwise `Conv1d(128,128,kernel_size=3,padding=1,groups=128,bias=True)`, GELU, and pointwise `Conv1d(128,128,kernel_size=1,bias=True)`; add the block output residually to the projected features, then reapply the mask before attention and residual projection. Standard PyTorch initializers are used. This specifies a single temporal residual block; masking immediately before convolution and immediately after the residual addition ensures padding contributes no input signal and cannot be attended to. Valid edge positions use zero padding.\n\n## Optimization and reproducibility\n\nUse the original frozen optimizer settings: AdamW learning rate 5e-4, weight decay 1e-2; cross-entropy with label smoothing 0.05; bag batch size 16; maximum 40 CV epochs; dropout 0.5. No learning-rate scheduler, clipping, class weighting, augmentation, or checkpoint-based early stopping. Use all training bags including the final partial batch. Use `seed=42` at the start of each independent inner-fold fit and each full-data refit; initialize model after setting the seed and use a seeded data-loader generator for shuffling. Seed Python, NumPy and PyTorch, including CUDA, and request deterministic algorithms; record platform/library/GPU versions and surface deterministic-operation errors instead of silently falling back. The sklearn split seed is separately fixed at 42. Set eval mode for scoring, use argmax with the lowest class index on exact ties, and apply softmax only when probabilities are stored.\n\n## Artifacts, safety, and audit\n\nBefore training, persist this record, the implementation source and SHA-256, environment metadata, split assignments, and planned output paths. Each of four candidates has its own output directory; fail closed on any pre-existing result rather than overwrite or resume silently. Write outputs via closed temporary files and atomic replace; mark a candidate complete only after all artifacts and hashes pass read-back. A crash or partial directory requires manual review, not automatic deletion, overwriting or rerunning. Record epoch-wise inner CV confusion matrices and scores, selected E*, model state_dict and metadata, final validation predictions and probabilities, per-class metrics, and SHA-256 pins. No checkpoint selection uses validation. Independent audit should verify pins, partitions, metric arithmetic, E* selection, architecture/masks and results without retraining or re-evaluating completed model checkpoints.\n\n## Promotion-rule discrepancy\n\nFrozen JSON: matched baseline delta >= +0.015 OR joint Arm-B versus Arm-A >= +0.050 AND versus Arm-B >= 0.000. Earlier draft: the joint Arm-B condition versus Arm-B was >= +0.010. Report outcomes under both formulations without silently changing the frozen JSON; the frozen JSON is the original frozen rule, with discrepancy prominently disclosed and subject to supervisor review. Apply full-precision metrics, not rounded display values. Candidate tie-breaking and confirmation logistics must be resolved transparently before choosing a recipe; no result-based protocol amendment represented as predeclared. At most one winner can be considered for Folds 2–4. Fold-1 validation results are exploratory, not test performance or proof of generalisation.\n'

main()