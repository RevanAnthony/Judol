"""Single-use, locked evaluation of inspection.label. No training and no tuning."""

import argparse
import csv
import json
import math
import os
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from panel import BLIND, SECOND, encode, exclusive, rows, write_csv
from sumber import FROZEN, HERE, git, sha

STATUSES = ("promosi", "nonpromosi", "konteks belum cukup", "perlu verifikasi")
LABELS = {"P": "promosi", "N": "nonpromosi"}
QUEST = "Apakah halaman ini mengajak membeli, mendaftar, bertaruh, atau memakai layanan tertentu (termasuk promosi tersamar)? Jika ya, P."


def read_sheet(path, fields, roster, snapshot, second=False):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != fields:
            raise ValueError(f"Kolom berubah: {path.name}")
        result = {}
        field = "keputusan_kedua" if second else "keputusan"
        for r in reader:
            i = r["id"]
            if i in result or i not in roster or None in r or None in r.values():
                raise ValueError("ID/kolom anotasi tidak sah")
            original = snapshot[i]
            if (r["url"], r["domain_anonim"], r["cuplikan"]) != (
                original["url"],
                roster[i]["domain_anonim"],
                original["teks"][:500],
            ):
                raise ValueError("Identitas/cuplikan berubah: " + i)
            label = r[field].strip()
            if label not in (("P", "N", "R", "") if second else ("P", "N", "R")):
                raise ValueError("Keputusan kosong/tidak sah: " + i)
            result[i] = label
    if result.keys() != roster.keys():
        raise ValueError("ID lembar tidak sesuai manifest")
    return result


def inputs(base):
    lock = json.loads((base / "kunci.json").read_bytes())
    for f, field in [("snapshot.json", "snapshot"), ("MANIFEST.csv", "manifest")]:
        if sha((base / f).read_bytes()) != lock[field]:
            raise ValueError("Integritas gagal: " + f)
    if lock["commit"] != FROZEN:
        raise ValueError("Commit panel berubah")
    items = json.loads((base / "snapshot.json").read_bytes())
    manifest = rows(base / "MANIFEST.csv")
    snap = {r["id"]: r for r in items}
    roster = {r["id"]: r for r in manifest}
    if not (
        len(items)
        == len(snap)
        == len(roster)
        == len(manifest)
        == len({r["domain"] for r in items})
        and snap.keys() == roster.keys()
    ):
        raise ValueError("Identitas atau domain panel tidak unik")
    for i, r in roster.items():
        if r["snapshot_sha256"] != sha(encode(snap[i])):
            raise ValueError("Snapshot berubah")
    first = read_sheet(base / "anotasi_buta.csv", BLIND, roster, snap)
    sample = {i: r for i, r in roster.items() if r["anotator_kedua"] == "1"}
    second = read_sheet(base / "anotasi_buta_kedua.csv", SECOND, sample, snap, True)
    return lock, snap, roster, first, second


def agreement(first, second):
    pairs = [(i, first[i], b) for i, b in second.items() if b]
    n = len(pairs)
    if not n:
        return dict(n=0, persen=None, kappa=None, beda=[])
    same = sum(a == b for _, a, b in pairs)
    a = Counter(x for _, x, _ in pairs)
    b = Counter(y for _, _, y in pairs)
    expected = sum(a[k] * b[k] for k in "PNR")
    denominator = n * n - expected
    return dict(
        n=n,
        persen=100 * same / n,
        kappa=(same * n - expected) / denominator if denominator else None,
        beda=[
            dict(id=i, keputusan=x, keputusan_kedua=y) for i, x, y in pairs if x != y
        ],
    )


def recall(k, n):
    if not n:
        return dict(benar=k, n=0, nilai=None, wilson95=None)
    z = 1.959963984540054
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return dict(
        benar=k, n=n, nilai=p, wilson95=[max(0, mid - margin), min(1, mid + margin)]
    )


