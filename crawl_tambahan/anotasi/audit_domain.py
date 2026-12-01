"""Cocokkan domain kandidat dengan sumber Git yang dapat dibaca dan daftar tambahan."""
import base64
import gzip
import io
import re
import subprocess
from collections import defaultdict
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[2]
EXTENSIONS = {'.csv', '.tsv', '.txt', '.json', '.jsonl', '.md', '.ipynb', '.py', '.html', '.sql'}
REFS = ('origin/main', 'origin/pengembangan/v9-handoff', 'origin/codex/v9-handoff-20261201')
IRISAN = 'IRISAN'
PARTIAL = 'BELUM_DICEK_PENUH'
CLEAR = 'BEBAS_TERVERIFIKASI'
RISK = 'Risiko sisa: manifest terenkripsi dan enam diagnostik V11 belum bisa dibandingkan.'


def audit(domains, additional):
    pattern = re.compile(
        rb'(?<![\w-])(' + b'|'.join(re.escape(site.encode('ascii')) for site in sorted(domains))
        + rb')(?![\w-]|\.[\w-])', re.I,
    )
    sources = defaultdict(set)
    checked_refs = []
    for ref in REFS:
        if subprocess.run(['git', 'rev-parse', '--verify', '--quiet', ref], cwd=ROOT,
                          stdout=subprocess.DEVNULL, check=False).returncode == 0:
            checked_refs.append(ref)
    if not checked_refs:
        checked_refs.append('HEAD')
    inventory = subprocess.check_output(
        ['git', 'rev-list', '--objects', *checked_refs], cwd=ROOT, text=True,
    )
    checked = 0
    with subprocess.Popen(['git', 'cat-file', '--batch'], cwd=ROOT,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as git:
        for line in inventory.splitlines():
            sha, sep, path = line.partition(' ')
            if not sep or path.startswith('crawl_tambahan/'):
                continue
            suffix = PurePosixPath(path).suffix.lower()
            if suffix not in EXTENSIONS | {'.zip', '.b64'}:
                continue
            git.stdin.write((sha + '\n').encode('ascii'))
            git.stdin.flush()
            header = git.stdout.readline().split()
            if len(header) != 3:
                raise ValueError(f'Objek Git tidak dapat dibaca: {sha}')
            raw = git.stdout.read(int(header[2]))
            git.stdout.read(1)
            if header[1] != b'blob':
                continue
            for name, contents in readable(path, raw):
                checked += 1
                text = contents.replace(b'[.]', b'.').replace(b'(.)', b'.')
                for match in pattern.finditer(text):
                    sources[match[1].decode('ascii').lower()].add(name)
        git.stdin.close()
        if git.wait():
            raise ValueError('Pembacaan objek Git gagal')
    if additional.is_file():
        from crawl_nonpromosi import domain
        for number, line in enumerate(additional.read_text(encoding='utf-8-sig').splitlines(), 1):
            value = line.strip()
            if value and not value.startswith('#'):
                try:
                    site = domain(value)
                except ValueError as error:
                    raise ValueError(f'Domain tambahan tidak sah pada baris {number}') from error
                if site in domains:
                    sources[site].add(additional.name)
    return sources, checked


def readable(path, raw):
    if path.lower().endswith('.zip'):
        try:
            with ZipFile(io.BytesIO(raw)) as archive:
                for member in archive.infolist():
                    if member.flag_bits & 1 or PurePosixPath(member.filename).suffix.lower() not in EXTENSIONS:
                        continue
                    yield f'{path}!{member.filename}', archive.read(member)
        except (BadZipFile, NotImplementedError):
            return
    elif path.lower().endswith('.gz.b64'):
        yield path, gzip.decompress(base64.b64decode(raw))
    elif PurePosixPath(path).suffix.lower() in EXTENSIONS:
        yield path, raw


def status_rows(indexed, allocation, additional, history=None):
    evidence, total = audit({row['domain'] for row in indexed.values()}, additional)
    if history is not None:
        from crawl_nonpromosi import load_history
        old, _, _, _, _ = load_history(history)
        for site in old & {row['domain'] for row in indexed.values()}:
            sources = evidence[site]
            sources.add(history.name)
    rows = []
    for row, split in allocation:
        site = row['domain']
        rows.append(dict(id=row['id'], domain=site, peruntukan=split,
                         status=IRISAN if evidence[site] else (CLEAR if history is not None else PARTIAL),
                         sumber_irisan=' | '.join(sorted(evidence[site]))))
    return rows, total
