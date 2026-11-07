# Cell 48: exploratory 14-way head training on previously saved UCF features.
# CPU only. New Head A; frozen fold Swin and existing binary Head B unchanged.
# No extra 800 videos, test data, test metadata, GPU, clips or re-forward.
# One job; do not Run All, overwrite, or rerun after a partial failure.
from common import *
from pathlib import Path
import csv, hashlib, json, math, os, time, warnings
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import f1_score, accuracy_score, confusion_matrix

BUILD='SC5F-48-MULTICLASS-REGULARIZED-HEAD-v1'
ROOT=Path(MODULE_DIR).resolve();U=ROOT/'data'/'ucf_crime';FEAT=ROOT/'runs'/'sc5f_sht_ucf_frozen_headb_v1';MATCH=ROOT/'runs'/'sc5f_matched_p2_regularized_headb_v1';EVAL=ROOT/'runs'/'sc5f_normalbal_v1_oof_eval'
A30=ROOT/'reports'/'sc5f_normalbal_binary_sparse_eval_audit.json';A32=ROOT/'reports'/'sc5f_sht_ucf_frozen_headb_v1_audit.json';A40=ROOT/'reports'/'sc5f_matched_p2_regularized_headb_v1_audit.json';BASE=U/'manifests'/'swin_clip_exploratory_5fold_v1_frozen.json';P1=U/'features_ta_v1'/'fold1_train_grid16_clips.csv';P2=U/'features_ta_v1'/'fold1_val_eval_p2_clips.csv'
SOURCE=ROOT/'scripts'/'sc5f_multiclass_regularized_head_v1.py';PROTO=U/'manifests'/'swin_clip_multiclass_regularized_head_v1.json';OUT=ROOT/'runs'/'sc5f_multiclass_regularized_head_v1'
PINS={A30:'24988672c04cb03fc06295ed1de02699d0a51551221c54bfd9d73ac30551040a',A32:'aea1617dca12e95ce3ceb80a8d47d5beb4be6176ddf50e302939ec03f6cf322e',A40:'f23e8bdd1ed3940ace2adef67e04283e9766b6713623606e50c2ba6dba28af9b',BASE:'c19683abb75c3378b6d42c1502b8a1ec6d0d202f402e6372b1979979e9478311',P1:'49936ca5c21084830b971424c9e4759786f07f06a3c5c90db05053e35f652b4b',P2:'39bd87c79a6018ee8b52edc4d8f2928f63558faa0e894b7eebb75f49383cb830'}
METHODS=['new_linear','new_fusion_50_50','baseline_swin_logit_mean','baseline_fusion_50_50','baseline_fusion_top_quarter']
def require(ok,msg):
 if not ok:raise RuntimeError(msg)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def save(path,obj):
 raw=(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('utf-8')
 with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 require(path.read_bytes()==raw,'write verification failed')
def labels_csv(p,n,classes):
 out={};count=0
 with p.open('r',encoding='utf-8',newline='') as f:
  for count,r in enumerate(csv.DictReader(f),1):
   idx=int(r['class_idx']);v=r['video'];require(int(r['row_idx'])==count-1 and 0<=idx<14 and r['class']==classes[idx] and (v not in out or out[v]==idx),'label index mismatch');out[v]=idx
 require(count==n,'label index count mismatch');return out
def scores_valid(p):
 p=np.asarray(p,dtype=float);return bool(p.ndim==2 and p.shape[1]==14 and np.isfinite(p).all() and (p>=0).all() and np.allclose(p.sum(axis=1),1,atol=1e-6,rtol=0))
def multiclass(y,p):
 y=np.asarray(y,dtype=int);p=np.asarray(p,float);require(len(y)==len(p) and scores_valid(p) and ((y>=0)&(y<14)).all(),'invalid multiclass inputs');pred=np.argmax(p,axis=1);return {'n_videos':len(y),'macro_f1':float(f1_score(y,pred,labels=list(range(14)),average='macro',zero_division=0)),'accuracy':float(accuracy_score(y,pred)),'per_class_f1':[float(x) for x in f1_score(y,pred,labels=list(range(14)),average=None,zero_division=0)],'confusion_true_rows_pred_cols':confusion_matrix(y,pred,labels=list(range(14))).tolist()}
def softmax(z):
 z=np.asarray(z,float);q=np.exp(z-z.max(axis=1,keepdims=True));return q/q.sum(axis=1,keepdims=True)
def fit(X,y):
 m=LogisticRegression(C=.001,class_weight=None,solver='lbfgs',max_iter=3000,random_state=42)
 with warnings.catch_warnings(record=True) as ws:
  warnings.simplefilter('always',ConvergenceWarning);m.fit(X,y)
 require(not any(issubclass(w.category,ConvergenceWarning) for w in ws) and m.classes_.tolist()==list(range(14)),'classifier did not converge or classes mismatched');return m
def main():
 print(f'CELL BUILD: {BUILD} | fixed C=.001 14-way head, 5 serial CPU folds',flush=True)
 require(not SOURCE.exists() and not PROTO.exists() and not OUT.exists(),'source/protocol/output exists; do not overwrite or rerun')
 for p,h in PINS.items():require(p.is_file() and sha(p)==h,f'pin mismatch: {p}')
 a30=json.loads(A30.read_text(encoding='utf-8'));a32=json.loads(A32.read_text(encoding='utf-8'));a40=json.loads(A40.read_text(encoding='utf-8'));require(all(a['verdict']=='PASS' and a['test_opened']==0 for a in (a30,a32,a40)),'prior audit scope failure')
 require(sha(FEAT/'complete.json')==a32['completion_sha256'] and sha(MATCH/'complete.json')==a40['completion_sha256'],'feature completion mismatch')
 base=json.loads(BASE.read_text(encoding='utf-8'));classes=base['classes'];require(len(classes)==14,'wrong class count');a=labels_csv(P1,5893,classes);b=labels_csv(P2,415,classes);require(not(set(a)&set(b)),'old development label partitions overlap');labels={**a,**b};require(len(labels)==532 and np.array_equal(np.bincount(list(labels.values()),minlength=14),np.full(14,38)),'UCF development labels mismatch')
 for fold in range(1,6):
  for root,name,info in ((FEAT,f'fold{fold}_video_features.npz',a32['artifact_files'][f'fold{fold}_video_features.npz']),(MATCH,f'fold{fold}_train_p2_features.npz',a40['artifact_files'][f'fold{fold}_train_p2_features.npz']),(EVAL,f'fold{fold}_predictions.json',a30['evaluation_files'][f'fold{fold}_predictions.json'])):
   p=root/name;require(p.is_file() and p.stat().st_size==info['bytes'] and sha(p)==info['sha256'],f'artifact mismatch: {p}')
 # Synthetic 14-way class order and folded linear-score test, without lab data.
 rng=np.random.default_rng(42);sx=rng.normal(size=(42,20));sy=np.repeat(np.arange(14),3);sc=StandardScaler().fit(sx);model=fit(sc.transform(sx),sy);w=model.coef_/sc.scale_[None,:];b=model.intercept_-np.sum(model.coef_*(sc.mean_/sc.scale_)[None,:],axis=1);require(np.allclose(model.predict_proba(sc.transform(sx)),softmax(sx@w.T+b),atol=1e-9),'synthetic head folding mismatch')
 protocol={'id':'SC5F-MULTICLASS-REGULARIZED-HEAD-v1','status':'post-hoc exploratory on repeatedly inspected development folds, not independent validation','scope':'same five independently initialized and trained fold-specific frozen Swin backbones; only new 14-class linear head is fitted; UCF training examples only, no mirror, no ShanghaiTech features, no tests','train_features':'Cell31 saved average of 4 grid16 features for each in-fold UCF train video, 425/426 videos; fit StandardScaler on those videos only','classifier':'14-class sklearn LogisticRegression C=.001, class_weight=None, lbfgs, max_iter=3000, random_state=42; 14-way softmax, fold scaler into 14x768 linear head','evaluation':'same fold-heldout cached UCF P2 video mean backbone features; frozen previously audited zero-shot CLIP video probability. Fixed fusion=(new head softmax + CLIP)/2. Report fold mean and pooled video macro F1 and accuracy vs audited normalbalanced Swin logit mean, 50/50 fusion and top-quarter fusion','overfitting_check':'compare new head predictions on in-sample UCF train P2 features vs heldout P2; same clip policy but train videos were seen by backbone and head; not an independent sample','binary':'prior fold binary head and anomaly threshold are unchanged; no new binary evaluation; no claim of reduced abnormal misses','limitations':'Frozen backbone was trained on same training videos, so new head may overfit; video-level train/heldout features have different original clip selection; same development folds inspected repeatedly. No 50-70% guarantee, no SHT, no extra mirror, no sealed test, no claim of source independence.'}
 src=get_ipython().history_manager.input_hist_raw[-1];require("BUILD='SC5F-48-MULTICLASS-REGULARIZED-HEAD-v1'" in src,'source capture mismatch')
 with SOURCE.open('xb') as f:f.write(src.encode('utf-8'));f.flush();os.fsync(f.fileno())
 require(SOURCE.read_bytes()==src.encode('utf-8'),'source readback failure');save(PROTO,protocol);ss=sha(SOURCE);ps=sha(PROTO);print(f'  PASS audited feature/CLIP pins + synthetic 14-class fit | source={ss} | protocol={ps}',flush=True)
 OUT.mkdir(parents=True,exist_ok=False);save(OUT/'config.json',{'build':BUILD,'source_sha256':ss,'protocol_sha256':ps,'audit30_sha256':PINS[A30],'audit32_sha256':PINS[A32],'audit40_sha256':PINS[A40],'classes':classes,'gpu_used':0,'test_opened':0,'mirror_used':0})
 allrows=[];folds=[];start=time.time()
 for fold in range(1,6):
  with np.load(FEAT/f'fold{fold}_video_features.npz',allow_pickle=False) as d:X=d['train_features'];domains=d['train_domains'];vids=d['train_videos'].tolist();Z=d['heldout_features'];held=d['heldout_videos'].tolist()
  with np.load(MATCH/f'fold{fold}_train_p2_features.npz',allow_pickle=False) as d:T=d['features'];tv=d['train_videos'].tolist()
  old=json.loads((EVAL/f'fold{fold}_predictions.json').read_text(encoding='utf-8'));require(old['fold']==fold,'baseline fold mismatch');lookup={r['video']:r for r in old['rows']};mask=domains=='ucf';train=[vids[i] for i in np.flatnonzero(mask)]
  require(len(train) in (425,426) and train==tv and set(held)==set(lookup) and len(held)==len(lookup) and not(set(train)&set(held)) and set(train)|set(held)==set(labels),'fold membership mismatch')
  require(X.shape==(len(train)+329,768) and T.shape==(len(train),768) and Z.shape==(len(held),768) and np.isfinite(X).all() and np.isfinite(T).all() and np.isfinite(Z).all(),'invalid feature geometry')
  yt=np.asarray([labels[v] for v in train]);yv=np.asarray([labels[v] for v in held]);require((np.bincount(yt,minlength=14)>=30).all() and (np.bincount(yv,minlength=14)>=7).all(),'fold class support mismatch')
  scaler=StandardScaler().fit(X[mask]);model=fit(scaler.transform(X[mask]),yt);w=model.coef_/scaler.scale_[None,:];bias=model.intercept_-np.sum(model.coef_*(scaler.mean_/scaler.scale_)[None,:],axis=1);require(w.shape==(14,768) and bias.shape==(14,) and np.isfinite(w).all() and np.isfinite(bias).all(),'invalid multiclass head')
  val=softmax(Z@w.T+bias);trainp2=softmax(T@w.T+bias);require(np.allclose(model.predict_proba(scaler.transform(Z)),val,atol=1e-8,rtol=1e-8),'folded validation head mismatch')
  clip=np.asarray([lookup[v]['scores']['clip_only'] for v in held]);swin=np.asarray([lookup[v]['scores']['swin_logit_mean'] for v in held]);fusion=np.asarray([lookup[v]['scores']['fusion_50_50'] for v in held]);top=np.asarray([lookup[v]['scores']['fusion_top_quarter'] for v in held]);require(all(scores_valid(p) for p in (val,clip,swin,fusion,top)) and all(lookup[v]['class_idx']==labels[v] for v in held),'baseline scores/labels mismatch')
  arrays={'new_linear':val,'new_fusion_50_50':(val+clip)/2,'baseline_swin_logit_mean':swin,'baseline_fusion_50_50':fusion,'baseline_fusion_top_quarter':top};fm={name:multiclass(yv,arr) for name,arr in arrays.items()};tr=multiclass(yt,trainp2)
  rows=[{'fold':fold,'video':v,'class_idx':int(labels[v]),'scores':{name:arrays[name][i].tolist() for name in METHODS}} for i,v in enumerate(held)];allrows.extend(rows);folds.append({'fold':fold,'train_p2_new_linear':tr,'heldout':fm})
  save(OUT/f'fold{fold}_head_and_predictions.json',{'fold':fold,'head_weights':w.tolist(),'head_bias':bias.tolist(),'iterations':model.n_iter_.tolist(),'train_videos':train,'train_p2_probabilities':trainp2.tolist(),'heldout_rows':rows,'train_p2_metrics':tr,'heldout_metrics':fm})
  print(f"  fold {fold}: train-P2 macro-F1={tr['macro_f1']:.4f} | heldout new={fm['new_linear']['macro_f1']:.4f} fusion={fm['new_fusion_50_50']['macro_f1']:.4f} | old fusion={fm['baseline_fusion_50_50']['macro_f1']:.4f} old top-quarter fusion={fm['baseline_fusion_top_quarter']['macro_f1']:.4f}",flush=True)
 require(len(allrows)==532 and len({r['video'] for r in allrows})==532,'OOF video coverage mismatch');y=[r['class_idx'] for r in allrows];pooled={m:multiclass(y,[r['scores'][m] for r in allrows]) for m in METHODS};averages={m:float(np.mean([f['heldout'][m]['macro_f1'] for f in folds])) for m in METHODS};train_mean=float(np.mean([f['train_p2_new_linear']['macro_f1'] for f in folds]))
 summary={'build':BUILD,'n_videos':532,'classes':classes,'pooled':pooled,'fold_mean_macro_f1':averages,'folds':folds,'mean_train_p2_new_linear_macro_f1':train_mean,'seconds':time.time()-start,'binary':'Existing binary head unchanged, not re-evaluated; no new 2% safety claim.','limitations':'Development folds previously inspected, so comparisons are post-hoc exploratory; train P2 is in-sample even though sampling matches; no sealed test, no mirror, no SHT, no new data or independence guarantee.'}
 save(OUT/'summary.json',summary);files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()};save(OUT/'complete.json',{'build':BUILD,'source_sha256':ss,'protocol_sha256':ps,'files':files,'complete':True,'gpu_used':0,'test_opened':0,'mirror_used':0})
 for m in METHODS:print(f"  {m}: pooled macro-F1={pooled[m]['macro_f1']:.6f} | fold mean macro-F1={averages[m]:.6f}")
 print(f'  train-P2 new head fold-mean macro-F1={train_mean:.6f} (IN-SAMPLE, not validation)')
 print(f'VERDICT: {BUILD} COMPLETE | exploratory dev only | GPU=0 | test_opened=0 | mirror_used=0 | output={OUT}',flush=True)
main()