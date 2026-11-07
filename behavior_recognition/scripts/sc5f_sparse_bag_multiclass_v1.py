# Cell 50: exploratory weakly supervised top-quarter bag 14-class head.
# Five folds serial in ONE GPU job; frozen same-fold Swin + unchanged Head B.
# Head A uses UCF fold-train videos only; binary head not retrained. No test.
# Exclusive protocol/source/run. On interruption/error do NOT rerun: inspect.
from common import *
from pathlib import Path
from collections import defaultdict
import csv, gc, hashlib, json, math, os, platform, subprocess, sys, time, types
import numpy as np
import sklearn, torch, torchvision
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import f1_score, accuracy_score, confusion_matrix

BUILD='SC5F-50-SPARSE-BAG-MULTICLASS-v1'
ROOT=Path(MODULE_DIR).resolve();U=ROOT/'data'/'ucf_crime';GRID=U/'clips_grid16_v1';P2=U/'clips_P2_v1';FEATURES=ROOT/'runs'/'sc5f_sht_ucf_frozen_headb_v1';OLD=ROOT/'runs'/'sc5f_normalbal_v1_oof_eval'
A30=ROOT/'reports'/'sc5f_normalbal_binary_sparse_eval_audit.json';A32=ROOT/'reports'/'sc5f_sht_ucf_frozen_headb_v1_audit.json';A49=ROOT/'reports'/'sc5f_multiclass_regularized_head_v1_audit.json';BASE=U/'manifests'/'swin_clip_exploratory_5fold_v1_frozen.json';TRAINPROTO=U/'manifests'/'swin_clip_normalbal_exploratory_v1.json';ENV=ROOT/'reports'/'swin_clip_exploratory_5fold_v1_training_environment.json';ENGINE=ROOT/'scripts'/'sc5f_normalbal_train_engine_v1.py';P1=U/'features_ta_v1'/'fold1_train_grid16_clips.csv';P2I=U/'features_ta_v1'/'fold1_val_eval_p2_clips.csv';GM=GRID/'clips_grid16_v1_manifest.csv';EM=P2/'clips_P2_v1_manifest.csv'
SOURCE=ROOT/'scripts'/'sc5f_sparse_bag_multiclass_v1.py';PROTO=U/'manifests'/'swin_clip_sparse_bag_multiclass_v1.json';OUT=ROOT/'runs'/'sc5f_sparse_bag_multiclass_v1'
PINS={A30:'24988672c04cb03fc06295ed1de02699d0a51551221c54bfd9d73ac30551040a',A32:'aea1617dca12e95ce3ceb80a8d47d5beb4be6176ddf50e302939ec03f6cf322e',A49:'da2836b859772079d5a617de33c8e156eddd007d37d17476b54be2dd4ac43a16',BASE:'c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311',TRAINPROTO:'889d7066789fc42ed6a1dd513f173d8310a52bc853d28b1f90407afeafa7fa14',ENV:'5125b8dd2319ee6875abb8994774180528cedb79d011f3c105954c03e4190299',ENGINE:'e5f2ca9adab400120587683cabae1a1e092e9d21f3c59d83793f6bdaa3fe158f',P1:'49936ca5c21084830b971424c9e4759786f07f06a3c5c90db05053e35f652b4b',P2I:'39bd87c79a6018ee8b52edc4d8f2928f63558faa0e894b7eebb75f49383cb830',GM:'788d9e1391c643c8ab150d430d3d27d566ceaf01e40a290da20407abab09c62b',EM:'4f4d402cc09ce3e78e58e840c368060e2c9021c07e6cd84be514d7e25a1bae75'}
CKPTS=['c358a449471ac7c47172ec35964cbf0bce85582a60f1a14a6dc989867ac0f127','8c99ffcf19684fdbf740e5479815f6b03cf28ac1ef36a86b462bfc331b79465e','c004f2277d1862e0c0e8067afd92d0d46615b64fa50de2503e1f22dfa9d8321a','2ae0bd3d9b47886f26b856774fcb150e58ebd48baf61b1d0d80a0db98d394a6a','8a58d5830df8e77c3f0715ce5ea3edf7c107eac239567db39725cc7bdb8ca05b']
METHODS=['bag_head','bag_clip_fusion','baseline_swin_logit_mean','baseline_fusion_50_50','baseline_fusion_top_quarter'];EPOCHS=20;BATCH=16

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
 require(path.read_bytes()==raw,'write readback mismatch')
