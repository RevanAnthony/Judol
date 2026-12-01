"""Recover weak labels within the original partition and compare three low-cost fits."""
import argparse
import json
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import SGDClassifier
from threadpoolctl import threadpool_limits

from crawl import canonical, digest, norm, site
from data_v9 import CATEGORIES, NEG, POS, frozen_v6, read, reject_near_duplicates, screen, sha
from model_v9 import CLASSES, SEED, THRESHOLDS, bootstrap, metrics, predicted, text, vector
from siapkan import sanitized


def attach_audit(data, audit_path):
    fields = ["id", "versi", "label_audit_ai", "keyakinan_audit", "kandidat_training_weak_label"]
    old = read(audit_path)[fields]
    return data.merge(old, how="left", on=["id", "versi"], validate="one_to_one").fillna("")


def reliable_archive(data):
    enough_text = data.clean.str.split().str.len().ge(35)
    placeholder = data.title_clean.str.contains(r"\b(?:domain default page|access denied|not found)\b", regex=True)
    return (data.label_audit_ai.isin(["0", "1"]) & data.keyakinan_audit.eq("tinggi")
            & data.kandidat_training_weak_label.eq("True") & enough_text & ~placeholder)


def external_rows(base, frozen, supplement, directory, root):
    candidates = read(supplement).copy()
    if not candidates.kategori.isin(CATEGORIES).all() or candidates.alasan.str.strip().eq("").any():
        raise ValueError("Tambahan crawl memerlukan tipe nonpromosi dan alasan audit per baris.")
    candidates["domain"] = candidates.url.map(site)
    addition, rejects = screen(frozen, candidates, directory, root)
    prior_new = base[base.asal_label_v9.ne("")]
    known_urls = set(prior_new.url_akhir.map(canonical))
    duplicate = addition.url.map(canonical).isin(known_urls)
    rejects.update(dict.fromkeys(addition.loc[duplicate, "url"], "url_v9"))
    addition = addition[~duplicate]
    if not addition.empty and not prior_new.empty:
        addition, near = reject_near_duplicates(prior_new, addition)
        rejects.update(near)
    domain_groups = prior_new.drop_duplicates("site_group").set_index("site_group").group
    groups = addition.domain.map(domain_groups).fillna(addition.domain.map(lambda d: "v10:" + d))
    records = pd.DataFrame({
        "id": addition.url.map(lambda url: digest("v10:" + canonical(url))),
        "versi": addition.isi.map(norm).map(digest), "url_akhir": addition.url,
        "group": groups, "site_group": addition.domain,
        "hash_teks_rekonstruksi": addition.isi.map(norm).map(digest),
        "split": "train", "gelombang": "crawl_v10", "sumber_temuan": addition.sumber,
        "title_clean": addition.judul.map(sanitized), "clean": addition.isi.map(sanitized),
        "label_audit_v9": NEG, "asal_label_v9": "AI", "kategori_audit_v9": addition.kategori,
        "label_v10": NEG, "asal_pemulihan_v10": "crawl_AI",
    })
    return records, Counter(rejects.values())


def get_training(train):
    active_rule = (train.label_AI.eq("") & train.label_audit_v9.eq("") & train.label_v10.eq("")
                   & train.label_aturan.eq("indikasi promosi"))
    effective = train.label_AI.where(train.label_AI.isin(CLASSES), train.label_audit_v9)
    effective = effective.where(effective.isin(CLASSES), train.label_v10)
    effective.loc[active_rule] = POS
    data = train[effective.isin(CLASSES)].assign(y=effective, weak_rule=active_rule)
    return data


def fit_variant(data, train_matrix, validation_matrix, val):
    weight = np.select(
        [data.weak_rule, data.asal_pemulihan_v10.eq("arsip_AI"), data.asal_label_v9.eq("AI")],
        [.20, .35, .50], default=1.0,
    )
    weight /= np.sqrt(data.groupby("group").id.transform("size").to_numpy())
    y = data.y.to_numpy()
    for name in CLASSES:
        idx = y == name
        weight[idx] /= weight[idx].sum()
    weight *= len(weight) / weight.sum()
    model = SGDClassifier(loss="log_loss", alpha=.001, max_iter=2000, tol=1e-4, random_state=SEED)
    model.fit(train_matrix[data.index.to_numpy()], y, sample_weight=weight)
    scores = model.decision_function(validation_matrix)
    options = []
    for threshold in THRESHOLDS:
        met = metrics(val.label_AI, predicted(scores, threshold), scores)
        options.append((threshold, met))
    threshold, met = max(options, key=lambda row: (
        row[1]["macro_f1"], row[1][NEG]["recall"], row[1][POS]["recall"], -abs(row[0])))
    return model, threshold, met


