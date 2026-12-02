"""Read historical inputs only. Never import the application or score a page."""

import ast
import base64
import csv
import gzip
import hashlib
import importlib
import io
import json
import re
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FROZEN = "c374e199d5d9ae4ca7ef2978ca02a69acaabd925"
CRAWL = "2c954726f8ef94844a5f7cb8ba400102ac20b4af"
REFS = [
    FROZEN,
    CRAWL,
    "6e30d1dc95d45f0085aea105b8da7fa83eb67cbe",
    "eb920406f7ef881d55a9ef1178a1a29e7328ee4d",
    "ee33697369ba53ad63dfc9f85f036f0c0da3c293",
    "d54d98a7851ce3cb0e32aad674f3ec78ffd2e042",
]
TEXT = set(
    "teks text isi body full_text doc teks_deteksi teks_bersih clean_text cleaned_text cuplikan cuplikan_teks abstrak abstract konten content narasi cuplikan_a cuplikan_b bukti_konteks".split()
)
URL = set(
    "domain url situs url_akhir final_url url_unik host host_akhir website".split()
)
HASH = {"hash_teks", "body_hash", "texthash", "text_hash"}
# Also catch bare domains and defanged domains in documentation and notebooks.
HOST = re.compile(
    rb"(?<![\w-])(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}(?![\w-])", re.I
)
csv.field_size_limit(100_000_000)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def crawler(tmp):
    for file in [
        "crawl_tambahan/crawl_nonpromosi.py",
        "pengembangan_v4_2026_11_30/crawl.py",
        "pengembangan_v4_2026_11_30/validasi.py",
    ]:
        target = tmp / file
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(git("show", CRAWL + ":" + file))
    sys.path.insert(0, str(tmp / "crawl_tambahan"))
    return importlib.import_module("crawl_nonpromosi")


def historical_strings(code):
    """Expand literal fixture concatenations and repetitions without executing tests."""
    env = {}

    def value(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (str, int)):
            return node.value
        if isinstance(node, ast.List):
            return [value(x) for x in node.elts]
        if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant):
            coll = value(node.value)
            i = node.slice.value
            if isinstance(coll, list) and isinstance(i, int) and 0 <= i < len(coll):
                return coll[i]
        if isinstance(node, ast.Name):
            return env.get(node.id)
        if isinstance(node, ast.BinOp):
            a, b = value(node.left), value(node.right)
            if (
                isinstance(node.op, ast.Add)
                and isinstance(a, str)
                and isinstance(b, str)
            ):
                return (a + b)[:100000]
            if (
                isinstance(node.op, ast.Mult)
                and isinstance(a, str)
                and isinstance(b, int)
                and 0 < b <= 25000
            ):
                return (a * b)[:100000]

    tree = ast.parse(code)
    for node in sorted(ast.walk(tree), key=lambda n: getattr(n, "lineno", 0)):
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            env[node.targets[0].id] = value(node.value)
        item = value(node)
        if isinstance(item, str) and item.strip():
            yield item


