"""Audit offline atas snapshot pilot terhadap riwayat parsial atau lengkap."""
import argparse
from collections import Counter
from pathlib import Path

from crawl_nonpromosi import domain, legacy, load_history, read_rows, write_rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--riwayat', type=Path, required=True)
    parser.add_argument('--kandidat', type=Path, required=True)
    parser.add_argument('--laporan', type=Path, required=True)
    parser.add_argument('--riwayat-parsial', action='store_true')
    args = parser.parse_args()

    report = []
    try:
        domains, hashes, index, counts, _ = load_history(
            args.riwayat, require_diagnostic=not args.riwayat_parsial)
        snapshots = read_rows(args.kandidat, ('url', 'teks'))
        for row in snapshots:
            url, text = row['url'].strip(), row['teks']
            digest = legacy.sha(legacy.norm(text).encode())
            if domain(url) in domains:
                status = 'domain_lama'
            elif digest in hashes:
                status = 'hash_crawler_sama'
            else:
                status = index.check(text) or 'tanpa_irisan_terdeteksi'
            report.append({'id': legacy.sha(url.encode())[:20], 'url': url, 'status_audit': status})
        write_rows(args.laporan, ('id', 'url', 'status_audit'), report)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f'Riwayat: {sum(counts.values())} baris, {len(domains)} domain, '
          f'{counts["diagnostik"]} artikel diagnostik')
    print(f'Snapshot pilot: {len(report)}')
    for status, count in sorted(Counter(row['status_audit'] for row in report).items()):
        print(f'{status}: {count}')
    print('Cakupan: riwayat parsial' if args.riwayat_parsial else 'Cakupan: inventaris yang diberikan')


if __name__ == '__main__':
    main()
