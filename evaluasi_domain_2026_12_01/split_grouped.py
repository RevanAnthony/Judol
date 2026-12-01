"""Manifest privat untuk evaluasi berkelompok. Python 3.11+, pandas, sklearn, libpsl."""
import argparse
import ctypes
import ctypes.util
import hashlib
import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

CLASSES = {'promosi', 'nonpromosi'}
PSL = ctypes.CDLL(ctypes.util.find_library('psl') or 'libpsl.so.5')
PSL.psl_builtin.restype = ctypes.c_void_p
PSL.psl_registrable_domain.argtypes = (ctypes.c_void_p, ctypes.c_char_p)
PSL.psl_registrable_domain.restype = ctypes.c_char_p
CTX = PSL.psl_builtin()

@lru_cache(None)
def registrable(address):
    host = urlsplit(address if '://' in address else 'https://' + address).hostname
    if not host or '.' not in host:
        raise ValueError('Host kosong atau tidak sah')
    host = host.rstrip('.').encode('idna').lower()
    value = PSL.psl_registrable_domain(CTX, host)
    if not value:
        raise ValueError('Domain registrabel tidak ditemukan')
    return value.decode()

def group_records(df):
    d = df.copy().sort_values('id').reset_index(drop=True)
    required = {'id','domain','teks','grup_asal','label','mutu','reservasi','jenis'}
    if not required <= set(d) or d.empty:
        raise ValueError('Input kosong atau kolom wajib kurang')
    if not d.id.is_unique or d.id.str.strip().eq('').any():
        raise ValueError('ID harus unik dan terisi')
    if not set(d.reservasi) <= {'dev','gold_baru','diagnostik','historis'}:
        raise ValueError('Reservasi tidak dikenal')
    if not set(d.mutu) <= {'manusia','silver','belum'}:
        raise ValueError('Asal label tidak dikenal')
    if not set(d.label) <= CLASSES | {'','ragu'}:
        raise ValueError('Label tidak dikenal')
    d['domain'] = d.domain.map(registrable)
    norm = d.teks.map(lambda t: ' '.join(re.findall(r'\w+', unicodedata.normalize('NFKC', t).casefold())))
    if norm.eq('').any():
        raise ValueError('Pisahkan halaman tanpa teks sebelum pengelompokan')
    d['hash'] = norm.map(lambda s: hashlib.sha256(s.encode()).hexdigest())
    parent = list(range(len(d)))
    def root(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    def union(i,j):
        i,j = root(i),root(j)
        parent[max(i,j)] = min(i,j)
    for col in ['domain','grup_asal','hash']:
        for key, indices in d.groupby(col).indices.items():
            if key.strip():
                for i in indices[1:]:
                    union(indices[0],i)
    # Exact Jaccard of 5-word shingles. Compare potential matches through an
    # inverted index. Identical normalized texts need only one representative.
    index = defaultdict(list)
    shingles = {}
    edges = []
    for i in d.drop_duplicates('hash').index:
        words = norm[i].split()
        a = {tuple(words[j:j+5]) for j in range(max(1,len(words)-4))}
        hits = defaultdict(int)
        for token in a:
            for j in index[token]:
                hits[j] += 1
        for j,common in hits.items():
            if 5*common >= 4*(len(a)+shingles[j]-common):
                union(i,j)
                edges.append((i,j))
        shingles[i] = len(a)
        for token in a:
            index[token].append(i)
    d['grup'] = [d.id.iat[root(i)] for i in d.index]
    for col in ['domain','hash','grup_asal']:
        assert d[d[col].ne('')].groupby(col).grup.nunique().le(1).all()
    assert all(d.grup.iat[i]==d.grup.iat[j] for i,j in edges)
    d['status'] = 'layak'
    # Do not silently resolve conflicts or move exposed groups to gold.
    conflict = d[d.label.isin(CLASSES)].groupby('hash').label.nunique()
    d.loc[d.hash.isin(conflict[conflict>1].index),'status'] = 'konflik_label'
    mixed = d.groupby('grup').reservasi.transform('nunique').gt(1)
    d.loc[mixed,'status'] = 'benturan_reservasi'
    eligible = d[d.status.eq('layak')].copy()
    eligible['rank'] = eligible.mutu.map({'manusia':0,'silver':1,'belum':2})
    eligible['ambigu'] = ~eligible.label.isin(CLASSES)
    repeated = eligible.sort_values(['ambigu','rank','id']).duplicated('hash')
    d.loc[repeated[repeated].index,'status'] = 'duplikat'
    return d, len(edges)

def manifest(d, folds=3, seeds=(19,43), minimum=30):
    base = d[['id','domain','grup','hash','label','mutu','reservasi','jenis','status']].copy()
    base['set'] = 'disisihkan'
    clean = base.status.eq('layak')
    binary = base.label.isin(CLASSES)
    human = base.mutu.eq('manusia') & binary
    base.loc[clean & base.reservasi.eq('gold_baru'),'set'] = 'cadangan_gold'
    base.loc[clean & base.reservasi.eq('gold_baru') & human,'set'] = 'gold'
    for role in ['diagnostik','historis']:
        base.loc[clean & base.reservasi.eq(role),'set'] = role
    dev = clean & base.reservasi.eq('dev')
    base.loc[dev & binary & base.mutu.isin(['manusia','silver']),'set'] = 'latih'
    ref = base[dev & human]
    def export(frame,seed,fold):
        return frame.assign(seed=seed,fold=fold)
    if ref.empty:
        return export(base,'',''), 'menunggu label manusia pada pengembangan'
    counts = ref.groupby('label').grup.nunique().reindex(sorted(CLASSES),fill_value=0)
    if counts.min() < folds*minimum:
        return export(base,'',''), 'grup manusia per kelas belum cukup untuk CV'
    joint = ref.label+'|'+ref.jenis
    strata = joint if ref.groupby(joint).grup.nunique().min() >= folds else ref.label
    pieces = []
    for seed in seeds:
        blocks = StratifiedGroupKFold(n_splits=folds,shuffle=True,random_state=seed)
        seen = []
        for fold,(_,right) in enumerate(blocks.split(ref,strata,ref.grup),1):
            v = ref.iloc[right]
            counts = v.groupby('label').grup.nunique().reindex(sorted(CLASSES),fill_value=0)
            if counts.min()<minimum:
                return export(base,'',''), 'kuota fold gagal; pertahankan seed dan tambah grup'
            seen.extend(v.id)
            f = base.copy()
            f.loc[dev & f.grup.isin(v.grup),'set'] = 'purge_fold'
            f.loc[v.index,'set'] = 'validasi'
            active = f[f.set.isin(['latih','validasi','gold','diagnostik','historis','cadangan_gold'])].copy()
            active['blok'] = active.set.replace({'cadangan_gold':'gold'})
            for key in ['domain','hash','grup','id']:
                assert active.groupby(key).blok.nunique().le(1).all()
            assert f[f.set.isin(['gold','validasi'])].mutu.eq('manusia').all()
            assert set(f[f.set.eq('latih')].label)==CLASSES
            pieces.append(export(f,seed,fold))
        assert sorted(seen)==sorted(ref.id)
    return pd.concat(pieces,ignore_index=True), 'CV siap; kecukupan gold diperiksa terpisah'

def training_view(data, split, seed, fold):
    """Satu-satunya masukan fit untuk Pipeline; validasi dan gold tetap terpisah."""
    rows = split[split.seed.eq(seed) & split.fold.eq(fold)]
    if rows.empty or not rows.id.is_unique or not data.id.is_unique:
        raise ValueError('Fold tidak tersedia atau ID tidak unik')
    train = rows[rows.set.eq('latih')]
    protect = rows[rows.set.isin(['validasi','gold','cadangan_gold','historis','diagnostik'])]
    assert set(train.id).isdisjoint(protect.id) and set(train.grup).isdisjoint(protect.grup)
    assert set(train.domain).isdisjoint(protect.domain) and set(train.hash).isdisjoint(protect.hash)
    assert train.reservasi.eq('dev').all() and set(train.label)==CLASSES
    result = train[['id','label']].merge(data[['id','teks']],on='id',validate='one_to_one')
    assert set(result.id)==set(train.id)
    return result

if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('input',type=Path)
    p.add_argument('output',type=Path)
    args = p.parse_args()
    data = pd.read_csv(args.input,dtype=str,keep_default_na=False)
    grouped, edges = group_records(data)
    out,status = manifest(grouped)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    out.to_csv(args.output,index=False)
    print(status, '| pasangan hampir duplikat:',edges,'| grup:',grouped.grup.nunique())
