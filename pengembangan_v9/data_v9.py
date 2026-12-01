"""Prepare training additions while retaining the original V6 partition."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from threadpoolctl import threadpool_limits

from crawl import REPO, canonical, digest, norm, reference_keys, site
from siapkan import sanitized, skeleton

POS, NEG = "promosi", "nonpromosi"
V6 = REPO / "pengembangan_v6_2026_12_01"
CATEGORIES = {"general_negative", "hard_negative"}
HUMAN_FIELDS = ["penilaian_manual", "manual_label", "keputusan_audit", "penilai", "tanggal_audit", "approved_for_training", "catatan"]
PARTITION = "partition_PRIVATE.csv"
LABELS = "label_AI_V6_PRIVATE.csv"


def read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_v6(directory):
    directory = Path(directory)
    label_path = directory / LABELS
    partition_path = directory / PARTITION
    missing = [str(path) for path in (label_path, partition_path) if not path.is_file()]
    if missing:
        raise ValueError("Berkas privat V6 belum tersedia: " + ", ".join(missing))
    config = json.loads((V6 / "hasil/konfigurasi_beku.json").read_text())
    meta = json.loads((V6 / "partition_meta.json").read_text())
    partition = read(partition_path)
    labels = read(label_path)
    if sha(label_path) != config["label_sha256"]:
        raise ValueError("SHA-256 file anotasi V6 berbeda dari manifest publik.")
    if digest(partition[["id", "group", "split"]].to_csv(index=False)) != config["split_sha256"]:
        raise ValueError("SHA-256 ID, grup dan split V6 berbeda dari manifest publik.")
    if partition.split.value_counts().to_dict() != meta["split"]:
        raise ValueError("Ukuran split V6 berubah.")
    for field in ("id", "group", "site_group", "hash_teks_rekonstruksi"):
        if partition.groupby(field).split.nunique().gt(1).any():
            raise ValueError(f"Irisan antarpartisi V6 pada {field}.")
    labels = labels[["id", "versi", "label_AI"]]
    data = partition.merge(labels, on=["id", "versi"], how="left", validate="one_to_one")
    data["label_AI"] = data.label_AI.fillna("")
    for split, n in (("validation", config["n_val"]), ("test", config["n_test"])):
        labeled = data[data.split.eq(split) & data.label_AI.isin([NEG, POS])]
        if len(labeled) != n or not labeled.group.is_unique:
            raise ValueError(f"Panel berlabel {split} berbeda dari konfigurasi V6.")
    return data, config


def audit(out):
    candidates = read(out / "dataset_nonpromosi_baru.csv")
    path = out / "audit_label.csv"
    candidates["candidate_id"] = [digest(canonical(url) + "|" + snapshot)
                                  for url, snapshot in zip(candidates.url, candidates.snapshot_id)]
    candidates["jenis_kandidat"] = candidates.kategori_kandidat
    candidates["label_ai_recommendation"] = np.where(candidates.kategori_kandidat.eq("review_required"),
                                                      "review_required", NEG)
    candidates["split"] = "candidate_train"
    if path.exists():
        prior = read(path)
        if "candidate_id" in prior:
            fields = ["candidate_id", *HUMAN_FIELDS]
            for field in HUMAN_FIELDS:
                if field not in prior:
                    prior[field] = ""
            candidates = candidates.drop(columns=HUMAN_FIELDS, errors="ignore").merge(
                prior[fields], on="candidate_id", how="left", validate="one_to_one")
            candidates[HUMAN_FIELDS] = candidates[HUMAN_FIELDS].fillna("")
        else:
            fields = ["url", "snapshot_id", "status_verifikasi", "penilaian_manual", "pemeriksa"]
            candidates = candidates.drop(columns=fields[2:]).merge(
                prior[fields], on=fields[:2], how="left", validate="one_to_one")
            candidates = candidates.fillna({"status_verifikasi": "weak_label", "penilaian_manual": "", "pemeriksa": ""})
    for field in HUMAN_FIELDS:
        if field not in candidates:
            candidates[field] = ""
    candidates.to_csv(path, index=False)
    return candidates


def reject_near_duplicates(data, candidates):
    """Use the historical V4 2–3 gram similarity over publisher/brand-masked text."""
    matcher = HashingVectorizer(n_features=2**20, ngram_range=(2, 3), binary=True,
                                alternate_sign=False, dtype=np.float32)
    original_titles = set(data.title_clean.map(skeleton))
    candidate_title = candidates.judul.map(skeleton)
    raw = data.clean.map(skeleton).tolist() + candidates.isi.map(skeleton).tolist()
    vectors = matcher.transform(raw)
    prior = len(data)
    reasons = {}
    kept = set()
    with threadpool_limits(limits=2):
        for i, (row, title) in enumerate(zip(candidates.itertuples(), candidate_title)):
            if len(title.split()) >= 5 and title in original_titles:
                reasons[row.url] = "judul_mirip"
                continue
            similarities = (vectors[prior + i] @ vectors[:prior + i].T).tocsr()
            matches = similarities.indices[similarities.data >= 0.80]
            if any(j < prior or j - prior in kept for j in matches):
                reasons[row.url] = "teks_mirip"
                continue
            if len(title.split()) >= 5:
                original_titles.add(title)
            kept.add(i)
    return candidates.iloc[sorted(kept)], reasons


def screen(data, selected, directory, out):
    urls, hashes = reference_keys()
    urls.update(data.url_akhir.map(canonical))
    hashes.update(data.clean.map(norm).map(digest))
    hashes.update(data.hash_teks_rekonstruksi)
    domains = set(data.url_akhir.map(site)) | set(data.site_group)
    compare_text = data[["title_clean", "clean"]]
    full_audit = directory.parent / "Audit_V6_3532_Label_Biner_AI.csv"
    if full_audit.is_file():
        legacy = read(full_audit)
        urls.update(legacy.url_akhir.map(canonical))
        hashes.update(legacy.hash_teks_rekonstruksi)
        hashes.update(legacy.teks_deteksi.map(norm).map(digest))
        domains.update(legacy.url_akhir.map(site))
        compare_text = pd.concat([compare_text, legacy[["judul", "teks_deteksi"]].rename(
            columns={"judul": "title_clean", "teks_deteksi": "clean"})], ignore_index=True)
    stress_domains = set()
    reproduced = out / "repro_v8/metrik.json"
    if reproduced.is_file():
        stress_domains.update(json.loads(reproduced.read_text())["held_domains"])
    rejected = {}
    eligible = []
    for r in selected.itertuples():
        url = canonical(r.url)
        text_hash = digest(norm(r.isi))
        reason = ""
        if not url or not r.isi.strip() or not r.judul.strip() or r.domain != site(url):
            reason = "metadata_tidak_valid"
        elif url in urls or text_hash in hashes or digest(norm(sanitized(r.isi))) in hashes:
            reason = "url_atau_hash_lama"
        elif getattr(r, "asal_import", "") == "crawler_v3_1" and not reproduced.is_file():
            reason = "domain_stress_v8_belum_tersedia"
        elif r.domain in stress_domains:
            reason = "domain_stress_v8"
        elif r.domain in domains:
            reason = "domain_v6"
        if reason:
            rejected[r.url] = reason
            continue
        eligible.append(r.Index)
        urls.add(url)
        hashes.add(text_hash)
    selected = selected.loc[eligible].reset_index(drop=True)
    if len(selected):
        selected, near = reject_near_duplicates(compare_text, selected)
        rejected.update(near)

    return selected, rejected


def prepare(directory, out, *, screen_only=False, ai_audit=None):
    data, config = frozen_v6(directory)
    train = data[data.split.eq("train")]
    anchor = train.label_AI.isin([NEG, POS])
    weak = train.label_AI.eq("") & train.label_aturan.eq("indikasi promosi")
    anchors = train.loc[anchor, "label_AI"].value_counts()
    positive, negative, weak_positive = int(anchors.get(POS, 0)), int(anchors.get(NEG, 0)), int(weak.sum())
    if (int(anchor.sum()), weak_positive) != (config["n_anchor"], config["n_weak_positive"]):
        raise ValueError("Distribusi train berbeda dari konfigurasi V6.")
    target = max(0, positive + weak_positive - negative)
    current = audit(out)
    eligible, rejected = screen(data, current.copy(), directory, out)
    current["saringan_data"] = current.url.map(rejected).fillna("lolos_saringan_data")
    current.to_csv(out / "audit_label.csv", index=False)
    ok = (eligible.manual_label.eq(NEG) & eligible.keputusan_audit.eq("approve")
          & eligible.approved_for_training.eq("yes") & eligible.penilai.str.strip().ne("")
          & eligible.penilaian_manual.isin(CATEGORIES))
    selected = eligible[ok].assign(label_audit_v9=NEG, asal_label_v9="manusia",
                                   kategori_audit_v9=eligible.loc[ok, "penilaian_manual"])
    if ai_audit is not None:
        decisions = read(ai_audit)[["candidate_id", "label_audit_v9", "kategori_audit_v9", "alasan_ai"]]
        if not decisions.candidate_id.is_unique or not set(decisions.candidate_id) <= set(eligible.candidate_id):
            raise ValueError("ID audit AI harus unik dan lolos saringan.")
        negative_ai = decisions.label_audit_v9.eq(NEG) & decisions.kategori_audit_v9.isin(CATEGORIES)
        positive_ai = decisions.label_audit_v9.eq(POS) & decisions.kategori_audit_v9.eq(POS)
        ambiguous = decisions.label_audit_v9.eq("review_required") & decisions.kategori_audit_v9.eq("review_required")
        if not (negative_ai | positive_ai | ambiguous).all() or decisions.alasan_ai.str.strip().eq("").any():
            raise ValueError("Keputusan audit AI memerlukan label, kategori dan alasan yang sah.")
        has_human_decision = eligible.manual_label.ne("") | eligible.keputusan_audit.ne("")
        ai = eligible[~has_human_decision].merge(
            decisions[negative_ai | positive_ai], on="candidate_id", validate="one_to_one")
        selected = pd.concat([selected, ai.assign(asal_label_v9="AI")], ignore_index=True)
    report_sources = selected.asal_label_v9.value_counts().to_dict()
    report = dict(anchor_promosi=positive, anchor_nonpromosi=negative, weak_promosi=weak_positive,
                  gap_anchor=max(0, positive - negative), gap_baris_pelatihan=target,
                  gap_bobot_awal_v6_sebelum_pembobotan_kelas=positive + 0.2 * weak_positive - negative,
                  kandidat=len(current), lolos_saringan_data=len(eligible), menunggu_atau_ditolak=len(eligible)-len(selected),
                  asal_label=report_sources,
                  kandidat_lolos=len(selected), eksklusi=rejected)
    (out / "audit_preprocessing.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(json.dumps(report, ensure_ascii=False))
    if screen_only:
        return
    if selected.empty:
        raise ValueError("Belum ada kandidat terverifikasi manusia yang lolos pemeriksaan.")

    input_fields = set(data) & {"label_audit_v9", "kategori_audit_v9", "asal_label_v9"}
    if input_fields:
        raise ValueError("Partisi privat V6 memuat kolom khusus V9.")
    new = pd.DataFrame({
        "id": selected.url.map(lambda u: digest("v9:" + canonical(u))),
        "versi": selected.snapshot_id, "group": selected.domain.map(lambda d: "v9:" + d), "site_group": selected.domain,
        "hash_teks_rekonstruksi": selected.isi.map(norm).map(digest),
        "split": "train", "gelombang": "crawl_v9", "sumber_temuan": selected.sumber,
        "title_clean": selected.judul.map(sanitized), "clean": selected.isi.map(sanitized),
        "label_AI": "", "label_aturan": "", "url_akhir": selected.url,
        "label_audit_v9": selected.label_audit_v9, "kategori_audit_v9": selected.kategori_audit_v9,
        "asal_label_v9": selected.asal_label_v9,
    })
    if set(new.id) & set(data.id) or new.id.duplicated().any():
        raise ValueError("ID snapshot V9 bertabrakan.")
    pd.concat([data, new], ignore_index=True).fillna("").to_csv(out / "dataset_gabungan_v9.csv", index=False)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tahap", choices=["audit", "saring", "siapkan"])
    parser.add_argument("--v6", type=Path, default=Path("input_privat/Judol_V6_Rekonstruksi"))
    parser.add_argument("--out", type=Path, default=Path("hasil"))
    args = parser.parse_args()
    try:
        if args.tahap == "audit":
            data = audit(args.out)
            print(data.kategori_kandidat.value_counts().to_string())
        else:
            prepare(args.v6, args.out, screen_only=args.tahap == "saring")
    except (ValueError, FileNotFoundError) as exc:
        parser.exit(2, f"{exc}\n")
