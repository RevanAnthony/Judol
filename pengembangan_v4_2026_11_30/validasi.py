"""Propose pages for blind review from actual archived HTML. No final labels here."""
import hashlib,sqlite3,re,sys
from pathlib import Path
import pandas as pd
from crawl import canon,norm,sha
topic=re.compile(r'(?i)\b(judi|perjudian|judol|togel|gambling|betting|cash\s?back|bonus|undian|jackpot|taruhan)\b')
purpose=re.compile(r'(?i)\b(penelitian|penyuluhan|sosialisasi|pengabdian|metode|menganalisis|mengkaji|this study|this research|research method|penegakan hukum|hasil kajian|edukasi|penindakan|tujuan kegiatan|mengetahui pengaruh|the purpose|kesadaran masyarakat|law enforcement|pelatihan|bertujuan|pencegahan)\b')
challenge=re.compile(r'(?i)guardian dome|checking your browser|verifying you are human|periksa.*keamanan|enable javascript and cookies|just a moment|verifikasi keamanan|domain suspended')
def candidates(db,baseline):
 d=pd.read_sql("select url as url_akhir,host,context as konteks,utc as diperiksa,version as versi,title as judul,body as isi,texthash as hash_teks from queue where status='ok' order by url",sqlite3.connect(db))
 b=pd.read_csv(baseline,keep_default_na=False);old=set(map(canon,b.url_akhir))
 d['id']=d.url_akhir.map(lambda u:sha(u.encode())[:20]);d['teks_deteksi']=[norm(t+' '+s) for t,s in zip(d.judul,d.isi)]
 d=d[~d.url_akhir.isin(old)&~d.hash_teks.isin(b.hash_teks)].drop_duplicates('hash_teks').copy()
 # Also compare the normalized article body on its own. The two collections used different field concatenation.
 d['body_hash']=d.isi.map(lambda s:sha(norm(s).encode()))
 d=d[~d.judul.str.contains(challenge)].drop_duplicates('body_hash')
 results=[]
 for r in d.itertuples():
  hit=topic.search(r.judul+' '+r.isi);m=purpose.search(r.isi)
  if not hit:continue
  sentences=re.split(r'(?<=[.!?])\s+',r.isi)
  relevant=next((s for s in sentences if topic.search(s) and purpose.search(s)),None) or next((s for s in sentences if topic.search(s)),r.isi)
  # Avoid references/menu masquerading as an abstract; reviewer can inspect full snapshot.
  snippet=relevant[:600]
  results.append({**r._asdict(),'bukti':snippet,'modus':'tujuan_ditemukan' if m else 'baca_konteks'})
 return pd.DataFrame(results).drop(columns='Index').sort_values('id')
if __name__=='__main__':candidates(*sys.argv[1:3]).to_csv(sys.argv[3],index=False)
