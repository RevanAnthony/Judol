"""Evaluasi silang baseline dan antrean triase per domain."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from jalankan import (
    ROOT, THRESHOLD, DuplicateIndex, SGDClassifier, TfidfVectorizer,
    load_samples, public_positives, sha, threadpool_limits, write_rows,
)
from metrik import report

SEED = 42
FOLDS = 5


def run_cv(frame):
    splitter = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=SEED)
    pred = np.empty(len(frame), dtype=object)
    probability = np.full(len(frame), np.nan)
    seen = set()
    fold_log = []
    for number, (fit, held) in enumerate(splitter.split(frame, frame.label, frame.domain), 1):
        test = frame.iloc[held]
        dev = frame.iloc[fit]
        assert not set(dev.domain) & set(test.domain)
        assert seen.isdisjoint(held)
        seen.update(held)

        # Remove cross-fold duplicates even when their registered domains differ.
        index = DuplicateIndex()
        for value in test.teks:
            index.check(value, add=True)
            index.check(value[:3200], add=True)
        selected = dev[~dev.teks.map(lambda value: bool(index.check(value) or index.check(value[:3200])))]
        if set(selected.label) != {'promosi', 'nonpromosi'} or test.label.nunique() != 2:
            raise ValueError(f'Fold {number} harus memuat kedua kelas')
        with threadpool_limits(limits=1):
            vec = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 5), min_df=3,
                                  max_features=30000, sublinear_tf=True, dtype=np.float32)
            model = SGDClassifier(loss='log_loss', alpha=.001, max_iter=2000, tol=1e-4,
                                  random_state=SEED, class_weight='balanced')
            model.fit(vec.fit_transform(selected.teks.str[:3200]), selected.label)
            matrix = vec.transform(test.teks.str[:3200])
            scores = model.decision_function(matrix)
            pred[held] = np.where(scores >= THRESHOLD, 'promosi', 'nonpromosi')
            probability[held] = model.predict_proba(matrix)[:, list(model.classes_).index('promosi')]
        fold_log.append(dict(fold=number, latih=len(selected), ditahan=len(test),
                             latih_dibuang_duplikat=len(dev) - len(selected),
                             ditahan_per_kelas={k: int(v) for k, v in test.label.value_counts().items()}))
    assert seen == set(range(len(frame))) and np.isfinite(probability).all()
    return pred, probability, fold_log


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    samples = load_samples(args.snapshot)
    held_outside = {r['domain'] for r in samples if r['peruntukan'] == 'uji_baru'}
    negative = [dict(row, label='nonpromosi') for row in samples
                if row['peruntukan'] in {'audit_train', 'train'}]
    candidates = {r['domain'] for r in samples}
    public = ROOT / 'terpadu_judol/analisis_1779a15145d8'
    audit = public / 'audit_deteksi.csv'
    preprocessing = public / 'preprocessing.csv'
    positive = [dict(row, label='promosi') for row in public_positives(audit, preprocessing)
                if row['domain'] not in candidates]
    frame = pd.DataFrame(negative + positive)
    assert len(negative) == 111 and frame.id.is_unique
    assert set(frame.domain).isdisjoint(held_outside)
    pred, probabilities, folds = run_cv(frame)
    frame['prediksi'] = pred
    frame['probabilitas_promosi'] = probabilities
    met = report(frame.rename(columns={'domain': 'grup'}), draws=5000, seed=SEED)
    top = (frame.iloc[:len(negative)]
           .sort_values(['probabilitas_promosi', 'id'], ascending=[False, True]).head(15))
    fields = ('id', 'url', 'domain', 'probabilitas_promosi', 'cuplikan_teks', 'keputusan_ulang')
    args.output.mkdir(parents=True, exist_ok=False)
    write_rows(args.output / 'periksa_ulang.csv', fields,
               top.assign(keputusan_ulang='')[list(fields)].to_dict('records'))
    result = dict(seed=SEED, folds=folds, threshold=THRESHOLD, n=len(frame),
                  label_referensi={'nonpromosi_manual': len(negative), 'promosi_audit_AI': len(positive)},
                  sha256={'snapshot': sha(args.snapshot), 'audit': sha(audit),
                          'preprocessing': sha(preprocessing),
                          'anotasi': sha(HERE.parents[1] / 'anotasi/anotasi_cepat.csv')}, **met)
    with (args.output / 'metrik_oof.json').open('x', encoding='utf-8') as file:
        json.dump(result, file, indent=2, allow_nan=False, ensure_ascii=False)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
