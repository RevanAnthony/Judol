"""Verify private evidence and publish only aggregate tables."""
from pathlib import Path
import hashlib,gzip,json,sqlite3,sys
import pandas as pd
from crawl import norm
def run(db_file,review,merged,output):
 out=Path(output);out.mkdir(exist_ok=True,parents=True)
 with sqlite3.connect(db_file) as db:
  rows=db.execute('select url,status,version,texthash,title,body,raw from queue')
  evidence={}
  counts={}
  for u,status,version,h,t,body,raw in rows:
   counts[status]=counts.get(status,0)+1
   if status=='ok':
    assert hashlib.sha256(gzip.decompress(raw)).hexdigest()==version
    assert hashlib.sha256(norm(t+' '+body).encode()).hexdigest()==h
    evidence[u]=(version,h)
  total_hosts=db.execute('select count(distinct host) from queue').fetchone()[0]
  max_host=db.execute("select max(n) from (select count(*) n from queue where status!='pending' group by host)").fetchone()[0]
  assert max_host<=5
 d=pd.read_csv(merged,dtype=str,keep_default_na=False);g=d[d.wave=='crawl_baru']
 r=pd.read_csv(review,keep_default_na=False)
 for row in g.itertuples():assert evidence[row.url_akhir]==(row.versi,row.hash_teks)
 assert g.hash_teks.is_unique and g.body_hash.is_unique and g.judul_norm.is_unique
 assert set(g.id)==set(r[r.keputusan=='nonpromosi'].id)
 d.groupby(['split','wave','tipe_acuan','ref'],dropna=False).size().rename('n').to_csv(out/'partisi.csv')
 g.groupby('konteks').agg(halaman=('id','count'),host=('host','nunique'),domain=('situs','nunique')).to_csv(out/'konteks.csv')
 summary=dict(antrian=sum(counts.values()),host_antrian=total_hosts,percobaan=sum(counts.values())-counts.get('pending',0),tertunda=counts.get('pending',0),
              snapshot_terverifikasi=len(evidence),ditelaah=len(r),keputusan=r.keputusan.value_counts().to_dict(),
              negatif_baru=len(g),host_negatif=g.host.nunique(),domain_negatif=g.situs.nunique(),maks_per_host=max_host)
 (out/'crawl.json').write_text(json.dumps(summary,indent=2));print(summary)
if __name__=='__main__':run(*sys.argv[1:])
