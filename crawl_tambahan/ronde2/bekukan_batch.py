"""Satukan ledger gelombang tanpa mengubah peruntukan yang sudah dibekukan."""
import argparse
import json
import random
from collections import Counter
from pathlib import Path

from crawl_ronde2 import FIELD, domain, hard_signal, legacy, read_rows, write_rows

LOCK = ('id','domain','peruntukan','seed','timestamp')
LOG = ('url','domain','jalur','metode_ambil','status','alasan')
BLIND = ('id','url','domain','cuplikan_teks','keputusan_manual','catatan')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('batches',type=Path,nargs='+')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    snapshots, frozen, logs = [], [], []
    preflight=Counter()
    cover=[]
    for batch in a.batches:
        snapshots += read_rows(batch/'snapshot_ronde2.csv',FIELD)
        frozen += read_rows(batch/'peruntukan_terkunci_ronde2.csv',LOCK)
        logs += read_rows(batch/'log_ronde2.csv',LOG)
        info=json.loads((batch/'ringkasan_crawl.json').read_text())
        cover.append(info)
        preflight.update(info['preflight'])
    assert len({r['id'] for r in snapshots})==len(snapshots)
    assert len({r['domain'] for r in logs})==len(logs)
    assert {(r['id'],r['domain'],r['peruntukan']) for r in snapshots}=={
        (r['id'],r['domain'],r['peruntukan']) for r in frozen}
    assert len(frozen)==len(snapshots)
    assert all(domain(r['url'])==r['domain'] for r in snapshots)
    for row in snapshots:
        row['hard_negative']='ya' if row['jalur']=='nonpromosi' and hard_signal(row['teks']) else 'tidak'
    by_id={r['id']:r for r in snapshots}
    rng=random.Random(42)
    test,train=(sorted(r['id'] for r in snapshots if r['peruntukan'].startswith('uji')),
                sorted(r['id'] for r in snapshots if r['peruntukan']=='latih'))
    rng.shuffle(test);rng.shuffle(train)
    a.output.mkdir(parents=True,exist_ok=False)
    write_rows(a.output/'peruntukan_terkunci_ronde2.csv',LOCK,frozen)
    write_rows(a.output/'snapshot_ronde2.csv',FIELD,snapshots)
    write_rows(a.output/'log_ronde2.csv',LOG,logs)
    write_rows(a.output/'metadata_ronde2.csv',
               tuple(k for k in FIELD if k!='teks')+('hash_teks',),(
        {k:r[k] for k in FIELD if k!='teks'}|{'hash_teks':legacy.sha(legacy.norm(r['teks']).encode())}
        for r in snapshots))
    write_rows(a.output/'anotasi_ronde2.csv',BLIND,(
        {k:by_id[i][k] for k in ('id','url','domain')}|
        {'cuplikan_teks':by_id[i]['teks'][:500],'keputusan_manual':'','catatan':''} for i in test+train))
    negatives=[r for r in snapshots if r['jalur']=='nonpromosi']
    lanes=('nonpromosi','promosi')
    selected_domains={r['domain'] for r in snapshots}
    summary=dict(cadangan_tanpa_alokasi=sum(r['status']=='calon' and r['domain'] not in selected_domains
                                            for r in logs), dicoba=Counter(r['jalur'] for r in logs),preflight=preflight,
                 status={lane:Counter(r['status'] for r in logs if r['jalur']==lane) for lane in lanes},
                 alokasi=Counter(r['peruntukan'] for r in snapshots),
                 sumber_np=Counter(r['sumber_jenis'] for r in negatives),
                 metode=Counter(r['metode_ambil'] for r in snapshots),
                 hard_np=sum(r['hard_negative']=='ya' for r in negatives),
                 jenis_promosi=Counter(r['sumber_jenis'] for r in snapshots if r['jalur']=='promosi'),
                 cakupan_batch=[{k:v for k,v in info.items()
                                 if k in ('git_terbaca','domain_historis','teks_historis','crossref_error')}
                                for info in cover])
    (a.output/'ringkasan_crawl.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(summary,ensure_ascii=False))


if __name__=='__main__':
    main()
