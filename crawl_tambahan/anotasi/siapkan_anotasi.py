"""Siapkan paket anotasi buta setelah pemeriksaan riwayat lengkap."""
import argparse
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(FOLDER.parent))
from crawl_nonpromosi import domain, read_rows, write_rows

from audit_domain import IRISAN, RISK, status_rows
from collections import Counter

SEED = 42
SIZES = {'uji_baru': 25, 'audit_train': 35, 'train': 110}
BLIND = ('id', 'url', 'domain', 'cuplikan_teks', 'keputusan_manual', 'catatan', 'peruntukan')
LOCK = ('id', 'domain', 'peruntukan', 'seed', 'timestamp')
KEY = ('id', 'label_ai')
STATUS = ('id', 'domain', 'peruntukan', 'status', 'sumber_irisan')
DISCARD = ('id', 'domain', 'alasan')
AI_CODES = {'n': 'N', 'nonpromosi': 'N', 'p': 'P', 'promosi': 'P',
            'r': 'R', 'ragu': 'R', 'kurang konteks': 'R'}


def by_id(rows):
    indexed = {}
    for row in rows:
        key = row['id']
        if not key or key != key.strip() or key in indexed:
            raise ValueError('ID kosong, tidak kanonik, atau berulang')
        indexed[key] = row
    return indexed


def candidates(path):
    rows = read_rows(path, ('id', 'url', 'domain', 'teks'))
    if rows and 'prioritas_telaah' in rows[0]:
        if any(row['prioritas_telaah'] not in {'ya', 'tahan'} for row in rows):
            raise ValueError('Status prioritas kandidat tidak dikenal')
        rows = [row for row in rows if row['prioritas_telaah'] == 'ya']
    indexed = by_id(rows)
    if len(indexed) != sum(SIZES.values()):
        raise ValueError('Jumlah kandidat harus tepat 170')
    sites = set()
    for row in rows:
        url = urlsplit(row['url'])
        site = domain(row['url'])
        if (url.scheme not in {'http', 'https'} or url.username is not None
                or site != row['domain'] or not row['teks'].strip()):
            raise ValueError('URL, domain, atau teks kandidat tidak sah')
        if site in sites:
            raise ValueError(f'Domain kandidat berulang: {site}')
        sites.add(site)
    return indexed


def ordered_allocation(indexed):
    ordered = sorted(indexed.values(), key=lambda row: row['domain'])
    random.Random(SEED).shuffle(ordered)
    allocation = []
    start = 0
    for split, size in SIZES.items():
        allocation.extend((row, split) for row in ordered[start:start + size])
        start += size
    assert len({row['domain'] for row, _ in allocation}) == len(allocation)
    return allocation


def load_key(path, indexed):
    key = by_id(read_rows(path, KEY))
    if set(key) != set(indexed):
        raise ValueError('ID kunci AI harus sama dengan 170 ID kandidat')
    for row in key.values():
        if row['label_ai'].strip().casefold() not in (AI_CODES.keys() | {''}):
            raise ValueError('Kunci AI memuat nilai yang tidak dikenal')
    return key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kandidat', type=Path, required=True)
    parser.add_argument('--label-ai', type=Path)
    args = parser.parse_args()
    lock = FOLDER / 'peruntukan_terkunci.csv'
    blind = FOLDER / 'anotasi_cepat.csv'
    key_path = FOLDER / 'kunci_label_ai.csv'
    try:
        audit_path = FOLDER / 'status_domain_awal.csv'
        discarded = FOLDER / 'dibuang.csv'
        if any(path.exists() for path in (lock, blind, audit_path, discarded)):
            raise FileExistsError('Paket anotasi sudah ada')
        indexed = candidates(args.kandidat)
        if key_path.exists() and args.label_ai:
            raise FileExistsError('Kunci AI sudah ada')
        existing_key = key_path.exists()
        if existing_key or args.label_ai:
            key = load_key(key_path if existing_key else args.label_ai, indexed)
        else:
            key = {i: {'id': i, 'label_ai': row.get('label_ai', '')}
                   for i, row in indexed.items()}
            if any(row['label_ai'].strip().casefold() not in (AI_CODES.keys() | {''})
                   for row in key.values()):
                raise ValueError('Kolom label_ai memuat nilai yang tidak dikenal')
        allocation = ordered_allocation(indexed)
        statuses, checked = status_rows(indexed, allocation, FOLDER / 'domain_lama_tambahan.txt')
        excluded = {row['id'] for row in statuses if row['status'] == IRISAN}
        stamp = datetime.now(timezone.utc).isoformat()
        write_rows(lock, LOCK, (
            dict(id=row['id'], domain=row['domain'], peruntukan=split, seed=SEED, timestamp=stamp)
            for row, split in allocation
        ))
        # The review order prioritizes test, with the remaining rows interleaved.
        review = allocation[:SIZES['uji_baru']]
        tail = allocation[SIZES['uji_baru']:]
        random.Random(SEED).shuffle(tail)
        review.extend(tail)
        write_rows(blind, BLIND, (
            dict(id=row['id'], url=row['url'], domain=row['domain'], cuplikan_teks=row['teks'][:500],
                 keputusan_manual='', catatan='', peruntukan=split)
            for row, split in review if row['id'] not in excluded
        ))
        write_rows(audit_path, STATUS, statuses)
        write_rows(discarded, DISCARD, (
            dict(id=row['id'], domain=row['domain'], alasan=IRISAN)
            for row in statuses if row['id'] in excluded
        ))
        print(f'Berkas historis terbaca: {checked}')
        print('Domain uji:', dict(Counter(row['status'] for row in statuses
                                         if row['peruntukan'] == 'uji_baru')))
        print(RISK)
        if not existing_key:
            write_rows(key_path, KEY, key.values())
        if any(not row['label_ai'].strip() for row in key.values()):
            print('Label AI yang belum tersedia dibiarkan kosong.')
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print('Peruntukan dikunci: 25 uji_baru, 35 audit_train, 110 train.')


if __name__ == '__main__':
    main()
