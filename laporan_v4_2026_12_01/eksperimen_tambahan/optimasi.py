"""Train and select variants only on development data. Evaluate frozen pair on new panel."""
from pathlib import Path
import json,re,sys
import numpy as np,pandas as pd
from scipy.sparse import hstack,csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from threadpoolctl import threadpool_limits
from model import Features,estimator,predict,label_rows,metrics,CUES

def context_features(d):
    indicators=CUES+[
      r'\b(?:penulis|artikel|ulasan|disebut|uraian|rekap|informasi tentang|perbedaan|berdasarkan|menurut|riwayat|mitos|mengenal)\b',
      r'\b(?:member|raih|rasakan|nikmati|menangkan|gabung|bergabung|promo|bonus|daftarkan|layanan|terpercaya|menawarkan|terbaik)\b',
      r'\b(?:rb|ribu|rupiah|qris|ewallet|pulsa|withdrawal|minimal|setor|bet kecil)\b'
    ]
    words=[re.compile(p) for p in indicators]
    def count(t):
        n=max(1,len(t.split()))
        freq=np.array([len(c.findall(t)) for c in words])
        return np.r_[np.log1p(freq),np.minimum(3,100*freq/n)]
    return csr_matrix(np.array([np.r_[count(t),count(b[:3200])] for t,b in zip(d.title_clean,d.fit_text)]))
def run(data,first,second,out,panel=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    a=pd.read_csv(data,dtype=str,keep_default_na=False)
    d=a[a.split.isin(['latih','validasi'])].copy()
    review=pd.read_csv(first);r2=pd.read_csv(second)
    orig,_,_,_=label_rows(d,review)
    tr,_,val,_=label_rows(d,pd.concat([review,r2]))
    arch=val.wave.eq('arsip3000'); assert arch.sum()==154
    base=Features('word');baseline=estimator('LR',.5).fit(base.matrix(orig,True),orig.target)
    vec=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True,min_df=2,max_features=24000)
    txt=lambda z:(z.title_clean+' '+z.fit_text).str.slice(0,3200)
    x=vec.fit_transform(txt(tr));y=vec.transform(txt(val));c1=context_features(tr);c2=context_features(val)
    if panel is None:
        result=[]
        for scale in [0,.15,.5]:
            X=hstack([x,c1*scale]);V=hstack([y,c2*scale])
            for importance in [1,4,12]:
                weight=np.where(tr.label_AI_dev.eq('nonpromosi'),importance,1.)
                clf=estimator('LR',1.).fit(X,tr.target,sample_weight=weight);s=clf.decision_function(V)
                for threshold in [-.5,0,.5]:
                    pred=predict(s,threshold)
                    f=f1_score(val.target[arch],pred[arch],average='macro')
                    recall=(pred[~arch]=='nonpromosi').mean()
                    result.append(dict(scale=scale,importance=importance,threshold=threshold,macro_arsip=f,recall_baru=recall,objective=.9*f+.1*recall))
        grid=pd.DataFrame(result).sort_values('objective',ascending=False,kind='stable')
        grid.to_csv(out/'validasi.csv',index=False)
        cfg=grid.iloc[0].to_dict();cfg['n_latih']=len(tr);cfg['n_validasi_arsip']=int(arch.sum())
        cfg['baseline_validasi']=metrics(val.target[arch],predict(baseline.decision_function(base.matrix(val[arch])),-.3))['macro_f1']
        (out/'konfigurasi_beku.json').write_text(json.dumps(cfg,indent=2));print(cfg);return
    cfg=json.loads((out/'konfigurasi_beku.json').read_text())
    z=pd.read_csv(panel,dtype=str,keep_default_na=False)
    assert set(z.situs).isdisjoint(a.situs) and z.id.is_unique
    z=z[z.label.isin(['promosi','nonpromosi'])].copy()
    preds={'V4':predict(baseline.decision_function(base.matrix(z)),-.3)}
    scale=cfg['scale'];importance=cfg['importance']
    clf=estimator('LR',1.).fit(hstack([x,c1*scale]),tr.target,sample_weight=np.where(tr.label_AI_dev.eq('nonpromosi'),importance,1.))
    preds['Kandidat']=predict(clf.decision_function(hstack([vec.transform(txt(z)),context_features(z)*scale])),cfg['threshold'])
    result=pd.DataFrame([dict(model=k,**metrics(z.label,p)) for k,p in preds.items()])
    result.to_csv(out/'uji_arsip_baru.csv',index=False);print(result.round(4).to_string(index=False))
if __name__=='__main__':
    with threadpool_limits(limits=2):run(*sys.argv[1:])
