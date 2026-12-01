import argparse,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import confusion_matrix,precision_recall_fscore_support
from threadpoolctl import threadpool_limits
p=argparse.ArgumentParser();p.add_argument('v6',type=Path);p.add_argument('out',type=Path);p.add_argument('--seed',type=int,default=42);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
P,N='promosi','nonpromosi';CL=[N,P]
d=pd.read_csv(a.v6/'partition_PRIVATE.csv',dtype=str,keep_default_na=False,usecols=['id','versi','group','site_group','hash_teks_rekonstruksi','split','gelombang','sumber_temuan','title_clean','clean','label_aturan'])
r=pd.read_csv(a.v6/'label_AI_V6_PRIVATE.csv',dtype=str,keep_default_na=False,usecols=['id','versi','label_AI'])
meta=json.loads((a.v6/'partition_meta.json').read_text()); assert len(d)==2856 and hashlib.sha256(d[['id','group','split']].to_csv(index=False).encode()).hexdigest()==meta['split_sha256']
d=d.merge(r,on=['id','versi'],how='left',validate='one_to_one').fillna({'label_AI':''});t=d[d.split=='train'].reset_index(drop=True);v=d[(d.split=='validation')&d.label_AI.isin(CL)].reset_index(drop=True);z=d[(d.split=='test')&d.label_AI.isin(CL)].reset_index(drop=True)
for c in ['id','group','site_group','hash_teks_rekonstruksi']:
 for i,j in [('train','validation'),('train','test'),('validation','test')]:assert not set(d.loc[d.split==i,c])&set(d.loc[d.split==j,c])
assert len(v)==81 and len(z)==99 and z.group.is_unique
neg=t[t.label_AI==N].index.to_numpy();pos=t[t.label_AI==P].index.to_numpy();assert len(neg)==24 and len(pos)==156
# Nested random samples from training only, independent of validation/test scores.
rng=np.random.default_rng(a.seed);pos=rng.permutation(pos)
text=lambda df:(df.title_clean+' '+df.clean).str.slice(0,3200)
def metrics(y,p):
 tn,fp,fn,tp=confusion_matrix(y,p,labels=CL).ravel();pr,rc,f,n=precision_recall_fscore_support(y,p,labels=CL,zero_division=0);return dict(n=int(sum(n)),neg=int(n[0]),pos=int(n[1]),tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp),f1_neg=float(f[0]),f1_pos=float(f[1]),recall_neg=float(rc[0]),recall_pos=float(rc[1]),balanced_accuracy=float(rc.mean()),macro_f1=float(f.mean()) if min(n)>0 else None)
def fit_model():return SGDClassifier(loss='log_loss',alpha=.001,max_iter=2000,tol=1e-4,random_state=a.seed)
# Fixed architecture and threshold as V6; no weak positives or class weights in any of the new arms.
# Include 156:24 as an unsampled reviewed-only control. V6 itself used weak positives and weighting.
with threadpool_limits(limits=2):
 vec=TfidfVectorizer(analyzer='char_wb',ngram_range=(2,5),min_df=3,max_features=30000,sublinear_tf=True,dtype=np.float32)
 vec.fit(text(t[t.label_AI.ne('kurang konteks')]));X=vec.transform(text(t));V=vec.transform(text(v));models={};rows=[]
 for ratio in [1,2,4,6.5]:
  idx=np.sort(np.r_[neg,pos[:int(len(neg)*ratio)]]);yy=t.loc[idx,'label_AI'].to_numpy();m=fit_model();m.fit(X[idx],yy);models[str(ratio)]=m;pred=m.predict(V);rows.append({'ratio':ratio,'train_neg':len(neg),'train_pos':int(len(idx)-len(neg)),**metrics(v.label_AI,pred)})
  print('validation',rows[-1],flush=True)
 best=max(rows,key=lambda x:(x['macro_f1'],x['recall_neg'],-x['ratio']));pd.DataFrame(rows).to_csv(a.out/'validasi.csv',index=False);(a.out/'pilihan_beku.json').write_text(json.dumps({'seed':a.seed,'split_sha256':meta['split_sha256'],'model':best},indent=2))
 Z=vec.transform(text(z));prediction=models[str(best['ratio'])].predict(Z)
 old=pd.read_csv(a.v6/'hasil/prediksi_test_PRIVATE.csv',dtype=str,keep_default_na=False);old=z[['id','label_AI']].merge(old[['id','label_AI','prediksi']],on=['id','label_AI'],validate='one_to_one');assert len(old)==len(z) and list(old.id)==list(z.id)
 result=[]
 for name,pp in [('V6_beku',old.prediksi.to_numpy()),('reviewed_only_156_24',models['6.5'].predict(Z)),('undersampling_terpilih',prediction)]:
  for group,mask in [('seluruh',np.ones(len(z),bool))]+[(k,z.gelombang.eq(k).to_numpy()) for k in z.gelombang.unique()]:result.append(dict(model=name,kelompok=group,**metrics(z.label_AI[mask],pp[mask])))
  # 50:50 class-prior standardization uses every test case, not a cherry-picked subset.
  m=metrics(z.label_AI,pp);tn=m['tn']/m['neg'];fp=m['fp']/m['neg'];tp=m['tp']/m['pos'];fn=m['fn']/m['pos'];print('balanced standardized',name,(2*tn/(2*tn+fp+fn)+2*tp/(2*tp+fp+fn))/2)
 pd.DataFrame(result).to_csv(a.out/'metrik.csv',index=False);print(pd.DataFrame(result).to_string(index=False))
