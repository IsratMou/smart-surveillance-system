# Cell 36: separate post-hoc exploratory training on audited saved features.
# CPU only: frozen same-fold Swin/Head A; re-train Head B with train-only
# low-confidence abnormal weighting. No test, no raw clips, no GPU/re-forward.
# Five serial folds, exclusive source/protocol/output. Do not rerun on failure.
from common import *
from pathlib import Path
import hashlib, json, os, time, warnings
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import roc_auc_score, average_precision_score, precision_recall_fscore_support, balanced_accuracy_score, accuracy_score, confusion_matrix

BUILD='SC5F-36-TRAIN-HARD-ABNORMAL-HEADB-v1'
ROOT=Path(MODULE_DIR).resolve();UCF=ROOT/'data'/'ucf_crime';OLD=ROOT/'runs'/'sc5f_sht_ucf_frozen_headb_v1'
AUDIT=ROOT/'reports'/'sc5f_sht_ucf_frozen_headb_v1_audit.json';CLASS_REPORT=ROOT/'reports'/'sc5f_sht_ucf_abnormal_class_miss_v1.json'
SOURCE=ROOT/'scripts'/'sc5f_hard_abnormal_headb_v1.py';PROTO=UCF/'manifests'/'swin_clip_hard_abnormal_headb_v1.json';OUT=ROOT/'runs'/'sc5f_hard_abnormal_headb_v1'
AUDIT_SHA='aea1617dca12e95ce3ceb80a8d47d5beb4be6176ddf50e302939ec03f6cf322e';CLASS_SHA='8bd70f0566731c6d933d0b3823e07bb86888bc3859d4e342c9d198357cfaca71'
SEED=42;C=.01;MAX_ITER=3000;THRESHOLDS=[.3,.5]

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
 require(path.read_bytes()==raw,f'write verification failed: {path}')
def fit_model(X,Y,weights=None):
 model=LogisticRegression(C=C,class_weight='balanced',max_iter=MAX_ITER,solver='lbfgs',random_state=SEED)
 with warnings.catch_warnings(record=True) as ws:
  warnings.simplefilter('always',ConvergenceWarning);model.fit(X,Y,sample_weight=weights)
 require(not any(issubclass(w.category,ConvergenceWarning) for w in ws) and model.classes_.tolist()==[0,1],'training did not converge or class order mismatch')
 return model
def train_weights(y,train_probs):
 y=np.asarray(y);p=np.asarray(train_probs);require(y.ndim==1 and p.shape==y.shape and set(y.tolist())=={0,1} and np.isfinite(p).all() and (p>=0).all() and (p<=1).all(),'invalid training inputs')
 w=np.ones(len(y),dtype=np.float64);bad=y==1;raw=2.0-p[bad];w[bad]=raw/raw.mean();require(np.isfinite(w).all() and (w>0).all() and abs(float(w[bad].mean())-1)<1e-12 and np.all(w[~bad]==1),'invalid weights');return w
def metrics(y,s,t):
 y=np.asarray(y,dtype=int);s=np.asarray(s,dtype=float);require(set(y.tolist())=={0,1} and np.isfinite(s).all() and (s>=0).all() and (s<=1).all(),'invalid binary inputs');pred=(s>=t).astype(int);pr,re,f,support=precision_recall_fscore_support(y,pred,labels=[0,1],zero_division=0);conf=confusion_matrix(y,pred,labels=[0,1]);return {'threshold':t,'roc_auc':float(roc_auc_score(y,s)),'average_precision':float(average_precision_score(y,s)),'confusion_true_rows_normal_abnormal':conf.tolist(),'normal_recall':float(re[0]),'abnormal_recall':float(re[1]),'normal_precision':float(pr[0]),'abnormal_precision':float(pr[1]),'balanced_accuracy':float(balanced_accuracy_score(y,pred)),'accuracy':float(accuracy_score(y,pred)),'normal_count':int(support[0]),'abnormal_count':int(support[1]),'abnormal_miss_count':int(conf[1,0]),'abnormal_miss_rate':float(conf[1,0]/support[1])}
