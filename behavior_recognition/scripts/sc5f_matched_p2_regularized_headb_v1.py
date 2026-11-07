# Cell 39: serial GPU feature diagnostic + CPU regularized binary-head training.
# Fixed same-fold models; only in-fold UCF development P2 clips read. No test.
# One GPU job only; new exclusive source/protocol/run. Never rerun on failure.
from common import *
from pathlib import Path
from collections import defaultdict
import csv, gc, hashlib, json, os, platform, subprocess, sys, time, types, warnings
import numpy as np
import torch, torchvision, sklearn
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import roc_auc_score, average_precision_score, confusion_matrix, precision_recall_fscore_support

BUILD='SC5F-39-MATCHED-P2-REGULARIZED-HEADB-v1'
ROOT=Path(MODULE_DIR).resolve();U=ROOT/'data'/'ucf_crime';FEATURES=ROOT/'runs'/'sc5f_sht_ucf_frozen_headb_v1';HARD=ROOT/'runs'/'sc5f_hard_abnormal_headb_v1';P2=U/'clips_P2_v1';P2M=P2/'clips_P2_v1_manifest.csv'
A32=ROOT/'reports'/'sc5f_sht_ucf_frozen_headb_v1_audit.json';A37=ROOT/'reports'/'sc5f_hard_abnormal_headb_v1_audit.json';GAP=ROOT/'reports'/'sc5f_hard_abnormal_train_heldout_gap_v1.json';ENV=ROOT/'reports'/'swin_clip_exploratory_5fold_v1_training_environment.json';ENGINE=ROOT/'scripts'/'sc5f_normalbal_train_engine_v1.py'
SOURCE=ROOT/'scripts'/'sc5f_matched_p2_regularized_headb_v1.py';PROTO=U/'manifests'/'swin_clip_matched_p2_regularized_headb_v1.json';OUT=ROOT/'runs'/'sc5f_matched_p2_regularized_headb_v1'
PINS={A32:'aea1617dca12e95ce3ceb80a8d47d5beb4be6176ddf50e302939ec03f6cf322e',A37:'3de2d65d86f3aedf87f13ed9be6e0141753aa2afa44f728d6a7a130223279cb0',GAP:'49ce16b37c8e148ddf4057ab3d494ebd1eb22cae96265e9e84015fc703bd6d5b',ENV:'5125b8dd2319ee6875abb8994774180528cedb79d011f3c105954c03e4190299',ENGINE:'e5f2ca9adab400120587683cabae1a1e092e9d21f3c59d83793f6bdaa3fe158f',P2M:'4f4d402cc09ce3e78e58e840c368060e2c9021c07e6cd84be514d7e25a1bae75'}
CKPTS=['c358a449471ac7c47172ec35964cbf0bce85582a60f1a14a6dc989867ac0f127','8c99ffcf19684fdbf740e5479815f6b03cf28ac1ef36a86b462bfc331b79465e','c004f2277d1862e0c0e8067afd92d0d46615b64fa50de2503e1f22dfa9d8321a','2ae0bd3d9b47886f26b856774fcb150e58ebd48baf61b1d0d80a0db98d394a6a','8a58d5830df8e77c3f0715ce5ea3edf7c107eac239567db39725cc7bdb8ca05b']

