"""Fit V9 on train and validation, then evaluate frozen models on the V6 test panel."""
import argparse
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import (average_precision_score, confusion_matrix,
                             precision_recall_fscore_support, roc_auc_score)
from sklearn.svm import LinearSVC
from threadpoolctl import threadpool_limits

from data_v9 import NEG, POS, V6, frozen_v6, prepare, read, sha

SEED = 42
CLASSES = [NEG, POS]
THRESHOLDS = [0, -0.25, 0.25, -0.5, 0.5]


def text(data):
    return (data.title_clean + " " + data.clean).str.slice(0, 3200).to_numpy()


def predicted(scores, threshold):
    return np.where(scores >= threshold, POS, NEG)


def metrics(y, p, scores):
    y, p = np.asarray(y), np.asarray(p)
    if len(y) == 0:
        undefined = dict(n=0, precision=None, recall=None, f1=None)
        return dict(n=0, accuracy=None, macro_f1=None, confusion_matrix=[[0, 0], [0, 0]],
                    roc_auc=None, pr_auc_avg_precision=None, **{NEG: undefined, POS: undefined})
    cm = confusion_matrix(y, p, labels=CLASSES)
    pr, rc, f1, n = precision_recall_fscore_support(y, p, labels=CLASSES, zero_division=0)
    binary = min(n) > 0
    return {
        "n": len(y), "accuracy": float((y == p).mean()) if len(y) else None,
        "macro_f1": float(f1.mean()) if binary else None, "confusion_matrix": cm.tolist(),
        "roc_auc": float(roc_auc_score(y == POS, scores)) if binary and scores is not None else None,
        "pr_auc_avg_precision": float(average_precision_score(y == POS, scores)) if binary and scores is not None else None,
        **{name: dict(n=int(n[i]), precision=float(pr[i]) if (p == name).any() else None,
                      recall=float(rc[i]) if n[i] else None, f1=float(f1[i]) if n[i] else None)
           for i, name in enumerate(CLASSES)},
    }


def vector(view):
    options = (
        dict(ngram_range=(1, 2), min_df=2, max_features=24000) if view == "word"
        else dict(analyzer="char_wb", ngram_range=(2, 5), min_df=3, max_features=30000)
    )
    return TfidfVectorizer(**options, sublinear_tf=True, dtype=np.float32)


def weights(data, labels):
    initial = np.select([data.asal_label_v9.eq("AI"), data.label_AI.eq("") & data.label_audit_v9.eq("")],
                        [0.50, 0.20], default=1.0)
    initial /= np.sqrt(data.groupby("group").id.transform("size").to_numpy())
    for label in CLASSES:
        mask = labels == label
        initial[mask] /= initial[mask].sum()
    return initial * len(initial) / initial.sum()


def validation_objective(y, p, threshold):
    met = metrics(y, p, None)
    return (met["macro_f1"], met[NEG]["recall"], met[POS]["recall"], -abs(threshold))


def train(directory, out, ai_audit=None):
    prepare(directory, out, ai_audit=ai_audit)
    path = out / "dataset_gabungan_v9.csv"
    all_rows = read(path)
    dev = all_rows[all_rows.split.eq("train")].reset_index(drop=True)
    val = all_rows[all_rows.split.eq("validation") & all_rows.label_AI.isin(CLASSES)]
    mask = (dev.label_AI.isin(CLASSES) | dev.label_audit_v9.isin(CLASSES)
            | (dev.label_AI.eq("") & dev.label_aturan.eq("indikasi promosi")))
    subset = dev[mask]
    y = np.where(subset.label_AI.ne(""), subset.label_AI, np.where(subset.label_audit_v9.ne(""), subset.label_audit_v9, POS))
    sample_weight = weights(subset, y)
    estimators = {
        "LR": LogisticRegression(C=2, solver="liblinear", max_iter=1000, random_state=SEED),
        "SVM": LinearSVC(C=0.5, dual=True, max_iter=3000, random_state=SEED),
        "SGD": SGDClassifier(loss="log_loss", alpha=0.001, max_iter=2000, tol=1e-4, random_state=SEED),
    }
    best = None
    rows = []
    for rep in ("char", "word"):
        vec = vector(rep)
        vec.fit(text(dev[dev.label_AI.ne("kurang konteks")]))
        x, v = vec.transform(text(subset)), vec.transform(text(val))
        for method, model in estimators.items():
            model.fit(x, y, sample_weight=sample_weight)
            scores = model.decision_function(v)
            for threshold in THRESHOLDS:
                objective = validation_objective(val.label_AI, predicted(scores, threshold), threshold)
                row = dict(model=method, representasi=rep, threshold=threshold, macro_f1=objective[0],
                           recall_nonpromosi=objective[1], recall_promosi=objective[2])
                rows.append(row)
                if best is None or objective > best[0]:
                    # Each estimator is reused for the next feature representation.
                    best = objective, vec, copy.deepcopy(model), row
    _, vec, model, choice = best
    pd.DataFrame(rows).to_csv(out / "validation_grid.csv", index=False)
    artifact = out / "model_v9.joblib"
    joblib.dump((vec, model), artifact)
    config = dict(seed=SEED, pilihan=choice, estimasi=model.get_params(), n_train=len(subset),
                  n_nonpromosi_v9=int(subset.label_audit_v9.eq(NEG).sum()), n_validation=len(val),
                  sumber_label_v9=subset.loc[subset.asal_label_v9.ne(""), "asal_label_v9"].value_counts().to_dict(),
                  audit_ai_sha256=sha(ai_audit) if ai_audit else None,
                  model_sha256=sha(artifact), data_sha256=sha(path))
    (out / "konfigurasi_v9.json").write_text(json.dumps(config, indent=2))
    print(json.dumps(config, indent=2))


