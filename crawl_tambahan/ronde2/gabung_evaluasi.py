"""Terapkan anotasi ronde 2 dan evaluasi satu kali dengan baseline yang beku."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'evaluasi_domain_2026_12_01'))
from metrik import report, wilson
from crawl_ronde2 import add_text, audit, domain, load_old, read_rows, write_rows

MODEL_SHA = '9c60bc161f0799ed2d3f862b2c1005b0ee37be5a03120c5ba2589ec07e7281da'
THRESHOLD = 0.25
SETS = {'uji_baru_np', 'uji_baru_promosi', 'latih'}


def index_rows(path, fields):
    rows = read_rows(path, ('id', *fields))
    indexed = {r['id']:r for r in rows}
    if len(indexed) != len(rows) or '' in indexed:
        raise ValueError(f'ID kosong atau berulang di {path}')
    return indexed


def combine(snapshots, frozen, review, old, index, *, skip_unreviewed_train=False):
    if set(snapshots) != set(frozen) or set(snapshots) != set(review):
        raise ValueError('ID snapshot, manifest beku, dan lembar anotasi berbeda')
    if len({r['domain'] for r in frozen.values()}) != len(frozen):
        raise ValueError('Domain berulang di manifest')
    accepted, discarded = [], []
    for identifier, locked in frozen.items():
        row, entry = snapshots[identifier], review[identifier]
        split, site = locked['peruntukan'], locked['domain']
        if (split not in SETS or locked['seed'] != '42' or split != row['peruntukan']
                or site != row['domain'] or site != domain(row['url'])
                or site != entry['domain'] or row['url'] != entry['url']
                or entry['cuplikan_teks'] != row['teks'][:500]):
            raise ValueError(f'Metadata alokasi berubah untuk {identifier}')
        label = entry['keputusan_manual'].strip()
        if not label and split == 'latih' and skip_unreviewed_train:
            continue
        if label not in {'N','P','R'}:
            raise ValueError(f'Keputusan N/P/R belum lengkap untuk {identifier}')
        target = 'P' if split == 'uji_baru_promosi' else 'N'
        overlap = site in old or index.check(row['teks'])
        if overlap or label != target:
            discarded.append({'id':identifier,'domain':site,'peruntukan':split,
                              'alasan':'irisan_riwayat' if overlap else f'keputusan_{label}'})
            continue
        accepted.append({**row, 'label':'promosi' if label=='P' else 'nonpromosi'})
        add_text(index, row['teks'])
    assert not {r['domain'] for r in accepted} & old
    return accepted, discarded


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('batch','sheet','snapshot-ronde1','final-ronde1','forbidden','extra-domains','model','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--history', type=Path, action='append', default=[])
    p.add_argument('--skip-unreviewed-train', action='store_true',
                   help='Biarkan kandidat latih kosong di luar hasil; keputusan uji tetap wajib lengkap.')
    a=p.parse_args()
    if a.output.exists():
        raise FileExistsError('Folder hasil sudah ada; evaluasi tidak ditimpa')
    rows=index_rows(a.batch/'snapshot_ronde2.csv',('url','domain','teks','peruntukan'))
    lock=index_rows(a.batch/'peruntukan_terkunci_ronde2.csv',('domain','peruntukan','seed','timestamp'))
    sheet=index_rows(a.sheet,('url','domain','cuplikan_teks','keputusan_manual'))
    if set(sheet) != set(lock):
        raise ValueError('ID lembar anotasi berbeda dari manifest')
    skipped_train = sum(not r['keputusan_manual'].strip() and lock[i]['peruntukan'] == 'latih'
                        for i, r in sheet.items())
    for identifier, row in sheet.items():
        label = row['keputusan_manual'].strip()
        if label in {'N','P','R'}:
            continue
        if not label and a.skip_unreviewed_train and lock[identifier]['peruntukan'] == 'latih':
            continue
        raise ValueError('Isi keputusan N/P/R yang diwajibkan sebelum evaluasi')
    previous=index_rows(a.final_ronde1,('url','domain','peruntukan','sumber_label'))
    previous_text=index_rows(a.snapshot_ronde1,('url','domain','teks'))
    if len(previous)!=132 or sum(r['peruntukan']=='uji_baru' for r in previous.values())!=21:
        raise ValueError('Hasil manual ronde 1 tidak cocok dengan panel beku')
    for i,row in previous.items():
        if row['domain'] != previous_text[i]['domain'] or row['url'] != previous_text[i]['url']:
            raise ValueError('Snapshot panel ronde 1 tidak cocok')
    old,index,_=load_old(a.snapshot_ronde1,a.forbidden,a.history)
    evidence,_=audit({r['domain'] for r in lock.values()},a.extra_domains)
    old.update(evidence.keys())
    accepted,discarded=combine(rows,lock,sheet,old,index,
                               skip_unreviewed_train=a.skip_unreviewed_train)
    old_test=[dict(r,teks=previous_text[r['id']]['teks'],label='nonpromosi')
              for r in previous.values() if r['peruntukan']=='uji_baru']
    test=old_test+[r for r in accepted if r['peruntukan'].startswith('uji_baru')]
    train=[r for r in previous.values() if r['peruntukan']!='uji_baru']+[
        r for r in accepted if r['peruntukan']=='latih']
    assert not {r['domain'] for r in train} & {r['domain'] for r in test}
    assert len({r['domain'] for r in test+train})==len(test+train)
    assert all(r['label']=='nonpromosi' for r in accepted if r['peruntukan']=='latih')
    binary=a.model.read_bytes()
    if hashlib.sha256(binary).hexdigest()!=MODEL_SHA:
        raise ValueError('Checksum baseline beku berbeda')

    # A successful reservation survives interrupted runs; the frozen panel is never silently rescored.
    a.output.mkdir(parents=True,exist_ok=False)
    with (a.batch/'evaluasi_dimulai.json').open('x',encoding='utf-8') as f:
        json.dump({'model_sha256':MODEL_SHA,'panel':[r['id'] for r in test]},f)
    vectorizer,model=joblib.load(a.model)
    frame=pd.DataFrame(test)
    matrix=vectorizer.transform(frame.teks.str[:3200])
    scores=model.decision_function(matrix)
    frame['prediksi']=np.where(scores>=THRESHOLD,'promosi','nonpromosi')
    frame['probabilitas_promosi']=model.predict_proba(matrix)[:,list(model.classes_).index('promosi')]
    negatives=frame[frame.label=='nonpromosi']
    successes=int((negatives.prediksi=='nonpromosi').sum())
    np_only=dict(benar=successes,n=len(negatives),recall=successes/len(negatives),
                 wilson95=wilson(successes,len(negatives)))
    combined=report(frame.rename(columns={'domain':'grup'}),draws=5000,seed=42) if frame.label.nunique()==2 else None
    fresh=frame[frame.id.isin({r['id'] for r in accepted if r['peruntukan'].startswith('uji_baru')})]
    fresh_metrics=report(fresh.rename(columns={'domain':'grup'}),draws=5000,seed=42) if fresh.label.nunique()==2 else None
    errors=frame[frame.label!=frame.prediksi][['id','domain','label','prediksi','probabilitas_promosi']]
    counts=Counter(r['peruntukan'] for r in accepted)
    all_negative=249+counts['uji_baru_np']+counts['latih']
    fit_negative=228+counts['latih']
    metrics=dict(nonpromosi_saja=np_only,gabungan=combined,hanya_uji_ronde2=fresh_metrics,alokasi_lolos=counts,
                 rasio_seluruh=all_negative/701,rasio_latih=fit_negative/701,
                 latih_tanpa_anotasi=skipped_train,
                 model_sha256=MODEL_SHA)
    (a.output/'metrik_ronde2.json').write_text(json.dumps(metrics,indent=2,allow_nan=False)+'\n')
    final_keys=('id','url','domain','peruntukan','label','sumber_label')
    old_final=[{**r,'label':'nonpromosi'} for r in previous.values()]
    new_final=[{**r,'sumber_label':'manual'} for r in accepted]
    write_rows(a.output/'data_final_gabungan.csv',final_keys,(
        {k:r[k] for k in final_keys} for r in old_final+new_final))
    write_rows(a.output/'dibuang_ronde2.csv',('id','domain','peruntukan','alasan'),discarded)
    write_rows(a.output/'uji_salah_ronde2.csv',tuple(errors.columns),errors.to_dict('records'))
    inventory=json.loads((a.batch/'ringkasan_crawl.json').read_text())
    wil=np_only['wilson95']
    lines=['# Laporan ronde 2','',
           f'URL dicoba: {sum(inventory["dicoba"].values())}. Kandidat lolos crawl: {sum(inventory["alokasi"].values())}.',
           f'Lolos anotasi ronde 2: {len(accepted)} domain unik. Dibuang: {len(discarded)}.',
           f'Peruntukan lolos: {dict(counts)}. Kandidat latih dilewati tanpa label: {skipped_train}.',
           f'Kekurangan baru: {max(0,20-counts["uji_baru_np"])} nonpromosi uji, '
           f'{max(0,20-counts["uji_baru_promosi"])} promosi uji, '
           f'{max(0,53-counts["latih"])} nonpromosi latih.',
           f'Rasio seluruh nonpromosi {all_negative}/701 ({all_negative/701:.2%}). '
           f'Rasio sisi latih {fit_negative}/701 ({fit_negative/701:.2%}).','',
           '## Panel nonpromosi saja','',
           f'Recall {successes}/{len(negatives)} ({np_only["recall"]:.2%}). Wilson 95% {wil[0]:.2%}–{wil[1]:.2%}.','',
           '## Panel gabungan','']
    if combined:
        pos=combined['promosi']
        lines.extend([f'Matriks acuan × prediksi (nonpromosi, promosi): {combined["cm"]}.',
                      f'Recall promosi {pos["recall"]["nilai"]}. Precision promosi {pos["precision"]["nilai"]}.',
                      f'Macro-F1 {combined["macro_f1"]:.4f}. IK bootstrap domain 95% {combined["ci_macro"]}.'])
    else:
        lines.append('Metrik biner belum tersedia karena panel hanya memiliki satu kelas.')
    lines.extend(['','Daftar kesalahan ada di `uji_salah_ronde2.csv`.',
                  'Status historis BELUM_DICEK_PENUH. V11 asli tidak ditemukan. '
                  'Label tambahan berasal dari satu anotator. Panel gabungan mencakup 21 uji yang sudah pernah dievaluasi.'])
    (a.output/'laporan_ronde2.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    main()
