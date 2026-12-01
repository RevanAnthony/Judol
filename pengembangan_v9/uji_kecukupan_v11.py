"""Audit data adequacy with grouped CV and a prespecified external negative panel."""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.stats import binomtest
from sklearn.linear_model import SGDClassifier
from sklearn.model_selection import StratifiedGroupKFold
from threadpoolctl import threadpool_limits

from data_v9 import NEG, POS, frozen_v6, read, sha
from model_v9 import CLASSES, SEED, metrics, predicted, text, vector
from pemulihan_v10 import external_rows, get_training


def components(data):
    """Keep shared groups, registrable domains and exact hashes in a single fold."""
    parent = list(range(len(data)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for field in ("group", "site_group", "hash_teks_rekonstruksi"):
        first = {}
        for i, key in enumerate(data[field]):
            if key:
                other = first.setdefault(key, i)
                parent[root(i)] = root(other)
    return np.array([root(i) for i in range(len(data))])


def fit(data, matrix, alpha):
    y = data.y.to_numpy()
    w = np.select(
        [data.weak_rule, data.asal_pemulihan_v10.eq("arsip_AI"), data.asal_label_v9.eq("AI")],
        [.20, .35, .50], default=1.,
    )
    w /= np.sqrt(data.groupby("group").id.transform("size").to_numpy())
    for label in CLASSES:
        same = y == label
        w[same] /= w[same].sum()
    w *= len(w) / w.sum()
    return SGDClassifier(loss="log_loss", alpha=alpha, max_iter=2000, tol=1e-4,
                         random_state=SEED).fit(matrix[data.index], y, sample_weight=w)


def subset(train, variant, fold):
    name, latest, alpha, fraction = variant
    rows = train[~train.gelombang.eq("crawl_v11")] if not latest else train
    if name == "kontrol_V9":
        rows = rows[~rows.gelombang.eq("crawl_v10")].assign(label_v10="", asal_pemulihan_v10="")
    supervised = get_training(rows)
    if fraction < 1:
        weak = supervised[supervised.weak_rule & supervised.y.eq(POS)]
        selected = weak.sample(frac=fraction, random_state=SEED + fold)
        supervised = supervised.drop(weak.index.difference(selected.index))
    return rows, supervised, alpha


def score(model, vec, frame):
    return model.decision_function(vec.transform(text(frame)))


def interval(success, n):
    if not n:
        return None
    return list(binomtest(success, n).proportion_ci(confidence_level=.95, method="exact"))


def score_stress(model, vec, threshold, stress):
    scores = score(model, vec, stress) if len(stress) else np.array([])
    labels = predicted(scores, threshold)
    result = {}
    for context in ("semua", "hard_negative", "general_negative"):
        use = np.ones(len(stress), dtype=bool) if context == "semua" else stress.kategori_audit_v9.eq(context).to_numpy()
        n, hits = int(use.sum()), int((labels[use] == NEG).sum())
        result[context] = dict(n=n, nonpromosi_benar=hits, recall=hits/n if n else None, ci95=interval(hits,n))
    return result


def main(root, directory, out, audit_path):
    out.mkdir(mode=0o700, parents=True, exist_ok=True)
    data = read(root / "pemulihan/dataset_v10_PRIVATE.csv")
    before = data[data.split.eq("train")]
    orig, provenance = frozen_v6(directory)
    untouched = ["id", "versi", "label_AI", "split", "group", "site_group"]
    baseline = orig[orig.split.ne("train")][untouched].reset_index(drop=True)
    if not data[data.split.ne("train")][untouched].reset_index(drop=True).equals(baseline):
        raise ValueError("Panel historis berubah.")
    audit = read(audit_path)
    if not audit.blok.isin(["train", "stress_baru"]).all() or audit.url.duplicated().any():
        raise ValueError("Tentukan satu blok per kandidat sebelum pengumpulan.")
    additions, excluded = external_rows(data, orig, audit_path, directory, root)
    additions = additions.merge(audit[["url", "blok"]].rename(columns={"url":"url_akhir"}),
                                on="url_akhir", validate="one_to_one")
    additions = additions.assign(gelombang="crawl_v11")
    stress = additions[additions.blok.eq("stress_baru")]
    pool = pd.concat([before, additions[additions.blok.eq("train")]], ignore_index=True).fillna("")
    assert set(stress.site_group).isdisjoint(pool.site_group)
    for field in ("id", "group", "site_group", "hash_teks_rekonstruksi", "url_akhir"):
        assert set(pool[field]).isdisjoint(data.loc[data.split.ne("train"),field]), field
    anchor = pool[pool.label_AI.isin(CLASSES)]
    block_id = components(pool)
    folds = list(StratifiedGroupKFold(n_splits=4, shuffle=True, random_state=SEED).split(
        anchor, anchor.label_AI, block_id[anchor.index]))
    observed = {key:int(value) for key, value in anchor.label_AI.value_counts().items()}
    if any(anchor.iloc[va].label_AI.nunique() < 2 for _,va in folds):
        raise ValueError("Fold memerlukan dukungan kedua kelas silver.")
    variants = [
        ("kontrol_V9", False, .001, 1.),
        ("tambahan_nonpromosi", True, .001, 1.),
        ("tambahan_dan_regularisasi", True, .005, 1.),
        ("tambahan_dan_setengah_weak_positive", True, .001, .5),
    ]
    threshold = .25
    records = {v[0]:{"fold":[],"oof":np.empty(len(anchor),dtype="U16")} for v in variants}
    for i,(left,right) in enumerate(folds):
        dev_anchor = anchor.iloc[left]
        held = anchor.iloc[right]
        blocked = np.unique(block_id[held.index])
        dev = pool[~np.isin(block_id,blocked)].reset_index(drop=True)
        assert set(dev.site_group).isdisjoint(held.site_group)
        for variant in variants:
            name = variant[0]
            source, fit_rows, alpha = subset(dev, variant, i)
            key = name == "kontrol_V9"
            if name in ("kontrol_V9", "tambahan_nonpromosi"):
                vec = vector("char")
                vec.fit(text(source[source.label_AI.ne("kurang konteks")]))
                matrix = vec.transform(text(dev))
                if key:
                    old_vec, old_matrix = vec, matrix
                else:
                    new_vec, new_matrix = vec, matrix
            vec, matrix = (old_vec, old_matrix) if key else (new_vec, new_matrix)
            model = fit(fit_rows, matrix, alpha)
            back = predicted(score(model, vec, dev_anchor), threshold)
            pred = predicted(score(model, vec, held), threshold)
            records[name]["fold"].append({
                "train_anchor_f1": metrics(dev_anchor.label_AI, back, None)["macro_f1"],
                "held_f1": metrics(held.label_AI, pred, None)["macro_f1"],
                "held_n": len(held), "held_neg": int(held.label_AI.eq(NEG).sum()),
            })
            records[name]["oof"][right] = pred
        print(f"Fold {i+1}/4 selesai", flush=True)
    for name, row in records.items():
        pred = row.pop("oof")
        row["oof_silver"] = metrics(anchor.label_AI, pred, None)
        row["mean_gap_train_minus_held"] = float(np.mean([f["train_anchor_f1"]-f["held_f1"] for f in row["fold"]]))
        row["mean_train_anchor_f1"] = float(np.mean([f["train_anchor_f1"] for f in row["fold"]]))
        row["mean_held_f1"] = float(np.mean([f["held_f1"] for f in row["fold"]]))
    winner = max(variants[1:], key=lambda v: (records[v[0]]["oof_silver"]["macro_f1"],
                                             records[v[0]]["oof_silver"][NEG]["recall"]))
    _, train_final, alpha = subset(pool, winner, SEED)
    vec = vector("char")
    vec.fit(text(pool[pool.label_AI.ne("kurang konteks")]))
    model = fit(train_final, vec.transform(text(pool)), alpha)
    joblib.dump((vec,model),out/"model_v11.joblib")
    frozen9 = json.loads((root/"konfigurasi_v9.json").read_text())
    if sha(root/"model_v9.joblib") != frozen9["model_sha256"]:
        raise ValueError("Model V9 berbeda dari konfigurasi beku.")
    bvec,bmodel = joblib.load(root/"model_v9.joblib")
    val = data[data.split.eq("validation") & data.label_AI.isin(CLASSES)]
    baseline_threshold = frozen9["pilihan"]["threshold"]
    def validation(m,v,t):
        scores=score(m,v,val)
        return metrics(val.label_AI,predicted(scores,t),scores)
    n_fit=train_final.y.value_counts().to_dict()
    pool["dipakai_fit_v11"] = pool.index.isin(train_final.index)
    pd.concat([pool, data[data.split.ne("train")], stress.assign(split="stress_baru")],
              ignore_index=True).fillna("").to_csv(out/"dataset_v11_PRIVATE.csv",index=False)
    report = {
        "split_sha256": provenance["split_sha256"], "anchor_cv": observed, "threshold_tetap":threshold,
        "varian_cv": records, "varian_baru_terbaik": winner[0], "alpha": alpha, "fit_v11": n_fit,
        "baris_train_v11":len(pool), "baris_hanya_kosakata_v11":int((~pool.dipakai_fit_v11 & pool.label_AI.ne("kurang konteks")).sum()),
        "baris_train_kurang_konteks":int(pool.label_AI.eq("kurang konteks").sum()),
        "tambahan": {
            "train": additions[additions.blok.eq("train")].kategori_audit_v9.value_counts().to_dict(),
            "stress_baru": stress.kategori_audit_v9.value_counts().to_dict(), "eksklusi":dict(excluded)
        },
        "validasi_silver": {"V9":validation(bmodel,bvec,baseline_threshold),"V11":validation(model,vec,threshold)},
        "stress_baru_weak_AI": {"V9":score_stress(bmodel,bvec,baseline_threshold,stress),
                               "V11":score_stress(model,vec,threshold,stress)},
        "historis_v9_ci_recall_negatif_binomial": interval(9,9)
    }
    (out/"metrik_v11.json").write_text(json.dumps(report,indent=2,allow_nan=False,ensure_ascii=False)+"\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--hasil",type=Path,default=Path("hasil"))
    p.add_argument("--v6",type=Path,default=Path("input_privat/Judol_V6_Rekonstruksi"))
    p.add_argument("--out",type=Path,default=Path("hasil/uji_kecukupan"))
    p.add_argument("--audit-crawl",type=Path,required=True)
    a=p.parse_args()
    with threadpool_limits(limits=2):
        main(a.hasil,a.v6,a.out,a.audit_crawl)
