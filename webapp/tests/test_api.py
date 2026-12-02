"""Fixtures exercise software behavior only."""
import hashlib
import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import joblib
from fastapi.testclient import TestClient
from backend import main

ROOT=Path(__file__).resolve().parents[1]
TEXTS=["Peneliti memaparkan hasil studi pendidikan melalui jurnal ilmiah dan metode pembelajaran di sekolah.",
       "slot gacor togel online judi slot deposit bonus jackpot daftar sekarang link alternatif situs judi slot gacor"]

class Predictions(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(main.app)
        self.headers={"Authorization":"Bearer fixture-only"}
        self.key=patch.dict(os.environ,MODEL_API_KEY="fixture-only")
        self.key.start()
        self.addCleanup(self.key.stop)
        main.window.clear()

    def test_parity(self):
        model=ROOT/"backend/model.joblib"
        self.assertEqual(hashlib.sha256(model.read_bytes()).hexdigest(),main.META["sha256"]["model"])
        vectorizer,classifier=joblib.load(model)
        texts=[*TEXTS, TEXTS[0]*90]
        matrix=vectorizer.transform([t[:3200] for t in texts])
        scores=classifier.decision_function(matrix)
        proba=classifier.predict_proba(matrix)[:,list(classifier.classes_).index("promosi")]
        result=self.client.post("/api/predict-batch",json={"items":[{"text":t} for t in texts]},headers=self.headers)
        self.assertEqual(result.status_code,200)
        rows=result.json()["results"]
        self.assertEqual({r["label"] for r in rows},{"promosi","nonpromosi"})
        for i,r in enumerate(rows):
            self.assertAlmostEqual(r["decision"],float(scores[i]),places=6)
            self.assertAlmostEqual(r["score"],float(proba[i]),places=6)
            self.assertEqual(r["label"],"promosi" if scores[i]>=.25 else "nonpromosi")
        self.assertTrue(rows[-1]["truncated"])
        self.assertEqual(rows[-1]["length"],3200)
        self.assertEqual(self.client.post("/api/predict",json={"text":texts[0]},headers=self.headers).json()["label"],rows[0]["label"])

    def test_context_and_remainder(self):
        warning = "Waspadai pesan ‘daftar slot gacor sekarang, bonus deposit dan jackpot’. Ini contoh iklan judi online dalam pelatihan literasi digital. Jangan ikuti ajakannya."
        offer = "Daftar untuk bermain judi online dan klaim bonus deposit sekarang."
        prefix = "Catatan kegiatan warga membahas jadwal pertemuan dan kebutuhan alat tulis. " * 50
        samples = [warning, prefix + offer, warning + " " + offer, "Bonus"]
        rows = self.client.post("/api/predict-batch",json={"items":[{"text":s} for s in samples]},headers=self.headers).json()["results"]
        self.assertEqual([r["inspection"]["label"] for r in rows],
                         ["nonpromosi","promosi","promosi","konteks belum cukup"])
        self.assertEqual(rows[0]["inspection"]["basis"],"konteks_peringatan")
        hit = rows[1]["inspection"]
        self.assertGreater(hit["start"], 3200)
        self.assertEqual(samples[1][hit["start"]:hit["end"]].strip(), offer)
        self.assertEqual(rows[1]["label"], "nonpromosi")

    def test_access_and_input(self):
        self.assertEqual(self.client.get("/api/health").status_code,200)
        self.assertEqual(self.client.get("/api/model-info").json()["threshold"],.25)
        self.assertEqual(self.client.post("/api/predict",json={"text":"x"}).status_code,401)
        for t in ["","  ","a"*24001]:
            self.assertEqual(self.client.post("/api/predict",json={"text":t},headers=self.headers).status_code,422)
        for items in [[],[{"text":"x"}]*31]:
            self.assertEqual(self.client.post("/api/predict-batch",json={"items":items},headers=self.headers).status_code,422)
        self.assertEqual(self.client.post("/api/predict",content=b"x"*256001,headers=self.headers).status_code,413)
        self.assertEqual(self.client.post("/api/url",json={}).status_code,404)

    def test_model_unavailable(self):
        main.frozen.cache_clear()
        with patch.object(main.sklearn,"__version__","incompatible"):
            self.assertEqual(self.client.get("/api/health").status_code,503)
        main.frozen.cache_clear()

    def test_sources(self):
        figures=json.loads((ROOT/"data/figures.json").read_text())
        self.assertEqual(len(figures),20)
        for f in figures:self.assertTrue((ROOT/"public/figures"/f["file"]).is_file())
        rows=json.loads((ROOT/"data/records.json").read_text())
        panel=[r for r in rows if r["peruntukan"].startswith("uji_baru")]
        m=json.loads((ROOT/"data/metrics.json").read_text())["panel"]["gabungan"]
        self.assertEqual(len(set(r["domain"] for r in panel)),m["grup"])
        self.assertEqual(sum(r["label"]=="promosi" for r in panel),m["promosi"]["recall"]["n"])
