# Cell 22: frozen exploratory 5-fold evaluation, one serial GPU job.
# Real held-out development inference. No training, tuning, or sealed test.
# Writes source freeze and new outputs. On failure, DO NOT RERUN: inspect files.
from common import *
from pathlib import Path
from collections import defaultdict
import csv, gc, hashlib, json, os, platform, subprocess, sys, time, types
import numpy as np
import sklearn, torch, torchvision
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import f1_score, accuracy_score, confusion_matrix
from PIL import Image

BUILD='SC5F-22-EVAL-ALL-FOLDS-v1'
ROOT=Path(MODULE_DIR).resolve();UCF=ROOT/'data'/'ucf_crime'
PROTO=UCF/'manifests'/'swin_clip_exploratory_5fold_v1_frozen.json'
ENGINE=ROOT/'scripts'/'sc5f_fold_train_engine_v1.py'
ENV=ROOT/'reports'/'swin_clip_exploratory_5fold_v1_training_environment.json'
BUNDLE=ROOT/'models'/'clip_openai_vitb32_v1';P2=UCF/'clips_P2_v1'
OUT=ROOT/'runs'/'sc5f_exp_v1_oof_eval';SOURCE=ROOT/'scripts'/'sc5f_eval_all_folds_v1.py'
PINS={PROTO:(6769,'c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311'),ENGINE:(15241,'115e34b21053c33fbbed9b3e3fc30fbb8291cb9444532dc7301079594e927ef2'),ENV:(908,'5125b8dd2319ee6875abb8994774180528cedb79d011f3c105954c03e4190299'),BUNDLE/'setup_record.json':(12843,'45029611abe1a05dcff005b9d981ba1248bf5de6e9670627e15977156cfb36c0'),BUNDLE/'ViT-B-32.pt':(353976522,'40d365715913c9da98579312b702a82c18be219cc2a73407c4526f58eba950af'),P2/'clips_P2_v1_manifest.csv':(827869,'4f4d402cc09ce3e78e58e840c368060e2c9021c07e6cd84be514d7e25a1bae75'),UCF/'features_ta_v1'/'fold1_train_grid16_clips.csv':(528934,'49936ca5c21084830b971424c9e4759786f07f06a3c5c90db05053e35f652b4b'),UCF/'features_ta_v1'/'fold1_val_eval_p2_clips.csv':(36721,'39bd87c79a6018ee8b52edc4d8f2928f63558faa0e894b7eebb75f49383cb830')}
AUDITS=[(1758,'6d620004eef2188bc139731111b32e1a6ab7ef9ed70761b42dc83a71bfff2faa'),(1758,'be45bb6183747f27975bbe2ef2c635a35156858d64406019e4d99620bd573fb5'),(1755,'359b3ba3c1762610c470734304c56e650bd1ab27f38038d7ed0bb47c6e1b0858'),(1757,'62d106808a3e8405bea12ca1990a0b98b78eb4a623a1e8c5ca0bb5e11b3f601f'),(1757,'d4a9cfe74fef87d36fb6cd3142edb48ca1226b43eb0b1209d6cbe82d375015e3')]
CKPTS=['0c948c181b35a0aba2dd739cbcba11657bf47beb7fbfaa962c01561ba62cb9bf','847bb4c1af828f7a3eb23c40baf0605b734a3a1d3b182ffc2ae317bae9c7334f','6ae9c409919f3946618c9e89be1dda0dceca5eb0efc8b02a24a4a38b9cc25d42','280fdc1273df59bb57b5173e59150039fc50310df95c6914348e88f47f026d93','a8ddfaae53d54e4c7fb0cab3c891d699f4604e22096027b58e6640d690cb8205']
METHODS=['swin_uniform','swin_logit_mean','clip_only','fixed_50_50_fusion']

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
 require(path.read_bytes()==raw,'write readback failure')
def softmax(x):
 x=np.asarray(x,dtype=np.float64);z=np.exp(x-np.max(x,axis=-1,keepdims=True));return z/z.sum(axis=-1,keepdims=True)
def scores(logits,clipprobs):
 a=np.asarray(logits,dtype=np.float64);c=np.asarray(clipprobs,dtype=np.float64)
 require(a.ndim==2 and a.shape[1]==14 and c.shape==a.shape and np.isfinite(a).all() and np.isfinite(c).all(),'invalid clip scores')
 require(np.all(c>=0) and np.allclose(c.sum(axis=1),1,atol=1e-5),'invalid CLIP probability')
 u=softmax(a).mean(0);l=softmax(a.mean(0));v=c.mean(0);f=.5*l+.5*v
 return {k:x.tolist() for k,x in zip(METHODS,[u,l,v,f])}
