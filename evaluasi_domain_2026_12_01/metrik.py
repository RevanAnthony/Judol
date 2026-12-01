"""Estimasi per halaman, dengan bootstrap seluruh komponen sebagai blok."""
from statistics import NormalDist
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

CLASSES = ['nonpromosi','promosi']

def wilson(k,n):
    if n == 0:
        return (None,None)
    z = NormalDist().inv_cdf(.975)
    p = k/n
    den = 1+z*z/n
    mid = (p+z*z/(2*n))/den
    half = z*(p*(1-p)/n+z*z/(4*n*n))**.5/den
    return max(0,mid-half),min(1,mid+half)

def report(df, draws=5000, seed=73):
    if not df.id.is_unique or df.grup.isna().any() or df.grup.astype(str).str.strip().eq('').any():
        raise ValueError('Butuh satu prediksi per ID dan komponen terisi')
    if set(df.label)!=set(CLASSES) or not set(df.prediksi)<=set(CLASSES):
        raise ValueError('Panel biner wajib memuat kedua kelas')
    mats = np.array([confusion_matrix(g.label,g.prediksi,labels=CLASSES)
                     for _,g in df.groupby('grup')])
    cm = mats.sum(axis=0)
    def macro(m):
        return np.mean(2*m.diagonal()/(m.sum(axis=0)+m.sum(axis=1)))
    rng = np.random.default_rng(seed)
    boot = []
    for _ in range(draws):
        sample = mats[rng.integers(len(mats),size=len(mats))].sum(axis=0)
        if (sample.sum(axis=1)>0).all():
            boot.append(macro(sample))
    result = {'cm':cm.tolist(),'macro_f1':macro(cm),'grup':len(mats),
              'bootstrap_valid':len(boot),'bootstrap_total':draws,
              'ci_macro':np.quantile(boot,[.025,.975]).tolist() if boot and len(mats)>1 else None}
    for i,name in enumerate(CLASSES):
        k = int(cm[i,i])
        result[name] = {}
        for metric,n in [('recall',int(cm[i].sum())),('precision',int(cm[:,i].sum()))]:
            result[name][metric] = {'k':k,'n':n,'nilai':k/n if n else None,'wilson':wilson(k,n)}
    return result

def report_gold(manifest_once, predictions, freeze_ids, min_groups=93):
    """Penilai independen menjalankan setelah prediksi dan daftar ID dikunci."""
    if not manifest_once.id.is_unique or not predictions.id.is_unique:
        raise ValueError('Gunakan satu manifest unik, satu prediksi per halaman')
    gold = manifest_once[manifest_once['set'].eq('gold')].copy()
    if len(set(freeze_ids))!=len(freeze_ids) or set(gold.id)!=set(freeze_ids) or set(predictions.id)!=set(freeze_ids):
        raise ValueError('Cakupan prediksi harus sama dengan daftar penilaian beku')
    if gold.empty or not gold.mutu.eq('manusia').all() or not gold.reservasi.eq('gold_baru').all():
        raise ValueError('Panel harus berisi label manusia dari reservasi baru')
    counts = gold.groupby('label').grup.nunique().reindex(CLASSES,fill_value=0)
    if counts.min()<min_groups:
        raise ValueError('Grup independen per kelas masih kurang')
    return report(gold.merge(predictions[['id','prediksi']],on='id',validate='one_to_one'))
