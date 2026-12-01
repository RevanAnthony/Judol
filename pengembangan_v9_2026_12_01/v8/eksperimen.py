import re,unicodedata,hashlib,json,ctypes,ctypes.util,zipfile,sys
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer,HashingVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import confusion_matrix,precision_recall_fscore_support
from threadpoolctl import threadpool_limits
from urllib.parse import urlsplit
B=Path(sys.argv[1] if len(sys.argv)>1 else '/mnt/data'); O=Path(sys.argv[2] if len(sys.argv)>2 else B/'Judol_V8_Hasil_PRIVATE'); O.mkdir(exist_ok=True,parents=True)
P,N='promosi','nonpromosi'; CL=[N,P]; seed=42
lib=ctypes.CDLL(ctypes.util.find_library('psl') or 'libpsl.so.5');lib.psl_builtin.restype=ctypes.c_void_p;lib.psl_registrable_domain.argtypes=[ctypes.c_void_p,ctypes.c_char_p];lib.psl_registrable_domain.restype=ctypes.c_char_p;ctx=lib.psl_builtin()
def site(u):
 h=urlsplit(u).hostname or '';r=lib.psl_registrable_domain(ctx,h.encode());return r.decode() if r else h
def urlkey(u):
 p=urlsplit(u);return (p.hostname or '').lower().removeprefix('www.')+p.path.rstrip('/')+('?' + p.query if p.query else '')
link=re.compile(r'https?://\S+|www\.\S+|\b[\w.+-]+@[\w.-]+\.\w+|\b(?:[a-z0-9-]+\.)+(?:com|id|org|net|edu|io|co|gov|ac|info|biz)\b(?:/\S*)?',re.I)
def sanitize(t):return ' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',link.sub(' ',str(t))).casefold()))
brand=re.compile(r'\b(?:[a-z]*\d+[a-z\d]*|[a-z]+(?:toto|togel|slot|bet|win))\b',re.I)
def skeleton(t):return ' '.join(brand.sub(' ',sanitize(t)).split())
with zipfile.ZipFile(B/'results (21).zip') as z:a=pd.read_csv(z.open('hasil_crawl_nonpromosi_v3_1_pilot/nonpromosi_candidates.csv'),keep_default_na=False)
b=pd.read_csv(B/'pilot_results20/hasil_crawl_nonpromosi_v3_pilot/nonpromosi_candidates.csv',keep_default_na=False)
a['batch']='V3.1';b['batch']='V3';c=pd.concat([a,b],ignore_index=True);c['url_key']=c.url.map(urlkey);c['decision']='';c.loc[c.url_key.duplicated(),'decision']='duplikat URL';c['title_review']=c.judul;c['abstract_clean']='';c['label_ai_review']='';c['site_group']=c.url.map(site)
for i,r in c[c.decision.eq('')].iterrows():
 t=r.teks_deteksi;title=r.judul
 if not title or 'QUICK MENU' in t[:120]:c.loc[i,'decision']='karantina ekstraksi';continue
 if title=='Darma Loka Journal - Open Access Law Journal':title=t[len(title):].split(' Authors ',1)[0].strip();c.loc[i,'title_review']=title
 m=re.search(r'\b(?:abstract|abstrak)\s*:?\s+',t,re.I)
 if not m:c.loc[i,'decision']='karantina tanpa abstrak';continue
 body=re.split(r'\b(?:Downloads|Unduhan|References|Referensi|Daftar Pustaka|Article Details|Published|Diterbitkan|Lisensi|Copyright|How to cite|Cara mengutip|Author Biography|Kata Kunci|Keywords|Rincian Artikel|Authors)\b|##submission\.|\b(?:Abstract|Abstrak)\s*:',t[m.end():],maxsplit=1,flags=re.I)[0].strip()
 j=body.casefold().find(title.casefold());body=body[:j].strip() if j>50 else body
 c.loc[i,'abstract_clean']=body
 if len(body.split())<45:c.loc[i,'decision']='karantina teks pendek';continue
 c.loc[i,'decision']='kandidat nonpromosi';c.loc[i,'label_ai_review']=N;c.loc[i,'jenis_sampel']='hard_negative' if re.search(r'\b(?:judi|perjudian|gambling|judol|togel)\b',title+' '+body,re.I) else 'general_negative'
