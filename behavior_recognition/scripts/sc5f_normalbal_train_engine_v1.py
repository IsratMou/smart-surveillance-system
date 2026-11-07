# SC5F exploratory five-fold Video Swin training engine v1.
# This file only defines functions; training requires an explicit call.
# It does NOT evaluate validation or test, or use ShanghaiTech.
from pathlib import Path
from collections import defaultdict
import csv, gc, hashlib, json, math, os, random, shutil, subprocess, time
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
from sklearn.model_selection import StratifiedKFold
from torchvision.models.video import swin3d_t, Swin3D_T_Weights

SC5F_ENGINE_BUILD='SC5F-NORMALBAL-TRAIN-v1'
SC5F_PROTOCOL_SHA='c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311'
SC5F_KINETICS_SHA='7615ae035996b65eb38dad437ae533d2dfcd36f9f89d28c0f0fa7bfb8e6b3130'
SC5F_CLASSES=sorted(['Abuse','Arrest','Arson','Assault','Burglary','Explosion','Fighting','Normal_Videos_event','RoadAccidents','Robbery','Shooting','Shoplifting','Stealing','Vandalism'])
SC5F_DRAW_HASHES={
 1:[('e26ada89e8c68ae2e967ecdbbe21297b0483a778fdd6038e0d2e3cadf51044cc','ad3aeb20303d12f9a4fd9bfeaf70aa10d25e2f415d409b0dfd8ed2280ad142de'),('713008b4f9ad68e22a1712885886ccd2359a7b914b28e175da46a2f4ef1ff817','5cce0dd59a4db60ac7a15a9bd0a5a74ce8d8c476dcd9a05c9686fae8f9482c87')],
 2:[('4a3d37109b6b7cdd14122412af97d3a076a2624a0e3408a5de2d2773caa187e2','fcc364a014465fc86dd5f1417ed15cca0c6a499e299f158b00a5651bc5881d04'),('d9fc119234a172b7f0d1ea152bec1427aa72f45adc7877e250ab0d6e84aeb6ea','44adfe780434eec47222c18e14d01867d4e0f8874e5350fb1503838b2cd62954')],
 3:[('207faa108440477f7ef0488e12c4ed735e08341e99f95e7887cf4f09cf7acf5d','75bb88f4ac3aa659222510de6b6051295b1638ccc0f679c1e9508155b796fdfd'),('421a76bd34e3f25473f2c23e010a02c5552030db91b39302046049101a9bfddc','5df19c6da6dbc2d8c152ae5e255a8ebd887cfa181c53ec8fb0a1837c9fc61dde')],
 4:[('b0ee012dcaf3abc51d5b907c29d61686055a39c8951693b869d76d9bb31ea203','84c76ca5f4d4f6c131f280d3ab85c7c41503c0af46d06caa7cc6e3a64061a474'),('483d2fec25b45008235596f2b03dff71c46951ce5b5a61ea61c9221606ee49bc','1889e5fda7afae292ab35cc0655d003979b2cc2bbfb27f1e74ca2a4f8888cdc0')],
 5:[('e9002d6c8308298e6ed60a03bba84f7dc805a5efdf93bcfabe28596db0e13d3d','5703858dbbd811cbc7cf8422c6b2c060e647be94183e7aeb92e1ebda7434c09a'),('ac7e050b3f218219755ac30d1d415c5e482214ad5d4b8794c48fc43b7efcff9d','2d82eb37ec445095f36d4e0b37288531772600fa45f1c64a1937d86f2d05b29a')],
}

def sc5f_require(ok,msg):
 if not ok:raise RuntimeError(msg)
def sc5f_sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def sc5f_objsha(obj):
 return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8')).hexdigest()
def sc5f_lr(step,steps):
 warm=steps*3;total=steps*50
 if step<warm:return float((step+1)/warm)
 progress=float(step-warm)/float(max(1,total-warm-1))
 return 0.5*(1+math.cos(math.pi*min(1.0,progress)))

def sc5f_draws(train,bags,epoch):
 rng=np.random.default_rng(42+epoch);draw=[]
 for v in sorted(train):
  pool=bags[v]; ix=rng.choice(len(pool),size=8,replace=len(pool)<8)
  draw.extend((v,int(pool[int(i)]['clip_idx'])) for i in ix)
 order=np.random.default_rng(42+100000+epoch).permutation(len(draw))
 return draw,order