def reproduce_v6(directory, out):
    frozen_v6(directory)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        tmp = Path(tmp)
        for filename in ("partition_PRIVATE.csv", "label_AI_V6_PRIVATE.csv"):
            shutil.copyfile(directory / filename, tmp / filename)
        shutil.copyfile(V6 / "partition_meta.json", tmp / "partition_meta.json")
        subprocess.run([sys.executable, str(V6 / "train.py"), str(tmp)], check=True)
        artifacts = tmp / "hasil"
        for filename in ("prediksi_test_PRIVATE.csv", "metrik.json", "konfigurasi_beku.json"):
            shutil.copyfile(artifacts / filename, out / ("repro_v6_" + filename))
    observed = json.loads((out / "repro_v6_konfigurasi_beku.json").read_text())
    expected = json.loads((V6 / "hasil/konfigurasi_beku.json").read_text())
    if observed["selected_supervised"] != expected["selected_supervised"]:
        print("Pilihan grid V6 berbeda dari konfigurasi historis; periksa versi dependensi.")


def baseline(path, test):
    data = read(path)
    required = {"id", "label_AI", "prediksi"}
    if (not required <= set(data) or not data.id.is_unique or set(data.id) != set(test.id)
            or not data.prediksi.isin(CLASSES).all()):
        raise ValueError(f"Prediksi {path.name} harus mencakup tepat seluruh ID panel test berlabel V6.")
    data = data.set_index("id").loc[test.id]
    if "versi" in data and not np.array_equal(data.versi.to_numpy(), test.versi.to_numpy()):
        raise ValueError(f"Versi snapshot panel di {path.name} berbeda.")
    if not np.array_equal(data.label_AI.to_numpy(), test.label_AI.to_numpy()):
        raise ValueError(f"Label acuan panel di {path.name} berbeda.")
    scores = None
    if "skor_keputusan" in data and data.skor_keputusan.ne("").all():
        scores = data.skor_keputusan.astype(float).to_numpy()
        if not np.isfinite(scores).all():
            raise ValueError(f"Skor bukan bilangan berhingga di {path.name}.")
    return data.prediksi.to_numpy(), scores


def get_slices(test, known_domains, test_audit):
    archive = test.gelombang.isin(["arsip_3000", "arsip_historis_tambahan"])
    base = {"seluruh": np.ones(len(test), dtype=bool), "arsip": archive.to_numpy(),
            "nonarsip": (~archive).to_numpy(),
            "domain_di_luar_train": (~test.site_group.isin(known_domains)).to_numpy()}
    for field, prefix in (("site_group", "domain"), ("sumber_temuan", "sumber"), ("gelombang", "gelombang")):
        base.update({prefix + ":" + key: test[field].eq(key).to_numpy() for key in sorted(set(test[field]))})
    if test_audit:
        audited = read(test_audit)[["id", "versi", "status_verifikasi", "penilaian_manual", "pemeriksa"]]
        audited = test[["id", "versi", "label_AI"]].merge(audited, how="left", on=["id", "versi"], validate="one_to_one")
        for category in ("hard_negative", "general_negative"):
            base[category] = (audited.label_AI.eq(NEG) & audited.penilaian_manual.eq(category)
                              & audited.status_verifikasi.eq("terverifikasi_manusia")
                              & audited.pemeriksa.fillna("").str.strip().ne("")).to_numpy()
    else:
        base.update({category: np.zeros(len(test), dtype=bool) for category in ("hard_negative", "general_negative")})
    return base