q=c[c.decision.eq('kandidat nonpromosi')].copy();q['title_key']=q.title_review.map(sanitize);q['doi']=q.teks_deteksi.str.extract(r'(?i)(\b10\.\d{4,9}/[^\s<>]+)')[0].fillna('').str.rstrip('.,;)').str.lower();q['abstract_key']=q.abstract_clean.map(sanitize)
for col in ['title_key','doi','abstract_key']:
 dup=q[col].ne('')&q[col].duplicated();c.loc[q.index[dup],'decision']='duplikat artikel '+col;q=q[~dup]
d=pd.read_csv(B/'Judol_V6_Rekonstruksi/partition_PRIVATE.csv',dtype=str,keep_default_na=False);r=pd.read_csv(B/'Judol_V6_Rekonstruksi/label_AI_V6_PRIVATE.csv',dtype=str,keep_default_na=False);d=d.merge(r[['id','versi','label_AI']],on=['id','versi'],how='left',validate='one_to_one').fillna({'label_AI':''});d['weak']=d.label_aturan.eq('indikasi promosi')
old=pd.read_csv(B/'Audit_V6_3532_Label_Biner_AI.csv',dtype=str,keep_default_na=False);oldsite=set(old.url_akhir.map(site));oldurl=set(old.url_akhir.map(urlkey));oldhash=set(old.hash_teks_rekonstruksi);oldtext=set(old.teks_deteksi.map(sanitize));oldtitle=set(old.judul.map(sanitize))
for i,x in q.iterrows():
 if x.url_key in oldurl or x.hash_teks in oldhash or sanitize(x.teks_deteksi) in oldtext or x.title_key in oldtitle or x.site_group in oldsite:c.loc[i,'decision']='karantina overlap V6'
q=c[c.decision.eq('kandidat nonpromosi')].copy();q['clean']=q.abstract_clean.map(sanitize);q['title_clean']=q.title_review.map(sanitize)
with threadpool_limits(limits=2):
 h=HashingVectorizer(n_features=2**20,ngram_range=(2,3),binary=True,alternate_sign=False,dtype=np.float32);oldX=h.transform(old.teks_deteksi.map(skeleton));newX=h.transform(q.abstract_clean.map(skeleton));sim=np.asarray((newX@oldX.T).max(axis=1).toarray()).ravel()
c.loc[q.index,'max_cosine_old']=sim;bad=q.index[sim>=.8];c.loc[bad,'decision']='karantina near duplicate V6';q=q.drop(bad)
sites=sorted(q.site_group.unique(),key=lambda s:hashlib.sha256(('V8-42-'+s).encode()).hexdigest());held=[];total=0
for s in sites:
 if total>=.2*len(q):break
 held.append(s);total+=int(q.site_group.eq(s).sum())
q['split_new']=np.where(q.site_group.isin(held),'stress_negative','train_new');c.loc[q.index,'split_new']=q.split_new;n=q[q.split_new=='train_new'].copy();stress=q[q.split_new=='stress_negative'].copy()
t=d[d.split=='train'].reset_index(drop=True);v=d[(d.split=='validation')&d.label_AI.isin(CL)].reset_index(drop=True);z=d[(d.split=='test')&d.label_AI.isin(CL)].reset_index(drop=True)
assert len(z)==99 and len(v)==81
for col in ['id','group','site_group','hash_teks_rekonstruksi']:assert set(t[col]).isdisjoint(d.loc[d.split!='train',col])
assert set(n.site_group).isdisjoint(stress.site_group) and set(n.site_group).isdisjoint(d.site_group)
if len(n) and len(stress):
 s=(h.transform(n.abstract_clean.map(skeleton))@h.transform(stress.abstract_clean.map(skeleton)).T).max(axis=1).toarray().ravel();bad=n.index[s>=.8];c.loc[bad,'decision']='karantina near duplicate stress';n=n.drop(bad);q=q.drop(bad)
anchor=t.label_AI.isin(CL);wp=t.label_AI.eq('')&t.weak;eligible=t.label_AI.ne('kurang konteks');mask=anchor|wp
train=t[mask].copy();train['y']=np.where(train.label_AI.isin(CL),train.label_AI,P);train['w']=np.where(train.label_AI.isin(CL),1.,.2)
new=n.copy();new['y']=N;new['w']=.5;new['group']='new:'+new.site_group

def txt(df):return (df.title_clean+' '+df.clean).str.slice(0,3200).to_numpy()
def weights(df):
 w=df.w.to_numpy(dtype=float)/np.sqrt(df.groupby('group').group.transform('size').to_numpy());y=df.y.to_numpy()
 for k in CL:w[y==k]/=w[y==k].sum()
 return w*len(w)/w.sum()
