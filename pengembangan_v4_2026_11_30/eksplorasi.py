"""Exploration of all snapshots, isolated from the supervised fit and selection."""
import itertools,re,json,sys
from collections import Counter
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer,CountVectorizer
from sklearn.preprocessing import normalize
from sklearn.metrics import silhouette_score
from threadpoolctl import threadpool_limits
from model import CUES

def run(data,out):
 out=Path(out);d=pd.read_csv(data,keep_default_na=False,dtype=str)
 v=TfidfVectorizer(min_df=3,max_features=16000,dtype=np.float32)
 x=v.fit_transform(d.fit_text.str.slice(0,3200))
 z=normalize(TruncatedSVD(n_components=48,random_state=42).fit_transform(x))
 labels=MiniBatchKMeans(n_clusters=24,batch_size=256,n_init=8,random_state=42).fit_predict(z)
 pd.crosstab(pd.Series(labels,name='cluster'),d.wave).to_csv(out/'cluster_gelombang.csv')
 sil=silhouette_score(z,labels,sample_size=1200,random_state=42)
 # Exact Jaccard of title word sets, streamed in blocks; exclude very short titles.
 tokens=CountVectorizer(binary=True,dtype=np.int32).fit_transform(d.title_clean)
 lengths=np.asarray(tokens.sum(axis=1)).ravel();pairs=together=0
 for start in range(0,len(d),100):
  overlap=(tokens[start:start+100]@tokens.T).tocoo();i=overlap.row+start;j=overlap.col
  keep=(i<j)&(lengths[i]>=5)&(lengths[j]>=5)&(4*overlap.data>=3*(lengths[i]+lengths[j]-overlap.data))
  pairs+=int(keep.sum());together+=int((labels[i[keep]]==labels[j[keep]]).sum())
 names=['penelitian','pencegahan','ritel','penjelasan','ajakan_akses','transaksi_bonus','kosakata_taruhan','janji_akses']
 compiled=[re.compile(c) for c in CUES]
 transactions=[frozenset(k for k,c in zip(names,compiled) if c.search(t)) for t in d.fit_text]
 frequent={};prev={():len(d)}
 for size in [1,2,3]:
  current={}
  for s in itertools.combinations(sorted(names),size):
   if size>1 and any(k not in prev for k in itertools.combinations(s,size-1)):continue
   count=sum(set(s)<=t for t in transactions)
   if count/len(d)>=.05:current[s]=count
  frequent.update(current);prev=current
 rules=[]
 for item,n in frequent.items():
  for b in item if len(item)>1 else ():
   a=tuple(k for k in item if k!=b);conf=n/frequent[a];lift=conf/(frequent[b,]/len(d))
   if conf>=.70 and lift>=1.15:rules.append(dict(jika=' + '.join(a),maka=b,support=n/len(d),confidence=conf,lift=lift))
 pd.DataFrame(rules,columns=['jika','maka','support','confidence','lift']).to_csv(out/'aturan_apriori.csv',index=False)
 obj=dict(halaman=len(d),k=24,silhouette_sampel_1200=float(sil),pasangan_jaccard_judul=pairs,pasangan_satu_cluster=together,aturan_apriori=len(rules))
 (out/'eksplorasi.json').write_text(json.dumps(obj,indent=2));print(obj)
if __name__=='__main__':
 with threadpool_limits(limits=2):run(*sys.argv[1:])