def bootstrap(y, p):
    """V6 checks one row per group; resampling rows therefore resamples groups."""
    if not len(y):
        return {"macro_f1_ci95": None, "bootstrap_valid": 0, "recall_promosi_ci95": None,
                "recall_nonpromosi_ci95": None}
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, len(y), size=(1000, len(y)))
    y, p = y[draws] == POS, p[draws] == POS
    positives, negatives = y.sum(axis=1), (~y).sum(axis=1)
    tp, tn = (y & p).sum(axis=1), (~y & ~p).sum(axis=1)
    valid = (positives > 0) & (negatives > 0)
    errors = (y != p).sum(axis=1)[valid]
    f1 = tp[valid] / (2 * tp[valid] + errors) + tn[valid] / (2 * tn[valid] + errors)
    pos, neg = positives > 0, negatives > 0

    def ci(values):
        return np.quantile(values, [.025, .975]).tolist() if len(values) else None

    return {"macro_f1_ci95": ci(f1), "bootstrap_valid": len(f1),
            "recall_promosi_ci95": ci(tp[pos] / positives[pos]),
            "recall_nonpromosi_ci95": ci(tn[neg] / negatives[neg])}


def evaluate(directory, out, v8, test_audit):
    data, provenance = frozen_v6(directory)
    artifact = out / "model_v9.joblib"
    merged = out / "dataset_gabungan_v9.csv"
    config = json.loads((out / "konfigurasi_v9.json").read_text())
    if sha(artifact) != config["model_sha256"] or sha(merged) != config["data_sha256"]:
        raise ValueError("Artefak model atau korpus berubah sejak pembekuan.")
    vec, model = joblib.load(artifact)
    test = data[data.split.eq("test") & data.label_AI.isin(CLASSES)].reset_index(drop=True)
    score_v9 = model.decision_function(vec.transform(text(test)))
    predictions = {"V9": (predicted(score_v9, config["pilihan"]["threshold"]), score_v9)}
    v6 = out / "repro_v6_prediksi_test_PRIVATE.csv"
    if v6.exists():
        predictions["V6"] = baseline(v6, test)
    if v8 is None:
        generated_v8 = out / "repro_v8_prediksi_test_PRIVATE.csv"
        v8 = generated_v8 if generated_v8.is_file() else None
    if v8:
        predictions["V8"] = baseline(v8, test)
    known_domains = set(read(merged).query("split == 'train'").site_group)
    diagnostics = get_slices(test, known_domains, test_audit)
    all_metrics = []
    for version, (p, scores) in predictions.items():
        for name, mask in diagnostics.items():
            y = test.label_AI.to_numpy()[mask]
            met = metrics(y, p[mask], scores[mask] if scores is not None else None)
            all_metrics.append(dict(model=version, kelompok=name, **met, **bootstrap(y, p[mask])))
    rows = [m for m in all_metrics if m["kelompok"] == "seluruh"]
    comparison = [dict(model=m["model"], status="dihitung_dari_prediksi", n=m["n"], accuracy=m["accuracy"],
                       macro_f1=m["macro_f1"], f1_nonpromosi=m[NEG]["f1"], f1_promosi=m[POS]["f1"]) for m in rows]
    for version in ("V6", "V8"):
        if version not in predictions:
            comparison.append(dict(model=version, status="prediksi_reproduksi_belum_tersedia"))
    pd.DataFrame(comparison).to_csv(out / "perbandingan_model.csv", index=False)
    test_predictions = test[["id", "versi", "site_group", "sumber_temuan", "gelombang", "label_AI"]].copy()
    for version, (p, scores) in predictions.items():
        test_predictions[f"prediksi_{version}"] = p
        test_predictions[f"skor_{version}"] = scores
    test_predictions.to_csv(out / "prediksi_test.csv", index=False)
    (out / "metrik.json").write_text(json.dumps(
        dict(split_sha256=provenance["split_sha256"], konfigurasi_v9=config, hasil=all_metrics),
        indent=2, ensure_ascii=False, allow_nan=False))

    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from sklearn.metrics import ConfusionMatrixDisplay

    fig, ax = plt.subplots(figsize=(5, 4), layout="constrained")
    ConfusionMatrixDisplay(np.array(rows[0]["confusion_matrix"]), display_labels=CLASSES).plot(ax=ax, colorbar=False)
    ax.set(title="V9 · Panel uji V6", xlabel="Prediksi", ylabel="Acuan silver")
    fig.savefig(out / "confusion_matrix.png", dpi=150)
    plt.close(fig)
    print(pd.DataFrame(comparison).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tahap", choices=["repro-v6", "latih", "evaluasi"])
    parser.add_argument("--v6", type=Path, default=Path("input_privat/Judol_V6_Rekonstruksi"))
    parser.add_argument("--out", type=Path, default=Path("hasil"))
    parser.add_argument("--prediksi-v8", type=Path)
    parser.add_argument("--audit-test", type=Path)
    parser.add_argument("--audit-ai", type=Path)
    args = parser.parse_args()
    args.out.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str((args.out / ".matplotlib").resolve()))
    try:
        with threadpool_limits(limits=2):
            if args.tahap == "latih":
                train(args.v6, args.out, args.audit_ai)
            elif args.tahap == "repro-v6":
                reproduce_v6(args.v6, args.out)
            else:
                evaluate(args.v6, args.out, args.prediksi_v8, args.audit_test)
    except (ValueError, FileNotFoundError) as exc:
        parser.exit(2, f"{exc}\n")