def labels_csv(p,n,classes):
 out={};count=0
 with p.open('r',encoding='utf-8',newline='') as f:
  for count,r in enumerate(csv.DictReader(f),1):
   idx=int(r['class_idx']);v=r['video'];require(int(r['row_idx'])==count-1 and 0<=idx<14 and r['class']==classes[idx] and (v not in out or out[v]==idx),'label CSV mismatch');out[v]=idx
 require(count==n,'label row count mismatch');return out
def stats(y,p):
 y=np.asarray(y,int);p=np.asarray(p,float);require(p.shape==(len(y),14) and np.isfinite(p).all() and (p>=0).all() and np.allclose(p.sum(axis=1),1,atol=1e-6,rtol=0),'invalid score arrays');pred=np.argmax(p,axis=1);return {'n_videos':len(y),'macro_f1':float(f1_score(y,pred,labels=list(range(14)),average='macro',zero_division=0)),'accuracy':float(accuracy_score(y,pred)),'per_class_f1':[float(x) for x in f1_score(y,pred,labels=list(range(14)),average=None,zero_division=0)],'confusion_true_rows_pred_cols':confusion_matrix(y,pred,labels=list(range(14))).tolist()}
def pool_numpy(z):
 z=np.asarray(z,dtype=np.float64);require(z.ndim==2 and z.shape[1]==14 and len(z)>0 and np.isfinite(z).all(),'invalid bag logits');k=max(1,math.ceil(len(z)/4));v=np.sort(z,axis=0)[-k:].mean(axis=0);v=np.exp(v-v.max());return v/v.sum()
def check_shards(root,bags,nsh,nclip):
 st=json.loads((root/'state.json').read_text(encoding='utf-8'));require(st.get('complete') is True and st.get('n_shards')==nsh and st.get('n_clips')==nclip,'cache state mismatch');meta={x['file']:int(x['bytes']) for x in st['shards']};require(len(meta)==nsh,'duplicate shard records')
 for name in {r['shard'] for bag in bags.values() for r in bag}:require(Path(name).name==name and name in meta and (root/name).is_file() and (root/name).stat().st_size==meta[name],f'shard metadata mismatch {name}')
