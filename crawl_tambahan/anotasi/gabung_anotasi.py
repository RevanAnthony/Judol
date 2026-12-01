"""Gabungkan keputusan manual dan laporkan status domain pada peruntukan beku."""
import argparse
from collections import Counter
from pathlib import Path

from audit_domain import CLEAR, IRISAN, PARTIAL, RISK, status_rows
from siapkan_anotasi import (
    AI_CODES, BLIND, DISCARD, FOLDER, LOCK, SEED, SIZES, STATUS,
    by_id, domain, load_key, ordered_allocation, read_rows, write_rows,
)

OLD_NEGATIVES, PROMOTIONS = 117, 701
MISSING_AI = 'tidak tersedia (label_ai asli tidak ditemukan)'


def agreement(pairs):
    total = len(pairs)
    manual = Counter(m for m, _ in pairs)
    ai = Counter(a for _, a in pairs)
    same = sum(m == a for m, a in pairs)
    expected = sum(manual[c] * ai[c] for c in 'NPR')
    return same / total, ((same * total - expected) / (total ** 2 - expected)
                          if expected < total ** 2 else None)


def load_annotation():
    lock = by_id(read_rows(FOLDER / 'peruntukan_terkunci.csv', LOCK))
    initial = by_id(read_rows(FOLDER / 'status_domain_awal.csv', STATUS))
    review = by_id(read_rows(FOLDER / 'anotasi_cepat.csv', BLIND))
    if len(lock) != sum(SIZES.values()) or set(lock) != set(initial):
        raise ValueError('Cakupan manifest atau audit awal berubah')
    original_exclusions = {i for i, row in initial.items() if row['status'] == IRISAN}
    if set(review) != set(lock) - original_exclusions:
        raise ValueError('Cakupan lembar anotasi berbeda dari alokasi yang bisa ditelaah')
    allocation = ordered_allocation(lock)
    for frozen, split in allocation:
        identifier, site = frozen['id'], frozen['domain']
        same_domain = initial[identifier]['domain'] == site == domain(site)
        if (not same_domain or frozen['seed'] != str(SEED) or frozen['peruntukan'] != split
                or initial[identifier]['peruntukan'] != split):
            raise ValueError(f'Alokasi beku tidak cocok untuk {identifier}')
        if identifier in review:
            row = review[identifier]
            if row['peruntukan'] != split or row['domain'] != site or domain(row['url']) != site:
                raise ValueError(f'Metadata anotasi tidak cocok untuk {identifier}')
    return lock, initial, review, allocation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--riwayat-lengkap', type=Path,
                        help='Opsional. Inventaris yang sudah mencakup seluruh dataset, manifest dan panel.')
    args = parser.parse_args()
    try:
        lock, initial, review, allocation = load_annotation()
        latest, checked = status_rows(lock, allocation, FOLDER / 'domain_lama_tambahan.txt',
                                      args.riwayat_lengkap)
        for row in latest:
            prior = initial[row['id']]
            if prior['status'] == IRISAN:
                row['status'] = IRISAN
                row['sumber_irisan'] = ' | '.join(sorted(set(filter(None,
                    (prior['sumber_irisan'] + ' | ' + row['sumber_irisan']).split(' | ')))))
        key_path = FOLDER / 'kunci_label_ai.csv'
        key = load_key(key_path, lock) if key_path.exists() else {}
        accepted, discarded, differences, pairs = [], [], [], []
        counts = {split: Counter() for split in SIZES}
        statuses = Counter()
        status_by_id = {row['id']: row['status'] for row in latest}
        for row in latest:
            identifier, split, site = row['id'], row['peruntukan'], row['domain']
            if split == 'uji_baru':
                statuses[row['status']] += 1
            if row['status'] == IRISAN:
                counts[split][IRISAN] += 1
                discarded.append(dict(id=identifier, domain=site, alasan=IRISAN))
                continue
            entry = review[identifier]
            decision = entry['keputusan_manual'].strip()
            if decision not in {'', 'N', 'P', 'R'} or (not decision and split == 'uji_baru'):
                raise ValueError(f'Keputusan tidak sah atau uji_baru belum diisi: {identifier}')
            counts[split][decision] += 1
            if decision == 'N':
                accepted.append(dict(id=identifier, url=entry['url'], domain=site,
                                     peruntukan=split, sumber_label='manual'))
            elif decision in {'P', 'R'}:
                discarded.append(dict(id=identifier, domain=site,
                                      alasan={'P': 'promosi', 'R': 'ragu'}[decision]))
            ai = AI_CODES.get(key.get(identifier, {}).get('label_ai', '').strip().casefold())
            if split == 'audit_train' and decision and ai:
                pairs.append((decision, ai))
                if decision != ai:
                    differences.append(dict(id=identifier, domain=site,
                                            keputusan_manual=decision, label_ai=ai))

        agree, kappa = agreement(pairs) if pairs else (None, None)
        percent = f'{agree:.2%}' if agree is not None else MISSING_AI
        coeff = f'{kappa:.4f}' if kappa is not None else ('tidak terdefinisi' if pairs else MISSING_AI)
        shortage = SIZES['uji_baru'] - counts['uji_baru']['N']
        options = [r['id'] + ' (' + r['domain'] + ')' for r in accepted
                   if r['peruntukan'] == 'train' and status_by_id[r['id']] == CLEAR]
        train = {r['domain'] for r in accepted if r['peruntukan'] != 'uji_baru'}
        test = {r['domain'] for r in accepted if r['peruntukan'] == 'uji_baru'}
        assert len(train | test) == len(accepted) and not train & test
        assert all(status_by_id[r['id']] != IRISAN for r in accepted)
        maximum = len(lock) - sum(n[IRISAN] for n in counts.values())
        ratio = lambda new: f'{OLD_NEGATIVES + new}/{PROMOTIONS} = {(OLD_NEGATIVES + new) / PROMOTIONS:.2%}'
        report = [
            '# Laporan anotasi', '',
            '| Peruntukan | Domain unik awal | N | P | R | Irisan | Belum diisi |',
            '| --- | ---: | ---: | ---: | ---: | ---: | ---: |',
            *(f"| {split} | {SIZES[split]} | {n['N']} | {n['P']} | {n['R']} | {n[IRISAN]} | {n['']} |"
              for split, n in counts.items()),
            '',
            f'Total lolos {len(accepted)} domain unik. Dibuang {len(discarded)}.',
            f'Cakupan Git: {checked} berkas historis terbaca.',
            'Status domain uji: ' + ', '.join(f'{status} {statuses[status]}'
                                              for status in (CLEAR, IRISAN, PARTIAL)) + '.',
            RISK if not args.riwayat_lengkap else 'Cakupan lengkap bergantung pada inventaris yang diberikan.',
            f'Audit train memakai {len(pairs)}/35 pasangan. Kecocokan: {percent}. Kappa: {coeff}.',
            '',
            f'- Skenario semua kandidat tanpa irisan lolos: {ratio(maximum)}.',
            f'- Aktual seluruh peruntukan: {ratio(len(accepted))}.',
            f'- Aktual sisi latih: {ratio(len(train))}.',
        ]
        if shortage:
            report.extend(('', f'Uji baru kurang {shortage} nonpromosi dari kuota 25.',
                           'Usulan dari train yang berlabel N dan bebas terverifikasi: '
                           + (', '.join(options[:shortage]) if options else 'belum tersedia')
                           + '. Usulan memerlukan keputusan pemilik proyek.'))

        outputs = {
            'nonpromosi_final.csv': (('id', 'url', 'domain', 'peruntukan', 'sumber_label'), accepted),
            'beda_audit.csv': (('id', 'domain', 'keputusan_manual', 'label_ai'), differences),
            'status_domain_final.csv': (STATUS, latest),
        }
        if any((FOLDER / name).exists() for name in (*outputs, 'laporan_anotasi.md', '.dibuang_baru.csv')):
            raise FileExistsError('Keluaran penggabungan sudah ada')
        for name, (fields, rows) in outputs.items():
            write_rows(FOLDER / name, fields, rows)
        pending = FOLDER / '.dibuang_baru.csv'
        write_rows(pending, DISCARD, discarded)
        pending.replace(FOLDER / 'dibuang.csv')
        with (FOLDER / 'laporan_anotasi.md').open('x', encoding='utf-8') as file:
            file.write('\n'.join(report) + '\n')
        print('\n'.join(report))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
