"""Crawl publik untuk anotasi buta, dengan inventaris historis wajib."""
import argparse
import csv
import hashlib
import ipaddress
import json
import random
import re
import socket
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit

import tldextract
from lxml import etree, html
from protego import Protego

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'pengembangan_v4_2026_11_30'))
import crawl as legacy
from validasi import challenge, topic

SEED = 19
BOT = legacy.UA.split('/', 1)[0]
TYPES = {'berita', 'blog', 'dokumentasi', 'edukasi', 'lainnya'}
EXTRACT = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None,
                               include_psl_private_domains=True)
FIELDS = ('id url domain sumber_jenis teks panjang_teks hash_teks tanggal_crawl '
          'status_saring label_ai label_manual peruntukan').split()
ACCESS = re.compile(
    r'(?i)\bisAccessibleForFree["\s]*:\s*"?false\b|'
    r'\b(?:subscribe|sign in|log in) to (?:continue reading|read (?:the|this) article)\b|'
    r'\b(?:berlangganan|masuk|login) untuk (?:melanjutkan membaca|membaca artikel)\b'
)


def domain(value):
    parsed = urlsplit(value if '://' in value else 'https://' + value)
    host = (parsed.hostname or '').rstrip('.').encode('idna').decode().lower()
    if not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+', host):
        raise ValueError('host_tidak_valid')
    result = EXTRACT(host).top_domain_under_public_suffix
    if not result:
        raise ValueError('domain_terdaftar_tidak_ditemukan')
    return result


