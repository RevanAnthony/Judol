"""Manifest kandidat dari Crossref. Metadata indeks belum merupakan observasi."""
from pathlib import Path
import time,json,re,urllib.request,urllib.parse,concurrent.futures as cf
import pandas as pd
from collections import Counter
from urllib.parse import urlsplit
W=Path(__file__).resolve().parents[1];P=W/'private';P.mkdir(exist_ok=True)
queries=['judi online','perjudian online','judi daring','judi slot','promosi judi','judi bola','gambling Indonesia','permainan judi','perjudian togel','cashback keputusan pembelian','cashback promosi dompet digital','promo cashback diskon pengguna','bonus deposit perbankan','promosi bonus penjualan','bonus loyalitas pelanggan','undian berhadiah bank','promosi penjualan hadiah','taruhan olahraga','literasi digital judi','voucher cashback shopeepay','cashback QRIS Indonesia','promosi gratis ongkir cashback','promosi judi online media sosial']
hard=re.compile(r'\b(judi|perjudian|judol|gambling|togel|taruhan|cash\s?back|jackpot|undian|bonus|sports betting)\b',re.I)
def run(item):
 i,q=item;f=P/f'crossref_{i}.json'
 if not f.exists():
  url='https://api.crossref.org/works?'+urllib.parse.urlencode({'query.title':q,'rows':1000,'filter':'type:journal-article','select':'title,resource'})
  try:
   for attempt in range(3):
    try:
     with urllib.request.urlopen(url,timeout=60) as r:x=json.load(r)['message']['items']
     break
    except urllib.error.HTTPError as e:
     if e.code!=429 or attempt==2:raise
     time.sleep(max(4,int(e.headers.get('Retry-After','5'))))
   time.sleep(1.6)
   f.write_text(json.dumps(x))
  except Exception as e:print(q,str(e)[:100],flush=True);return []
 out=[]
 for r in json.loads(f.read_text()):
  t=' '.join(r.get('title',[]));u=r.get('resource',{}).get('primary',{}).get('URL','');h=urlsplit(u).hostname or ''
  # Only a publisher article endpoint, with contextually relevant Indonesian titles.
  if not (hard.search(t) and re.search(r'\b(terhadap|pada|pengaruh|analisis|perjudian|tindak|putusan|dalam|hukum|judi|pembelian|pengguna|keputusan|undian|tinjauan|perilaku)\b',t,re.I) and re.search('/article/(view|detail)/',u,re.I) and not re.search('slot|togel|casino|jackpot|trycloudflare|ngrok',h,re.I)):continue
  out.append((u,'jurnal',t))
 return out
if __name__=='__main__':
 rows=[]
 for s in ['kandidat_hard_negative_v3.csv','kandidat_hard_negative.csv']:
  d=pd.read_csv(W/'pengembangan_2026_11_30'/s,keep_default_na=False)
  rows.extend((r.url,getattr(r,'kelompok','manifest'),getattr(r,'alasan_pemilihan','')) for r in d.itertuples())
 with cf.ThreadPoolExecutor(1) as pool:
  for out in pool.map(run,enumerate(queries)):rows+=out
 d=pd.DataFrame(rows,columns=['url','konteks','petunjuk']).drop_duplicates('url');d.to_csv(P/'manifest.csv',index=False)
 c=Counter(urlsplit(u).hostname for u in d.url);print('candidates/hosts/capped',len(d),len(c),sum(min(i,5) for i in c.values()))
