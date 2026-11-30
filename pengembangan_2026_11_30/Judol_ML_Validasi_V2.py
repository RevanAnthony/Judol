import zipfile, hashlib, json, argparse
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.svm import LinearSVC
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import f1_score, accuracy_score, confusion_matrix, precision_recall_fscore_support
from sklearn.metrics.pairwise import cosine_similarity
from threadpoolctl import threadpool_limits

def metric(y,p):
    pr,rc,f,_=precision_recall_fscore_support(y,p,labels=[0,1],zero_division=0)
    return dict(n=len(y),macro_f1=float(f.mean()),accuracy=float(accuracy_score(y,p)),precision_promosi=float(pr[1]),recall_promosi=float(rc[1]),f1_nonpromosi=float(f[0]),f1_promosi=float(f[1]),confusion_matrix=confusion_matrix(y,p,labels=[0,1]).tolist())

def run(source,out,final_csv=None,audit_csv=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(source) as z:
        read=lambda n:pd.read_csv(z.open(n),keep_default_na=False,dtype={'id':str,'versi':str})
        pre=read('preprocessing.csv');rv=read('review_halaman.csv');au=read('audit_deteksi.csv');ca=read('studi_kasus_kampus.csv');pairs=read('pasangan_teks.csv')
    d=pre.merge(rv[['id','versi','label_aturan']],on=['id','versi'],validate='one_to_one');assert len(d)==3000 and d.id.is_unique and d.url_akhir.is_unique
    parent=list(range(len(d)));lookup=dict(zip(d.id,range(len(d))))
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def union(i,j):parent[root(i)]=root(j)
    for col in ['situs','teks_deteksi']:
        seen={}
        for i,v in enumerate(d[col]):
            if v and v in seen:union(i,seen[v])
            elif v:seen[v]=i
    for a,b in zip(pairs.id_a,pairs.id_b):union(lookup[a],lookup[b])
    d['group']=[root(i) for i in range(len(d))]
    excluded=set(d.loc[d.id.isin(set(au.id)|set(ca.id)),'group']);e=d[~d.group.isin(excluded)].reset_index(drop=True)
    y=e.label_aturan.eq('indikasi promosi').astype(int).to_numpy();g=e.group.to_numpy();x=e.teks_deteksi.to_numpy()
    def split(x,y,g,k,seed):
        cand=list(StratifiedGroupKFold(n_splits=k,shuffle=True,random_state=seed).split(x,y,g))
        def quality(s):
            a,b=s;return abs(len(b)/len(y)-1/k)+abs(y[b].mean()-y.mean())+max(pd.Series(g[b]).value_counts())/len(b)
        a,b=min(cand,key=quality);assert not set(g[a])&set(g[b]);return a,b
    dev,test=split(x,y,g,5,42);it,iv=split(x[dev],y[dev],g[dev],4,43);tr,val=dev[it],dev[iv]
    def make(rep,alg):
        w=TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=30000,sublinear_tf=True,dtype=np.float32)
        f=w if rep=='word' else FeatureUnion([('word',w),('char',TfidfVectorizer(analyzer='char',ngram_range=(3,5),min_df=3,max_features=20000,sublinear_tf=True,dtype=np.float32))])
        c=LinearSVC(C=1,class_weight='balanced',random_state=42) if alg=='SVM' else LogisticRegression(C=2,class_weight='balanced',max_iter=500,random_state=42)
        return Pipeline([('features',f),('clf',c)])
    rows=[]
    with threadpool_limits(limits=2):
        for rep in ['word','word_char']:
            for alg in ['SVM','LR']:
                m=make(rep,alg);m.fit(x[tr],y[tr]);r=metric(y[val],m.predict(x[val]));rows.append(dict(rep=rep,alg=alg,**r));print('DEV',rep,alg,round(r['macro_f1'],4),flush=True)
        best=max(rows,key=lambda r:r['macro_f1']);m=make(best['rep'],best['alg']);m.fit(x[dev],y[dev]);pilot=metric(y[test],m.predict(x[test]));print('PILOT',pilot,flush=True)
    pd.DataFrame(rows).to_csv(out/'validasi_pilot.csv',index=False);pd.DataFrame([pilot]).to_csv(out/'test_pilot.csv',index=False)
    summary=dict(label='aturan otomatis; negatif = tidak ditandai, bukan ground truth',source_sha256=hashlib.sha256(Path(source).read_bytes()).hexdigest(),n_source=len(d),n_excluded_group=len(d)-len(e),n_train_dev=len(dev),n_test=len(test),n_train_tuning=len(tr),n_validation=len(val),groups_test=len(set(g[test])),largest_test_group=int(pd.Series(g[test]).value_counts().max()),selected={k:best[k] for k in ['rep','alg']},pilot=pilot,external_status='belum dijalankan')
    (out/'ringkasan.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
    if final_csv and audit_csv:
        clean=pd.read_csv(final_csv,keep_default_na=False,dtype={'id':str,'versi':str});audit=pd.read_csv(audit_csv,keep_default_na=False,dtype={'id':str,'versi':str})
        if not {'id','versi','label_final','uji_utama'}<=set(audit):raise ValueError('Audit harus memiliki id, versi, label_final, uji_utama yang sudah ditentukan dari metadata audit asli; jangan memilih berdasarkan skor.')
        flag=audit.uji_utama.astype(str).str.lower().isin(['1','true','ya']);a=audit[flag].merge(clean[['id','versi','teks_deteksi','situs','sumber_temuan']],on=['id','versi'],validate='one_to_one');assert len(a)==809
        a=a[a.label_final.str.lower().isin(['promosi','nonpromosi'])].copy();assert len(a)==805 and not set(a.id)&set(d.id)
        ey=a.label_final.str.lower().eq('promosi').astype(int).to_numpy();assert ey.sum()==462
        m=make(best['rep'],best['alg']);m.fit(x,y);pred=m.predict(a.teks_deteksi);result=[dict(scope='all_805_AI_reference',**metric(ey,pred))]
        unseen=(~a.situs.isin(set(e.situs))&~a.teks_deteksi.isin(set(e.teks_deteksi))).to_numpy()
        if unseen.sum():result.append(dict(scope='unseen_site_and_exact_text',**metric(ey[unseen],pred[unseen])))
        tf=TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=30000,sublinear_tf=True);base=tf.fit_transform(x);mx=cosine_similarity(tf.transform(a.teks_deteksi),base).max(axis=1);mask=unseen&(mx<.90)
        if mask.sum():result.append(dict(scope='unseen_site_exact_cosine_lt_090',**metric(ey[mask],pred[mask])))
        for s in sorted(a.sumber_temuan.unique()):
            mask=a.sumber_temuan.eq(s).to_numpy();result.append(dict(scope='source:'+s,**metric(ey[mask],pred[mask])))
        pd.DataFrame(result).to_csv(out/'evaluasi_eksternal_AI.csv',index=False);summary.update(external_status='evaluated against AI reference, not human ground truth',external_results=result);(out/'ringkasan.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',default='ml_validasi_v2');p.add_argument('--final-csv');p.add_argument('--audit-csv');a=p.parse_args();run(a.source,a.out,a.final_csv,a.audit_csv)