def main():
 print(f'CELL BUILD: {BUILD} | same-fold frozen Swin, top-quarter video bag Head A, 5 serial folds',flush=True)
 require(not SOURCE.exists() and not PROTO.exists() and not OUT.exists(),'source/protocol/output exists; inspect and do not rerun')
 for p,h in PINS.items():require(p.is_file() and sha(p)==h,f'input pin mismatch: {p}')
 a30=json.loads(A30.read_text(encoding='utf-8'));a32=json.loads(A32.read_text(encoding='utf-8'));a49=json.loads(A49.read_text(encoding='utf-8'));require(all(a['verdict']=='PASS' and a['test_opened']==0 for a in (a30,a32,a49)),'prior audit scope mismatch');require(sha(FEATURES/'complete.json')==a32['completion_sha256'],'feature completion mismatch')
 env=json.loads(ENV.read_text(encoding='utf-8'));actual={'python':sys.version,'python_executable':sys.executable,'platform':platform.platform(),'torch':torch.__version__,'torchvision':torchvision.__version__,'numpy':np.__version__,'scikit_learn':sklearn.__version__,'torch_cuda':torch.version.cuda,'cudnn_version':torch.backends.cudnn.version()}
 for k,v in actual.items():require(env[k]==v,f'environment drift: {k}')
 nv=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total','--format=csv,noheader'],capture_output=True,text=True);require(nv.returncode==0 and nv.stdout.strip()==env['gpu_nvidia_smi'],'GPU or driver drift')
 e=types.ModuleType('normalbal_engine');exec(compile(ENGINE.read_bytes(),str(ENGINE),'exec'),e.__dict__)
 classes=json.loads(BASE.read_text(encoding='utf-8'))['classes'];a=labels_csv(P1,5893,classes);b=labels_csv(P2I,415,classes);require(not(set(a)&set(b)),'old label overlap');labels={**a,**b};require(len(labels)==532 and np.array_equal(np.bincount(list(labels.values()),minlength=14),np.full(14,38)),'development corpus mismatch')
 splits=[]
 for fold in range(1,6):
  feat=FEATURES/f'fold{fold}_video_features.npz';info=a32['artifact_files'][feat.name];require(feat.is_file() and feat.stat().st_size==info['bytes'] and sha(feat)==info['sha256'],'fold feature membership artifact mismatch')
  with np.load(feat,allow_pickle=False) as d:domains=d['train_domains'];vids=d['train_videos'].tolist();held=d['heldout_videos'].tolist()
  train=[vids[i] for i in np.flatnonzero(domains=='ucf')];require(len(train) in (425,426) and len(held) in (106,107) and len(set(train))==len(train) and set(train).isdisjoint(held) and set(train)|set(held)==set(labels),'fold membership mismatch');splits.append((train,held))
  cp=ROOT/'runs'/f'sc5f_normalbal_v1_fold{fold}_swin_b'/'epoch5.pt';require(cp.is_file() and sha(cp)==CKPTS[fold-1],'fold checkpoint mismatch')
  p=OLD/f'fold{fold}_predictions.json';info=a30['evaluation_files'][p.name];require(p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256'],'old evaluation pin mismatch')
 require(sorted(v for tr,va in splits for v in va)==sorted(labels),'OOF coverage mismatch')
 trainbags=defaultdict(list);evalbags=defaultdict(list)
 for path,target in ((GM,trainbags),(EM,evalbags)):
  with path.open('r',encoding='utf-8',newline='') as f:
   for r in csv.DictReader(f):
    v=r['video']
    if r['role_f1'] not in ('train','val') or v not in labels:continue
    require(r['class']==classes[labels[v]],'manifest label mismatch');target[v].append({'clip_idx':int(r['clip_idx']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['sha256'].lower()})
 require(set(trainbags)==set(labels) and set(evalbags)==set(labels) and sum(map(len,evalbags.values()))==3895,'clip coverage mismatch')
 for bags,cap in ((trainbags,16),(evalbags,8)):
  for v in bags:bags[v].sort(key=lambda r:r['clip_idx']);require(1<=len(bags[v])<=cap and len({r['clip_idx'] for r in bags[v]})==len(bags[v]),'bad clip pool')
 check_shards(GRID,trainbags,35,8783);check_shards(P2,evalbags,21,5146)
 total=8*sum(len(tr) for tr,va in splits)+3895;require(total==20919,'unexpected total clip count')
 # Synthetic bag objective: gradients flow, top-k and numpy inference agree.
 torch.manual_seed(7);sx=torch.randn(3,8,20);sy=torch.tensor([0,1,2]);head=torch.nn.Linear(20,14);logits=head(sx);pooled=logits.topk(2,dim=1).values.mean(dim=1);loss=torch.nn.functional.cross_entropy(pooled,sy,label_smoothing=.1);loss.backward();require(torch.isfinite(loss).item() and torch.isfinite(head.weight.grad).all().item(),'synthetic MIL gradient failed');require(np.allclose(torch.softmax(pooled[0].detach(),0).numpy(),pool_numpy(logits[0].detach().numpy()),atol=1e-7),'synthetic pooling mismatch')
 protocol={'id':'SC5F-SPARSE-BAG-MULTICLASS-v1','status':'post-hoc exploratory; same development folds already inspected','features':'same-fold normalbalanced epoch5 frozen Video Swin backbone, each UCF fold-train video 8 deterministic sampled grid16 clips, replacement only if pool<8, default_rng(42+fold); each heldout video all its P2 clips, no tests, no SHT, no mirror','head_a':'new 14-way linear head on frozen 768-d clip features, train-only scaler fit over 8 clips per training video, per-class top ceil(n/4) logits averaged then softmax; classwise sparse MIL ignores temporal order','training':'CPU AdamW lr=.0005 weight_decay=.1, dropout=.2 on standardized clip features, CE label_smoothing=.1, batch 16 videos, 20 fixed epochs, manual seed 42000+fold, default_rng(100000+fold) shuffle each epoch. No early stopping or heldout selection. 14-way UCF labels only.','evaluation':'top-quarter per-class clip logits, probability softmax, optional fixed 50/50 fusion with previously audited CLIP probability. Report heldout pooled and fold mean macro F1 vs audited old fusion and topquarter fusion','binary':'existing Cell31/Cell36 Head B on identical backbone unchanged, no binary or routing evaluation in this experiment','limitations':'Frozen backbone already trained on training videos; overfitting remains possible. Top-k ignores time order. Thresholds/folds previously seen; no independent generalization, 2% miss guarantee, causal effect, or 50-70% F1 guarantee. No test or extra mirror data.'}
 src=get_ipython().history_manager.input_hist_raw[-1];require("BUILD='SC5F-50-SPARSE-BAG-MULTICLASS-v1'" in src,'source capture mismatch')
 with SOURCE.open('xb') as f:f.write(src.encode('utf-8'));f.flush();os.fsync(f.fileno())
 require(SOURCE.read_bytes()==src.encode('utf-8'),'source readback mismatch');save(PROTO,protocol);ss=sha(SOURCE);ps=sha(PROTO);gc.collect();torch.cuda.empty_cache();free,_=e.sc5f_gpu_guard();print(f'  PASS pinned inputs and synthetic MIL gradient | clips={total} | GPU free={free/2**30:.2f} GiB | source={ss} | protocol={ps}',flush=True)
 OUT.mkdir(parents=True,exist_ok=False);save(OUT/'config.json',{'build':BUILD,'source_sha256':ss,'protocol_sha256':ps,'audit30_sha256':PINS[A30],'audit32_sha256':PINS[A32],'audit49_sha256':PINS[A49],'classes':classes,'checkpoints':CKPTS,'expected_clips':total,'test_opened':0,'sht_test_opened':0,'mirror_used':0})
 mean=torch.tensor([.485,.456,.406]).view(1,3,1,1,1);std=torch.tensor([.229,.224,.225]).view(1,3,1,1,1);mmaps={};folds=[];allrows=[];start=time.time();torch.set_num_threads(min(4,os.cpu_count() or 1))
 def encode(model,root,records):
  out=[]
  for i in range(0,len(records),4):
   batch=records[i:i+4];arr=[]
   for r in batch:
    key=(str(root),r['shard'])
    if key not in mmaps:
     mm=np.load(root/r['shard'],mmap_mode='r',allow_pickle=False);require(mm.ndim==5 and tuple(mm.shape[1:])==(16,224,224,3) and mm.dtype==np.uint8,'bad shard geometry');mmaps[key]=mm
    mm=mmaps[key];require(0<=r['slot']<len(mm),'bad slot');v=np.asarray(mm[r['slot']]);require(hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()==r['sha256'],'clip checksum mismatch');arr.append(v)
   x=torch.from_numpy(np.stack(arr)).permute(0,4,1,2,3).flip(1).contiguous().float().div_(255).sub_(mean).div_(std).to('cuda:0')
   with torch.inference_mode():
    with torch.autocast(device_type='cuda',dtype=torch.bfloat16):z=model.backbone(x)
   z=z.float().cpu().numpy();require(z.shape==(len(batch),768) and np.isfinite(z).all(),'backbone feature mismatch');out.extend(z.tolist())
  return np.asarray(out,dtype=np.float32)
 for fold,(train,held) in enumerate(splits,1):
  p=OLD/f'fold{fold}_predictions.json';old=json.loads(p.read_text(encoding='utf-8'));lookup={r['video']:r for r in old['rows']};require(old['fold']==fold and set(lookup)==set(held),'old prediction membership mismatch')
  rng=np.random.default_rng(42+fold);draw=[];drawmeta=[]
  for v in train:
   pool=trainbags[v];ix=rng.choice(len(pool),8,replace=len(pool)<8);chosen=[pool[int(i)] for i in ix];draw.extend(chosen);drawmeta.extend((v,r['clip_idx']) for r in chosen)
  ev=[r for v in held for r in evalbags[v]];require(len(draw)==8*len(train),'train draw mismatch');cp=ROOT/'runs'/f'sc5f_normalbal_v1_fold{fold}_swin_b'/'epoch5.pt';payload=torch.load(cp,map_location='cpu',weights_only=True);require(payload['fold']==fold and payload['epoch']==5 and payload['experiment_protocol_sha256']==PINS[TRAINPROTO],'checkpoint metadata mismatch');state=payload['model_state_dict'];backbone={k[len('backbone.'):]:v for k,v in state.items() if k.startswith('backbone.')};require(len(backbone)==183,'backbone state count mismatch');model=e.SC5FDualHead(backbone);model.load_state_dict(state,strict=True);model.to('cuda:0');model.eval();del payload,state,backbone
  train_features=encode(model,GRID,draw).reshape(len(train),8,768);eval_features=encode(model,P2,ev);require(eval_features.shape==(len(ev),768),'eval feature geometry mismatch');del model;gc.collect();torch.cuda.empty_cache()
  scaler=StandardScaler().fit(train_features.reshape(-1,768));x=scaler.transform(train_features.reshape(-1,768)).reshape(len(train),8,768).astype(np.float32);y=np.array([labels[v] for v in train],dtype=np.int64);vy=np.array([labels[v] for v in held],dtype=np.int64);require(np.min(np.bincount(y,minlength=14))>=30 and np.min(np.bincount(vy,minlength=14))>=7,'class support mismatch')
  torch.manual_seed(42000+fold);head=torch.nn.Linear(768,14);drop=torch.nn.Dropout(.2);optim=torch.optim.AdamW(head.parameters(),lr=.0005,weight_decay=.1);shuffle=np.random.default_rng(100000+fold);epoch_losses=[];xt=torch.from_numpy(x);yt=torch.from_numpy(y)
  for epoch in range(1,EPOCHS+1):
   head.train();drop.train();order=shuffle.permutation(len(train));loss_sum=0.;seen=0
   for starti in range(0,len(order),BATCH):
    ii=torch.from_numpy(order[starti:starti+BATCH]);logits=head(drop(xt[ii]));pooled=logits.topk(2,dim=1).values.mean(dim=1);loss=torch.nn.functional.cross_entropy(pooled,yt[ii],label_smoothing=.1);require(torch.isfinite(loss).item(),'nonfinite training loss');optim.zero_grad(set_to_none=True);loss.backward();optim.step();loss_sum+=float(loss.detach())*len(ii);seen+=len(ii)
   require(seen==len(train),'training epoch membership mismatch');epoch_losses.append(loss_sum/seen)
  head.eval();weight=head.weight.detach().numpy().astype(np.float64)/scaler.scale_[None,:];bias=head.bias.detach().numpy().astype(np.float64)-np.sum(head.weight.detach().numpy().astype(np.float64)*(scaler.mean_/scaler.scale_)[None,:],axis=1);require(weight.shape==(14,768) and np.isfinite(weight).all() and np.isfinite(bias).all(),'invalid folded head')
  # Audit raw-head folding at clip and bag levels.
  with torch.no_grad():probe=head(xt[:2]).numpy().astype(float)
  require(np.allclose(probe,train_features[:2].astype(float)@weight.T+bias,atol=3e-5,rtol=1e-5),'folded head mismatch')
  trainprob=np.asarray([pool_numpy(z.astype(float)@weight.T+bias) for z in train_features]);val=[];idx=0
  for v in held:
   n=len(evalbags[v]);val.append(pool_numpy(eval_features[idx:idx+n].astype(float)@weight.T+bias));idx+=n
  require(idx==len(ev),'heldout bag grouping mismatch');val=np.asarray(val);clip=np.asarray([lookup[v]['scores']['clip_only'] for v in held]);old_swin=np.asarray([lookup[v]['scores']['swin_logit_mean'] for v in held]);old_fusion=np.asarray([lookup[v]['scores']['fusion_50_50'] for v in held]);old_top=np.asarray([lookup[v]['scores']['fusion_top_quarter'] for v in held]);require(all(lookup[v]['class_idx']==labels[v] for v in held),'baseline labels mismatch');arrays={'bag_head':val,'bag_clip_fusion':(val+clip)/2,'baseline_swin_logit_mean':old_swin,'baseline_fusion_50_50':old_fusion,'baseline_fusion_top_quarter':old_top};fm={k:stats(vy,p) for k,p in arrays.items()};tm=stats(y,trainprob)
  rows=[{'fold':fold,'video':v,'class_idx':int(labels[v]),'clip_indices':[r['clip_idx'] for r in evalbags[v]],'scores':{m:arrays[m][i].tolist() for m in METHODS}} for i,v in enumerate(held)];allrows.extend(rows);folds.append({'fold':fold,'train_grid_bag':tm,'heldout':fm})
  with (OUT/f'fold{fold}_clip_features.npz').open('xb') as f:np.savez_compressed(f,train_features=train_features,train_videos=np.asarray(train),train_labels=y,eval_features=eval_features,eval_videos=np.asarray(held),eval_labels=vy,eval_lengths=np.asarray([len(evalbags[v]) for v in held],dtype=np.int64));f.flush();os.fsync(f.fileno())
  save(OUT/f'fold{fold}_head_and_predictions.json',{'fold':fold,'checkpoint_sha256':CKPTS[fold-1],'train_draw_sha256':objsha(drawmeta),'head_weights':weight.tolist(),'head_bias':bias.tolist(),'scaler_mean':scaler.mean_.tolist(),'scaler_scale':scaler.scale_.tolist(),'epoch_losses':epoch_losses,'train_probabilities':trainprob.tolist(),'heldout_rows':rows,'train_grid_bag_metrics':tm,'heldout_metrics':fm})
  print(f"  fold {fold}: train bag F1={tm['macro_f1']:.4f} | heldout bag F1={fm['bag_head']['macro_f1']:.4f} bag+CLIP={fm['bag_clip_fusion']['macro_f1']:.4f} | prior top-quarter fusion={fm['baseline_fusion_top_quarter']['macro_f1']:.4f}",flush=True)
  del train_features,eval_features,x,xt,yt,head,optim,scaler;gc.collect()
 require(len(allrows)==532 and len({r['video'] for r in allrows})==532,'pooled coverage mismatch');y=[r['class_idx'] for r in allrows];pooled={m:stats(y,[r['scores'][m] for r in allrows]) for m in METHODS};means={m:float(np.mean([f['heldout'][m]['macro_f1'] for f in folds])) for m in METHODS};trainmean=float(np.mean([f['train_grid_bag']['macro_f1'] for f in folds]));summary={'build':BUILD,'n_videos':532,'n_clips_processed':total,'classes':classes,'folds':folds,'pooled':pooled,'fold_mean_macro_f1':means,'mean_train_grid_bag_macro_f1':trainmean,'seconds':time.time()-start,'binary':'same-fold backbone and existing binary Head B unchanged; no new binary/routing evaluation','limitations':'Post-hoc exploratory folds; MIL pooling ignores temporal order, no independence/causal or 2% safety claim; train evaluation in-sample; no sealed test or mirror.'}
 save(OUT/'summary.json',summary);files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()};save(OUT/'complete.json',{'build':BUILD,'source_sha256':ss,'protocol_sha256':ps,'files':files,'complete':True,'test_opened':0,'sht_test_opened':0,'mirror_used':0})
 for name in METHODS:print(f"  {name}: pooled macro-F1={pooled[name]['macro_f1']:.6f} | fold mean={means[name]:.6f}")
 print(f'  train-grid bag fold-mean F1={trainmean:.6f} (in-sample)');print(f'VERDICT: {BUILD} COMPLETE | exploratory only | test_opened=0 | sht_test_opened=0 | mirror_used=0 | output={OUT}',flush=True)
main()