def met(y,p):
 cm=confusion_matrix(y,p,labels=CL);pr,rc,f,s=precision_recall_fscore_support(y,p,labels=CL,zero_division=0);return dict(n=int(len(y)),neg=int(s[0]),pos=int(s[1]),tn=int(cm[0,0]),fp=int(cm[0,1]),fn=int(cm[1,0]),tp=int(cm[1,1]),precision_neg=float(pr[0]),recall_neg=float(rc[0]),f1_neg=float(f[0]),precision_pos=float(pr[1]),recall_pos=float(rc[1]),f1_pos=float(f[1]),macro_f1=float(f.mean()) if min(s)>0 else None,accuracy=float(np.mean(np.array(y)==np.array(p))))
def boot(y,p):
 rng=np.random.default_rng(seed);y=np.array(y);p=np.array(p);ix=rng.integers(0,len(y),(1000,len(y)));a=y[ix];b=p[ix];tn=((a==N)&(b==N)).sum(1);fp=((a==N)&(b==P)).sum(1);fn=((a==P)&(b==N)).sum(1);tp=((a==P)&(b==P)).sum(1);m=(tp+fn>0)&(tn+fp>0);rr=tp+fn>0
 f=lambda x:[float(u) for u in np.quantile(x,[.025,.975])] if len(x) else None
 return f(.5*(2*tp[m]/(2*tp[m]+fp[m]+fn[m])+2*tn[m]/(2*tn[m]+fp[m]+fn[m]))),f(tp[rr]/(tp[rr]+fn[rr]))
results=[];preds=z[['id','versi','gelombang','sumber_temuan','label_AI']].copy()
with threadpool_limits(limits=2):
 for name,extra in [('V6_replikasi',False),('V8_tambah_negatif',True)]:
  fit=pd.concat([train,new],ignore_index=True) if extra else train;voc=pd.concat([t[eligible],new],ignore_index=True) if extra else t[eligible]
  ve=TfidfVectorizer(analyzer='char_wb',ngram_range=(2,5),min_df=3,max_features=30000,sublinear_tf=True,dtype=np.float32);ve.fit(txt(voc));model=SGDClassifier(loss='log_loss',alpha=.001,max_iter=2000,tol=1e-4,random_state=seed);model.fit(ve.transform(txt(fit)),fit.y,sample_weight=weights(fit));print(name,'trained',len(fit),flush=True)
  for panel,frame in [('validasi_V6',v),('uji_V6',z)]+[(k,z[z.gelombang==k]) for k in z.gelombang.unique()]+[('sumber:'+k,z[z.sumber_temuan==k]) for k in z.sumber_temuan.unique()]+[('stress_negatif_baru',stress)]:
   if not len(frame):continue
   y=frame.label_AI.to_numpy() if panel!='stress_negatif_baru' else np.repeat(N,len(frame));p=model.predict(ve.transform(txt(frame)));m=met(y,p);ci,rc=boot(y,p) if panel!='stress_negatif_baru' else (None,None);results.append(dict(model=name,panel=panel,**m,macro_ci95=ci,recall_promosi_ci95=rc));
   if panel=='uji_V6':preds[name]=p
  print(name,'evaluated',flush=True)
c.to_csv(O/'audit_100_PRIVATE.csv',index=False);q=c.loc[q.index].copy();q.to_csv(O/'kandidat_unik_PRIVATE.csv',index=False);preds.to_csv(O/'prediksi_uji_PRIVATE.csv',index=False);pd.DataFrame(results).to_csv(O/'metrik.csv',index=False)
summary=dict(raw=100,decision=c.decision.value_counts().to_dict(),accepted=len(q),train_new=len(n),stress_new=len(stress),domains=int(q.site_group.nunique()),hard=int(q.jenis_sampel.eq('hard_negative').sum()),general=int(q.jenis_sampel.eq('general_negative').sum()),train_old_pos=int(train.y.eq(P).sum()),train_old_neg=int(train.y.eq(N).sum()),held_domains=held,stress_hard=int(stress.jenis_sampel.eq('hard_negative').sum()),train_hard=int(n.jenis_sampel.eq('hard_negative').sum()),split_sha256=hashlib.sha256(d[['id','group','split']].to_csv(index=False).encode()).hexdigest(),results=results)
(O/'metrik.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False));print(json.dumps({k:v for k,v in summary.items() if k!='results'},ensure_ascii=False));print(pd.DataFrame(results)[['model','panel','n','neg','pos','tn','fp','fn','tp','macro_f1']].to_string(index=False))
