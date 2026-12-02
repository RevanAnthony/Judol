"""Freeze the ledger before creating the writable blind annotation sheets."""

import argparse
import csv
import fcntl
import json
import os
import random
import re
import tempfile
from contextlib import contextmanager
from pathlib import Path

from sumber import CRAWL, FROZEN, HERE, History, crawler, inventory, sha

SEED = 42
BLIND = ["id", "url", "domain_anonim", "cuplikan", "keputusan", "catatan"]
SECOND = ["id", "url", "domain_anonim", "cuplikan", "keputusan_kedua", "catatan"]
MANIFEST = [
    "id",
    "seed",
    "domain_anonim",
    "jenis_kasus",
    "hash_teks",
    "snapshot_sha256",
    "anotator_kedua",
]
HARD = re.compile(
    r"tiket|hiburan|konser|peringatan|berita|edukasi|tersamar|pendek|literasi", re.I
)


@contextmanager
def exclusive(base):
    with (base / ".panel.lock").open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def write_csv(path, fields, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2).encode()


def lock_panel(base, accepted, logs, coverage):
    if len(accepted) < 25:
        raise ValueError(
            f"{len(accepted)} lolos; kumpulkan setidaknya 25 untuk lembar kedua."
        )
    if len({r["domain"] for r in accepted}) != len(accepted):
        raise ValueError("Domain berulang")
    ordered = sorted(accepted, key=lambda r: r["id"])
    if len({r["id"] for r in ordered}) != len(ordered):
        raise ValueError("ID berulang")
    rng = random.Random(SEED)
    domains = sorted(r["domain"] for r in ordered)
    rng.shuffle(domains)
    aliases = {d: f"D{i:03d}" for i, d in enumerate(domains, 1)}
    rng.shuffle(ordered)
    subset = rng.sample(ordered, 25)
    second_ids = {r["id"] for r in subset}

    def sheet(r, field):
        return dict(
            id=r["id"],
            url=r["url"],
            domain_anonim=aliases[r["domain"]],
            cuplikan=r["teks"][:500],
            **{field: ""},
            catatan="",
        )

    with tempfile.TemporaryDirectory(dir=base, prefix=".panel-") as d:
        tmp = Path(d)
        (tmp / "snapshot.json").write_bytes(encode(ordered))
        manifest = [
            dict(
                id=r["id"],
                seed=SEED,
                domain_anonim=aliases[r["domain"]],
                jenis_kasus=r["jenis_kasus"],
                hash_teks=r["hash_teks"],
                snapshot_sha256=sha(encode(r)),
                anotator_kedua=int(r["id"] in second_ids),
            )
            for r in ordered
        ]
        write_csv(tmp / "MANIFEST.csv", MANIFEST, manifest)
        write_csv(
            tmp / "anotasi_buta.csv", BLIND, [sheet(r, "keputusan") for r in ordered]
        )
        write_csv(
            tmp / "anotasi_buta_kedua.csv",
            SECOND,
            [sheet(r, "keputusan_kedua") for r in subset],
        )
        write_csv(
            tmp / "log_crawl.csv", ["baris", "url", "domain", "status", "alasan"], logs
        )
        (tmp / "kunci.json").write_bytes(
            encode(
                dict(
                    commit=FROZEN,
                    crawler=CRAWL,
                    seed=SEED,
                    cakupan=coverage,
                    manifest=sha((tmp / "MANIFEST.csv").read_bytes()),
                    snapshot=sha((tmp / "snapshot.json").read_bytes()),
                )
            )
        )
        files = [
            "MANIFEST.csv",
            "snapshot.json",
            "log_crawl.csv",
            "kunci.json",
            "anotasi_buta.csv",
            "anotasi_buta_kedua.csv",
        ]
        if any((base / f).exists() for f in files):
            raise FileExistsError("Keluaran sudah ada; panel terkunci.")
        created = []
        try:
            for name in files:
                os.link(tmp / name, base / name)
                created.append(base / name)
        except BaseException:
            for path in created:
                path.unlink()
            raise


def prepare(base, extras, complete):
    os.umask(0o077)
    if (base / "MANIFEST.csv").exists():
        raise FileExistsError("MANIFEST.csv sudah terkunci.")
    with tempfile.TemporaryDirectory() as d:
        c = crawler(Path(d))
        seeds = c.read_rows(base / "seed_urls.csv", ("url", "sumber_jenis"))
        if not seeds:
            print("Seed kosong. Tidak ada permintaan HTTP, manifest atau label.")
            return
        meta = {}
        for r in seeds:
            url = r["url"].strip()
            source = r["sumber_jenis"].strip()
            kind = (r.get("jenis_kasus") or "").strip()
            if (
                not url
                or not source
                or kind not in ("", "mudah", "sulit")
                or url in meta
            ):
                raise ValueError(
                    "Seed kosong, URL berulang, atau jenis_kasus tidak valid."
                )
            meta[url] = (source, kind)
        with exclusive(base):
            if (base / "MANIFEST.csv").exists():
                raise FileExistsError("Panel sudah terkunci.")
            extras = list(
                dict.fromkeys(
                    [*sorted((base / ".cache/riwayat").glob("*.csv")), *extras]
                )
            )
            h = History(c)
            coverage = inventory(h, extras)
            if complete:
                c.load_history(complete, require_diagnostic=True)
                h.inspect(complete.name, complete.read_bytes())
            coverage.update(
                status="BELUM_DICEK_PENUH",
                riwayat_privat_diberikan=bool(complete),
                domain=len(h.domains),
                sumber_tambahan=[
                    dict(nama=p.name, sha256=sha(p.read_bytes())) for p in extras
                ],
            )
            # Historical collector validates source taxonomy. Keep the original metadata in the snapshot.
            ordered_urls = sorted(
                meta,
                key=lambda u: (
                    not (
                        meta[u][1] == "sulit"
                        or (not meta[u][1] and HARD.search(meta[u][0]))
                    )
                ),
            )
            jobs = [
                dict(
                    url=u,
                    sumber_jenis=meta[u][0] if meta[u][0] in c.TYPES else "lainnya",
                )
                for u in ordered_urls
            ]
            accepted, logs = c.collect(
                jobs, h.domains, h.hashes, h.index, c.PublicCrawler()
            )
            original_line = {r["url"].strip(): n for n, r in enumerate(seeds, 2)}
            for log in logs:
                log["baris"] = original_line[log["url"]]
            keep = []
            for r in accepted:
                if len(r["teks"]) > 24000:
                    log = next(x for x in logs if x["url"] == r["url"])
                    log.update(
                        status="gagal_saring", alasan="melebihi_batas_input_aplikasi"
                    )
                    continue
                source, kind = meta[r["url"]]
                kind = kind or (
                    "sulit"
                    if len(r["teks"].split()) <= 40
                    or HARD.search(source + " " + r["teks"])
                    else "mudah"
                )
                keep.append(
                    {k: r[k] for k in ("id", "url", "domain", "teks", "hash_teks")}
                    | dict(jenis_kasus=kind, sumber_jenis=source)
                )
            print(
                f"{len(keep)} dari {len(seeds)} URL lolos; target label baru diketahui setelah anotasi."
            )
            lock_panel(base, keep, logs, coverage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--riwayat",
        type=Path,
        action="append",
        default=[],
        help="CSV snapshot/daftar domain atau fixture historis tambahan",
    )
    parser.add_argument(
        "--riwayat-lengkap",
        type=Path,
        help="Ekspor privat id,domain,teks,set termasuk 6 diagnostik",
    )
    args = parser.parse_args()
    prepare(HERE, args.riwayat, args.riwayat_lengkap)