def metrics(rows,classes):
 y=[r['label'] for r in rows];result={}
 for m in METHODS:
  yp=[int(np.argmax(r['scores'][m])) for r in rows]
  result[m]={'macro_f1':float(f1_score(y,yp,labels=list(range(14)),average='macro',zero_division=0)),'accuracy':float(accuracy_score(y,yp)),'per_class_f1':dict(zip(classes,[float(x) for x in f1_score(y,yp,labels=list(range(14)),average=None,zero_division=0)])),'confusion_matrix':confusion_matrix(y,yp,labels=list(range(14))).tolist()}
 return result

def main():
 print(f'CELL BUILD: {BUILD} | REAL development-heldout evaluation | 5 folds serial',flush=True)
 require(not OUT.exists() and not SOURCE.exists(),'evaluation output/source exists: stop, inspect, never overwrite')
 for p,(n,h) in PINS.items():require(p.is_file() and p.stat().st_size==n and sha(p)==h,f'pin mismatch: {p}')
 env=json.loads(ENV.read_text(encoding='utf-8'));actual={'python':sys.version,'python_executable':sys.executable,'platform':platform.platform(),'torch':torch.__version__,'torchvision':torchvision.__version__,'numpy':np.__version__,'scikit_learn':sklearn.__version__,'torch_cuda':torch.version.cuda,'cudnn_version':torch.backends.cudnn.version()}
 for k,v in actual.items():require(env[k]==v,f'environment drift: {k}')
 nv=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total','--format=csv,noheader'],capture_output=True,text=True);require(nv.returncode==0 and nv.stdout.strip()==env['gpu_nvidia_smi'],'GPU environment drift')
 proto=json.loads(PROTO.read_text(encoding='utf-8'));classes=proto['classes'];require(len(classes)==14 and len(set(classes))==14,'class count mismatch')
 require(proto['protocol_id']=='SWIN-CLIP-EXP5F-v1' and proto['fusion']['formula']=='0.5 * swin_logit_mean_probability + 0.5 * clip_mean_probability','protocol mismatch')
 for fold in range(1,6):
  ap=ROOT/'reports'/f'sc5f_exp_v1_fold{fold}_train_audit.json';size,h=AUDITS[fold-1];require(ap.is_file() and ap.stat().st_size==size and sha(ap)==h,f'fold {fold} audit pin mismatch')
  audit=json.loads(ap.read_text(encoding='utf-8'));cp=ROOT/'runs'/f'sc5f_exp_v1_fold{fold}_swin_b'/'epoch2.pt'
  require(audit['verdict']=='PASS' and audit['fold']==fold and audit['files']['epoch2.pt']['sha256']==CKPTS[fold-1] and cp.is_file() and sha(cp)==CKPTS[fold-1],f'fold {fold} checkpoint mismatch')
 rec=json.loads((BUNDLE/'setup_record.json').read_text(encoding='utf-8'));count=0
 for item in rec['artifacts']:
  rel=item['path']
  if not (rel.startswith('source/') or rel.startswith('deps/')):continue
  p=BUNDLE/rel;require(not p.is_symlink() and p.resolve().is_relative_to(BUNDLE.resolve()) and p.is_file() and p.stat().st_size==item['bytes'] and sha(p)==item['sha256'],f'CLIP artifact mismatch: {rel}');count+=1
 require(count>0,'CLIP artifacts missing')
 e=types.ModuleType('sc5f_training_engine');exec(compile(ENGINE.read_bytes(),str(ENGINE),'exec'),e.__dict__)
 a=e.sc5f_labels(UCF/'features_ta_v1'/'fold1_train_grid16_clips.csv',5893);b=e.sc5f_labels(UCF/'features_ta_v1'/'fold1_val_eval_p2_clips.csv',415);require(not(set(a)&set(b)),'old partition overlap');labels={**a,**b};names=sorted(labels);y=np.array([labels[v] for v in names]);require(len(names)==532 and np.array_equal(np.bincount(y,minlength=14),np.full(14,38)),'corpus mismatch')
 splits=[]
 for i,(tr,va) in enumerate(StratifiedKFold(5,shuffle=True,random_state=42).split(np.zeros(532),y)):
  train=[names[int(j)] for j in tr];held=[names[int(j)] for j in va];require(objsha({'train':train,'validation':held})==proto['splits']['partition_sha256'][i] and not(set(train)&set(held)),'split mismatch');splits.append(held)
 require(sorted(v for held in splits for v in held)==names,'OOF membership mismatch')
 bags=defaultdict(list)
 with (P2/'clips_P2_v1_manifest.csv').open('r',encoding='utf-8',newline='') as f:
  for r in csv.DictReader(f):
   v=r['video']
   if r['role_f1'] not in ('train','val') or v not in labels:continue
   require(r['class']==classes[labels[v]],'class mismatch in P2');bags[v].append({'clip_idx':int(r['clip_idx']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['sha256'].lower()})
 require(set(bags)==set(names) and sum(len(x) for x in bags.values())==3895,'P2 coverage mismatch')
 for v in bags:
  bags[v].sort(key=lambda x:x['clip_idx']);require(1<=len(bags[v])<=8 and len({r['clip_idx'] for r in bags[v]})==len(bags[v]),'bad P2 bag')
 st=json.loads((P2/'state.json').read_text(encoding='utf-8'));require(st.get('complete') is True and st.get('n_shards')==21 and st.get('n_clips')==5146,'P2 state mismatch');shards={x['file']:x['bytes'] for x in st['shards']}
 for name in {r['shard'] for bag in bags.values() for r in bag}:
  require(Path(name).name==name and name in shards and (P2/name).is_file() and (P2/name).stat().st_size==shards[name],'P2 shard metadata mismatch')
 # Test the aggregation code independently on synthetic data before real inference.
 z=np.zeros((2,14));c=np.full((2,14),1/14);sc=scores(z,c);require(all(np.allclose(sc[m],np.full(14,1/14)) for m in METHODS),'synthetic uniform aggregation failed')
 z[0,0]=5;z[1,1]=2;c[0]=0;c[0,2]=1;c[1]=0;c[1,3]=1;sc=scores(z,c)
 require(np.allclose(sc['swin_uniform'],(softmax(z[0])+softmax(z[1]))/2) and np.allclose(sc['swin_logit_mean'],softmax((z[0]+z[1])/2)) and np.allclose(sc['clip_only'],(c[0]+c[1])/2) and np.allclose(sc['fixed_50_50_fusion'],.5*np.array(sc['swin_logit_mean'])+.5*np.array(sc['clip_only'])),'synthetic aggregation failed')
 # Freeze exact executing notebook cell source BEFORE real-data forward.
 source=get_ipython().history_manager.input_hist_raw[-1];require("BUILD='SC5F-22-EVAL-ALL-FOLDS-v1'" in source,'cannot identify executing source');raw=source.encode('utf-8')
 with SOURCE.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 require(SOURCE.read_bytes()==raw,'source freeze readback failed');source_sha=sha(SOURCE)
 free,total=e.sc5f_gpu_guard();print(f'  PASS inputs, five audits, splits, synthetic math; source sha={source_sha} | GPU free={free/2**30:.2f} GiB',flush=True)
 # Reserve unique output before any real-data forward. Never reuse on failure.
 OUT.mkdir(parents=True,exist_ok=False)
 save(OUT/'config.json',{'build':BUILD,'source_sha256':source_sha,'protocol_sha256':PINS[PROTO][1],'engine_sha256':PINS[ENGINE][1],'environment_sha256':PINS[ENV][1],'checkpoint_sha256':CKPTS,'audit_sha256':[h for n,h in AUDITS],'methods':METHODS,'precision':'Swin bf16 autocast; CLIP official load','test_opened':0,'status':'exploratory'})
 require('clip' not in sys.modules,'clip already imported: restart kernel only after inspecting partial output')
 sys.dont_write_bytecode=True;sys.path.insert(0,str(BUNDLE/'source'));sys.path.insert(0,str(BUNDLE/'deps'))
 import clip
 require(Path(clip.__file__).resolve().is_relative_to((BUNDLE/'source').resolve()),'CLIP import not from pinned source')
 clipmodel,preprocess=clip.load(str(BUNDLE/'ViT-B-32.pt'),device='cuda:0',jit=False);clipmodel.eval()
 prompts=[proto['clip']['prompts'][c] for c in classes];require(len(prompts)==14,'prompt count mismatch')
 with torch.inference_mode():
  text=clipmodel.encode_text(clip.tokenize(prompts).to('cuda:0')).float();text=text/text.norm(dim=-1,keepdim=True);scale=clipmodel.logit_scale.exp().float()
 require(bool(torch.isfinite(text).all().item()) and bool(torch.isfinite(scale).item()) and float(scale.item())>0,'invalid CLIP text/logit scale')
 mean=torch.tensor([.485,.456,.406]).view(1,3,1,1,1);std=torch.tensor([.229,.224,.225]).view(1,3,1,1,1)
 mmaps={};all_rows=[];fold_metrics=[];started=time.time()
 for fold,held in enumerate(splits,1):
  cp=ROOT/'runs'/f'sc5f_exp_v1_fold{fold}_swin_b'/'epoch2.pt';payload=torch.load(cp,map_location='cpu',weights_only=True)
  require(payload['fold']==fold and payload['epoch']==2 and payload['protocol_sha256']==PINS[PROTO][1],'checkpoint metadata mismatch')
  state=payload['model_state_dict'];backbone={k[len('backbone.'):]:v for k,v in state.items() if k.startswith('backbone.')};require(len(backbone)==183,'backbone tensor count mismatch')
  model=e.SC5FDualHead(backbone);model.load_state_dict(state,strict=True);model.to('cuda:0');model.eval();del state,backbone,payload
  rows=[];clips_seen=0
  for v in held:
   logits=[];clipprobs=[];bag=bags[v]
   for start in range(0,len(bag),4):
    batch=bag[start:start+4];arrays=[]
    for r in batch:
     name=r['shard']
     if name not in mmaps:
      q=np.load(P2/name,mmap_mode='r',allow_pickle=False);require(q.ndim==5 and tuple(q.shape[1:])==(16,224,224,3) and q.dtype==np.uint8,'P2 shard shape mismatch');mmaps[name]=q
     mm=mmaps[name];require(0<=r['slot']<len(mm),'P2 slot out of range');arr=np.asarray(mm[r['slot']]);require(hashlib.sha256(np.ascontiguousarray(arr).tobytes()).hexdigest()==r['sha256'],'P2 per-clip checksum mismatch');arrays.append(arr)
    raw=np.stack(arrays);sx=torch.from_numpy(raw).permute(0,4,1,2,3).flip(1).contiguous().float().div_(255).sub_(mean).div_(std).to('cuda:0')
    cx=torch.stack([preprocess(Image.fromarray(frame[8,:,:,::-1].copy(),'RGB')) for frame in arrays]).to('cuda:0')
    with torch.inference_mode():
     with torch.autocast(device_type='cuda',dtype=torch.bfloat16):la,_=model(sx)
     image=clipmodel.encode_image(cx).float();image=image/image.norm(dim=-1,keepdim=True);prob=(scale*(image@text.T)).softmax(dim=-1)
    x=la.float().cpu().numpy();p=prob.float().cpu().numpy();require(x.shape==(len(batch),14) and p.shape==x.shape and np.isfinite(x).all() and np.isfinite(p).all(),'nonfinite prediction')
    logits.extend(x.tolist());clipprobs.extend(p.tolist());clips_seen+=len(batch)
   rows.append({'fold':fold,'video':v,'label':int(labels[v]),'class':classes[labels[v]],'n_clips':len(bag),'clip_indices':[r['clip_idx'] for r in bag],'swin_clip_logits':logits,'clip_clip_probabilities':clipprobs,'scores':scores(logits,clipprobs)})
  require(len(rows)==len(held) and set(r['video'] for r in rows)==set(held),'fold coverage mismatch')
  fm=metrics(rows,classes);fold_metrics.append(fm);all_rows.extend(rows)
  save(OUT/f'fold{fold}_predictions.json',{'fold':fold,'rows':rows,'clip_count':clips_seen,'metrics':fm})
  print('  fold',fold,'heldout',len(rows),'clips',clips_seen,'macro-F1:',{m:round(fm[m]['macro_f1'],6) for m in METHODS},flush=True)
  del model,sx,cx,la,image,prob;gc.collect();torch.cuda.empty_cache()
 require(len(all_rows)==532 and len({r['video'] for r in all_rows})==532 and sum(r['n_clips'] for r in all_rows)==3895,'OOF coverage mismatch')
 pooled=metrics(all_rows,classes);aggregate={}
 for m in METHODS:
  vals=[f[m]['macro_f1'] for f in fold_metrics];aggregate[m]={'fold_macro_f1':vals,'fold_mean':float(np.mean(vals)),'fold_std_population':float(np.std(vals,ddof=0)),'pooled':pooled[m]}
 delta=[fm['fixed_50_50_fusion']['macro_f1']-fm['swin_logit_mean']['macro_f1'] for fm in fold_metrics]
 save(OUT/'summary.json',{'build':BUILD,'n_videos':532,'n_clips':3895,'aggregate':aggregate,'fusion_minus_swin_logit_mean_per_fold':delta,'interpretation':'exploratory validation only; no sealed test or independently untouched confirmation','seconds':time.time()-started})
 files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()};save(OUT/'complete.json',{'build':BUILD,'source_sha256':source_sha,'files':files,'heldout_videos':532,'test_opened':0,'complete':True})
 for m in METHODS:print(f"  {m}: fold mean={aggregate[m]['fold_mean']:.6f} +/- {aggregate[m]['fold_std_population']:.6f} population SD | pooled OOF macro-F1={pooled[m]['macro_f1']:.6f}",flush=True)
 print(f'VERDICT: {BUILD} COMPLETE | exploratory validation only | output={OUT} | test_opened=0',flush=True)

main()