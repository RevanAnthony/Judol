"""Kumpulkan snapshot ronde 2 dan bekukan alokasi sebelum anotasi."""
import argparse
import csv
import json
import random
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'anotasi'))
from crawl_nonpromosi import DuplicateIndex, PublicCrawler, challenge, domain, legacy, read_rows, topic, write_rows
from audit_domain import audit
from lxml import etree

site = lru_cache(maxsize=65536)(domain)
BRANDS = re.compile(r'\b(?:Dana|GoPay|OVO|ShopeePay|LinkAja|QRIS|Telegram|WhatsApp|TikTok|Instagram|Roblox|Steam|Free Fire|Mobile Legends|Higgs Domino|Facebook|YouTube|Google Play|Xendit|PayPal|Binance|Meta Platforms|Discord|Bank Mandiri|BCA|BRI|BNI|SeaBank|Tokopedia|Shopee|DraftKings|FanDuel|BetMGM|bet365|Stake\.com|Twitch|Kick\.com|Visa|Mastercard|ESPN|NCAA|Caesars|BetRivers)\b', re.I)
# DANA is also a common noun; require its brand typography separately.
BRANDS = re.compile(BRANDS.pattern.replace('Dana|', ''), re.I)
CTA = re.compile(r'(?i)\b(daftar sekarang|klik (?:di sini|disini) untuk daftar|klaim bonus|bonus new member|deposit sekarang|play now|register now|bet now)\b')
GAMBLING = re.compile(r'(?i)\b(judi|judol|perjudian|slot|gambling|togel|sportsbook|casino|kasino|taruhan|sports betting)\b')
EDITORIAL = re.compile(r'(?i)cegah|pencegah|literasi|dampak|kecanduan|penegakan|penyuluhan|edukasi|penanggulangan|analisis|tinjauan|perlindungan|regulasi|kesadaran')
QUERIES = (
    'judi online QRIS DANA transaksi dompet digital pencegahan',
    'judi online Higgs Domino Mobile Legends Free Fire penelitian dampak',
    'promosi judi online TikTok Telegram WhatsApp Instagram literasi digital',
    'perjudian online perlindungan konsumen fintech pembayaran perbankan',
    'advokasi pencegahan perjudian daring keluarga sekolah literasi',
    'dampak ekonomi sosial perjudian daring desa masyarakat',
    'penanggulangan tindak pidana judi online perspektif hukum Indonesia',
    'pencegahan judi online kebijakan digital hukum pidana kepolisian',
    'perjudian daring kesehatan jiwa kecanduan remaja Indonesia',
    'analisis penanganan judi online cybercrime literasi digital Indonesia',
    'judi online tindakan preventif pemberdayaan masyarakat pengabdian sekolah',
    'judi online media sosial pendidikan Indonesia santri psikologi',
    'penegakan hukum tindak pidana perjudian online teknologi Indonesia',
    'judi online literasi keuangan orang tua anak penyuluhan masyarakat desa',
)
FIELD = ('id','url','domain','teks','sumber_jenis','hard_negative','metode_ambil','jalur','peruntukan')


def valid_site(address):
    try:
        parts = urlsplit(address)
        if (parts.scheme != 'https' or parts.username or parts.password or parts.port not in (None, 443)
                or any(ch.isspace() for ch in address)):
            return None
        return site(address)
    except ValueError:
        return None


def add_text(index, text):
    if text.strip() and re.search(r'\w', text):
        index.check(text, add=True)


def load_old(snapshot, forbidden, extra_history):
    index = DuplicateIndex()
    old = set()
    unique = set()
    paths = subprocess.check_output(['git','ls-files','*.csv'], cwd=ROOT, text=True).splitlines()
    def ingest(rows):
        for row in rows:
            for k in ('domain','url','final_url','url_akhir','url_unik','host','host_akhir'):
                val = (row.get(k) or '').strip()
                if val:
                    try:
                        old.add(site(val))
                    except ValueError:
                        pass
            for key in ('full_text','doc','teks_deteksi','isi','teks'):
                text = (row.get(key) or '').strip()
                if text:
                    digest = legacy.sha(legacy.norm(text).encode())
                    if digest not in unique:
                        unique.add(digest)
                        add_text(index, text)
    for name in paths:
        if name.startswith(('data/','hasil_crawling_3000/','hasil_pola_promosi/','terpadu_judol/')):
            with (ROOT / name).open(encoding='utf-8-sig', newline='') as f:
                ingest(csv.DictReader(f))
    for path in (snapshot, *extra_history):
        with path.open(encoding='utf-8-sig', newline='') as f:
            ingest(csv.DictReader(f))
    for line in forbidden.read_text(encoding='utf-8-sig').splitlines():
        if line.strip() and not line.lstrip().startswith('#'):
            old.add(site(line.strip()))
    return old, index, len(unique)