class History:
    def __init__(self, c):
        self.c = c
        self.domains = set()
        self.hashes = set()
        self.seen_text = set()
        self.index = c.DuplicateIndex()
        self.counts = Counter()
        self.unreadable = set()

    @lru_cache(maxsize=65536)
    def domain(self, s):
        try:
            self.domains.add(self.c.domain(s))
        except (ValueError, UnicodeError):
            pass

    def text(self, s):
        s = s.strip()
        if not s:
            return
        digest = self.c.legacy.sha(self.c.legacy.norm(s).encode())
        if digest in self.seen_text:
            return
        self.seen_text.add(digest)
        self.hashes.add(digest)
        if re.search(r"\w", s):
            self.index.check(s, add=True)
        self.counts["teks_unik"] += 1

    def row(self, r):
        for k, v in r.items():
            if not isinstance(k, str) or not isinstance(v, str):
                continue
            k = k.lstrip("\ufeff").lower()
            if k in URL and v:
                self.domain(v)
            if k in TEXT:
                self.text(v)
        if r.get("judul") and isinstance(r["judul"], str):
            self.text(r["judul"])
            for k in ("isi", "body", "teks"):
                if isinstance(r.get(k), str):
                    for sep in (" ", "\n"):
                        self.text(r["judul"] + sep + r[k])
        for k in HASH:
            if isinstance(r.get(k), str):
                self.hashes.add(r[k].lower())

    def inspect(self, path, raw):
        p = path.lower()
        if p.endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                for m in z.infolist():
                    if m.flag_bits & 1:
                        self.unreadable.add(path)
                        continue
                    if not m.is_dir():
                        self.inspect(path + "!" + m.filename, z.read(m))
            return
        if p.endswith(".gz.b64"):
            payload = gzip.decompress(base64.b64decode(raw))
            # Some archives store JSON lines under a CSV-like outer name.
            fmt = ".jsonl" if payload.lstrip().startswith(b"{") else ".csv"
            self.inspect(path[:-7] + fmt, payload)
            return
        if p.endswith((".sqlite", ".db")):
            with sqlite3.connect(":memory:") as db:
                db.deserialize(raw)
                db.row_factory = sqlite3.Row
                for (table,) in db.execute(
                    "select name from sqlite_master where type='table'"
                ):
                    quoted = '"' + table.replace('"', '""') + '"'
                    for row in db.execute("select * from " + quoted):
                        self.row(dict(row))
            return
        if not p.endswith(
            (
                ".csv",
                ".tsv",
                ".txt",
                ".md",
                ".json",
                ".jsonl",
                ".ipynb",
                ".py",
                ".tsx",
                ".ts",
                ".html",
            )
        ):
            return
        self.counts["sumber_terbaca"] += 1
        for host in set(HOST.findall(raw.replace(b"[.]", b".").replace(b"(.)", b"."))):
            self.domain(host.decode("ascii"))
        code = raw.decode("utf-8-sig", "replace")
        if p.endswith((".csv", ".tsv")):
            for r in csv.DictReader(
                io.StringIO(code), delimiter="\t" if p.endswith(".tsv") else ","
            ):
                self.row(r)
        elif p.endswith((".json", ".jsonl")):

            def walk(x):
                if isinstance(x, dict):
                    self.row(x)
                    for v in x.values():
                        walk(v)
                elif isinstance(x, list):
                    for v in x:
                        walk(v)

            if p.endswith(".json"):
                walk(json.loads(code))
            else:
                for line in code.splitlines():
                    if line.strip():
                        walk(json.loads(line))
        elif p.endswith(".py") and ("test" in p or "bukti" in p or "cases" in p):
            for s in historical_strings(code):
                self.text(s)
        elif p.endswith(".ts") and "/tests/" in p:
            for s in re.findall(r'"((?:[^"\\]|\\.)*)"', code):
                for v in s.replace(r"\n", "\n").splitlines():
                    self.text(v)
            for s in re.findall(r"Buffer\.from\('([^']*)'\)", code):
                for row in csv.DictReader(
                    io.StringIO(s.replace(r"\uFEFF", "").replace(r"\n", "\n"))
                ):
                    self.row(row)


def inventory(history, extras):
    inventory = git("rev-list", "--objects", *REFS).decode().splitlines()
    extensions = (
        ".csv",
        ".tsv",
        ".md",
        ".txt",
        ".json",
        ".jsonl",
        ".py",
        ".ts",
        ".tsx",
        ".ipynb",
        ".html",
        ".zip",
        ".sqlite",
        ".gz.b64",
    )
    with subprocess.Popen(
        ["git", "cat-file", "--batch"],
        cwd=ROOT,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as proc:
        for line in inventory:
            oid, _, name = line.partition(" ")
            if not name.lower().endswith(extensions) or name.endswith(
                "package-lock.json"
            ):
                continue
            proc.stdin.write((oid + "\n").encode())
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            if len(header) != 3:
                raise ValueError("Objek Git hilang: " + name)
            raw = proc.stdout.read(int(header[2]))
            proc.stdout.read(1)
            if header[1] == b"blob":
                history.inspect(name, raw)
        proc.stdin.close()
        if proc.wait():
            raise ValueError("Git gagal membaca riwayat")
    for path in [HERE / "fixture_lokal_terdahulu.csv", *extras]:
        history.inspect(path.name, path.read_bytes())
    for path in ROOT.rglob("domain_lama_tambahan.txt"):
        for line in path.read_text().splitlines():
            if line.strip() and not line.lstrip().startswith("#"):
                history.domains.add(history.c.domain(line.strip()))
    return dict(
        domain=len(history.domains),
        **history.counts,
        arsip_terenkripsi=sorted(history.unreadable),
        refs=REFS,
    )
