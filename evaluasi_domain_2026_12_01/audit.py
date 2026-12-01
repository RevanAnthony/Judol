"""Audit acuan lama terhadap penilai pertama; masukan dan ID tetap privat."""
import sys
import pandas as pd
from pathlib import Path

def audit(manifest, archive, ratings, out):
    read=lambda f:pd.read_csv(f,dtype=str,keep_default_na=False)
    old=read(archive)[['id','ref','tipe_acuan','split']]
    master=read(manifest)[['id','grup','domain','label','mutu','jenis']]
    labels=read(ratings)
    x=labels.merge(master,on=['jenis','id'],validate='one_to_one',how='left')
    assert len(x)==x.id.nunique()==x.grup.nunique()==x.domain.nunique()==30
    x=x.merge(old,on='id',how='left',validate='one_to_one')
    arch=x.jenis.eq('arsip3000')
    assert x.loc[arch,'split'].eq('latih').all() and x.loc[arch,'tipe_acuan'].eq('aturan lemah').all()
    x['acuan_sebelum']=x.ref.where(arch,x.label)
    assert set(x.acuan_sebelum)==set(x.label_penilai_1)=={'promosi','nonpromosi'}
    x['sesuai']=x.acuan_sebelum.eq(x.label_penilai_1)
    out=Path(out);out.mkdir(exist_ok=True,parents=True)
    x.to_csv(out/'audit_PRIVATE.csv',index=False)
    summary=x.groupby(['jenis','acuan_sebelum','label_penilai_1']).size().rename('jumlah').reset_index()
    summary.to_csv(out/'audit_agregat.csv',index=False)
    print(summary.to_string(index=False))
if __name__=='__main__':audit(*sys.argv[1:])
