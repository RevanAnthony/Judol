"""Crawl explicit, reviewed informational URLs using the V3 HTTP conventions."""
import argparse
import hashlib
import json
import random
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import pandas as pd
import requests
from bs4 import BeautifulSoup

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "pengembangan_2026_11_30"),
                str(REPO / "pengembangan_v4_2026_11_30")]
from Judol_Crawl_Terarah import MAX, UA, canonical
from siapkan import digest, norm, site

SEED = 42
ARCHIVES = (REPO / "hasil_crawling_3000/lanjut/halaman_unik.csv",
            REPO / "data/historis/dataset_web_valid.csv")
TEXT_COLUMNS = ("url", "domain", "judul", "isi", "sumber", "izin", "snapshot_id",
                "kategori_kandidat", "alasan_klasifikasi", "confidence", "status_verifikasi",
                "penilaian_manual", "pemeriksa")
LOG_COLUMNS = ("url", "domain", "sumber", "waktu_utc", "robots_http", "http_status", "status")


class StopFetch(Exception):
    pass


def parse(page):
    soup = BeautifulSoup(page, "html.parser")
    if soup.select_one("#challenge-form, .g-recaptcha, iframe[src*='captcha'], [itemprop='isAccessibleForFree'][content='false']"):
        raise StopFetch("captcha_atau_paywall")
    for node in soup.select("script,style,nav,footer,aside,noscript,form,.sidebar,.mw-editsection,.navbox, .infobox"):
        node.decompose()
    title = soup.select_one("h1.page_title, .page-header h1, h1") or soup.title
    # OJS often renders author metadata, references and navigation outside the abstract.
    content = (soup.select_one(".obj_article_details .item.abstract, .article-details .abstract")
               or soup.select_one("#mw-content-text .mw-parser-output")
               or soup.select_one("article, [itemprop='articleBody']")
               or soup.select_one("main"))
    heading = title.get_text(" ", strip=True) if title else ""
    body = content.get_text(" ", strip=True) if content else ""
    if not heading or len(body.split()) < 35:
        raise StopFetch("teks_artikel_kurang")
    if re.search(r"^(just a moment|access denied|attention required|verify you are human)\b", heading, re.I):
        raise StopFetch("tantangan_akses")
    return heading, " ".join(body.split())[:30000]


def weak_category(title, body):
    text = norm(title + " " + body)
    topic = re.search(r"\b(judi|judol|perjudian|gambling|togel|taruhan)\b", text)
    risk = re.search(r"\b(daftar sekarang|link alternatif|klaim bonus|situs judi terpercaya|main sekarang)\b", text)
    if risk:
        return "review_required", "Frasa ajakan muncul; cek siapa yang berbicara dan tujuan halaman.", "rendah"
    online_topic = re.search(r"\b(judol|(?:judi|perjudian|gambling|togel|taruhan)\s+(?:online|daring))\b", text)
    if online_topic:
        return "hard_negative", "Topik perjudian terdeteksi tanpa frasa ajakan yang diperiksa.", "rendah"
    if topic:
        return "review_required", "Perjudian muncul tetapi konteks daring belum jelas.", "rendah"
    return "general_negative", "Pencocokan istilah tidak mendeteksi topik atau frasa ajakan.", "rendah"


def reference_keys():
    urls, hashes = set(), set()
    for path in ARCHIVES:
        table = pd.read_csv(path, dtype=str, keep_default_na=False, usecols=["url", "final_url", "doc"])
        urls.update(filter(None, map(canonical, table.final_url.where(table.final_url.ne(""), table.url))))
        hashes.update(digest(norm(doc)) for doc in table.doc if doc.strip())
    return urls, hashes


def round_robin(manifest):
    queues = defaultdict(deque)
    rng = random.Random(SEED)
    entries = sorted(manifest[["url", "sumber", "izin"]].drop_duplicates().itertuples(index=False, name=None))
    rng.shuffle(entries)
    for url, source, permission in entries:
        url = canonical(url)
        if not url or not source.strip() or not permission.strip():
            raise ValueError("Setiap URL publik memerlukan sumber dan rujukan izin/ketentuan yang sudah diperiksa.")
        queues[source].append((url, source, permission))
    while queues:
        for source in list(queues):
            yield queues[source].popleft()
            if not queues[source]:
                del queues[source]


class Fetcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers["User-Agent"] = UA
        self.last = {}
        self.robots = {}

    def request(self, url, audit, key, delay=1.5):
        host = urlsplit(url).hostname
        time.sleep(max(0, delay - (time.monotonic() - self.last.get(host, 0))))
        self.last[host] = time.monotonic()
        with self.session.get(url, timeout=(4, 6), allow_redirects=False, stream=True) as response:
            audit[key] = response.status_code
            if response.status_code != 200:
                raise StopFetch(f"{key}_{response.status_code}")
            data = bytearray()
            finish_by = time.monotonic() + 12
            for chunk in response.iter_content(16384):
                data.extend(chunk)
                if len(data) > MAX:
                    raise StopFetch("respons_terlalu_besar")
                if time.monotonic() > finish_by:
                    raise StopFetch("waktu_baca_habis")
            return bytes(data), response.headers.get("Content-Type", "")

    def html(self, url, audit):
        p = urlsplit(url)
        origin = f"{p.scheme}://{p.netloc}"
        if origin not in self.robots:
            robot = RobotFileParser(origin + "/robots.txt")
            try:
                data, content_type = self.request(robot.url, audit, "robots_http")
                if "html" in content_type.lower() or not data.strip():
                    raise StopFetch("robots_tidak_valid")
                robot.parse(data.decode("utf-8-sig", errors="replace").splitlines())
                self.robots[origin] = robot, 200, ""
            except (StopFetch, requests.RequestException) as exc:
                status = audit["robots_http"]
                self.robots[origin] = None, status, "" if status in (404, 410) else f"robots_gagal_{status or type(exc).__name__}"
        robot, audit["robots_http"], error = self.robots[origin]
        if error:
            raise StopFetch(error)
        if robot and not robot.can_fetch(UA, url):
            raise StopFetch("robots_melarang")
        delay = 1.5
        if robot:
            rate = robot.request_rate(UA)
            delay = max(delay, robot.crawl_delay(UA) or 0, rate.seconds / rate.requests if rate and rate.requests else 0)
        if delay > 60:
            raise StopFetch("jeda_robots_melebihi_batas_pilot")
        data, content_type = self.request(url, audit, "http_status", delay)
        if "html" not in content_type.lower():
            raise StopFetch("bukan_html")
        return data


def collect(manifest, out, max_attempts, max_per_domain):
    out.mkdir(mode=0o700, parents=True, exist_ok=True)
    known_urls, known_hashes = reference_keys()
    fetcher = Fetcher()
    with sqlite3.connect(out / "crawl.sqlite") as db:
        db.execute("""CREATE TABLE IF NOT EXISTS attempts (
            url TEXT PRIMARY KEY, domain TEXT, text_hash TEXT, log TEXT NOT NULL, candidate TEXT
        )""")
        previous = db.execute("SELECT url, domain, text_hash, log FROM attempts").fetchall()
        counts = Counter(row[1] for row in previous if json.loads(row[3])["status"] != "url_arsip")
        seen = {row[0] for row in previous}
        known_hashes.update(row[2] for row in previous if row[2])
        attempts = sum(counts.values())
        for url, source, permission in round_robin(pd.read_csv(manifest, dtype=str, keep_default_na=False)):
            domain = site(url)
            if url in seen or counts[domain] >= max_per_domain or attempts >= max_attempts:
                continue
            audit = dict(url=url, domain=domain, sumber=source, waktu_utc=datetime.now(timezone.utc).isoformat(),
                         robots_http=None, http_status=None, status="ok")
            candidate = None
            text_hash = None
            try:
                if url in known_urls:
                    raise StopFetch("url_arsip")
                counts[domain] += 1
                attempts += 1
                html = fetcher.html(url, audit)
                title, body = parse(html)
                text_hash = digest(norm(body))
                if text_hash in known_hashes:
                    raise StopFetch("duplikat_hash_teks")
                known_hashes.add(text_hash)
                category, reason, confidence = weak_category(title, body)
                candidate = dict(url=url, domain=domain, judul=title, isi=body, sumber=source,
                                 izin=permission, snapshot_id=hashlib.sha256(html).hexdigest(),
                                 kategori_kandidat=category, alasan_klasifikasi=reason,
                                 confidence=confidence, status_verifikasi="weak_label",
                                 penilaian_manual="", pemeriksa="")
            except StopFetch as exc:
                audit["status"] = str(exc)
            except requests.RequestException as exc:
                audit["status"] = type(exc).__name__
            db.execute("INSERT INTO attempts VALUES (?,?,?,?,?)",
                       (url, domain, text_hash, json.dumps(audit), json.dumps(candidate) if candidate else None))
            db.commit()
            seen.add(url)
            print(audit["status"], domain, flush=True)
        rows = db.execute("SELECT log, candidate FROM attempts ORDER BY rowid").fetchall()
    logs = [json.loads(log) for log, _ in rows]
    candidates = [json.loads(candidate) for _, candidate in rows if candidate]
    pd.DataFrame(logs, columns=LOG_COLUMNS).to_csv(out / "crawl_log.csv", index=False)
    data = pd.DataFrame(candidates, columns=TEXT_COLUMNS)
    data.to_csv(out / "dataset_nonpromosi_baru.csv", index=False)
    data.groupby(["domain", "sumber", "kategori_kandidat"]).size().rename("n").reset_index().to_csv(
        out / "distribusi_domain.csv", index=False)
    print(dict(Counter(row["status"] for row in logs)), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path, default=Path("hasil"))
    parser.add_argument("--max-attempts", type=int, default=8)
    parser.add_argument("--max-per-domain", type=int, default=2)
    args = parser.parse_args()
    if min(args.max_attempts, args.max_per_domain) < 1:
        parser.error("Batas harus positif.")
    collect(args.manifest, args.out, args.max_attempts, args.max_per_domain)