def metrics(records):
    matrix = {v: dict.fromkeys(STATUSES, 0) for v in LABELS.values()}
    for r in records:
        matrix[LABELS[r["label_manusia"]]][r["status_aplikasi"]] += 1
    n = len(records)
    counts = {
        "langsung_benar": sum(matrix[k][k] for k in LABELS.values()),
        "salah": matrix["promosi"]["nonpromosi"] + matrix["nonpromosi"]["promosi"],
    }
    for s in STATUSES[2:]:
        counts[s] = sum(row[s] for row in matrix.values())
    assert sum(counts.values()) == n
    return dict(
        n=n,
        matriks=matrix,
        jumlah=counts,
        persen={k: 100 * v / n if n else None for k, v in counts.items()},
        recall={k: recall(row[k], sum(row.values())) for k, row in matrix.items()},
    )


def markdown(result):
    lines = [
        "# Laporan uji aplikasi",
        result["status_uji"],
        "Commit " + result["commit"],
        f"R dikeluarkan: {result['r_dikeluarkan']}.",
        "Acuan manual: " + QUEST,
        "Definisi P mencakup iklan komersial umum. Selisih dengan ruang lingkup promosi judi dapat memengaruhi hasil.",
    ]

    def pct(x):
        return "tidak tersedia" if x is None else f"{x:.2f}%".replace(".", ",")

    for name, m in result["kelompok"].items():
        lines += [
            "",
            f"## {name} (n={m['n']})",
            "",
            "| Label manusia | " + " | ".join(STATUSES) + " |",
            "|---|" + "---:|" * 4,
        ]
        for label, row in m["matriks"].items():
            lines.append(
                "| " + label + " | " + " | ".join(str(row[s]) for s in STATUSES) + " |"
            )
        for k, n in m["jumlah"].items():
            lines += ["", f"{k}: {n}/{m['n']} ({pct(m['persen'][k])})."]
        for k, v in m["recall"].items():
            interval = (
                " – ".join(pct(x * 100) for x in v["wilson95"])
                if v["wilson95"]
                else "tidak tersedia"
            )
            lines += [
                "",
                f"Recall {k}: {v['benar']}/{v['n']} ({pct(100 * v['nilai'] if v['nilai'] is not None else None)}), Wilson 95% {interval}.",
            ]
    for name, row in result["kelompok"]["seluruh"]["matriks"].items():
        n = sum(row.values())
        lines.append(
            f"Target 30–40 {name}: {n} tersedia, kurang {max(0, 30 - n)} dari batas bawah."
        )
    a = result["anotator"]
    lines += [
        "",
        "## Anotator",
        f"{a['n']} baris berpasangan. Kecocokan {pct(a['persen'])}. Kappa {a['kappa'] if a['kappa'] is not None else 'tidak tersedia'}.",
        "Rincian ada di salah.csv dan beda_anotator.csv.",
        "",
        "## Batasan",
        "Seed dipilih terarah. Teks sangat pendek dan halaman di luar penyaring topik historis dapat tersisih. Label utama berasal dari anotator pertama. Dua status tunda dihitung dalam penyebut recall.",
        "Cakupan sumber riwayat dan arsip yang belum diperiksa tercatat di laporan.json. Tes perangkat lunak tidak masuk panel.",
    ]
    return "\n\n".join(lines) + "\n"


def frozen_runner(rev, tmp):
    # Export only trusted backend files from the specified Git object; never use a running, unversioned HTTP server.
    names = ("main.py", "inspection.py", "model.joblib", "model.json")
    for name in names:
        (tmp / name).write_bytes(git("show", rev + ":webapp/backend/" + name))
    sys.path.insert(0, str(tmp))
    import main

    main.frozen()
    return main


