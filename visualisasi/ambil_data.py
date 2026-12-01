"""Turunkan angka visual dari artefak yang tercatat. Tidak memanggil fit classifier."""
import argparse
import base64
import hashlib
import io
import json
import subprocess
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tldextract
from sklearn.decomposition import PCA

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CRAWL = ROOT / 'crawl_tambahan'
REF = 'ee33697369ba53ad63dfc9f85f036f0c0da3c293'
RESULT = CRAWL / 'ronde2/evaluasi_uji'
AUDIT = ROOT / 'terpadu_judol/analisis_1779a15145d8'
extract = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None, include_psl_private_domains=True)


def table(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding='utf-8-sig')


def versioned(path):
    return json.loads(subprocess.check_output(['git','show',f'{REF}:{path}'],cwd=ROOT))


def dump(n, data, columns=None):
    frame = data if isinstance(data, pd.DataFrame) else pd.DataFrame(data, columns=columns)
    frame.to_csv(HERE / f'data/gambar_{n:02}.csv', index=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot-ronde1',type=Path,required=True)
    parser.add_argument('--snapshot-ronde2',type=Path,required=True)
    args=parser.parse_args()
    (HERE/'data').mkdir(exist_ok=True)
    (HERE/'_private').mkdir(exist_ok=True)
    v11=versioned('pengembangan_v9/uji_kecukupan_v11/metrik_agregat.json')
    v10=versioned('pengembangan_v9/pemulihan_v10/metrik_agregat.json')
    v9=v11['varian_cv']['kontrol_V9']
    meta=json.loads((RESULT/'metrik_ronde2.json').read_text())
    all_test,fresh=meta['gabungan'],meta['hanya_uji_ronde2']
    pilot_report=(CRAWL/'AUDIT_PROGRES.md').read_text()
    assert '| **Total** | **127**' in pilot_report
    target_report=(CRAWL/'TARGET_40_PERSEN.md').read_text()
    assert '182' in target_report and '104' in target_report and '170' in target_report
    lock=table(CRAWL/'anotasi/status_domain_awal.csv')
    manual=table(CRAWL/'anotasi/anotasi_cepat.csv')
    final=table(RESULT/'data_final_gabungan.csv')
    errors=table(RESULT/'uji_salah_ronde2.csv')
    source=table(CRAWL/'ronde2/metadata_ronde2.csv')
    source=source[source.jalur.eq('nonpromosi')]
    full=final.merge(pd.concat([table(args.snapshot_ronde1),table(args.snapshot_ronde2)])[['id','url','domain','teks']],
                    on=['id','url','domain'],validate='one_to_one')
    assert len(full)==len(final)==181 and full.domain.is_unique
    # The public label cohort is the same reference population used in the OOF report.
    ref=table(AUDIT/'audit_deteksi.csv').query('label_referensi=="promosi"')
    archive=ref.merge(table(AUDIT/'preprocessing.csv')[['id','versi','url_akhir']],
                      on=['id','versi'],validate='one_to_one')
    archive['domain']=archive.url_akhir.map(lambda url:extract(url).top_domain_under_public_suffix)
    dev=manual[manual.peruntukan.isin(['train','audit_train'])][['domain']]
    dev=dev.assign(label='nonpromosi')
    archive=archive[~archive.domain.isin(manual.domain)][['domain']].assign(label='promosi')
    domains=pd.concat([dev,archive],ignore_index=True)
    oof=json.loads((CRAWL/'baseline_publik/oof/metrik_oof.json').read_text())
    assert len(domains)==oof['n'] and domains.domain.nunique()==oof['grup']
    names=sorted(set(domains.domain)|set(full.domain))
    aliases={name:f'Domain {i:02d}' for i,name in enumerate(names,1)}
    pd.DataFrame(sorted(aliases.items()),columns=['domain_asli','domain_anonim']).to_csv(
        HERE/'_private/peta_domain.csv',index=False)

    fit=v11['fit_v11']
    previous_n=fit['nonpromosi']
    manual_n=manual.keputusan_manual.eq('N').sum()
    new_test_n=((final.peruntukan=='uji_baru_np') & (final.label=='nonpromosi')).sum()
    all_n=previous_n+manual_n+new_test_n
    train_n=previous_n+manual.peruntukan.isin(['train','audit_train']).sum()
    promos=fit['promosi']
    assert abs(all_n/promos-meta['rasio_seluruh'])<1e-9 and abs(train_n/promos-meta['rasio_latih'])<1e-9
    dump(1,[('Pemahaman bisnis','Definisi promosi dan nonpromosi',''),
            ('Pemahaman data','Inventaris dan pengambilan','Extract'),
            ('Persiapan data','Bersihkan, deduplikasi, anotasi','Transform'),
            ('Persiapan data','Bekukan alokasi per domain','Load'),
            ('Pemodelan','Pelatihan baseline','Modeling'),
            ('Evaluasi','Uji beku dan pelaporan','Evaluation')],
         ['fase','aktivitas','tahap'])
    dump(2,[('URL dicoba',v11['crawl']['url']),('Lolos',v11['crawl']['hasil']['ok']),
            ('Latih',sum(v11['tambahan']['train'].values())),
            ('Panel ditahan',sum(v11['tambahan']['stress_baru'].values()))],['tahap','jumlah'])
    dump(3,[('URL dicoba',182),('Kandidat baru',104),('Kandidat gabungan',len(lock)),
            ('Irisan',lock.status.eq('IRISAN').sum()),('Kandidat aktif',len(manual))],['tahap','jumlah'])
    groups=[('uji_baru','Uji baru'),('audit_train','Audit latih'),('train','Latih')]
    dump(4,[(label,((lock.peruntukan==k)&(lock.status!='IRISAN')).sum(),
              ((lock.peruntukan==k)&(lock.status=='IRISAN')).sum()) for k,label in groups],
         ['peruntukan','aktif','irisan'])
    dump(5,[('Semua peruntukan',all_n,promos),('Sisi latih',train_n,promos)],
         ['cakupan','nonpromosi','promosi'])
    v10_count=next(v['kelas_fit']['nonpromosi'] for v in v10['varian'] if v['nama']==v10['terpilih_v10'])
    dump(6,[('V9 fit',v10['train_v9']['nonpromosi']),('V10 fit',v10_count),('V11 fit',previous_n),
            ('+ ronde 1',previous_n+manual_n),('+ uji ronde 2',all_n)],['tahap','nonpromosi'])
    dump(7,[('Sisi latih',train_n,promos,train_n/promos,.40,(2*promos+4)//5),
            ('Termasuk uji',all_n,promos,all_n/promos,.40,(2*promos+4)//5)],
         ['cakupan','nonpromosi','promosi','rasio','target_rasio','target_minimum'])
    domain_counts=(domains.groupby(['domain','label']).size().unstack(fill_value=0)
                   .assign(total=lambda a:a.sum(axis=1)).sort_values(['total','domain'],ascending=[False,True]))
    top=domain_counts.head(15).reset_index()
    local_review=table(AUDIT/'review_halaman.csv')[['id','versi','merek']]
    brand_audit=ref.merge(local_review,on=['id','versi'],validate='one_to_one')
    brand_audit=brand_audit.merge(table(AUDIT/'preprocessing.csv')[['id','versi','url_akhir']],
                                 on=['id','versi'],validate='one_to_one')
    brand_audit['website']=brand_audit.url_akhir.map(lambda u:extract(u).top_domain_under_public_suffix)
    brand_audit.loc[brand_audit.merek.eq('') & brand_audit.judul.str.contains(r'\bSLOT777\b',case=False),
                    'merek']='SLOT777'
    def listed_brands(group):
        counts=Counter(x for x in group.merek if x)
        return ', '.join(f'{name} ({n})' if n>1 else name for name,n in sorted(
            counts.items(), key=lambda x:(-x[1],x[0])))
    brand_by_site={key:listed_brands(group) for key,group in brand_audit.groupby('website')}
    top['website']=top.domain
    top['merek_tercatat']=top.website.map(brand_by_site).fillna('')
    top['label_acuan']=np.where(top.promosi.eq(0),'nonpromosi',np.where(top.nonpromosi.eq(0),'promosi','campuran'))
    top['sumber_label']=np.where(top.promosi.eq(0),'Manual',
                                np.where(top.nonpromosi.eq(0),'Audit berbantuan AI','Manual dan audit berbantuan AI'))
    top['domain']=top.domain.map(aliases)
    dump(8,top)
    dump(9,domain_counts.total.value_counts().reindex(range(1, int(domain_counts.total.max())+1),fill_value=0).rename_axis('halaman_per_domain').reset_index(name='domain'))
    dump(10,full.assign(karakter=full.teks.str.len(),domain=full.domain.map(aliases))[['domain','label','karakter','peruntukan']])
    binary=base64.b64decode((CRAWL/'baseline_publik/baseline_publik.joblib.b64').read_bytes())
    expected=json.loads((CRAWL/'baseline_publik/metrik.json').read_text())['sha256']['model']
    assert hashlib.sha256(binary).hexdigest()==expected
    vec,classifier=joblib.load(io.BytesIO(binary))
    assert list(classifier.classes_)==['nonpromosi','promosi']
    terms=vec.get_feature_names_out()
    coefs=classifier.coef_[0]
    ix=sorted(range(len(terms)), key=lambda i:(coefs[i],terms[i]))
    dump(11,[(str(terms[i]).replace(' ','·'),float(coefs[i]),'promosi' if coefs[i]>0 else 'nonpromosi')
             for i in ix[:10]+ix[-10:]],['potongan_karakter','koefisien','kelas'])
    source_names={'edukasi_jurnal':'Jurnal edukasi','berita_atau_ulasan':'Berita atau ulasan',
                  'dokumentasi_edukasi':'Dokumentasi / edukasi','pencarian_web':'Pencarian web',
                  'crossref':'Crossref','seed_kurasi':'Seed kurasi'}
    dump(12,[(axis,source_names[val],int(part.hard_negative.eq('ya').sum()),int(part.hard_negative.eq('tidak').sum()))
             for axis,column in [('Jenis sumber','sumber_jenis'),('Metode ambil','metode_ambil')]
             for val,part in source.groupby(column)],['dimensi','kategori','hard','lainnya'])
    assert len(errors)==all_test['cm'][1][0] and all_test['cm'][0][1]==0
    assert errors.label.eq('promosi').all() and errors.prediksi.eq('nonpromosi').all()
    panel=final[final.peruntukan.str.startswith('uji_baru')]
    assert len(panel)==70 and panel.label.value_counts().to_dict()=={'nonpromosi':44,'promosi':26}
    assert set(errors.id)<=set(panel.id)
    threshold=1/(1+np.exp(-json.loads((CRAWL/'baseline_publik/metrik.json').read_text())['threshold']))
    # Curated example brands must appear literally in the stored page snapshot.
    examples={
        'cbssports.com': ('DraftKings','FanDuel','Fanatics Sportsbook','BetMGM'),
        'si.com': ('BetMGM','Fanatics','bet365','Kalshi'),
        'topendsports.com': ('FanDuel','DraftKings','BetMGM'),
    }
    error_rows=errors.merge(full[['id','domain','teks']],on=['id','domain'],validate='one_to_one')
    error_rows['website']=error_rows.domain
    def checked_examples(row):
        names=examples.get(row.website,())
        if any(name.casefold() not in row.teks.casefold() for name in names):
            raise ValueError(f'Merek tidak ditemukan pada snapshot: {row.id}')
        return ', '.join(names)
    error_rows['contoh_merek']=[checked_examples(row) for row in error_rows.itertuples()]
    error_rows['domain_dirujuk']=np.where(error_rows.website.eq('scamadviser.com'),
                                         'situs-judi-online-hebat.net','')
    target=error_rows[error_rows.domain_dirujuk.ne('')]
    assert all(r.domain_dirujuk in r.teks for r in target.itertuples())
    dump(13,error_rows.assign(domain=error_rows.domain.map(aliases),batas_probabilitas=threshold)[
        ['domain','website','label','prediksi','probabilitas_promosi','batas_probabilitas','contoh_merek','domain_dirujuk']])
    dump(14,[(f'Fold {j}',r['train_anchor_f1'],r['held_f1']) for j,r in enumerate(v9['fold'],1)] +
            [('Rata-rata',v9['mean_train_anchor_f1'],v9['mean_held_f1'])],['fold','dalam_fold','ditahan'])
    labels=['Nonpromosi','Promosi']
    dump(15,[(labels[i],labels[j],all_test['cm'][i][j]) for i in range(2) for j in range(2)],
         ['acuan','prediksi','jumlah'])
    dump(16,[(k.title(),metric,r['nilai'],*r['wilson'],r['k'],r['n'])
             for k in ('nonpromosi','promosi') for metric,r in all_test[k].items() if metric in ('recall','precision')],
         ['kelas','metrik','nilai','bawah','atas','pembilang','penyebut'])
    dump(17,[('Baseline','Ronde 2 saja',fresh['macro_f1'],*fresh['ci_macro']),
             ('Baseline','Panel gabungan',all_test['macro_f1'],*all_test['ci_macro']),
             ('V9','Grup ditahan',v9['mean_held_f1'],None,None)],
         ['model','panel','nilai','bawah','atas'])
    z=1.959963984540054
    dump(18,[(n,n/(n+z*z),n in (9,21,44)) for n in range(5,101)],['n','wilson_bawah','titik'])
    r2lock=table(CRAWL/'ronde2/peruntukan_terkunci_ronde2.csv')
    dump(19,[(label,r2lock.peruntukan.eq(k).sum(),meta['alokasi_lolos'][k],
              r2lock.peruntukan.eq(k).sum()-meta['alokasi_lolos'][k]) for k,label in
             [('uji_baru_np','Nonpromosi'),('uji_baru_promosi','Promosi')]],
         ['alokasi','dikunci','lolos_label','dibuang'])
    # PCA hanya untuk posisi visual; encoder yang disimpan digunakan tanpa perubahan.
    vectors=vec.transform(full.teks.str[:3200])
    pca=PCA(n_components=2,svd_solver='arpack',random_state=42)
    xy=pca.fit_transform(vectors)
    dump(20,full.assign(domain=full.domain.map(aliases), pc1=xy[:,0], pc2=xy[:,1],
                       var1=pca.explained_variance_ratio_[0],var2=pca.explained_variance_ratio_[1])[
        ['domain','label','peruntukan','pc1','pc2','var1','var2']])


if __name__=='__main__':
    main()
