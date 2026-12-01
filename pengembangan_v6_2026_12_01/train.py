import sys,json,hashlib,time
from pathlib import Path
import numpy as np,pandas as pd
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression,SGDClassifier
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import ComplementNB
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import confusion_matrix,precision_recall_fscore_support
from threadpoolctl import threadpool_limits
P,N='promosi','nonpromosi';CL=[N,P];seed=42
root=Path(sys.argv[1]);out=root/'hasil';out.mkdir(exist_ok=True);start=time.monotonic()
d=pd.read_csv(root/'partition_PRIVATE.csv',dtype=str,keep_default_na=False,usecols=['id','versi','group','site_group','hash_teks_rekonstruksi','split','gelombang','sumber_temuan','title_clean','clean','label_aturan','url_akhir'])
r=pd.read_csv(root/'label_AI_V6_PRIVATE.csv',dtype=str,keep_default_na=False,usecols=['id','versi','label_AI']);assert len(r)==382 and r.id.is_unique
meta=json.loads((root/'partition_meta.json').read_text());assert len(d)==2856 and hashlib.sha256(d[['id','group','split']].to_csv(index=False).encode()).hexdigest()==meta['split_sha256']
d=d.merge(r,on=['id','versi'],how='left',validate='one_to_one').fillna({'label_AI':''});d['weak']=d.label_aturan.eq('indikasi promosi')
t=d[d.split=='train'].reset_index(drop=True);v=d[(d.split=='validation')&d.label_AI.isin(CL)].reset_index(drop=True);z=d[(d.split=='test')&d.label_AI.isin(CL)].reset_index(drop=True)
for a,b in [(t,d[d.split=='validation']),(t,d[d.split=='test']),(d[d.split=='validation'],d[d.split=='test'])]:
 for c in ['id','group','site_group','hash_teks_rekonstruksi']:assert set(a[c]).isdisjoint(b[c]),c
assert len(z)==99 and len(v)==81 and z.group.is_unique and v.group.is_unique
eligible=t.label_AI.ne('kurang konteks').to_numpy();anchor=t.label_AI.isin(CL).to_numpy();wp=(t.label_AI.eq('')&t.weak).to_numpy();u=t.label_AI.eq('').to_numpy()&~wp
# Use the same features as the previous experiments; no features depend on model errors in V6 holdout.
def txt(d):return (d.title_clean+' '+d.clean).str.slice(0,3200).to_numpy()
def vector(view):return TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=24000,sublinear_tf=True,dtype=np.float32) if view=='word' else TfidfVectorizer(analyzer='char_wb',ngram_range=(2,5),min_df=3,max_features=30000,sublinear_tf=True,dtype=np.float32)
def clf(a,c):
 if a=='LR':return LogisticRegression(C=c,solver='liblinear',max_iter=1000,random_state=seed)
 if a=='SVM':return LinearSVC(C=c,dual=True,max_iter=3000,random_state=seed)
 if a=='SGD':return SGDClassifier(loss='log_loss',alpha=c,max_iter=2000,tol=1e-4,random_state=seed)
 return ComplementNB(alpha=c)
def scores(m,X):return m.decision_function(X) if hasattr(m,'decision_function') else m.predict_log_proba(X)[:,1]-m.predict_log_proba(X)[:,0]
def pred(s,th):return np.where(np.asarray(s)>=th,P,N)
def metrics(y,p):
 y=np.asarray(y);p=np.asarray(p);cm=confusion_matrix(y,p,labels=CL);pr,rc,f,n=precision_recall_fscore_support(y,p,labels=CL,zero_division=0)
 return dict(n=len(y),n_neg=int(n[0]),n_pos=int(n[1]),tn=int(cm[0,0]),fp=int(cm[0,1]),fn=int(cm[1,0]),tp=int(cm[1,1]),precision_neg=float(pr[0]),recall_neg=float(rc[0]),f1_neg=float(f[0]),precision_pos=float(pr[1]),recall_pos=float(rc[1]),f1_pos=float(f[1]),macro_f1=float(f.mean()) if min(n)>0 else None,accuracy=float((y==p).mean()))