def run(base, ulang=None, agreement_only=False):
    with exclusive(base):
        lock, snap, roster, first, second = inputs(base)
        labels_hash = sha(encode(first))
        if agreement_only:
            start = json.loads((base / "mulai_evaluasi.json").read_bytes())
            if labels_hash != start["label_sha256"]:
                raise ValueError("Keputusan utama berubah.")
            with (base / "kecocokan_kedua.json").open("x") as f:
                json.dump(agreement(first, second), f, indent=2)
            return
        rev = FROZEN
        if ulang:
            if not (base / "mulai_evaluasi.json").exists():
                raise ValueError("Belum ada evaluasi utama")
            rev = git("rev-parse", "--verify", ulang + "^{commit}").decode().strip()
            if (
                json.loads((base / "mulai_evaluasi.json").read_bytes())["label_sha256"]
                != labels_hash
            ):
                raise ValueError("Keputusan utama berubah")
        official = not ulang
        dest = base / ("hasil" if official else "hasil_ulang_" + rev[:12])
        marker = base / (
            "mulai_evaluasi.json" if official else "mulai_ulang_" + rev[:12] + ".json"
        )
        if marker.exists() or dest.exists():
            raise FileExistsError("Versi ini sudah dibuka; pengulangan buta ditolak.")
        ids = [i for i in roster if first[i] in LABELS]
        with (
            tempfile.TemporaryDirectory() as modeldir,
            tempfile.TemporaryDirectory(dir=base, prefix=".hasil-") as d,
        ):
            app = frozen_runner(rev, Path(modeldir)) if ids else None
            samples = [app.Sample(text=snap[i]["teks"]) for i in ids]
            record = dict(
                commit=rev,
                manifest=lock["manifest"],
                label_sha256=labels_hash,
                waktu_utc=datetime.now(timezone.utc).isoformat(),
            )
            with marker.open("x") as f:
                json.dump(record, f, indent=2)
            result_rows = []
            for offset in range(0, len(ids), 16):
                for i, out in zip(
                    ids[offset : offset + 16],
                    app.classify(samples[offset : offset + 16]),
                    strict=True,
                ):
                    result_rows.append(
                        dict(
                            id=i,
                            domain_anonim=roster[i]["domain_anonim"],
                            jenis_kasus=roster[i]["jenis_kasus"],
                            status_aplikasi=out["inspection"]["label"],
                            label_manusia=first[i],
                        )
                    )
            groups = {"seluruh": metrics(result_rows)}
            for kind in ("mudah", "sulit"):
                groups[kind] = metrics(
                    [r for r in result_rows if r["jenis_kasus"] == kind]
                )
            agreement_data = agreement(first, second)
            report = record | dict(
                status_uji="uji terkunci pertama"
                if official
                else "uji ulang, tidak lagi buta",
                cakupan=lock["cakupan"],
                kelompok=groups,
                r_dikeluarkan=sum(x == "R" for x in first.values()),
                anotator=agreement_data,
            )
            tmp = Path(d)
            fields = [
                "id",
                "domain_anonim",
                "jenis_kasus",
                "status_aplikasi",
                "label_manusia",
            ]
            write_csv(tmp / "prediksi.csv", fields, result_rows)
            write_csv(
                tmp / "salah.csv",
                fields,
                [
                    r
                    for r in result_rows
                    if r["status_aplikasi"] in LABELS.values()
                    and r["status_aplikasi"] != LABELS[r["label_manusia"]]
                ],
            )
            write_csv(
                tmp / "beda_anotator.csv",
                ["id", "keputusan", "keputusan_kedua"],
                agreement_data["beda"],
            )
            (tmp / "laporan.json").write_bytes(encode(report))
            (tmp / "laporan.md").write_text(markdown(report))
            tmp.rename(dest)
        print(dest / "laporan.md")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group()
    g.add_argument("--uji-ulang", metavar="COMMIT")
    g.add_argument("--kecocokan-saja", action="store_true")
    args = p.parse_args()
    os.umask(0o077)
    if not (HERE / "MANIFEST.csv").exists():
        raise SystemExit("Menunggu seed dan manifest; aplikasi belum dijalankan.")
    run(HERE, args.uji_ulang, args.kecocokan_saja)
