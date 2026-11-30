"""CPU-only text classification. Tune on development, freeze before external scoring."""
import argparse, hashlib, json, re
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import hstack, csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import confusion_matrix, f1_score, precision_recall_fscore_support
from threadpoolctl import threadpool_limits

CLASSES=['nonpromosi','promosi']
CUES=[
 r'\b(?:penelitian|peneliti|metode|responden|pengaruh|abstrak|study|research|findings|sampling)\b',
 r'\b(?:pencegahan|penindakan|ditangkap|ditangkapnya|korban|waspada|bahaya|penyuluhan|menjelaskan|dampak)\b',
 r'\b(?:diskon|belanja|pembelian|merchant|nasabah|ritel|perbankan|perdagangan)\b',
 r'\b(?:memahami|teoretis|membandingkan|statistik|historis|ilustrasi|probabilitas|tidak menjamin)\b',
 r'\b(?:daftar sekarang|login daftar|daftar login|main sekarang|gabung sekarang|daftar akun|join now)\b',
 r'\b(?:depo|deposit|withdraw|setoran|pasang taruhan|bonus new member|klaim bonus|freespin)\b',
 r'\b(?:gacor|maxwin|jackpot|togel|slot|taruhan|casino|kasino)\b',
 r'\b(?:gampang menang|mudah menang|pasti menang|anti blokir|link alternatif|bocoran pola)\b'
]

def contexts(series):
 return csr_matrix(np.array([[min(4,len(re.findall(c,t))) / 2 for c in CUES] for t in series],dtype=np.float32))

def label_rows(d,review):
 dev=d[d.split.isin(['latih','validasi'])].merge(review[['id','versi','label_AI_dev']],on=['id','versi'],how='left',validate='one_to_one')
 assert len(dev.label_AI_dev.dropna())==len(review)
 dev['target']=dev.label_AI_dev.fillna(dev.ref)
 train=dev[(dev.split=='latih') & dev.target.isin(CLASSES)].copy()
 valid=dev[(dev.split=='validasi') & dev.target.isin(CLASSES)].copy()
 # Equal total weight for archival (manually read by AI) and newly collected validation sets.
 selected=valid[(valid.label_AI_dev.notna()) | (valid.wave=='crawl_baru')].copy()
 weight=selected.groupby('wave').id.transform('size').rdiv(1.)
 return train,valid,selected,weight

class Features:
 def __init__(self,name):
  self.name=name
  self.word=TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=24000,sublinear_tf=True,dtype=np.float32)
  self.char=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),min_df=3,max_features=30000,sublinear_tf=True,dtype=np.float32)
 def matrix(self,d,fit=False):
  text=(d.sig_title+' '+d.template if 'masked' in self.name else d.title_clean+' '+d.fit_text).str.slice(0,3200)
  transform=lambda v:v.fit_transform(text) if fit else v.transform(text)
  parts=[transform(self.word)]
  if 'char' in self.name:parts.append(transform(self.char))
  if 'cues' in self.name:parts.append(contexts(text))
  return hstack(parts,format='csr')

def metrics(y,p,weights=None):
 cm=confusion_matrix(y,p,labels=CLASSES)
 pr,rec,f,s=precision_recall_fscore_support(y,p,labels=CLASSES,zero_division=0,sample_weight=weights)
 return dict(n=len(y),tn=int(cm[0,0]),fp=int(cm[0,1]),fn=int(cm[1,0]),tp=int(cm[1,1]),
             precision_neg=pr[0],recall_neg=rec[0],f1_neg=f[0],precision_pos=pr[1],
             recall_pos=rec[1],f1_pos=f[1],accuracy=np.average(np.asarray(y)==np.asarray(p),weights=weights),
             macro_f1=float(np.mean(f)) if len(set(y))==2 else None)

def predict(scores,threshold):return np.where(scores>=threshold,CLASSES[1],CLASSES[0])

def estimator(name,c):
 if name=='LR':return LogisticRegression(C=c,class_weight='balanced',solver='liblinear',random_state=42,max_iter=1000)
 return LinearSVC(C=c,class_weight='balanced',dual=True,random_state=42,max_iter=1500)

