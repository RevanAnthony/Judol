"""Connect the published crawler and V8 experiment to the local V9 workflow."""
import argparse
import base64
import gzip
import importlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd
from requests.adapters import HTTPAdapter

from crawl import ARCHIVES, REPO, TEXT_COLUMNS, canonical, digest, norm, site, weak_category
from data_v9 import frozen_v6, read

HANDOFF = REPO / "pengembangan_v9_2026_12_01"
CANDIDATES_V31 = "hasil_crawl_nonpromosi_v3_1_pilot/nonpromosi_candidates.csv"
RAW_V3 = Path("pilot_results20/hasil_crawl_nonpromosi_v3_pilot/nonpromosi_candidates.csv")


def decode_crawler(out):
    out.mkdir(mode=0o700, parents=True, exist_ok=True)
    for packed in sorted((HANDOFF / "crawler_v3_1").glob("*.gz.b64")):
        unpacked = out / packed.name.removesuffix(".gz.b64")
        unpacked.write_bytes(gzip.decompress(base64.b64decode(packed.read_bytes())))


def pilot_v31(out):
    summary = out / "ringkasan.json"
    if summary.is_file():
        print(summary.read_text())
        return
    out.mkdir(mode=0o700, parents=True, exist_ok=True)
    assets = out / "aset"
    decode_crawler(assets)
    sys.path.insert(0, str(assets.resolve()))
    crawler = importlib.import_module("crawl_nonpromosi_v3_1")
    allowed = {"journal.umy.ac.id", "online-journal.unja.ac.id",
               "journal.um-surabaya.ac.id", "journal.umpr.ac.id"}
    seed_data = read(assets / "Nonpromosi_Seed_URLs_V3_minimal.csv")
    domains = seed_data.url.map(lambda u: urlsplit(u).hostname)
    selected = seed_data[domains.isin(allowed)].groupby(domains).head(1)
    if len(selected) != len(allowed):
        raise ValueError("Seed pilot tidak cocok dengan empat domain.")
    selected.to_csv(out / "seeds.csv", index=False)
    pd.DataFrame(columns=["domain", "archive_url"]).to_csv(out / "sources.csv", index=False)
    archives = pd.concat([read(path)[["url", "final_url", "doc"]] for path in ARCHIVES])
    pd.DataFrame({
        "url_akhir": archives.final_url.where(archives.final_url.ne(""), archives.url),
        "hash_teks": archives.doc.map(lambda text: digest(" ".join(text.split()).casefold())),
    }).to_csv(out / "referensi_publik.csv", index=False)

    original_session = crawler.make_session
    original_check = crawler.PoliteCrawler.robots_allowed

    def no_retry_session():
        client = original_session()
        for protocol in ("http://", "https://"):
            client.mount(protocol, HTTPAdapter(max_retries=0))
        return client

    def allowed_domain(self, url):
        if urlsplit(url).hostname not in allowed:
            return False, "domain_di_luar_pilot"
        return original_check(self, url)

    crawler.make_session = no_retry_session
    crawler.PoliteCrawler.robots_allowed = allowed_domain
    sys.argv = [
        "crawl_nonpromosi_v3_1.py", "--sources", str(out / "sources.csv"),
        "--seeds", str(out / "seeds.csv"), "--existing", str(out / "referensi_publik.csv"),
        "--target-new", "4", "--max-per-domain", "1", "--delay", "2", "--outdir", str(out),
    ]
    crawler.main()