def require(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def save(p,obj):
 raw=(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n').encode('utf-8')
 with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 require(p.read_bytes()==raw,'write verification failure')
def sigmoid(z):
 a=np.exp(-np.abs(z));return np.where(z>=0,1/(1+a),a/(1+a))
def metrics(y,s):
 y=np.asarray(y,dtype=int);s=np.asarray(s,float);require(set(y.tolist())=={0,1} and len(y)==len(s) and np.isfinite(s).all() and (s>=0).all() and (s<=1).all(),'invalid metric inputs');out={'n_normal':int((y==0).sum()),'n_abnormal':int((y==1).sum()),'roc_auc':float(roc_auc_score(y,s)),'average_precision':float(average_precision_score(y,s)),'thresholds':{}}
 for t in (.3,.5):
  pred=(s>=t).astype(int);pr,re,f,support=precision_recall_fscore_support(y,pred,labels=[0,1],zero_division=0);cm=confusion_matrix(y,pred,labels=[0,1]);out['thresholds'][f'{t:.2f}']={'confusion_true_rows_pred_columns_normal_abnormal':cm.tolist(),'normal_recall':float(re[0]),'abnormal_recall':float(re[1]),'normal_precision':float(pr[0]),'abnormal_miss_count':int(cm[1,0]),'abnormal_miss_rate':float(cm[1,0]/support[1])}
 return out
def fit(x,y,c):
 model=LogisticRegression(C=c,class_weight='balanced',max_iter=3000,solver='lbfgs',random_state=42)
 with warnings.catch_warnings(record=True) as ws:
  warnings.simplefilter('always',ConvergenceWarning);model.fit(x,y)
 require(model.classes_.tolist()==[0,1] and not any(issubclass(w.category,ConvergenceWarning) for w in ws),'binary head failed to converge');return model
def main():
 print(f'CELL BUILD: {BUILD} | matched train P2 diagnosis + stronger C regularization; 5 folds serial',flush=True)
 require(not SOURCE.exists() and not PROTO.exists() and not OUT.exists(),'output/source/protocol exists; do not overwrite or rerun')
 for p,h in PINS.items():require(p.is_file() and sha(p)==h,f'input pin mismatch: {p}')
 a32=json.loads(A32.read_text(encoding='utf-8'));a37=json.loads(A37.read_text(encoding='utf-8'));gap=json.loads(GAP.read_text(encoding='utf-8'));require(a32['verdict']=='PASS' and a37['verdict']=='PASS' and gap['build']=='SC5F-38-TRAIN-HELDOUT-GAP-v1' and all(x['test_opened']==0 for x in (a32,a37,gap)),'prior scope/audit mismatch')
 require(sha(FEATURES/'complete.json')==a32['completion_sha256'] and sha(HARD/'complete.json')==a37['training_completion_sha256'],'prior completion mismatch')
 env=json.loads(ENV.read_text(encoding='utf-8'));actual={'python':sys.version,'python_executable':sys.executable,'platform':platform.platform(),'torch':torch.__version__,'torchvision':torchvision.__version__,'numpy':np.__version__,'scikit_learn':sklearn.__version__,'torch_cuda':torch.version.cuda,'cudnn_version':torch.backends.cudnn.version()}
 for k,v in actual.items():require(env[k]==v,f'environment drift: {k}')
 nv=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total','--format=csv,noheader'],capture_output=True,text=True);require(nv.returncode==0 and nv.stdout.strip()==env['gpu_nvidia_smi'],'GPU or driver drift')
 e=types.ModuleType('normalbal_engine');exec(compile(ENGINE.read_bytes(),str(ENGINE),'exec'),e.__dict__)
 splits=[];labels={}
 for fold in range(1,6):
  names=[f'fold{fold}_video_features.npz',f'fold{fold}_head_and_predictions.json']
  for name in names:
   p=FEATURES/name;inf=a32['artifact_files'][name];require(p.is_file() and p.stat().st_size==inf['bytes'] and sha(p)==inf['sha256'],'prior feature/head mismatch')
  p=HARD/names[1];inf=a37['training_files'][names[1]];require(p.is_file() and p.stat().st_size==inf['bytes'] and sha(p)==inf['sha256'],'hard head mismatch')
  cp=ROOT/'runs'/f'sc5f_normalbal_v1_fold{fold}_swin_b'/'epoch5.pt';require(cp.is_file() and sha(cp)==CKPTS[fold-1],'checkpoint mismatch')
  with np.load(FEATURES/names[0],allow_pickle=False) as z:domains=z['train_domains'].tolist();vids=z['train_videos'].tolist();y=z['train_labels'].tolist();held=z['heldout_videos'].tolist()
  old=json.loads((FEATURES/names[1]).read_text(encoding='utf-8'));hard=json.loads((HARD/names[1]).read_text(encoding='utf-8'));require(old['fold']==fold and hard['fold']==fold and old['checkpoint_sha256']==CKPTS[fold-1] and hard['prior_checkpoint_sha256']==CKPTS[fold-1] and held==[r['video'] for r in old['rows']],'model/heldout mismatch')
  train=[vids[i] for i,d in enumerate(domains) if d=='ucf'];require(len(train) in (425,426) and domains.count('sht')==329 and len(set(train))==len(train) and not(set(train)&set(held)),'fold training membership mismatch')
  for v,val in zip(vids,y):
   if v in train:require(v not in labels or labels[v]==int(val),'inconsistent UCF label');labels[v]=int(val)
  for r in old['rows']:
   v=r['video'];require(v not in labels or labels[v]==int(r['binary_label']),'heldout label mismatch');labels[v]=int(r['binary_label'])
  splits.append((train,held))
 require(len(labels)==532 and sum(x==0 for x in labels.values())==38 and sorted(v for tr,va in splits for v in va)==sorted(labels),'UCF development coverage mismatch')
 bags=defaultdict(list)
 with P2M.open('r',encoding='utf-8',newline='') as f:
  for r in csv.DictReader(f):
   if r['role_f1'] not in ('train','val') or r['video'] not in labels:continue
   v=r['video'];require((r['class']=='Normal_Videos_event')==(labels[v]==0),'P2 label mismatch');bags[v].append({'clip_idx':int(r['clip_idx']),'shard':r['shard'],'slot':int(r['slot']),'sha256':r['sha256'].lower()})
 require(set(bags)==set(labels) and sum(map(len,bags.values()))==3895,'P2 development coverage mismatch')
 for v in bags:bags[v].sort(key=lambda x:x['clip_idx']);require(1<=len(bags[v])<=8 and len({r['clip_idx'] for r in bags[v]})==len(bags[v]),'P2 clip uniqueness mismatch')
 state=json.loads((P2/'state.json').read_text(encoding='utf-8'));require(state.get('complete') is True and state.get('n_shards')==21 and state.get('n_clips')==5146,'P2 state mismatch');shards={x['file']:int(x['bytes']) for x in state['shards']}
 for name in {r['shard'] for bag in bags.values() for r in bag}:require(Path(name).name==name and name in shards and (P2/name).is_file() and (P2/name).stat().st_size==shards[name],'P2 shard mismatch')
 totalclips=sum(len(bags[v]) for train,held in splits for v in train);require(totalclips==15580,'unexpected train clip count')
 # Synthetic solver and linear folding smoke before real training.
 sx=np.array([[0.,0.],[0.,.1],[1.,1.],[1.,.9]]);sy=np.array([0,0,1,1]);ss=StandardScaler().fit(sx);sm=fit(ss.transform(sx),sy,.001);sw=sm.coef_[0]/ss.scale_;sb=float(sm.intercept_[0]-np.dot(sm.coef_[0],ss.mean_/ss.scale_));require(np.allclose(sm.predict_proba(ss.transform(sx))[:,1],sigmoid(sx@sw+sb),atol=1e-10),'synthetic head mismatch');require(metrics([0,1],[.2,.8])['roc_auc']==1,'metric smoke mismatch')
 protocol={'id':'SC5F-MATCHED-P2-REGULARIZED-HEADB-v1','status':'post-hoc exploratory, same development folds already inspected','part_a':'Re-forward each same-fold frozen backbone for its own UCF train videos using all eval_P2 clips, average features per video. Compare train P2 vs heldout P2 using SAME frozen Cell36 hard binary head. Compare train grid16 features from Cell31 vs train P2 for the SAME train videos. P2 clips do not make train videos independent; Swin and head saw the videos during training.','part_b':'From SAME previously audited Cell31 fold-train video features, fit train-only StandardScaler plus balanced sklearn logistic regression C=.001, max_iter=3000, lbfgs, random_state=42. No abnormal hard weights. Compare identical non-weighted baseline Cell31 C=.01, using same scaler, features and labels; only C changes. Compare hard Cell36 separately. Backbone and 14-class head unchanged.','metrics':'per-fold ROC-AUC/AP and binary metrics threshold .30 and .50; UCF train only, UCF heldout only, pooled heldout; no SHT train metrics; .30 chosen post-hoc','limits':'Same folds/thresholds already viewed, exploratory only. P2 train videos remain in-sample; no causal proof of memorization. Head-B C=.001 results are not threshold-calibrated and cannot guarantee user 2% miss target. No sealed test or ShanghaiTech test.'}
 src=get_ipython().history_manager.input_hist_raw[-1];require("BUILD='SC5F-39-MATCHED-P2-REGULARIZED-HEADB-v1'" in src,'source capture mismatch')
 with SOURCE.open('xb') as f:f.write(src.encode('utf-8'));f.flush();os.fsync(f.fileno())
 require(SOURCE.read_bytes()==src.encode('utf-8'),'source readback mismatch');save(PROTO,protocol);ssha=sha(SOURCE);psha=sha(PROTO);gc.collect();torch.cuda.empty_cache();free,total=e.sc5f_gpu_guard();print(f'  PASS metadata, synthetic smoke, {totalclips} train-only P2 clips | GPU free={free/2**30:.2f} GiB | source={ssha} | protocol={psha}',flush=True)
 OUT.mkdir(parents=True,exist_ok=False);save(OUT/'config.json',{'build':BUILD,'source_sha256':ssha,'protocol_sha256':psha,'audit32_sha256':PINS[A32],'audit37_sha256':PINS[A37],'gap_report_sha256':PINS[GAP],'checkpoints':CKPTS,'expected_p2_train_clips':totalclips,'test_opened':0,'sht_test_opened':0})
 mean=torch.tensor([.485,.456,.406]).view(1,3,1,1,1);std=torch.tensor([.229,.224,.225]).view(1,3,1,1,1);mmaps={};folds=[];allrows=[];start=time.time()
 def backbone_features(model,flat):
  result=[]
  for i in range(0,len(flat),4):
   batch=flat[i:i+4];arr=[]
   for r in batch:
    name=r['shard']
    if name not in mmaps:
     mm=np.load(P2/name,mmap_mode='r',allow_pickle=False);require(mm.ndim==5 and tuple(mm.shape[1:])==(16,224,224,3) and mm.dtype==np.uint8,'bad cache shape');mmaps[name]=mm
    mm=mmaps[name];require(0<=r['slot']<len(mm),'slot out of range');v=np.asarray(mm[r['slot']]);require(hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()==r['sha256'],'clip checksum mismatch');arr.append(v)
   x=torch.from_numpy(np.stack(arr)).permute(0,4,1,2,3).flip(1).contiguous().float().div_(255).sub_(mean).div_(std).to('cuda:0')
   with torch.inference_mode():
    with torch.autocast(device_type='cuda',dtype=torch.bfloat16):z=model.backbone(x)
   z=z.float().cpu().numpy();require(z.shape==(len(batch),768) and np.isfinite(z).all(),'invalid output feature');result.extend(z.tolist())
  return np.asarray(result,dtype=np.float64)
 for fold,(train,held) in enumerate(splits,1):
  with np.load(FEATURES/f'fold{fold}_video_features.npz',allow_pickle=False) as d:X=d['train_features'];Y=d['train_labels'];domains=d['train_domains'];vids=d['train_videos'].tolist();Z=d['heldout_features'];hv=d['heldout_videos'].tolist()
  base=json.loads((FEATURES/f'fold{fold}_head_and_predictions.json').read_text(encoding='utf-8'));hard=json.loads((HARD/f'fold{fold}_head_and_predictions.json').read_text(encoding='utf-8'));mask=domains=='ucf';require([vids[i] for i in np.flatnonzero(mask)]==train and hv==held and X.shape==(len(train)+329,768) and Z.shape==(len(held),768),'feature geometry mismatch')
  scaler=StandardScaler().fit(X);scaled=scaler.transform(X);zs=scaler.transform(Z);reg=fit(scaled,Y,.001);regw=reg.coef_[0]/scaler.scale_;regb=float(reg.intercept_[0]-np.dot(reg.coef_[0],scaler.mean_/scaler.scale_));require(np.allclose(reg.decision_function(zs),Z@regw+regb,atol=1e-8,rtol=1e-8),'regularized linear folding mismatch')
  basew=np.asarray(base['head_weight'],float);baseb=float(base['head_bias']);hardw=np.asarray(hard['head_weight'],float);hardb=float(hard['head_bias']);require(basew.shape==hardw.shape==(768,) and np.isfinite(X).all() and np.isfinite(Z).all(),'head/feature mismatch')
  require(np.allclose(sigmoid(Z@basew+baseb),[r['score'] for r in base['rows']],atol=1e-8,rtol=0) and np.allclose(sigmoid(Z@hardw+hardb),[r['score'] for r in hard['rows']],atol=1e-8,rtol=0),'saved baseline score mismatch')
  cp=ROOT/'runs'/f'sc5f_normalbal_v1_fold{fold}_swin_b'/'epoch5.pt';payload=torch.load(cp,map_location='cpu',weights_only=True);require(payload['fold']==fold and payload['epoch']==5,'checkpoint metadata mismatch');state=payload['model_state_dict'];bs={k[len('backbone.'):]:v for k,v in state.items() if k.startswith('backbone.')};require(len(bs)==183,'backbone state mismatch');model=e.SC5FDualHead(bs);model.load_state_dict(state,strict=True);model.to('cuda:0');model.eval();del payload,state,bs
  flat=[r for v in train for r in bags[v]];feat=backbone_features(model,flat);P=[];idx=0
  for v in train:
   n=len(bags[v]);P.append(feat[idx:idx+n].mean(axis=0));idx+=n
  P=np.asarray(P);require(idx==len(feat) and P.shape==(len(train),768),'train feature grouping mismatch');trainy=Y[mask];valy=np.asarray([r['binary_label'] for r in base['rows']]);require(np.array_equal(trainy,np.asarray([labels[v] for v in train])) and np.array_equal(valy,np.asarray([labels[v] for v in held])),'label mismatch')
  models={'base_c_0.01':(basew,baseb),'hard_weighted':(hardw,hardb),'regularized_c_0.001':(regw,regb)};fm={};saved_scores={}
  for name,(w,bias) in models.items():
   grid=sigmoid(X[mask]@w+bias);p2=sigmoid(P@w+bias);val=sigmoid(Z@w+bias);fm[name]={'train_grid16':metrics(trainy,grid),'train_p2_matched':metrics(trainy,p2),'heldout_p2':metrics(valy,val)};saved_scores[name]={'train_grid16':grid.tolist(),'train_p2':p2.tolist(),'heldout_p2':val.tolist()}
  require(abs(fm['hard_weighted']['train_grid16']['roc_auc']-gap['folds'][fold-1]['ucf_training']['roc_auc'])<1e-10 and abs(fm['hard_weighted']['heldout_p2']['roc_auc']-gap['folds'][fold-1]['ucf_heldout']['roc_auc'])<1e-10,'diagnostic baseline mismatch')
  with (OUT/f'fold{fold}_train_p2_features.npz').open('xb') as f:np.savez_compressed(f,features=P,train_videos=np.asarray(train),train_labels=trainy);f.flush();os.fsync(f.fileno())
  save(OUT/f'fold{fold}_metrics_and_head.json',{'fold':fold,'checkpoint_sha256':CKPTS[fold-1],'train_p2_clip_count':len(flat),'train_p2_clip_indices':{v:[r['clip_idx'] for r in bags[v]] for v in train},'heldout_videos':held,'heldout_labels':valy.tolist(),'regularized_weight':regw.tolist(),'regularized_bias':regb,'regularized_iterations':reg.n_iter_.tolist(),'scores':saved_scores,'metrics':fm})
  folds.append({'fold':fold,'metrics':fm});allrows.extend({'video':v,'label':int(y),'base':float(saved_scores['base_c_0.01']['heldout_p2'][j]),'hard':float(saved_scores['hard_weighted']['heldout_p2'][j]),'regularized':float(saved_scores['regularized_c_0.001']['heldout_p2'][j])} for j,(v,y) in enumerate(zip(held,valy)))
  g=fm['hard_weighted']['train_grid16'];p=fm['hard_weighted']['train_p2_matched'];h=fm['hard_weighted']['heldout_p2'];r=fm['regularized_c_0.001']['heldout_p2'];print(f"  fold {fold}: hard AUC train-grid={g['roc_auc']:.4f} train-P2={p['roc_auc']:.4f} heldout-P2={h['roc_auc']:.4f} | C=.001 heldout AUC={r['roc_auc']:.4f} | P2 train clips={len(flat)}",flush=True)
  del model,feat,P,X,Y,Z,reg;gc.collect();torch.cuda.empty_cache()
 require(len(allrows)==532 and len({r['video'] for r in allrows})==532,'heldout coverage mismatch');y=[r['label'] for r in allrows];pooled={name:metrics(y,[r[key] for r in allrows]) for name,key in [('base_c_0.01','base'),('hard_weighted','hard'),('regularized_c_0.001','regularized')]}
 summary={'build':BUILD,'n_videos':532,'n_train_p2_clips':totalclips,'folds':folds,'pooled_heldout':pooled,'mean_fold_hard_auc':{k:float(np.mean([f['metrics']['hard_weighted'][k]['roc_auc'] for f in folds])) for k in ('train_grid16','train_p2_matched','heldout_p2')},'seconds':time.time()-start,'limitations':'Same dev folds repeatedly inspected; threshold .30 post-hoc. Matched P2 reduces sampling mismatch but train videos remain in-sample; no independent confirmation or proof of memorization, no 2% guarantee. C=.001 head uses train grid features, not P2 train features. Head A unchanged and not rescored.'}
 save(OUT/'summary.json',summary);files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()};save(OUT/'complete.json',{'build':BUILD,'source_sha256':ssha,'protocol_sha256':psha,'files':files,'complete':True,'test_opened':0,'sht_test_opened':0})
 print('  MEAN hard head AUC train-grid/train-P2/heldout-P2:',summary['mean_fold_hard_auc'])
 for name,m in pooled.items():
  t=m['thresholds']['0.30'];print(f"  {name}: AUC={m['roc_auc']:.6f} | threshold .30 normal recall={t['normal_recall']:.6f} abnormal misses={t['abnormal_miss_count']}/{m['n_abnormal']} confusion={t['confusion_true_rows_pred_columns_normal_abnormal']}")
 print(f'VERDICT: {BUILD} COMPLETE | exploratory only | test_opened=0 | sht_test_opened=0 | output={OUT}',flush=True)
main()