def read_rows(path, required):
    with path.open(encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)
        if not set(required) <= set(reader.fieldnames or ()):
            raise ValueError(f'{path}: kolom wajib {", ".join(required)}')
        rows = list(reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError(f'{path}: ada baris CSV dengan jumlah kolom yang salah')
        return rows


def write_rows(path, fields, rows):
    with path.open('x', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


class DuplicateIndex:
    def __init__(self):
        self.exact = set()
        self.sizes = []
        self.postings = defaultdict(list)

    def check(self, text, add=False):
        # split_grouped.py: NFKC, casefold, word tokens and exact 5-word Jaccard.
        words = re.findall(r'\w+', unicodedata.normalize('NFKC', text).casefold())
        if not words:
            raise ValueError('teks_tanpa_token')
        digest = legacy.sha(' '.join(words).encode())
        if digest in self.exact:
            return 'hash_normalisasi_sama'
        shingles = {tuple(words[i:i + 5]) for i in range(max(1, len(words) - 4))}
        reason = ''
        if not add:
            hits = Counter(i for token in shingles for i in self.postings.get(token, ()))
            if any(5 * common >= 4 * (len(shingles) + self.sizes[i] - common)
                   for i, common in hits.items()):
                reason = 'jaccard_5_kata_ge_0_80'
        else:
            for token in shingles:
                self.postings[token].append(len(self.sizes))
            self.sizes.append(len(shingles))
            self.exact.add(digest)
        return reason


def load_history(path, *, require_diagnostic=True):
    domains, hashes, ids = set(), set(), set()
    counts = Counter()
    text_counts = Counter()
    index = DuplicateIndex()
    for row in read_rows(path, ('id', 'domain', 'teks', 'set')):
        identifier = row['id'].strip()
        if not identifier or identifier in ids:
            raise ValueError('id_historis_kosong_atau_berulang')
        ids.add(identifier)
        split = row['set'].strip()
        if not split:
            raise ValueError('set_historis_kosong')
        counts[split] += 1
        domains.add(domain(row['domain'].strip()))
        for field in ('url', 'url_akhir'):
            if row.get(field, '').strip():
                domains.add(domain(row[field].strip()))
        text = row['teks']
        if text.strip():
            index.check(text, add=True)
            hashes.add(legacy.sha(legacy.norm(text).encode()))
            text_counts[split] += 1
        if row.get('hash_teks', '').strip():
            hashes.add(row['hash_teks'].strip().lower())
    if not all(text_counts[key] for key in ('train', 'validasi', 'uji')):
        raise ValueError('Riwayat wajib mencakup teks train, validasi, dan uji')
    if require_diagnostic and (counts['diagnostik'] != 6 or text_counts['diagnostik'] != 6):
        raise ValueError('Riwayat wajib mencakup tepat 6 artikel diagnostik dengan teks')
    return domains, hashes, index, counts, text_counts


class PublicCrawler:
    def __init__(self):
        self.policies = {}
        self.last_request = 0.0

    def request(self, url, delay):
        for attempt in range(2):
            time.sleep(max(0, self.last_request + delay - time.monotonic()))
            try:
                return legacy.fetch(url)
            except HTTPError as error:
                if error.code not in {500, 502, 503, 504} or attempt:
                    raise
            except (URLError, TimeoutError):
                if attempt:
                    raise
            finally:
                self.last_request = time.monotonic()

    def fetch(self, url):
        parsed = urlsplit(url)
        origin = f'{parsed.scheme}://{parsed.netloc}'
        if origin not in self.policies:
            addresses = socket.getaddrinfo(parsed.hostname, parsed.port or
                                           (443 if parsed.scheme == 'https' else 80),
                                           type=socket.SOCK_STREAM)
            if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global
                                    for item in addresses):
                raise ValueError('alamat_nonpublik')
            delay = 1.5
            try:
                raw, _, _ = self.request(origin + '/robots.txt', delay)
            except HTTPError as error:
                if error.code != 404:
                    raise ValueError(f'robots_http_{error.code}') from error
                raw = b''
            robots = raw.decode('utf-8-sig', 'replace')
            # Protego expects a unit even when the rate is written as N/seconds.
            robots = re.sub(r'(?im)^([ \t]*request-rate[ \t]*:[ \t]*\d+/\d+)(?=[ \t#\r]|$)',
                            r'\1s', robots)
            policy = Protego.parse(robots)
            delay = max(delay, policy.crawl_delay(BOT) or 0)
            rate = policy.request_rate(BOT)
            if rate and rate.requests:
                delay = max(delay, rate.seconds / rate.requests)
            self.policies[origin] = policy, delay
        policy, delay = self.policies[origin]
        if not policy.can_fetch(url, BOT):
            raise ValueError('robots_melarang')
        if delay > 60:
            raise ValueError('jeda_robots_lebih_dari_60_detik')
        return self.request(url, delay)


def extract_article(raw, content_type, charset):
    if content_type not in {'text/html', 'application/xhtml+xml'}:
        raise ValueError('bukan_html')
    if ACCESS.search(raw.decode('utf-8', 'replace')):
        raise ValueError('akses_terbatas')
    tree = html.fromstring(raw)
    if tree.xpath('//form//input[translate(@type,"PASSWORD","password")="password"]'):
        raise ValueError('form_login')
    title, body, _ = legacy.parse(raw, charset)
    if challenge.search(title):
        raise ValueError('halaman_tantangan')
    if not topic.search(title + ' ' + body):
        raise ValueError('topik_tidak_cocok')
    return title + ' ' + body, body


def collect(seeds, old_domains, hashes, index, crawler):
    accepted, logs, used = [], [], set()
    for number, row in enumerate(seeds, 2):
        url = row['url'].strip()
        source = row['sumber_jenis'].strip()
        log = {'baris': number, 'url': url, 'domain': '', 'status': '', 'alasan': ''}
        logs.append(log)
        try:
            parsed = urlsplit(url)
            if (parsed.scheme not in {'http', 'https'} or parsed.username is not None
                    or parsed.port not in {None, 80, 443} or any(c.isspace() for c in url)):
                raise ValueError('url_tidak_valid')
            site = domain(url)
        except ValueError as error:
            log.update(status='gagal_saring', alasan=str(error))
            continue
        log['domain'] = site
        if site in old_domains or site in used or source not in TYPES:
            status, reason = ('domain_lama', 'domain_ada_di_riwayat') if site in old_domains else (
                ('domain_terpakai', 'sudah_ada_artikel_lolos') if site in used else
                ('gagal_saring', 'sumber_jenis_tidak_dikenal'))
            log.update(status=status, alasan=reason)
            continue
        if re.search(r'(?i)(?:^|/)(login|signin|sign-in|subscribe)(?:/|$)', parsed.path):
            log.update(status='gagal_saring', alasan='url_akses_terbatas')
            continue
        try:
            response = crawler.fetch(url)
        except HTTPError as error:
            log.update(status='gagal_ambil', alasan=f'http_{error.code}')
            continue
        except (OSError, ValueError) as error:
            log.update(status='gagal_ambil', alasan=str(error))
            continue
        try:
            text, body = extract_article(*response)
            digest = legacy.sha(legacy.norm(text).encode())
            body_digest = legacy.sha(legacy.norm(body).encode())
            if {digest, body_digest} & hashes:
                reason = 'hash_crawler_sama'
            else:
                reason = index.check(text) or index.check(body)
        except (ValueError, etree.LxmlError) as error:
            log.update(status='gagal_saring', alasan=str(error))
            continue
        if reason:
            log.update(status='duplikat', alasan=reason)
            continue
        hashes.update((digest, body_digest))
        index.check(text, add=True)
        index.check(body, add=True)
        used.add(site)
        log['status'] = 'lolos'
        accepted.append(dict(id=legacy.sha(url.encode())[:20], url=url, domain=site,
                             sumber_jenis=source, teks=text, panjang_teks=len(text),
                             hash_teks=digest, tanggal_crawl=datetime.now(timezone.utc).isoformat(),
                             status_saring='lolos', label_ai='', label_manual=''))
    return accepted, logs


def allocate(rows, old_domains, split):
    domains = sorted(row['domain'] for row in rows)
    random.Random(SEED).shuffle(domains)
    test_count = (3 * len(domains) + 2) // 5 if split else len(domains)
    test_domains = set(domains[:test_count])
    assert len(set(domains)) == len(domains) and not set(domains) & old_domains
    for row in rows:
        row['peruntukan'] = 'uji_baru' if row['domain'] in test_domains else 'train'
    train = {row['domain'] for row in rows if row['peruntukan'] == 'train'}
    assert not train & test_domains and not (train | test_domains) & old_domains


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed-urls', type=Path, default=Path('seed_urls.csv'))
    parser.add_argument('--riwayat', type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--semua_uji', action='store_true')
    mode.add_argument('--split-60-40', action='store_true')
    args = parser.parse_args()
    output = ROOT / 'crawl_tambahan' / 'hasil_lokal'
    try:
        with args.riwayat.open('rb') as file:
            history_before = hashlib.file_digest(file, 'sha256').hexdigest()
        domains, hashes, index, history_counts, text_counts = load_history(args.riwayat)
        with args.riwayat.open('rb') as file:
            history_after = hashlib.file_digest(file, 'sha256').hexdigest()
        if history_before != history_after:
            raise ValueError('inventaris berubah saat dibaca')
        seeds = read_rows(args.seed_urls, ('url', 'sumber_jenis'))
        output.mkdir(parents=True, exist_ok=False)
    except (ValueError, OSError) as error:
        parser.error(str(error))

    accepted, logs = collect(seeds, domains, hashes, index, PublicCrawler())
    allocate(accepted, domains, args.split_60_40)
    manifest_fields = ('id', 'domain', 'hash_teks', 'peruntukan')
    write_rows(output / 'manifest_split.csv', manifest_fields,
               ({key: row[key] for key in manifest_fields} for row in accepted))
    write_rows(output / 'domain_larangan.csv', ('domain',),
               ({'domain': site} for site in sorted(domains)))
    write_rows(output / 'crawl_baru.csv', FIELDS, accepted)
    write_rows(output / 'crawl_log.csv', ('baris', 'url', 'domain', 'status', 'alasan'), logs)
    blind = [{key: row[key] for key in ('id', 'teks')} for row in accepted]
    random.Random(SEED + 1).shuffle(blind)
    write_rows(output / 'label_buta.csv', ('id', 'teks'), blind)
    with (output / 'ringkasan_batch.json').open('x', encoding='utf-8') as file:
        json.dump({'seed': SEED, 'riwayat_sha256': history_after,
                   'riwayat_per_set': history_counts, 'riwayat_teks_per_set': text_counts,
                   'domain_larangan': len(domains),
                   'mode': '60-40' if args.split_60_40 else 'semua_uji'}, file, indent=2)

    totals = Counter(row['status'] for row in logs)
    print(f'URL masuk: {len(seeds)} | Lolos: {len(accepted)} dari {len(seeds)}')
    for key in ('domain_lama', 'gagal_ambil', 'gagal_saring', 'duplikat', 'domain_terpakai'):
        print(f'{key}: {totals[key]}')
    for split in ('uji_baru', 'train'):
        group = [row for row in accepted if row['peruntukan'] == split]
        print(f'{split}: {len(group)} artikel, {len({row["domain"] for row in group})} domain unik')
    if len(accepted) < 20:
        print('Peringatan: hasil akhir kurang dari 20 artikel.')


if __name__ == '__main__':
    main()
