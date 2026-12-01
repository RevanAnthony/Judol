"""Validasi keputusan buta dan gabungkan hasil setelah anotasi."""
import argparse
from collections import Counter
from datetime import datetime
from pathlib import Path

from siapkan_anotasi import (
    AI_CODES, BLIND, FOLDER, LOCK, SEED, SIZES, by_id, candidates, load_key,
    ordered_allocation, read_rows, write_rows,
)

OLD_NEGATIVES, PROMOTIONS = 117, 701


def agreement(pairs):
    if not pairs:
        return None, None
    total = len(pairs)
    manual = Counter(m for m, _ in pairs)
    ai = Counter(a for _, a in pairs)
    same = sum(m == a for m, a in pairs)
    expected = sum(manual[c] * ai[c] for c in 'NPR')
    return same / total, ((same * total - expected) / (total ** 2 - expected)
                          if expected < total ** 2 else None)


def validate(indexed):
    lock = by_id(read_rows(FOLDER / 'peruntukan_terkunci.csv', LOCK))
    review = by_id(read_rows(FOLDER / 'anotasi_cepat.csv', BLIND))
    if set(indexed) != set(lock) or set(indexed) != set(review):
        raise ValueError('ID kandidat, manifest beku, dan anotasi berbeda')
    stamps = {row['timestamp'] for row in lock.values()}
    if len(stamps) != 1 or datetime.fromisoformat(next(iter(stamps))).utcoffset() is None:
        raise ValueError('Timestamp manifest beku tidak sah')
    for source, split in ordered_allocation(indexed):
        identifier = source['id']
        frozen, entry = lock[identifier], review[identifier]
        if (frozen['seed'] != str(SEED) or frozen['peruntukan'] != split
                or entry['peruntukan'] != split or frozen['domain'] != source['domain']
                or any(entry[field] != source[field] for field in ('url', 'domain'))
                or entry['cuplikan_teks'] != source['teks'][:500]):
            raise ValueError(f'Metadata kandidat atau peruntukan berubah: {identifier}')
        decision = entry['keputusan_manual'].strip()
        if decision not in {'', 'N', 'P', 'R'} or (not decision and split == 'uji_baru'):
            raise ValueError(f'Keputusan manual tidak sah atau uji_baru kosong: {identifier}')
        entry['keputusan_manual'] = decision
    test = {r['domain'] for r in review.values() if r['peruntukan'] == 'uji_baru'}
    train = {r['domain'] for r in review.values() if r['peruntukan'] != 'uji_baru'}
    assert len(test) == SIZES['uji_baru'] and not test & train
    return review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kandidat', type=Path, required=True)
    parser.add_argument('--riwayat', type=Path, required=True)
    args = parser.parse_args()
    try:
        indexed = candidates(args.kandidat, args.riwayat)
        review = validate(indexed)
        key = load_key(FOLDER / 'kunci_label_ai.csv', indexed)
        accepted, discarded, differences, pairs = [], [], [], []
        counts = {split: Counter() for split in SIZES}
        for identifier, row in review.items():
            split, decision = row['peruntukan'], row['keputusan_manual']
            counts[split][decision] += 1
            if decision == 'N':
                accepted.append({**{k: row[k] for k in ('id', 'url', 'domain', 'peruntukan')},
                                 'sumber_label': 'manual'})
            elif decision in ('P', 'R'):
                discarded.append(dict(id=identifier, domain=row['domain'],
                                      alasan={'P': 'promosi', 'R': 'ragu'}[decision]))
            ai = AI_CODES.get(key[identifier]['label_ai'].strip().casefold())
            if split == 'audit_train' and decision and ai is not None:
                pairs.append((decision, ai))
                if decision != ai:
                    differences.append(dict(id=identifier, domain=row['domain'],
                                            keputusan_manual=decision, label_ai=ai))

        agree, kappa = agreement(pairs)
        percent = f'{agree:.2%}' if agree is not None else 'belum tersedia'
        coeff = f'{kappa:.4f}' if kappa is not None else 'tidak terdefinisi'
        shortage = SIZES['uji_baru'] - counts['uji_baru']['N']
        all_actual = OLD_NEGATIVES + len(accepted)
        fit_new = sum(r['peruntukan'] != 'uji_baru' for r in accepted)
        report = [
            '# Laporan anotasi', '',
            '| Peruntukan | Domain unik awal | N (lolos) | P | R | Belum diisi |',
            '| --- | ---: | ---: | ---: | ---: | ---: |',
            *(f"| {split} | {SIZES[split]} | {n['N']} | {n['P']} | {n['R']} | {n['']} |"
              for split, n in counts.items()),
            '',
            f'Total domain unik 170. Lolos {len(accepted)} dari {len(accepted)} domain unik. '
            f'Dibuang {len(discarded)}. Belum diisi {sum(n[""] for n in counts.values())}.',
            f'Audit train memakai {len(pairs)}/35 pasangan dengan keputusan manual dan label AI asli. Persetujuan {percent}. '
            f"Cohen's kappa {coeff}. Perbedaan {len(differences)} tercatat di `beda_audit.csv`.",
            '',
            f'- Skenario semua lolos pada seluruh peruntukan {(OLD_NEGATIVES + len(indexed))}/{PROMOTIONS}'
            f' = {(OLD_NEGATIVES + len(indexed)) / PROMOTIONS:.2%}.',
            f'- Aktual seluruh peruntukan {all_actual}/{PROMOTIONS} = {all_actual / PROMOTIONS:.2%}.',
            f'- Aktual bagian latih saja {OLD_NEGATIVES + fit_new}/{PROMOTIONS}'
            f' = {(OLD_NEGATIVES + fit_new) / PROMOTIONS:.2%}.',
            f'- Maksimum bagian latih saja berdasarkan peruntukan beku '
            f'{OLD_NEGATIVES + len(indexed) - SIZES["uji_baru"]}/{PROMOTIONS}'
            f' = {(OLD_NEGATIVES + len(indexed) - SIZES["uji_baru"]) / PROMOTIONS:.2%}.',
        ]
        if shortage:
            report.extend(('', f'Uji baru kurang {shortage} artikel nonpromosi dari kuota 25. '
                            'Bagaimana kamu ingin menangani kekurangan ini?'))
        outputs = {
            'nonpromosi_final.csv': (('id', 'url', 'domain', 'peruntukan', 'sumber_label'), accepted),
            'dibuang.csv': (('id', 'domain', 'alasan'), discarded),
            'beda_audit.csv': (('id', 'domain', 'keputusan_manual', 'label_ai'), differences),
        }
        if any((FOLDER / name).exists() for name in (*outputs, 'laporan_anotasi.md')):
            raise FileExistsError('Keluaran penggabungan sudah ada')
        for file, (fields, rows) in outputs.items():
            write_rows(FOLDER / file, fields, rows)
        with (FOLDER / 'laporan_anotasi.md').open('x', encoding='utf-8') as file:
            file.write('\n'.join(report) + '\n')
        print('\n'.join(report))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
