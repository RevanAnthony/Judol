"""Reserve a blinded archive panel independent of the frozen 4,484 rows. No network."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from siapkan import site,sanitized,skeleton,digest,norm
from crawl import canon

def reserve(merged,archives,dest):
    old=pd.read_csv(merged,dtype=str,keep_default_na=False)
    raw=pd.concat([pd.read_csv(f,dtype=str,keep_default_na=False) for f in archives])
    raw=raw[raw.outcome.eq('ok') & raw.checked.ne('') & raw.live_title.ne('') & raw.doc.str.split().str.len().ge(20)].copy()
    raw['url']=raw.final_url.map(canon)
    raw=raw[raw.url.ne('') & ~raw.url.isin(old.url_akhir.map(canon))].sort_values('checked').drop_duplicates('url',keep='last')
    raw['situs']=raw.url.map(site)
    raw=raw[~raw.situs.isin(old.situs)].copy()
    raw['id']=raw.url.map(lambda t:digest(t)[:20])
    raw['blind_order']=raw.id.map(lambda t:digest('panel-bisnis-01/'+t))
    raw=raw.sort_values('blind_order')
    raw['title_clean']=raw.live_title.map(sanitized)
    text=[norm(t+' '+b) for t,b in zip(raw.live_title,raw.doc)]
    raw['fit_text']=[sanitized(t) for t in text]
    raw['template']=[skeleton(t) for t in text]
    raw['sig_title']=raw.live_title.map(skeleton)
    raw['exact']=[digest(t) for t in text]
    keys=['template','sig_title','exact']
    raw=raw[~raw.template.isin(old.template) & ~raw.exact.isin(old.sig_exact) & ~raw.sig_title.isin(old.sig_title)].drop_duplicates(['situs'])
    for key in keys:raw=raw.drop_duplicates(key)
    raw=raw.reset_index(drop=True)
    v=HashingVectorizer(n_features=2**20,ngram_range=(2,3),binary=True,alternate_sign=False,dtype=np.float32)
    x=v.transform(raw.template)
    overlap=(x @ v.transform(old.template).T).max(axis=1).toarray().ravel()
    prior=(x@x.T).toarray()
    eligible=[]
    for i,s in enumerate(overlap):
        if s>=.8 or (eligible and prior[i,eligible].max()>=.8):continue
        eligible.append(i)
    raw=raw.iloc[eligible].copy()
    # Include both informational and other phrasing without using labels or predictions.
    raw['stratum']=raw.title_clean.str.contains(r'\b(?:data|panduan|informasi|hasil|analisis|pengaruh|aturan|pelajari|memahami|tips|risiko|paito|rekap|keluaran|cara)\b')
    result=raw.groupby('stratum',group_keys=False).head(48).sort_values('blind_order')
    result[['id','situs','title_clean','fit_text','template','sig_title','stratum']].to_csv(dest,index=False)
    print('eligible and selected by title stratum',raw.stratum.value_counts().to_dict(),result.stratum.value_counts().to_dict())
if __name__=='__main__':reserve(sys.argv[1],sys.argv[3:],sys.argv[2])