def per_class(rows,t):
 out={}
 for r in rows:
  if r['binary_label']==1:
   a=out.setdefault(r['class'],{'count':0,'missed_as_normal':0});a['count']+=1;a['missed_as_normal']+=int(r['score']<t)
 return dict(sorted(out.items()))
def main():
 print(f'CELL BUILD: {BUILD} | five folds, CPU training on audited frozen features',flush=True)
 require(not SOURCE.exists() and not PROTO.exists() and not OUT.exists(),'source/protocol/output exists; inspect, do not overwrite or rerun')
 require(AUDIT.is_file() and AUDIT.stat().st_size==7448 and sha(AUDIT)==AUDIT_SHA,'previous independent audit pin mismatch');require(CLASS_REPORT.is_file() and CLASS_REPORT.stat().st_size==4204 and sha(CLASS_REPORT)==CLASS_SHA,'prior descriptive analysis pin mismatch')
 audit=json.loads(AUDIT.read_text(encoding='utf-8'));cr=json.loads(CLASS_REPORT.read_text(encoding='utf-8'));require(audit['verdict']=='PASS' and audit['n_videos']==532 and audit['test_opened']==0 and audit['sht_test_opened']==0 and cr['test_opened']==0,'prior scope/audit mismatch')
 require((OLD/'complete.json').is_file() and sha(OLD/'complete.json')==audit['completion_sha256'],'prior completion mismatch')
 for fold in range(1,6):
  for suffix in ('video_features.npz','head_and_predictions.json'):
   name=f'fold{fold}_{suffix}';p=OLD/name;inf=audit['artifact_files'][name];require(p.is_file() and p.stat().st_size==inf['bytes'] and sha(p)==inf['sha256'],f'prior artifact pin mismatch: {name}')
 # Synthetic tests do not depend on any real data or outcomes.
 sy=np.array([0,0,1,1]);sp=np.array([.4,.9,.1,.8]);sw=train_weights(sy,sp);require(sw[2]>sw[3] and np.all(sw[:2]==1) and abs(sw[2:].mean()-1)<1e-12,'synthetic hard weighting test failed')
 X=np.array([[0.,0.],[0.,.2],[1.,1.],[1.,.8]]);sc=StandardScaler().fit(X);m=fit_model(sc.transform(X),sy,sw);w=m.coef_[0]/sc.scale_;b=m.intercept_[0]-np.dot(m.coef_[0],sc.mean_/sc.scale_);require(np.allclose(m.decision_function(sc.transform(X)),X@w+b,atol=1e-10),'synthetic linear transformation failed')
 protocol={'id':'SC5F-HARD-ABNORMAL-HEADB-v1','status':'post-hoc exploratory; development and threshold outcomes already inspected','input':'exact audited Cell31 frozen video features, same fold training and heldout groups, same UCF+ShanghaiTech train-only data','model':'same frozen fold-specific normal-balanced epoch5 Swin backbone and unchanged 14-way Head A; new linear binary Head B','fold_train':'fit StandardScaler and initial balanced logistic regression C=.01, lbfgs, max_iter=3000, random_state=42 only on saved same-fold UCF train and ShanghaiTech normal train feature vectors','hard_weight':'on those same training vectors only, compute initial abnormal probability p; normal weight=1; abnormal raw weight=2-p, divide by mean raw abnormal weight. Multiply by balanced class_weight in logistic fit; no classes, threshold, or scores from heldout determine weights','weighted_model':'fit NEW balanced logistic regression C=.01, lbfgs, max_iter=3000, random_state=42 and sample weights computed above on same train vectors; fold scaler into 768-dimensional binary linear head','evaluation':'reuse same fold-heldout stored P2 mean features; sigmoid folded head; report both .30 and .50 prespecified comparisons to Cell31 with pooled/per-fold and per-class misses plus ROC-AUC/AP','threshold_scope':'0.30 was observed/identified post-hoc on the same OOF data; not an independently selected or confirmed operating threshold; 2% is user objective, not a guarantee','limits':'In-sample train scores for hard weighting may be optimistic and overfit. Five fold models and heldout outcomes previously inspected. No causal test of ShanghaiTech alone; no deployment, test or guarantee. Per-class binary misses are not 14-way recognition errors.'}
 src=get_ipython().history_manager.input_hist_raw[-1];require("BUILD='SC5F-36-TRAIN-HARD-ABNORMAL-HEADB-v1'" in src,'source capture mismatch')
 with SOURCE.open('xb') as f:f.write(src.encode('utf-8'));f.flush();os.fsync(f.fileno())
 require(SOURCE.read_bytes()==src.encode('utf-8'),'source readback mismatch');save(PROTO,protocol);ss=sha(SOURCE);ps=sha(PROTO);print(f'  PASS audit pins + synthetic hard weighting | source={ss} | protocol={ps}',flush=True)
 OUT.mkdir(parents=True,exist_ok=False);save(OUT/'config.json',{'build':BUILD,'source_sha256':ss,'protocol_sha256':ps,'prior_audit_sha256':AUDIT_SHA,'prior_class_report_sha256':CLASS_SHA,'thresholds':THRESHOLDS,'gpu_used':0,'test_opened':0,'sht_test_opened':0})
 allnew=[];allold=[];fold_summaries=[];start=time.time()
 for fold in range(1,6):
  prior=json.loads((OLD/f'fold{fold}_head_and_predictions.json').read_text(encoding='utf-8'));require(prior['fold']==fold,'prior fold mismatch')
  with np.load(OLD/f'fold{fold}_video_features.npz',allow_pickle=False) as d:
   X=d['train_features'];Y=d['train_labels'];domains=d['train_domains'].tolist();vids=d['train_videos'].tolist();Z=d['heldout_features'];held=d['heldout_videos'].tolist()
  rows=prior['rows'];require(X.ndim==2 and X.shape[1]==768 and Y.shape==(len(X),) and Z.shape==(len(rows),768) and len(domains)==len(X) and len(vids)==len(X) and held==[r['video'] for r in rows] and np.isfinite(X).all() and np.isfinite(Z).all() and set(Y.tolist())=={0,1},'feature shape/membership mismatch')
  require(domains.count('sht')==329 and all(Y[i]==0 for i,domain in enumerate(domains) if domain=='sht') and set(held).isdisjoint({vids[i] for i,d in enumerate(domains) if d=='ucf'}),'train/heldout provenance mismatch')
  scaler=StandardScaler().fit(X);Xs=scaler.transform(X);Zs=scaler.transform(Z);initial=fit_model(Xs,Y);train_p=initial.predict_proba(Xs)[:,1];eval_prior=initial.predict_proba(Zs)[:,1];prior_p=np.asarray([r['score'] for r in rows]);require(np.allclose(eval_prior,prior_p,rtol=0,atol=1e-8),'baseline refit did not reproduce saved predictions')
  weights=train_weights(Y,train_p);weighted=fit_model(Xs,Y,weights);scores=weighted.predict_proba(Zs)[:,1];raw_w=weighted.coef_[0]/scaler.scale_;raw_b=float(weighted.intercept_[0]-np.dot(weighted.coef_[0],scaler.mean_/scaler.scale_));require(np.allclose(weighted.decision_function(Zs),Z@raw_w+raw_b,atol=1e-8,rtol=1e-8),'folded head mismatch')
  newrows=[{'fold':fold,'video':r['video'],'class_idx':r['class_idx'],'class':r['class'],'binary_label':r['binary_label'],'score':float(s),'baseline_score':r['score']} for r,s in zip(rows,scores)]
  labels=[r['binary_label'] for r in newrows];fm={f'{t:.2f}':metrics(labels,scores,t) for t in THRESHOLDS};oldfm={f'{t:.2f}':metrics(labels,prior_p,t) for t in THRESHOLDS};fold_summaries.append({'fold':fold,'new':fm,'baseline':oldfm});allnew.extend(newrows);allold.extend({'class':r['class'],'binary_label':r['binary_label'],'score':r['baseline_score']} for r in newrows)
  save(OUT/f'fold{fold}_head_and_predictions.json',{'fold':fold,'prior_checkpoint_sha256':prior['checkpoint_sha256'],'head_weight':raw_w.tolist(),'head_bias':raw_b,'initial_iterations':initial.n_iter_.tolist(),'weighted_iterations':weighted.n_iter_.tolist(),'train_weights':weights.tolist(),'train_weight_order':'same as Cell31 train_domains/train_videos in audited feature NPZ','abnormal_raw_weight_formula':'2 - initial in-sample abnormal probability, divided by abnormal mean','abnormal_weight_min':float(weights[Y==1].min()),'abnormal_weight_max':float(weights[Y==1].max()),'rows':newrows,'new_metrics':fm,'baseline_metrics':oldfm})
  print(f"  fold {fold}: train UCF={domains.count('ucf')} SHT normal=329 | eval={len(rows)} | AUC={fm['0.30']['roc_auc']:.6f} | at 0.30 abnormal misses={fm['0.30']['abnormal_miss_count']}/{fm['0.30']['abnormal_count']} normal recall={fm['0.30']['normal_recall']:.6f}",flush=True)
 require(len(allnew)==532 and len({r['video'] for r in allnew})==532 and sum(r['binary_label']==0 for r in allnew)==38,'pooled OOF coverage mismatch');y=[r['binary_label'] for r in allnew];ns=[r['score'] for r in allnew];bs=[r['score'] for r in allold];new={f'{t:.2f}':metrics(y,ns,t) for t in THRESHOLDS};old={f'{t:.2f}':metrics(y,bs,t) for t in THRESHOLDS};require(abs(old['0.50']['roc_auc']-audit['pooled_binary']['roc_auc'])<1e-12 and old['0.50']['confusion_true_rows_normal_abnormal']==audit['pooled_binary']['confusion_true_rows_normal_abnormal'],'prior audit comparison mismatch')
 summary={'build':BUILD,'n_videos':532,'new_pooled':new,'baseline_pooled':old,'folds':fold_summaries,'new_per_class_abnormal_misses':{f'{t:.2f}':per_class(allnew,t) for t in THRESHOLDS},'baseline_per_class_abnormal_misses':{f'{t:.2f}':per_class(allold,t) for t in THRESHOLDS},'seconds':time.time()-start,'head_a':'unchanged frozen backbone and 14-way head; no rescoring','limitations':'post-hoc exploratory OOF; threshold .30 chosen after observing same data; 2% target is not a guarantee; in-sample hardness can overfit; saved features only, no independent backbone re-forward.'}
 save(OUT/'summary.json',summary);files={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()};save(OUT/'complete.json',{'build':BUILD,'source_sha256':ss,'protocol_sha256':ps,'files':files,'complete':True,'gpu_used':0,'test_opened':0,'sht_test_opened':0})
 for t in THRESHOLDS:
  a=old[f'{t:.2f}'];b=new[f'{t:.2f}'];print(f"  threshold={t:.2f}: normal recall {a['normal_recall']:.6f} -> {b['normal_recall']:.6f} | abnormal misses {a['abnormal_miss_count']}/{a['abnormal_count']} -> {b['abnormal_miss_count']}/{b['abnormal_count']} | confusion {b['confusion_true_rows_normal_abnormal']}")
 print(f"  ROC-AUC {old['0.30']['roc_auc']:.6f} -> {new['0.30']['roc_auc']:.6f}; AP {old['0.30']['average_precision']:.6f} -> {new['0.30']['average_precision']:.6f}; Head A unchanged, not rescored")
 print(f'VERDICT: {BUILD} COMPLETE | exploratory dev only | GPU=0 | test_opened=0 | sht_test_opened=0 | output={OUT}',flush=True)
main()