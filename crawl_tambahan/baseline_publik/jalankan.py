"""Fit satu baseline publik, evaluasi panel beku, dan buat antrean triase."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(ROOT / 'evaluasi_domain_2026_12_01'))
from crawl_nonpromosi import DuplicateIndex, domain, read_rows, write_rows
from metrik import wilson

THRESHOLD = 0.25
SIZES = {'uji_baru': 21, 'audit_train': 26, 'train': 85}


def sha(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def keyed(rows, fields):
    indexed = {tuple(row[f] for f in fields): row for row in rows}
    if len(indexed) != len(rows):
        raise ValueError('Kunci sumber berulang')
    return indexed


def load_samples(snapshots):
    annotated = read_rows(HERE.parent / 'anotasi/anotasi_cepat.csv',
                          ('id', 'url', 'domain', 'cuplikan_teks', 'keputusan_manual', 'peruntukan'))
    history = read_rows(HERE.parent / 'anotasi/peruntukan_terkunci.csv', ('id', 'domain', 'peruntukan'))
    frozen = keyed(history, ('id',))
    source = keyed(read_rows(snapshots, ('id', 'url', 'domain', 'teks')), ('id',))
    if Counter(r['peruntukan'] for r in annotated) != SIZES:
        raise ValueError('Jumlah peruntukan berbeda dari panel beku')
    keyed(annotated, ('domain',))
    keyed(annotated, ('id',))
    for row in annotated:
        key = (row['id'],)
        old, snap = frozen[key], source[key]
        if (row['keputusan_manual'] != 'N' or row['peruntukan'] != old['peruntukan']
                or row['domain'] != old['domain'] or row['domain'] != snap['domain']
                or row['url'] != snap['url'] or row['cuplikan_teks'] != snap['teks'][:500]
                or domain(row['url']) != row['domain']):
            raise ValueError('Label, snapshot, atau peruntukan tidak cocok')
        row['teks'] = snap['teks']
    return annotated


def public_positives(audit, preprocessing):
    columns = ('id', 'versi')
    refs = read_rows(audit, (*columns, 'label_referensi', 'sumber_referensi'))
    records = keyed(read_rows(preprocessing, (*columns, 'url_akhir', 'teks_deteksi')), columns)
    for ref in refs:
        if ref['label_referensi'] != 'promosi':
            continue
        row = records[tuple(ref[k] for k in columns)]
        yield dict(id=row['id'], domain=domain(row['url_akhir']), teks=row['teks_deteksi'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    snap = load_samples(args.snapshot)
    test = [r for r in snap if r['peruntukan'] == 'uji_baru']
    audit_set = [r for r in snap if r['peruntukan'] == 'audit_train']
    dev = [r for r in snap if r['peruntukan'] == 'train']

    held = test + audit_set
    held_domains = {r['domain'] for r in held}
    all_new_domains = {r['domain'] for r in snap}
    held_text = DuplicateIndex()
    for row in held:
        held_text.check(row['teks'], add=True)
        held_text.check(row['teks'][:3200], add=True)
    negative = [r for r in dev if r['domain'] not in held_domains
                and not held_text.check(r['teks']) and not held_text.check(r['teks'][:3200])]
    seen = DuplicateIndex()
    for row in negative:
        seen.check(row['teks'], add=True)
        seen.check(row['teks'][:3200], add=True)
    public = ROOT / 'terpadu_judol/analisis_1779a15145d8'
    audit, preprocessing = public / 'audit_deteksi.csv', public / 'preprocessing.csv'
    positive = []
    skipped = Counter()
    for row in public_positives(audit, preprocessing):
        if row['domain'] in all_new_domains:
            skipped['domain_kandidat'] += 1
        elif any(index.check(text) for index in (held_text, seen)
                 for text in (row['teks'], row['teks'][:3200])):
            skipped['teks_beririsan'] += 1
        else:
            positive.append(row)
            seen.check(row['teks'], add=True)
            seen.check(row['teks'][:3200], add=True)
    training = negative + positive
    if not negative or not positive:
        raise ValueError('Latih memerlukan kedua kelas')
    fit_ids = {r['id'] for r in training}
    assert len(fit_ids) == len(training)
    assert not fit_ids & {r['id'] for r in held}
    assert not {r['domain'] for r in training} & held_domains

    args.output.mkdir(parents=True, exist_ok=False)
    vectorizer = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 5), min_df=3,
                                 max_features=30000, sublinear_tf=True, dtype=np.float32)
    model = SGDClassifier(loss='log_loss', alpha=.001, max_iter=2000, tol=1e-4,
                          random_state=42, class_weight='balanced')
    with threadpool_limits(limits=1):
        matrix = vectorizer.fit_transform([r['teks'][:3200] for r in training])
        labels = ['nonpromosi'] * len(negative) + ['promosi'] * len(positive)
        model.fit(matrix, labels)
        model_path = args.output / 'baseline_publik.joblib'
        joblib.dump((vectorizer, model), model_path, compress=3)
        vectorizer, model = joblib.load(model_path)
        score_all = vectorizer.transform([r['teks'][:3200] for r in snap])
        scores = model.decision_function(score_all)
        proba = model.predict_proba(score_all)[:, list(model.classes_).index('promosi')]

    by_id = {r['id']: (float(s), float(p)) for r, s, p in zip(snap, scores, proba, strict=True)}
    errors = [{k: r[k] for k in ('id','domain')} | {'probabilitas_promosi': by_id[r['id']][1]}
              for r in test if by_id[r['id']][0] >= THRESHOLD]
    correct = len(test) - len(errors)
    train_review = sorted(dev + audit_set, key=lambda r: (-by_id[r['id']][1], r['id']))[:15]
    triage = [{k: r[k] for k in ('id','url','domain','cuplikan_teks')}
              | {'probabilitas_promosi': by_id[r['id']][1], 'keputusan_ulang': ''}
              for r in train_review]
    write_rows(args.output / 'periksa_ulang.csv',
               ('id','url','domain','probabilitas_promosi','cuplikan_teks','keputusan_ulang'), triage)
    write_rows(args.output / 'uji_salah.csv', ('id','domain','probabilitas_promosi'), errors)

    result = dict(model='baseline_publik', threshold=THRESHOLD, sklearn=sklearn.__version__,
                  fit={'promosi': len(positive), 'nonpromosi': len(negative)}, fit_excluded=dict(skipped),
                  test={'n': len(test), 'benar': correct, 'recall_nonpromosi': correct / len(test),
                        'wilson95': wilson(correct, len(test)), 'salah': errors},
                  triase_teratas=dict(Counter('ikut_fit' if r['id'] in fit_ids else 'di_luar_fit'
                                              for r in train_review)),
                  sha256={'model': sha(model_path), 'audit': sha(audit), 'preprocessing':sha(preprocessing),
                          'snapshot': sha(args.snapshot), 'anotasi':sha(HERE.parent/'anotasi/anotasi_cepat.csv')})
    with (args.output / 'metrik.json').open('x', encoding='utf-8') as file:
        json.dump(result, file, indent=2, ensure_ascii=False, allow_nan=False)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
