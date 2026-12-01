"""Audit kandidat pemakaian ulang V4 terhadap semesta URL V6. Input tetap privat."""
import sys,pandas as pd
from crawl import canon,norm
from siapkan import site,skeleton
from sklearn.feature_extraction.text import HashingVectorizer
import numpy as np
def audit(base,hist,review,out):
 b=pd.read_csv(base,keep_default_na=False);b=b[b.gelombang=='arsip_3000']
 h=pd.read_csv(hist,keep_default_na=False)
 old=pd.concat([pd.DataFrame({'url':b.url_akhir,'text':b.teks_deteksi}),pd.DataFrame({'url':h.final_url,'text':h.live_title+' '+h.doc})]);old.url=old.url.map(canon)
 assert old.url.nunique()==3532 and len(set(h.final_url.map(canon))-set(b.url_akhir.map(canon)))==532
 g=pd.read_csv(review,keep_default_na=False).query("keputusan=='nonpromosi'").copy()
 g['url_sama']=g.url_akhir.map(canon).isin(old.url);g['domain_sama']=g.url_akhir.map(site).isin(old.url.map(site));g['teks_sama']=g.teks_deteksi.map(norm).isin(old.text.map(norm))
 v=HashingVectorizer(n_features=2**20,ngram_range=(2,3),alternate_sign=False,binary=True,dtype=np.float32)
 m=v.transform(g.teks_deteksi.map(skeleton))@v.transform(old.text.map(skeleton)).T
 g['templat_mirip']=m.max(axis=1).toarray().ravel()>=.8
 g.groupby('konteks').agg(ditelaah=('id','size'),url_sama=('url_sama','sum'),domain_sama=('domain_sama','sum'),teks_sama=('teks_sama','sum'),templat_mirip=('templat_mirip','sum')).to_csv(out)
if __name__=='__main__':audit(*sys.argv[1:])