def experiment(data,labels,out):
 import sklearn
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 d=pd.read_csv(data,dtype=str,keep_default_na=False)
 review=pd.read_csv(labels,dtype=str)
 train,valid,sel,w=label_rows(d,review)
 for x,y in [(train,valid),(train,d[d.split.isin(['uji_panel','audit_lama'])]),(valid,d[d.split.isin(['uji_panel','audit_lama'])])]:
  for col in ['id','grup','situs','sig_exact']:
   assert set(x[col]).isdisjoint(y[col]),col
 search=[]
 for rep in ['word','word_char','masked_word_char_cues']:
  features=Features(rep);a=features.matrix(train,fit=True);b=features.matrix(sel)
  for algo in ['LR','LinearSVC']:
   for c in [.5,2.]:
    clf=estimator(algo,c).fit(a,train.target);s=clf.decision_function(b)
    for threshold in [-.3,0.,.3]:
     p=predict(s,threshold)
     search.append(dict(rep=rep,algo=algo,C=c,threshold=threshold,
       validation_macro_f1=f1_score(sel.target,p,average='macro',sample_weight=w),
       archive_dev_f1=f1_score(sel.target[sel.wave=='arsip3000'],p[sel.wave=='arsip3000'],average='macro'),
       n_validation=len(sel)))
 grid=pd.DataFrame(search).sort_values('validation_macro_f1',ascending=False,kind='stable')
 grid.to_csv(out/'validation.csv',index=False)
 best=grid.iloc[0]; cfg=best[['rep','algo','C','threshold']].to_dict()
 freeze=dict(config=cfg,split_sha256=hashlib.sha256(d[['id','grup','split']].to_csv(index=False).encode()).hexdigest(),
             sklearn=sklearn.__version__,seed=42,n_train=len(train),n_validation_selection=len(sel),n_config=len(grid))
 (out/'pilihan_beku.json').write_text(json.dumps(freeze,indent=2))
 matrix=Features(cfg['rep']);clf=estimator(cfg['algo'],cfg['C']).fit(matrix.matrix(train,True),train.target)
 lookup=train.groupby('sumber_temuan').target.agg(lambda s:s.mode().iloc[0]);fallback=train.target.mode().iloc[0]
 reports=[]; biases=[]; sources=[]; errors=[]
 def score(name,x,y,source=False):
  s=clf.decision_function(matrix.matrix(x));p=predict(s,cfg['threshold'])
  reports.append(dict(panel=name,**metrics(y,p)))
  if not source:return
  source_pred=x.sumber_temuan.map(lookup).fillna(fallback)
  biases.append(dict(panel=name,metode='mayoritas_sumber_dipelajari_latih',**metrics(y,source_pred)))
  inv=x.groupby('grup').id.transform('size').rdiv(1.)
  biases.append(dict(panel=name,metode='model_bobot_setara_per_grup',**metrics(y,p,inv)))
  # Oracle descriptive upper bound for a lookup of a single source in this sample only.
  prior=pd.DataFrame({'sumber':x.sumber_temuan,'y':y}).groupby('sumber').y.agg(lambda a:a.mode().iloc[0])
  biases.append(dict(panel=name,metode='mayoritas_sumber_orakel_deskriptif',**metrics(y,x.sumber_temuan.map(prior))))
  for src in sorted(set(x.sumber_temuan)):
   m=x.sumber_temuan==src;sources.append(dict(panel=name,sumber=src,**metrics(y[m],p[m])))
  for k in ['promosi','nonpromosi']:
   wrong=(p!=np.array(y)) & (np.array(y)==k)
   for flag,pat in [('ajakan_akses',CUES[4]),('transaksi_bonus',CUES[5]),('kosakata_taruhan',CUES[6]),('penjelasan',CUES[3])]:
    errors.append(dict(panel=name,acuan=k,indikator=flag,jumlah=int(x.fit_text[wrong].str.contains(pat).sum()),total_salah=int(wrong.sum())))
 score('latih',train,train.target)
 score('validasi_semua_campuran',valid,valid.target)
 m=sel.wave=='arsip3000';score('validasi_arsip_ditelaah',sel[m],sel[m].target)
 for name in ['uji_panel','audit_lama']:
  x=d[d.split==name];score(name,x,x.ref,True)
 pd.DataFrame(reports).to_csv(out/'metrik.csv',index=False)
 pd.DataFrame(biases).to_csv(out/'diagnostik.csv',index=False)
 pd.DataFrame(sources).to_csv(out/'per_sumber.csv',index=False)
 pd.DataFrame(errors).to_csv(out/'analisis_error.csv',index=False)
 print(grid.head(3).to_string(index=False));print(pd.DataFrame(reports).round(4).to_string(index=False))
 return freeze

if __name__=='__main__':
 import sys
 with threadpool_limits(limits=2):experiment(*sys.argv[1:])
