"""Dev-only follow-up. Accept only train/validation input; never score the test panel."""
import sys
from pathlib import Path
import pandas as pd
from model import Features,estimator,predict,metrics,label_rows
from threadpoolctl import threadpool_limits

def run(dev,first,second,out):
 d=pd.read_csv(dev,dtype=str,keep_default_na=False)
 assert set(d.split)=={'latih','validasi'}
 one=pd.read_csv(first);two=pd.read_csv(second);both=pd.concat([one,two])
 tr0,_,_,_=label_rows(d,one)
 tr,_,val,_=label_rows(d,both)
 val=val[val.wave=='arsip3000']
 out=Path(out);records=[]
 # Compare all candidates on identical reviewed archival validation rows.
 configurations=[('beku','word','LR',.5,-.3,1.,tr0),
 ('telaah','word','LR',.5,-.3,1.,tr),
 ('bobot_2','word','LR',.5,0.,2.,tr),('bobot_5','word','LR',.5,0.,5.,tr),
 ('konteks','masked_word_char_cues','LinearSVC',.5,0.,5.,tr),
 ('konteks_ambang','masked_word_char_cues','LinearSVC',.5,.3,5.,tr)]
 for title,rep,algo,c,threshold,k,x in configurations:
  ft=Features(rep);features=ft.matrix(x,True)
  # Emphasize the reviewed counterexamples in the training fold.
  w=(x.label_AI_dev.eq('nonpromosi')).astype(float)*(k-1)+1
  clf=estimator(algo,c).fit(features,x.target,sample_weight=w)
  p=predict(clf.decision_function(ft.matrix(val)),threshold)
  records.append(dict(varian=title,fitur=rep,algoritma=algo,bobot=k,ambang=threshold,**metrics(val.target,p)))
 pd.DataFrame(records).to_csv(out/'pengembangan_lanjutan.csv',index=False)
 print(pd.DataFrame(records)[['varian','n','macro_f1']].to_string(index=False))
if __name__=='__main__':
 with threadpool_limits(limits=2):run(*sys.argv[1:])
