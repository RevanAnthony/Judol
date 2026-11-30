"""Merge immutable private inputs. Group before splitting; all thresholds fixed in advance."""
import argparse,ctypes,ctypes.util,hashlib,re,unicodedata,json
from urllib.parse import urlsplit
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from threadpoolctl import threadpool_limits
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def norm(s):return ' '.join(unicodedata.normalize('NFKC',str(s)).casefold().split())
def site(url):
 h=urlsplit(url).hostname or '';result=psl.psl_registrable_domain(ctx,h.encode())
 return result.decode() if result else h
psl=ctypes.CDLL(ctypes.util.find_library('psl') or 'libpsl.so.5');psl.psl_builtin.restype=ctypes.c_void_p
psl.psl_registrable_domain.argtypes=[ctypes.c_void_p,ctypes.c_char_p];psl.psl_registrable_domain.restype=ctypes.c_char_p;ctx=psl.psl_builtin()
link=re.compile(r'https?://\S+|www\.\S+|\b[\w.+-]+@[\w.-]+\.\w+|\b(?:[a-z0-9-]+\.)+(?:com|id|org|net|edu|io|co|gov|ac|info|biz)\b(?:/\S*)?',re.I)
brand=re.compile(r'\b(?:[a-z]*\d+[a-z\d]*|[a-z]+(?:toto|togel|slot|bet|win))\b',re.I)
publisher=re.compile(r'\b(?:antara(?:news)?|detik(?:news|com|finance|net|jatim|jabar|health)?|urlscan|tribratanews|kompas\.com)\b',re.I)
def sanitized(t):
 return ' '.join(re.findall(r'[^\W_]+',publisher.sub(' ',link.sub(' ',norm(t)))))
def skeleton(t):return ' '.join(brand.sub(' ',sanitized(t)).split())
def load(p):return pd.read_csv(p,keep_default_na=False,dtype=str)
def prepare(base,audit,neg,panel,pairs,olddev,output):
 out=Path(output);out.mkdir(exist_ok=True,parents=True)
 b=load(base);ar=load(audit);g=load(neg);p=load(panel)
 assert len(b)==3814 and b.id.is_unique and len(ar)==814 and ar.id.is_unique
 audit_key=ar[~ar.kelompok.eq('contoh awal 5') & ar.label_final.isin(['promosi','nonpromosi'])]
 assert len(audit_key)==805 and (audit_key.label_final=='promosi').sum()==462
 b=b.merge(ar[['id','versi','kelompok','label_final']],on=['id','versi'],how='left',validate='one_to_one',suffixes=('_lama','')).fillna('')
 b['wave']=np.where(b.gelombang.eq('arsip_3000'),'arsip3000','audit814')
 b['ref']=np.where(b.wave.eq('arsip3000'),np.where(b.label_aturan.eq('indikasi promosi'),'promosi','nonpromosi'),b.label_final)
 b['tipe_acuan']=np.where(b.wave.eq('arsip3000'),'aturan lemah','AI lama')
 g=g[g.keputusan.eq('nonpromosi')].copy();g['wave']='crawl_baru';g['ref']=g.keputusan;g['tipe_acuan']='AI baru';g['sumber_temuan']=g.sumber_akuisisi
 p['wave']='panel_arsip';p['ref']=p.label_AI;p['tipe_acuan']='AI panel';p['teks_deteksi']=[norm(t+' '+s) for t,s in zip(p.judul,p.isi)]
 d=pd.concat([b,g,p],ignore_index=True).fillna('').sort_values('id').reset_index(drop=True)
 assert d.id.is_unique and d.url_akhir.is_unique
 d['situs']=d.url_akhir.map(site);d['title_clean']=d.judul.map(sanitized);d['fit_text']=d.teks_deteksi.map(sanitized)
 d['template']=d.teks_deteksi.map(skeleton);d['sig_title']=d.judul.map(skeleton)
 d['sig_exact']=d.teks_deteksi.map(norm).map(digest)
 parent=list(range(len(d)))
 def root(i):
  while i!=parent[i]:parent[i]=parent[parent[i]];i=parent[i]
  return i
 def union(i,j):parent[root(i)]=root(j)
 for col in ['situs','sig_exact','sig_title','template']:
  seen={}
  for i,v in enumerate(d[col]):
   if not v or (col=='sig_title' and len(v.split())<5):continue
   if v in seen:union(i,seen[v])
   else:seen[v]=i
 lookup=dict(zip(d.id,d.index));pair=load(pairs)
 for a,bid in zip(pair.id_a,pair.id_b):union(lookup[a],lookup[bid])
 H=HashingVectorizer(n_features=2**20,ngram_range=(2,3),binary=True,alternate_sign=False,dtype=np.float32)
 x=H.transform(d.template);edges=0
 for start in range(0,len(d),90):
  sim=(x[start:start+90]@x.T).tocoo()
  for i,j in zip(sim.row[sim.data>=.80]+start,sim.col[sim.data>=.80]):
   if i<j:union(int(i),int(j));edges+=1
 d['grup']=[root(i) for i in d.index]
 d['grup']=d.groupby('grup').id.transform('min')
 # Precedence preserves entire test groups. No labels or scores used to assign development/holdout.
 new=d[d.wave.eq('crawl_baru')].sort_values(['diperiksa','id'])
 late=set(new.iloc[int(.80*len(new)):].grup);mid=set(new.iloc[int(.60*len(new)):int(.80*len(new))].grup)
 historical=set(d.loc[d.wave.eq('audit814'),'grup']); panel_groups=set(d.loc[d.wave.eq('panel_arsip'),'grup'])
 known=set(load(olddev).id)|{'209dfb6e3443f9f93d90','db85cceefc38682b30cd'}
 excluded=set(d.loc[d.id.isin(known),'grup'])
 def fold(r):
  if r.wave=='audit814':return 'audit_lama' if r.id in set_ids else 'bukan_uji'
  if r.wave=='panel_arsip':return 'uji_panel' if r.ref in ['promosi','nonpromosi'] and r.grup not in excluded else 'bukan_uji'
  if r.wave=='crawl_baru' and r.id in late_ids and r.grup not in excluded:return 'uji_panel'
  if r.grup in excluded|historical|panel_groups|late:return 'purge'
  if r.grup in mid or int(digest('dev'+r.grup)[:8],16)%5==0:return 'validasi'
  return 'latih'
 set_ids=set(audit_key.id);late_ids=set(new.iloc[int(.80*len(new)):].id)
 d['split']=[fold(r) for r in d.itertuples()]
 groups=lambda names:set(d[d.split.isin(names)].grup)
 for a,c in [(['latih'],['validasi','uji_panel','audit_lama']),(['validasi'],['uji_panel','audit_lama'])]:assert not groups(a)&groups(c)
 d.to_csv(out/'gabungan_PRIVATE.csv',index=False)
 meta={'hash_inputs':{Path(f).name:hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in [base,audit,neg,panel,pairs,olddev]},'n':len(d),'edges_cosine':edges,'edges_jaccard_archive':len(pair),'n_groups':d.grup.nunique(),'cut_60':new.iloc[int(.60*len(new))].diperiksa,'cut_80':new.iloc[int(.80*len(new))].diperiksa,'split_digest':digest(d[['id','grup','split']].to_csv(index=False)),'overlap_latih_valid_uji':0}
 (out/'integritas.json').write_text(json.dumps(meta,indent=2));print(pd.crosstab(d.split,[d.wave,d.ref]).to_string())
if __name__=='__main__':
 import sys
 with threadpool_limits(limits=2):prepare(*sys.argv[1:])