def evaluate(model, vec, threshold, panel, label):
    score = model.decision_function(vec.transform(text(panel)))
    y = panel[label].to_numpy()
    p = predicted(score, threshold)
    met = metrics(y, p, score)
    if len(y) and panel.group.is_unique:
        met.update(bootstrap(y, p))
    return met, p, score


def main(root, directory, out, supplement):
    out.mkdir(mode=0o700, parents=True, exist_ok=True)
    config9 = json.loads((root / "konfigurasi_v9.json").read_text())
    dataset9 = root / "dataset_gabungan_v9.csv"
    model9 = root / "model_v9.joblib"
    if sha(dataset9) != config9["data_sha256"] or sha(model9) != config9["model_sha256"]:
        raise ValueError("Artefak V9 berbeda dari konfigurasi beku.")
    base = read(dataset9)
    train9 = get_training(base[base.split.eq("train")].assign(label_v10=""))
    original, config6 = frozen_v6(directory)
    original_splits = ["id", "versi", "group", "site_group", "split", "label_AI"]
    if not base[original_splits].iloc[:len(original)].reset_index(drop=True).equals(original[original_splits]):
        raise ValueError("Partisi asli atau label silver V6 berbeda.")
    archive_path = directory.parent / "Audit_V6_3532_Label_Biner_AI.csv"
    base = attach_audit(base, archive_path)
    external, rejects = external_rows(base, original, supplement, directory, root)
    full = pd.concat([base, external], ignore_index=True).fillna("")
    for key in ("id", "group", "site_group", "hash_teks_rekonstruksi", "url_akhir"):
        if full.groupby(key).split.nunique().gt(1).any():
            raise ValueError(f"Ada irisan antarpartisi pada {key}.")
    ok = reliable_archive(full)
    train = full[full.split.eq("train")].copy().reset_index(drop=True)
    archive_mask = (reliable_archive(train) & train.label_AI.eq("") & train.label_audit_v9.eq("")
                    & train.label_aturan.ne("indikasi promosi"))
    neg = archive_mask & train.label_audit_ai.eq("0")
    pos = archive_mask & train.label_audit_ai.eq("1")
    train.loc[neg, ["label_v10", "asal_pemulihan_v10"]] = [NEG, "arsip_AI"]
    data_a = get_training(train)
    train.loc[pos, ["label_v10", "asal_pemulihan_v10"]] = [POS, "arsip_AI"]
    data_b = get_training(train)
    weak_positive = data_b.weak_rule | (data_b.asal_pemulihan_v10.eq("arsip_AI") & data_b.y.eq(POS))
    dropped = data_b[weak_positive].sample(frac=.5, random_state=SEED).index
    data_c = data_b.drop(dropped)
    kept = full[~full.split.eq("train")]
    val = kept[kept.split.eq("validation") & kept.label_AI.isin(CLASSES)]
    vec = vector("char")
    vec.fit(text(train[train.label_AI.ne("kurang konteks")]))
    training_matrix = vec.transform(text(train))
    validation_matrix = vec.transform(text(val))
    models = []
    for name, data in [("negatif_diperluas", data_a), ("pulihkan_dua_kelas", data_b),
                       ("pulihkan_dan_undersampling", data_c)]:
        model, threshold, met = fit_variant(data, training_matrix, validation_matrix, val)
        models.append((model, {"nama": name, "threshold": threshold, "validasi_silver": met,
                               "kelas_fit": data.y.value_counts().to_dict(), "n_fit": len(data)}))
    model, decision = max(models, key=lambda item: (item[1]["validasi_silver"]["macro_f1"],
                                                   item[1]["validasi_silver"][NEG]["recall"]))
    threshold = decision["threshold"]
    joblib.dump((vec, model), out / "model_v10.joblib")
    (out / "pilihan_validasi.json").write_text(json.dumps(decision, indent=2, allow_nan=False))
    selected_data = dict(negatif_diperluas=data_a, pulihkan_dua_kelas=data_b,
                         pulihkan_dan_undersampling=data_c)[decision["nama"]]
    train.loc[~train.index.isin(selected_data.index) & train.label_v10.ne("") & train.asal_pemulihan_v10.eq("arsip_AI"),
              ["label_v10", "asal_pemulihan_v10"]] = ""
    train["dipakai_fit_v10"] = train.index.isin(selected_data.index)
    diagnostic_mask = (kept.label_AI.eq("") & reliable_archive(kept))
    kept = kept.assign(
        status_pemakaian_v10=np.select(
            [kept.label_AI.isin(CLASSES), diagnostic_mask, kept.label_AI.eq("kurang konteks")],
            ["evaluasi_silver", "diagnostik_weak_AI", "kurang_konteks"],
            default="tanpa_acuan_yang_memadai",
        )
    )
    train["status_pemakaian_v10"] = np.select(
        [train.dipakai_fit_v10, train.label_AI.eq("kurang konteks")],
        ["fit_supervisi", "kurang_konteks"],
        default="hanya_kosakata_TFIDF",
    )
    pd.concat([train, kept], ignore_index=True).fillna("").to_csv(out / "dataset_v10_PRIVATE.csv", index=False)

    baseline_vec, baseline_model = joblib.load(model9)
    baseline_threshold = config9["pilihan"]["threshold"]
    test = kept[kept.split.eq("test") & kept.label_AI.isin(CLASSES)]
    m10, p10, s10 = evaluate(model, vec, threshold, test, "label_AI")
    m9, p9, _ = evaluate(baseline_model, baseline_vec, baseline_threshold, test, "label_AI")
    test[["id", "versi", "label_AI", "group"]].assign(prediksi_V10=p10, skor_V10=s10, prediksi_V9=p9).to_csv(
        out / "prediksi_PRIVATE.csv", index=False)
    diagnostics = {}
    for split in ("validation", "test"):
        weak = full[full.split.eq(split) & full.label_AI.eq("") & ok].copy()
        weak["weak_ref"] = weak.label_audit_ai.map({"0": NEG, "1": POS})
        diagnostics[split] = {
            "n": len(weak), "kelas": weak.weak_ref.value_counts().to_dict(),
            "V9": evaluate(baseline_model, baseline_vec, baseline_threshold, weak, "weak_ref")[0],
            "V10": evaluate(model, vec, threshold, weak, "weak_ref")[0],
        }
    report = {
        "split_sha256": config6["split_sha256"], "train_v9": train9.y.value_counts().to_dict(),
        "pulih_arsip": {"promosi": int(pos.sum()), "nonpromosi": int(neg.sum())},
        "crawl": {"nonpromosi_lolos": len(external), "domain": int(external.site_group.nunique()),
                  "eksklusi": dict(rejects), "kategori": external.kategori_audit_v9.value_counts().to_dict()},
        "varian": [row for _, row in models], "terpilih_v10": decision["nama"],
        "macro_f1_validasi_v9": config9["pilihan"]["macro_f1"],
        "uji_silver": {"V9": m9, "V10": m10},
        "panel_diagnostik_weak_ai": diagnostics,
    }
    (out / "metrik_v10.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False)+"\n")
    print(json.dumps({"pulih": report["pulih_arsip"], "crawl": report["crawl"],
                      "varian": [[row["nama"],row["kelas_fit"],row["validasi_silver"]["macro_f1"]] for _,row in models],
                      "uji": {k:v["macro_f1"] for k,v in report["uji_silver"].items()}}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hasil-v9", type=Path, default=Path("hasil"))
    parser.add_argument("--v6", type=Path, default=Path("input_privat/Judol_V6_Rekonstruksi"))
    parser.add_argument("--out", type=Path, default=Path("hasil/pemulihan"))
    parser.add_argument("--audit-crawl", type=Path, required=True)
    args = parser.parse_args()
    with threadpool_limits(limits=2):
        main(args.hasil_v9, args.v6, args.out, args.audit_crawl)