def discover(query):
    url = 'https://api.crossref.org/works?' + urlencode({
        'query.title': query, 'rows': 500, 'filter': 'type:journal-article,from-pub-date:2023-01-01',
        'select':'DOI,title,resource'})
    try:
        with urlopen(Request(url, headers={'User-Agent':legacy.UA}), timeout=20) as response:
            works = json.load(response)['message']['items']
    except (OSError, ValueError) as error:
        return [], str(error)
    matches = []
    for work in works:
        title = ' '.join(work.get('title', []))
        url = work.get('resource', {}).get('primary', {}).get('URL', '')
        if (GAMBLING.search(title) and EDITORIAL.search(title) and
                re.search(r'/article/(?:view|detail)/',urlsplit(url).path,re.I)):
            matches.append((url, bool(BRANDS.search(title) or 'DANA' in title)))
    return matches, ''


def hard_signal(text):
    return bool(BRANDS.search(text) or re.search(r'\bDANA\b', text))


def source_kind(url, lane, method):
    host, path = urlsplit(url).hostname or '', urlsplit(url).path.lower()
    if lane == 'promosi':
        if any(word in path for word in ('review','ulasan','best','terbaik','offer')):
            return 'ulasan_atau_afiliasi'
        if any(word in path for word in ('artikel','blog','news','berita')):
            return 'artikel_atau_sponsor'
        return 'landing'
    if method == 'crossref' or '/article/view/' in path:
        return 'edukasi_jurnal'
    if '/blog/' in path:
        return 'blog'
    if host.endswith('.go.id') or '/docs/' in path:
        return 'dokumentasi_edukasi'
    return 'berita_atau_ulasan'