class SC5FDualHead(nn.Module):
 def __init__(self,sd):
  super().__init__(); trunk=swin3d_t(weights=None); dim=trunk.head.in_features;trunk.head=nn.Identity()
  self.backbone=trunk;self.head_a=nn.Linear(dim,14);self.head_b=nn.Linear(dim,1)
  result=self.backbone.load_state_dict(sd,strict=True)
  sc5f_require(not result.missing_keys and not result.unexpected_keys,'backbone state mismatch')
 def forward(self,x):
  z=self.backbone(x);return self.head_a(z),self.head_b(z).squeeze(-1)

def sc5f_gpu_guard():
 sc5f_require(torch.cuda.is_available() and torch.cuda.is_bf16_supported(),'CUDA and native bfloat16 required')
 nv=shutil.which('nvidia-smi');sc5f_require(nv is not None,'nvidia-smi unavailable')
 p=subprocess.run([nv,'--query-compute-apps=pid,process_name,used_memory','--format=csv,noheader'],capture_output=True,text=True)
 sc5f_require(p.returncode==0,'nvidia-smi compute query failed')
 for line in p.stdout.splitlines():
  parts=[x.strip() for x in line.split(',')]
  if len(parts)>=2 and parts[0].isdigit() and int(parts[0])!=os.getpid():
   mem=int(parts[2].split()[0]) if len(parts)>2 and parts[2].split() and parts[2].split()[0].isdigit() else 0
   sc5f_require(not any(k in parts[1].lower() for k in ('python','conda','pytorch')) and mem<1024,f'other GPU process: {line}')
 free,total=torch.cuda.mem_get_info(0);sc5f_require(free>=11*2**30,'free VRAM below 11 GiB')
 return free,total

def sc5f_labels(path,nrows):
 result={};count=0
 with path.open('r',encoding='utf-8',newline='') as f:
  for count,r in enumerate(csv.DictReader(f),1):
   sc5f_require(int(r['row_idx'])==count-1,'row index mismatch');c=int(r['class_idx'])
   sc5f_require(0<=c<14 and r['class']==SC5F_CLASSES[c],'class mismatch')
   v=r['video'];sc5f_require(v not in result or result[v]==c,'video class inconsistency');result[v]=c
 sc5f_require(count==nrows,'index count mismatch');return result

def sc5f_write(path,raw):
 with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 sc5f_require(path.read_bytes()==raw,f'write readback mismatch: {path}')