def import_candidates(inputs, out):
    out.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = out / "dataset_nonpromosi_baru.csv"
    current = read(path) if path.is_file() else pd.DataFrame(columns=TEXT_COLUMNS)
    # Match extraction snapshots rather than overwriting an existing human review.
    seen_url = {canonical(url) for url in current.url}
    seen_text = {digest(norm(body)) for body in current.isi}
    if "asal_import" not in current:
        current["asal_import"] = ""
    batches = []
    for source_path in inputs:
        try:
            records = read(source_path)
        except pd.errors.EmptyDataError:
            continue
        required = {"url", "judul", "teks_deteksi", "lisensi"}
        if not required.issubset(records):
            raise ValueError(f"Kolom kandidat crawler V3.1 tidak lengkap pada {source_path.name}.")
        for row in records.to_dict("records"):
            if row.get("split_new") == "stress_negative":
                continue
            url = canonical(row.get("final_url") or row["url"])
            body, title = row.get("abstract_clean") or row["teks_deteksi"], row.get("title_review") or row["judul"]
            snapshot = digest(norm(body))
            if (not url or not norm(body) or not title.strip() or not row["lisensi"].strip()
                    or url in seen_url or snapshot in seen_text):
                continue
            category, reason, confidence = weak_category(title, body)
            batches.append(dict(url=url, domain=site(url), judul=title, isi=body,
                                sumber=row.get("sumber_domain") or site(url), izin=row["lisensi"],
                                snapshot_id=snapshot, kategori_kandidat=category, alasan_klasifikasi=reason,
                                confidence=confidence, status_verifikasi="weak_label",
                                penilaian_manual="", pemeriksa="", asal_import="crawler_v3_1"))
            seen_url.add(url)
            seen_text.add(snapshot)
    merged = pd.concat([current, pd.DataFrame(batches, columns=current.columns)], ignore_index=True)
    merged.to_csv(path, index=False)
    merged.groupby(["domain", "sumber", "kategori_kandidat"]).size().rename("n").reset_index().to_csv(
        out / "distribusi_domain.csv", index=False)
    print(f"{len(batches)} snapshot untuk audit, {len(merged)} total kandidat.")


def reproduce_v8(root, out):
    v6 = root / "Judol_V6_Rekonstruksi"
    _, config = frozen_v6(v6)
    missing = [p for p in (root / RAW_V3, root / "results (21).zip",
                          root / "Audit_V6_3532_Label_Biner_AI.csv") if not p.is_file()]
    if missing:
        raise ValueError("Input V8 belum tersedia: " + ", ".join(str(p) for p in missing))
    with zipfile.ZipFile(root / "results (21).zip") as archive:
        if CANDIDATES_V31 not in archive.namelist():
            raise ValueError("ZIP pilot V3.1 tidak memuat CSV kandidat yang diperlukan.")
    result = out / "repro_v8"
    result.mkdir(mode=0o700, parents=True, exist_ok=True)
    subprocess.run(
        [sys.executable, str(HANDOFF / "v8/eksperimen.py"), str(root), str(result)],
        check=True,
    )
    measured = json.loads((result / "metrik.json").read_text())
    if measured["split_sha256"] != config["split_sha256"]:
        raise ValueError("Hash partisi V8 hasil eksekusi berbeda dari konfigurasi V6.")
    prior = read(HANDOFF / "v8/metrik.csv")
    compare = ["model", "panel", "n", "tn", "fp", "fn", "tp"]
    rerun = read(result / "metrik.csv")
    panels = ["validasi_V6", "uji_V6", "stress_negatif_baru"]
    expected = prior.loc[prior.panel.isin(panels), compare].sort_values(compare[:2]).reset_index(drop=True)
    observed = rerun.loc[rerun.panel.isin(panels), compare].sort_values(compare[:2]).reset_index(drop=True)
    if not observed.equals(expected):
        print("Matriks hasil ulang berbeda dari artefak historis. Tinjau metrik dan versi dependensi.", flush=True)
    else:
        print("Matriks validasi, uji, dan stress cocok dengan artefak historis.", flush=True)
    report = read(result / "prediksi_uji_PRIVATE.csv")
    report[["id", "versi", "label_AI", "V8_tambah_negatif"]].rename(
        columns={"V8_tambah_negatif": "prediksi"}).to_csv(out / "repro_v8_prediksi_test_PRIVATE.csv", index=False)
    print("Prediksi reproduksi V8 siap untuk evaluasi panel V6.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tahap", choices=["dekode-crawler", "pilot-v31", "impor-kandidat", "repro-v8"])
    parser.add_argument("--out", type=Path)
    parser.add_argument("--kandidat", type=Path, action="append", default=[])
    parser.add_argument("--input-root", type=Path, default=Path("input_privat"))
    args = parser.parse_args()
    if args.out is None:
        args.out = Path("hasil/crawl_v31") if args.tahap == "pilot-v31" else Path("hasil")
    try:
        if args.tahap == "dekode-crawler":
            decode_crawler(args.out)
        elif args.tahap == "pilot-v31":
            pilot_v31(args.out)
        elif args.tahap == "impor-kandidat":
            if not args.kandidat:
                parser.error("Tambahkan --kandidat untuk setiap CSV yang akan diimpor.")
            import_candidates(args.kandidat, args.out)
        else:
            reproduce_v8(args.input_root, args.out)
    except (ValueError, FileNotFoundError, zipfile.BadZipFile) as exc:
        parser.exit(2, f"{exc}\n")
