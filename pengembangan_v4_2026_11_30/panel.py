"""Reserve supplemental out-of-baseline archived snapshots by a fixed hash."""
from pathlib import Path
import pandas as pd,hashlib,re,sys
from crawl import canon,norm,sha
def reserve(baseline,sources):
 b=pd.read_csv(baseline,keep_default_na=False)
 old=set(map(canon,b.url_akhir)); x=pd.concat([pd.read_csv(f,keep_default_na=False) for f in sources])
 x=x[x.outcome.eq('ok') & x.checked.ne('') & x.live_title.ne('') & x.doc.str.split().str.len().ge(20)].copy();x['url_akhir']=x.final_url.map(canon)
 x=x[x.url_akhir.ne('') & ~x.url_akhir.isin(old)].sort_values('checked').drop_duplicates('url_akhir',keep='last')
 x=x.rename(columns={'live_title':'judul','doc':'isi','checked':'diperiksa','source':'sumber_temuan'})
 x['id']=x.url_akhir.map(lambda s:sha(s.encode())[:20]);x['versi']=[sha((t+'\n'+s).encode()) for t,s in zip(x.judul,x.isi)]
 x['order']=x.id.map(lambda s:sha(('v4_panel_20261130'+s).encode()))
 return x.sort_values('order').head(120)[['id','url_akhir','judul','isi','versi','diperiksa','sumber_temuan']]
if __name__=='__main__':reserve(sys.argv[1],sys.argv[3:]).to_csv(sys.argv[2],index=False)