def boot(d,p):
 assert d.group.is_unique
 rng=np.random.default_rng(seed);y=d.label_AI.to_numpy();p=np.asarray(p);ix=rng.integers(0,len(d),(1000,len(d)));a=y[ix];b=p[ix];tn=((a==N)&(b==N)).sum(1);fp=((a==N)&(b==P)).sum(1);fn=((a==P)&(b==N)).sum(1);tp=((a==P)&(b==P)).sum(1);m=(tp+fn>0)&(tn+fp>0);r=tp+fn>0
 f=lambda x:[float(v) for v in np.quantile(x,[.025,.975])] if len(x) else None
 return dict(macro_ci95=f(.5*(2*tp[m]/(2*tp[m]+fp[m]+fn[m])+2*tn[m]/(2*tn[m]+fp[m]+fn[m]))),recall_pos_ci95=f(tp[r]/(tp[r]+fn[r])),valid_macro_draws=int(m.sum()),valid_recall_draws=int(r.sum()))
def weights(d,y,w):
 w=np.asarray(w,dtype=float)/np.sqrt(d.groupby('group').id.transform('size').to_numpy())
 for k in CL:
  m=y==k;assert m.any();w[m]/=w[m].sum()
 return w*len(w)/w.sum()
yv=v.label_AI.to_numpy();models={};grid=[];vec={};A={};B={}
def choose(s,ths):return max(ths,key=lambda th:(metrics(yv,pred(s,th))['macro_f1'],-abs(th)))
with threadpool_limits(limits=2):
 st=np.where(anchor,t.label_AI,np.where(wp,'weakP','U'));joint=pd.Series(st,index=t.index)+'|'+t.sumber_temuan;counts=pd.DataFrame({'s':joint,'g':t.group}).drop_duplicates().groupby('s').size();joint=joint.where(joint.map(counts).ge(5),pd.Series(st,index=t.index)+'|other')
 fs=list(StratifiedGroupKFold(5,shuffle=True,random_state=seed).split(t,joint,t.group));assert np.array_equal(np.sort(np.concatenate([b for a,b in fs])),np.arange(len(t)))
 oof=np.full((len(t),2),np.nan);puoof=oof.copy();s=(t.label_AI.eq(P)|wp).astype(int).to_numpy()
 for i,(a,b) in enumerate(fs):
  assert not set(t.iloc[a].group)&set(t.iloc[b].group);a=a[eligible[a]];xa=t.iloc[a];xb=t.iloc[b]
  for j,view in enumerate(['word','char']):
   ve=vector(view);X=ve.fit_transform(txt(xa));Y=ve.transform(txt(xb));am=anchor[a];yy=xa.label_AI.to_numpy()[am];w=weights(xa.iloc[np.flatnonzero(am)],yy,np.ones(am.sum()));m=clf('LR',2.).fit(X[am],yy,sample_weight=w);oof[b,j]=m.predict_proba(Y)[:,1];m=clf('LR',1.).fit(X,s[a]);puoof[b,j]=m.predict_proba(Y)[:,1]
  print('OOF fold',i+1,flush=True)
 assert np.isfinite(oof).all() and np.isfinite(puoof).all()
 pp=u&(oof>=.9).all(1);pn=u&(oof<=.1).all(1);pseudo=pp|pn;assert not (pseudo&anchor).any() and set(t.loc[pseudo,'id']).isdisjoint(z.id);adopt=bool(pp.sum()>=3 and pn.sum()>=3)
 for view in ['word','char']:
  ve=vector(view);ve.fit(txt(t[eligible]));vec[view]=ve;A[view]=ve.transform(txt(t));B[view]=ve.transform(txt(v))
 for X in [A,B]:X['word_char']=hstack([X['word'],X['char']],format='csr')
 y0=np.where(anchor,t.label_AI,np.where(t.weak,P,N));bm=clf('LR',.5);bm.set_params(class_weight='balanced');bm.fit(A['word'][eligible],y0[eligible]);models['baseline_LR_weak']=(bm,'word',-.3)
 for rep in ['word','char','word_char']:
  for mode,w0 in [('anchor',0.),('weak_005',.05),('weak_020',.20)]+([('self_train',.05)] if adopt else []):
   mask=anchor|(wp&(w0>0))|(pseudo&(mode=='self_train'));y=np.where(anchor,t.label_AI,np.where(pn,N,P))[mask];w=weights(t[mask],y,np.where(anchor,1.,np.where(pseudo&(mode=='self_train'),.25,w0))[mask]);
   for algo,c in [('LR',.5),('LR',2.),('SVM',.5),('SVM',2.),('SGD',.001),('CNB',.5)]:
    m=clf(algo,c).fit(A[rep][mask],y,sample_weight=w);sv=scores(m,B[rep]);th=choose(sv,[-.5,-.25,0.,.25,.5]);met=metrics(yv,pred(sv,th));row=dict(rep=rep,mode=mode,weak_weight=w0,algo=algo,C=c,threshold=th,train_n=int(mask.sum()),**met);grid.append(row);key='self_training' if mode=='self_train' else 'supervised';obj=(met['macro_f1'],met['recall_neg'],met['recall_pos'],-abs(th))
    if key not in models or obj>models[key][3]:models[key]=(m,rep,th,obj,row)
  print('grid complete',rep,flush=True)
 cs=puoof[s==1].mean(0);pu=[clf('LR',1.).fit(A[view][eligible],s[eligible]) for view in ['word','char']]
 def puscore(X):return np.mean([np.clip(m.predict_proba(X[view])[:,1]/cs[j],0,1) for j,(m,view) in enumerate(zip(pu,['word','char']))],axis=0)
 pt=choose(puscore(B),np.arange(.1,.96,.05));pd.DataFrame(grid).to_csv(out/'validation_grid.csv',index=False)
 freeze={'seed':seed,'split_sha256':meta['split_sha256'],'label_sha256':hashlib.sha256((root/'label_AI_V6_PRIVATE.csv').read_bytes()).hexdigest(),'n_train':len(t),'n_anchor':int(anchor.sum()),'n_weak_positive':int(wp.sum()),'n_unlabeled':int(u.sum()),'n_ambiguous_train':int((~eligible).sum()),'n_val':len(v),'n_test':len(z),'grid_count':len(grid),'selected_supervised':models['supervised'][4],'selected_self_training':models['self_training'][4] if adopt else None,'pu_c':cs.tolist(),'pu_threshold':float(pt),'pseudo_iterations':[{'iteration':1,'pos':int(pp.sum()),'neg':int(pn.sum()),'changed':int(pseudo.sum()) if adopt else 0,'adopted':adopt}],'pseudo_thresholds':[.1,.9]}
 (out/'konfigurasi_beku.json').write_text(json.dumps(freeze,indent=2));print('FROZEN',json.dumps(freeze),flush=True)
 C={view:vec[view].transform(txt(z)) for view in ['word','char']};C['word_char']=hstack([C['word'],C['char']],format='csr')
 predictions={'mayoritas':np.repeat(pd.Series(y0[eligible]).mode().iloc[0],len(z)),'aturan_awal':np.where(z.weak,P,N),'PU':pred(puscore(C),pt)};sc={}
 for name,entry in models.items():
  m,rep,th=entry[:3];sc[name]=scores(m,C[rep]);predictions[name]=pred(sc[name],th)
 rows=[]
 for group,mask in [('seluruh',np.ones(len(z),bool))]+[(str(k),z.gelombang.eq(k).to_numpy()) for k in z.gelombang.unique()]+[('sumber:'+str(k),z.sumber_temuan.eq(k).to_numpy()) for k in z.sumber_temuan.unique()]:
  for name,p in predictions.items():
   zz=z[mask].reset_index(drop=True);p=p[mask];rows.append(dict(model=name,kelompok=group,**metrics(zz.label_AI,p),**boot(zz,p)))
 pd.DataFrame(rows).to_csv(out/'metrik.csv',index=False)
 q=z[['id','url_akhir','group','gelombang','sumber_temuan','label_aturan','label_AI']].copy();q['prediksi']=predictions['supervised'];q['skor_keputusan']=sc['supervised'];q['penilaian_manual']='';q.to_csv(out/'prediksi_test_PRIVATE.csv',index=False)
 e=q[q.label_AI.ne(q.prediksi)];audit=pd.concat([e.sample(min(len(e),40),random_state=seed),q[q.label_AI.eq(q.prediksi)].sample(min(40-min(len(e),40),len(q)-len(e)),random_state=seed)]);audit.to_csv(out/'audit_sampel_PRIVATE.csv',index=False)
 freeze['durasi_detik']=round(time.monotonic()-start,2);freeze['audit_n']=len(audit);(out/'metrik.json').write_text(json.dumps({'config':freeze,'results':rows},indent=2,ensure_ascii=False,allow_nan=False));print(pd.DataFrame(rows).query("kelompok=='seluruh'")[['model','n','tn','fp','fn','tp','f1_neg','f1_pos','macro_f1','macro_ci95']].to_string(index=False),flush=True)