def sc5f_json(path,obj):
 sc5f_write(path,(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n').encode('utf-8'))

def sc5f_train_fold(module_dir,fold,engine_file,engine_sha):
 """Train one fold only; no validation evaluation. Refuses any existing run path."""
 sc5f_require(type(fold)==int and fold in range(1,6),'fold must be integer 1..5')
 root=Path(module_dir).resolve(); ucf=root/'data'/'ucf_crime'; feat=ucf/'features_ta_v1'; grid=ucf/'clips_grid16_v1'; proto_path=ucf/'manifests'/'swin_clip_exploratory_5fold_v1_frozen.json'
 run=root/'runs'/f'sc5f_normalbal_v1_fold{fold}_swin_b';engine_file=Path(engine_file).resolve()
 sc5f_require(not run.exists(),f'run already exists; no resume or overwrite: {run}')
 sc5f_require(engine_file.is_file() and sc5f_sha(engine_file)==engine_sha,'engine source pin mismatch')
 sc5f_require(proto_path.is_file() and proto_path.stat().st_size==6769 and sc5f_sha(proto_path)==SC5F_PROTOCOL_SHA,'protocol pin mismatch')
 candidate=root/'data'/'ucf_crime'/'manifests'/'swin_clip_normalbal_exploratory_v1.json'
 sc5f_require(candidate.is_file() and candidate.stat().st_size==1651 and sc5f_sha(candidate)=='889d7066789fc42ed6a1dd513f173d8310a52bc853d28b1f90407afeafa7fa14','5-epoch protocol mismatch')
 proto=json.loads(proto_path.read_text(encoding='utf-8'));sc5f_require(proto['protocol_id']=='SWIN-CLIP-EXP5F-v1' and proto['swin']['epochs']==2,'wrong frozen protocol')
 p1=feat/'fold1_train_grid16_clips.csv';p2=feat/'fold1_val_eval_p2_clips.csv';gm=grid/'clips_grid16_v1_manifest.csv'
 for path,size,h in [(p1,528934,'49936ca5c21084830b971424c9e4759786f07f06a3c5c90db05053e35f652b4b'),(p2,36721,'39bd87c79a6018ee8b52edc4d8f2928f63558faa0e894b7eebb75f49383cb830'),(gm,1422997,'788d9e1391c643c8ab150d430d3d27d566ceaf01e40a290da20407abab09c62b')]:
  sc5f_require(path.is_file() and path.stat().st_size==size and sc5f_sha(path)==h,f'input pin mismatch: {path}')
 init=Path(torch.hub.get_dir())/'checkpoints'/Path(Swin3D_T_Weights.KINETICS400_V1.url).name
 sc5f_require(init.is_file() and init.stat().st_size==127447114 and sc5f_sha(init)==SC5F_KINETICS_SHA,'Kinetics init mismatch')
 aa=sc5f_labels(p1,5893);bb=sc5f_labels(p2,415);sc5f_require(not(set(aa)&set(bb)),'old Fold 1 overlap')
 labels={**aa,**bb};names=sorted(labels);y=np.asarray([labels[v] for v in names]);sc5f_require(len(names)==532 and np.array_equal(np.bincount(y,minlength=14),np.full(14,38)),'corpus mismatch')
 tr,va=list(StratifiedKFold(5,shuffle=True,random_state=42).split(np.zeros(532),y))[fold-1]
 train=[names[int(i)] for i in tr];held=[names[int(i)] for i in va];heldset=set(held)
 sc5f_require(sc5f_objsha({'train':train,'validation':held})==proto['splits']['partition_sha256'][fold-1],'split fingerprint mismatch')
 bags=defaultdict(list)
 with gm.open('r',encoding='utf-8',newline='') as f:
  for r in csv.DictReader(f):
   if r['role_f1'] not in ('train','val'):continue
   v=r['video']
   if v not in set(train):continue
   sc5f_require(v not in heldset and r['class']==SC5F_CLASSES[labels[v]],'train label/leakage mismatch')
   sc5f_require(len(r['sha256'])==64 and all(ch in '0123456789abcdef' for ch in r['sha256'].lower()),'invalid clip digest')
   bags[v].append({'clip_idx':int(r['clip_idx']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['sha256'].lower()})
 sc5f_require(set(bags)==set(train),'missing training video candidate pool')
 for v in train:
  bags[v].sort(key=lambda r:r['clip_idx']); sc5f_require(1<=len(bags[v])<=16 and len({r['clip_idx'] for r in bags[v]})==len(bags[v]),'bad train bag')
 normal_count=sum(1 for v in train if SC5F_CLASSES[labels[v]]=='Normal_Videos_event');abnormal_count=len(train)-normal_count
 sc5f_require(normal_count>0 and abnormal_count>0,'invalid binary class counts');normal_weight=abnormal_count/normal_count;weight_normalizer=2*abnormal_count/len(train)
 bykey={(v,r['clip_idx']):r for v in train for r in bags[v]};steps=len(train)*2
 draws=[]
 for epoch in (1,2,3,4,5):
  draw,order=sc5f_draws(train,bags,epoch); hashes=(sc5f_objsha(draw),sc5f_objsha([draw[int(i)] for i in order]))
  if epoch<=2:sc5f_require(hashes==SC5F_DRAW_HASHES[fold][epoch-1],f'epoch {epoch} sampling differs from baseline')
  sc5f_require(len(draw)==steps*4 and all(v not in heldset for v,_ in draw),'training draw mismatch')
  draws.append((draw,order,hashes))
 st=json.loads((grid/'state.json').read_text(encoding='utf-8'));sc5f_require(st.get('complete') is True and st.get('n_shards')==35 and st.get('n_clips')==8783,'grid state mismatch')
 shard_meta={x['file']:x['bytes'] for x in st['shards']};used={r['shard'] for r in bykey.values()}
 for name in used:
  p=grid/name;sc5f_require(Path(name).name==name and name in shard_meta and p.is_file() and p.stat().st_size==shard_meta[name],'shard metadata mismatch')
 sc5f_require(shutil.disk_usage(root).free>=5*2**30,'insufficient disk space');free,total=sc5f_gpu_guard()
 print(f'SC5F TRAIN fold={fold} | train={len(train)} | heldout={len(held)} | steps/epoch={steps} | GPU free={free/2**30:.2f} GiB',flush=True)
 # Reserve a unique run directory before model forward. A partial directory must be investigated.
 run.mkdir(parents=True,exist_ok=False)
 sc5f_json(run/'run_config.json',{'engine_build':SC5F_ENGINE_BUILD,'engine_sha256':engine_sha,'experiment_protocol_sha256':'889d7066789fc42ed6a1dd513f173d8310a52bc853d28b1f90407afeafa7fa14','protocol_sha256':SC5F_PROTOCOL_SHA,'fold':fold,'train_videos':len(train),'heldout_videos':len(held),'steps_per_epoch':steps,'epochs_fixed':5,'head_b_normal_train_videos':normal_count,'head_b_abnormal_train_videos':abnormal_count,'head_b_normal_weight':normal_weight,'head_b_weight_normalizer':weight_normalizer,'head_b_weighting':'normal=abnormal_count/normal_count; abnormal=1; divide by fixed population mean weight','epoch_selection':'fixed; no heldout selection','kinetics_sha256':SC5F_KINETICS_SHA,'sample_hashes':[list(x[2]) for x in draws],'gpu_name':torch.cuda.get_device_name(0),'test_opened':0})
 random.seed(42);np.random.seed(42);torch.manual_seed(42);torch.cuda.manual_seed_all(42);torch.backends.cudnn.benchmark=True;torch.backends.cudnn.deterministic=False
 sd=torch.load(init,map_location='cpu',weights_only=True);sd={k:v for k,v in sd.items() if not k.startswith('head.')};sc5f_require(len(sd)==183,'unexpected Kinetics backbone tensor count')
 model=SC5FDualHead(sd);del sd
 sc5f_require(sum(p.numel() for p in model.parameters() if p.requires_grad)==27862005,'unexpected model parameter count')
 opt=torch.optim.AdamW([{'params':list(model.backbone.parameters()),'lr':3e-5},{'params':list(model.head_a.parameters())+list(model.head_b.parameters()),'lr':1e-3}],weight_decay=.05,betas=(.9,.999),eps=1e-8)
 sched=torch.optim.lr_scheduler.LambdaLR(opt,lr_lambda=lambda s:sc5f_lr(s,steps));model.to('cuda:0')
 mean=torch.tensor([.485,.456,.406],dtype=torch.float32).view(1,3,1,1,1)
 std=torch.tensor([.229,.224,.225],dtype=torch.float32).view(1,3,1,1,1)
 mmaps={}
 for name in sorted(used):
  x=np.load(grid/name,mmap_mode='r',allow_pickle=False);sc5f_require(x.ndim==5 and tuple(x.shape[1:])==(16,224,224,3) and x.dtype==np.uint8,'bad shard shape/dtype');mmaps[name]=x
 # Verify one deterministic training clip per class against the pinned manifest.
 sampled=set()
 for v in sorted(train):
  c=labels[v]
  if c in sampled:continue
  r=bags[v][0];a=mmaps[r['shard']];sc5f_require(0<=r['slot']<len(a),'sample slot out of range')
  digest=hashlib.sha256(np.ascontiguousarray(a[r['slot']]).tobytes()).hexdigest()
  sc5f_require(digest==r['sha256'],'sampled training clip hash mismatch');sampled.add(c)
 sc5f_require(len(sampled)==14,'clip integrity sample missing class')
 print('  PASS one pinned training clip per class (14/14)',flush=True)
 log=[];global_step=0
 for epoch,(draw,order,hashes) in enumerate(draws,1):
  torch.manual_seed(42+epoch);torch.cuda.manual_seed_all(42+epoch);model.train();start_time=time.time();loss_sum=0.0
  for start in range(0,len(order),4):
   records=[(draw[int(i)],bykey[draw[int(i)]]) for i in order[start:start+4]]
   sc5f_require(len(records)==4 and all(v not in heldset for (v,_),_ in records),'invalid training batch')
   raw=np.stack([np.asarray(mmaps[r['shard']][r['slot']]) for _,r in records]);sc5f_require(raw.shape==(4,16,224,224,3) and raw.dtype==np.uint8,'bad clip batch')
   x=torch.from_numpy(raw).permute(0,4,1,2,3).flip(1).contiguous().float().div_(255).sub_(mean).div_(std).to('cuda:0')
   ya=torch.tensor([labels[v] for (v,_),_ in records],dtype=torch.long,device='cuda:0');yb=torch.tensor([0.0 if SC5F_CLASSES[labels[v]]=='Normal_Videos_event' else 1.0 for (v,_),_ in records],dtype=torch.float32,device='cuda:0')
   expected=sc5f_lr(global_step,steps);sc5f_require(abs(opt.param_groups[0]['lr']-3e-5*expected)<1e-12 and abs(opt.param_groups[1]['lr']-1e-3*expected)<1e-12,'LR schedule mismatch')
   opt.zero_grad(set_to_none=True)
   with torch.autocast(device_type='cuda',dtype=torch.bfloat16):la,lb=model(x)
   binary_losses=F.binary_cross_entropy_with_logits(lb.float(),yb,reduction='none')
   weights=torch.where(yb==0,torch.full_like(yb,normal_weight),torch.ones_like(yb))
   loss=F.cross_entropy(la.float(),ya)+.2*(binary_losses*weights).mean()/weight_normalizer
   sc5f_require(bool(torch.isfinite(loss).item()),'nonfinite loss');loss.backward();opt.step();sched.step();global_step+=1;loss_sum+=float(loss.item())*4
  sc5f_require(global_step==epoch*steps,'step count mismatch')
  entry={'epoch':epoch,'seconds':time.time()-start_time,'train_loss':loss_sum/len(draw),'selection_sha256':hashes[0],'order_sha256':hashes[1]};log.append(entry)
  print(f"  epoch {epoch}/5 complete | train loss={entry['train_loss']:.6f} | {entry['seconds']:.1f}s",flush=True)
 sc5f_json(run/'train_log.json',{'epochs':log,'test_opened':0,'heldout_clip_reads':0})
 tmp=run/'epoch5.pt.tmp'; target=run/'epoch5.pt';sc5f_require(not tmp.exists() and not target.exists(),'checkpoint path exists')
 with tmp.open('xb') as f:
  torch.save({'build':SC5F_ENGINE_BUILD,'fold':fold,'epoch':5,'model_state_dict':model.state_dict(),'protocol_sha256':SC5F_PROTOCOL_SHA,'experiment_protocol_sha256':'889d7066789fc42ed6a1dd513f173d8310a52bc853d28b1f90407afeafa7fa14','engine_sha256':engine_sha},f);f.flush();os.fsync(f.fileno())
 os.replace(tmp,target)
 saved=torch.load(target,map_location='cpu',weights_only=True);sc5f_require(saved['fold']==fold and saved['epoch']==5 and saved['protocol_sha256']==SC5F_PROTOCOL_SHA,'checkpoint readback metadata mismatch')
 sc5f_require(set(saved['model_state_dict'])==set(model.state_dict()) and all(torch.equal(saved['model_state_dict'][k],v.detach().cpu()) for k,v in model.state_dict().items()),'checkpoint tensor mismatch')
 files={p.name:{'bytes':p.stat().st_size,'sha256':sc5f_sha(p)} for p in (run/'run_config.json',run/'train_log.json',target)}
 sc5f_json(run/'complete.json',{'fold':fold,'engine_sha256':engine_sha,'experiment_protocol_sha256':'889d7066789fc42ed6a1dd513f173d8310a52bc853d28b1f90407afeafa7fa14','protocol_sha256':SC5F_PROTOCOL_SHA,'files':files,'training_complete':True,'heldout_clip_reads':0,'test_opened':0})
 del saved,model,opt,sched,mmaps,x,la,lb,loss,ya,yb
 gc.collect();torch.cuda.empty_cache()
 print(f"VERDICT: SC5F-TRAIN fold {fold} COMPLETE | epoch5.pt sha256={files['epoch5.pt']['sha256']} | no validation evaluation",flush=True)