def fetch(job):
    url, lane, method, domain_name = job
    try:
        raw, kind, charset = PublicCrawler().fetch(url)
    except Exception as error:
        code = getattr(error,'code',None)
        return None, 'gagal_ambil', f'http_{code}' if code else str(error)
    try:
        if kind not in {'text/html','application/xhtml+xml'}:
            raise ValueError('bukan_html')
        decoded = raw.decode('utf-8','replace')
        if re.search(r'(?i)isAccessibleForFree["\s]*:\s*"?false|(?:subscribe|sign in|log in) to (?:continue reading|read this article)|(?:berlangganan|masuk) untuk melanjutkan membaca',decoded):
            raise ValueError('akses_terbatas')
        title, body, _ = legacy.parse(raw,charset)
        if challenge.search(title):
            raise ValueError('halaman_tantangan')
        text = title + ' ' + body
        if not GAMBLING.search(text) and not topic.search(text):
            raise ValueError('topik_tidak_cocok')
        if lane == 'nonpromosi' and CTA.search(body):
            raise ValueError('penanda_ajakan_perlu_telaah')
        if lane == 'promosi' and not (GAMBLING.search(text) and re.search(
                r'(?i)bonus|deposit|daftar|register|odds|bet now|taruhan|sportsbook|afiliasi',text)):
            raise ValueError('penanda_kandidat_promosi_kurang')
        hard = lane == 'nonpromosi' and hard_signal(text)
    except (ValueError, etree.LxmlError) as error:
        return None, 'gagal_saring', str(error)
    return (text, body, hard), '', ''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('snapshot','forbidden','seeds','output'):
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--history', type=Path, action='append', default=[])
    parser.add_argument('--extra-domains', type=Path, required=True)
    parser.add_argument('--skip-crossref',action='store_true')
    parser.add_argument('--target-uji',type=int)
    parser.add_argument('--cap-np',type=int,default=195)
    parser.add_argument('--cap-promosi',type=int,default=55)
    parser.add_argument('--kuota-promosi',type=int,default=30)
    args = parser.parse_args()
    manual = json.loads(args.seeds.read_text())
    old,index,old_texts = load_old(args.snapshot,args.forbidden,args.history)
    print('Riwayat awal',len(old),old_texts,flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        discovery = [] if args.skip_crossref else list(pool.map(discover,QUERIES))
    web = [(url,'nonpromosi','pencarian_web') for url in manual['nonpromosi']]
    promo = [(url,'promosi','pencarian_web') for url in manual['promosi']]
    seed = [(url,'nonpromosi','seed_kurasi') for url in manual.get('manual_np',[])]
    br = [(url,'nonpromosi','crossref') for matches,_ in discovery for url,hard in matches if hard]
    jr = [(url,'nonpromosi','crossref') for matches,_ in discovery for url,hard in matches if not hard]
    candidates = {}
    pre = Counter()
    for url,lane,method in seed+web+br+jr+promo:
        domain_name=valid_site(url)
        if not domain_name or domain_name in old:
            pre['domain_lama_atau_url_tidak_sah']+=1
            continue
        if domain_name in candidates:
            pre['domain_berulang']+=1
            continue
        candidates[domain_name] = (url,lane,method,domain_name)
    # The Git scan covers history, archived seeds, notebooks and checked-in documents.
    if candidates:
        evidence,checked = audit(set(candidates),args.extra_domains)
    else:
        raise SystemExit('Tidak ada kandidat')
    old.update(evidence.keys())
    jobs=[]
    limits={'nonpromosi':args.cap_np,'promosi':args.cap_promosi}
    found=Counter()
    for d,job in candidates.items():
        lane=job[1]
        if d in evidence:
            pre['irisan_git']+=1
        elif found[lane]<limits[lane]:
            jobs.append(job);found[lane]+=1
    print('URL dijadwalkan',dict(found),'historis Git',checked,'sebelum HTTP',dict(pre),flush=True)

    args.output.mkdir(parents=True,exist_ok=False)
    all_rows=[]; logs=[]
    with ThreadPoolExecutor(max_workers=18) as pool:
        for (url,lane,method,d),(result,status,reason) in zip(jobs,pool.map(fetch,jobs),strict=True):
            if result is not None:
                text,body,hard=result
                reason=index.check(text) or index.check(body)
                if reason:
                    status='duplikat'
                else:
                    status='calon'
                    add_text(index,text)
                    add_text(index,body)
                    all_rows.append(dict(id=legacy.sha(url.encode())[:20],url=url,domain=d,teks=text,
                                         sumber_jenis=source_kind(url,lane,method),hard_negative='ya' if hard else 'tidak',
                                         metode_ambil=method,jalur=lane))
            logs.append(dict(url=url,domain=d,jalur=lane,metode_ambil=method,status=status,alasan=reason))
            if len(logs)%10==0:
                print('Progres',len(logs),len(all_rows),flush=True)
    rng=random.Random(42)
    negatives=sorted((r for r in all_rows if r['jalur']=='nonpromosi'),key=lambda r:r['domain'])
    promotions=sorted((r for r in all_rows if r['jalur']=='promosi'),key=lambda r:r['domain'])
    rng.shuffle(negatives); rng.shuffle(promotions)
    # Reserve extra candidates for manual attrition while preserving room for training.
    test_count=min(28, max(min(20,len(negatives)),len(negatives)-65))
    if args.target_uji is not None:
        test_count=min(max(0,args.target_uji),len(negatives))
    stamp=datetime.now(timezone.utc).isoformat()
    accepted=negatives+promotions[:args.kuota_promosi]
    for i,row in enumerate(negatives):
        row['peruntukan']='uji_baru_np' if i<test_count else 'latih'
    for row in promotions[:args.kuota_promosi]:
        row['peruntukan']='uji_baru_promosi'
    assert len({r['domain'] for r in accepted})==len(accepted)
    assert not {r['domain'] for r in accepted}&old
    write_rows(args.output/'peruntukan_terkunci_ronde2.csv',('id','domain','peruntukan','seed','timestamp'),(
        {k:r[k] for k in ('id','domain','peruntukan')}|{'seed':42,'timestamp':stamp} for r in accepted))
    write_rows(args.output/'snapshot_ronde2.csv',FIELD,accepted)
    write_rows(args.output/'log_ronde2.csv',('url','domain','jalur','metode_ambil','status','alasan'),logs)
    test=[r for r in accepted if r['peruntukan'].startswith('uji')]
    rng.shuffle(test)
    fields=('id','url','domain','cuplikan_teks','keputusan_manual','catatan')
    write_rows(args.output/'anotasi_ronde2.csv',fields,(
        {k:r[k] for k in ('id','url','domain')}|dict(cuplikan_teks=r['teks'][:500],
                                                   keputusan_manual='',catatan='')
        for r in test+[r for r in accepted if r['peruntukan']=='latih']))
    stats=dict(dicoba=found,preflight=pre,git_terbaca=checked,domain_historis=len(old),
               teks_historis=old_texts,status={lane:Counter(r['status'] for r in logs if r['jalur']==lane) for lane in limits},
               alokasi=Counter(r['peruntukan'] for r in accepted),
               sumber_np=Counter(r['sumber_jenis'] for r in negatives),
               metode=Counter(r['metode_ambil'] for r in accepted),
               hard_np=sum(r['hard_negative']=='ya' for r in negatives),
               crossref_error=[err for _,err in discovery if err])
    (args.output/'ringkasan_crawl.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(stats,ensure_ascii=False),flush=True)


if __name__=='__main__':
    main()
