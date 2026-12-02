"""Software-only fixtures; all outputs live in temporary directories."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evaluasi import agreement, inputs, metrics, recall, run
from panel import BLIND, SECOND, lock_panel, rows, write_csv
from sumber import History, crawler, historical_strings


class TestPanel(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.docs = [
            dict(
                id=str(i),
                domain=f"fixture-{i}.example",
                url=f"https://fixture-{i}.example/",
                teks="Materi pembelajaran untuk pemeriksaan perangkat lunak " + str(i),
                hash_teks="fixture",
                jenis_kasus="sulit" if i % 2 else "mudah",
            )
            for i in range(31)
        ]
        lock_panel(self.base, self.docs, [], {"cakupan": "fixture"})

    def annotate(self):
        f = self.base / "anotasi_buta.csv"
        sheet = rows(f)
        for j, r in enumerate(sheet):
            r["keputusan"] = "PNR"[j % 3]
        f.unlink()
        write_csv(f, BLIND, sheet)

    def test_lock_and_blinding(self):
        self.assertEqual(len(rows(self.base / "anotasi_buta_kedua.csv")), 25)
        self.assertEqual(list(rows(self.base / "anotasi_buta.csv")[0]), BLIND)
        self.assertEqual(list(rows(self.base / "anotasi_buta_kedua.csv")[0]), SECOND)
        with self.assertRaises(FileExistsError):
            lock_panel(self.base, self.docs, [], {})
        with self.assertRaises(ValueError):
            inputs(self.base)
        self.annotate()
        inputs(self.base)
        with (self.base / "snapshot.json").open("a") as f:
            f.write(" ")
        with self.assertRaises(ValueError):
            inputs(self.base)

    def test_full_flow_on_fixtures_only(self):
        self.annotate()
        run(self.base)
        report = json.loads((self.base / "hasil/laporan.json").read_text())
        self.assertEqual(report["r_dikeluarkan"], 10)
        self.assertEqual(report["kelompok"]["seluruh"]["n"], 21)
        self.assertEqual(report["anotator"]["n"], 0)
        with self.assertRaises(FileExistsError):
            run(self.base)
        f = self.base / "anotasi_buta_kedua.csv"
        sheet = rows(f)
        sheet[0]["keputusan_kedua"] = "N"
        f.unlink()
        write_csv(f, SECOND, sheet)
        run(self.base, agreement_only=True)
        self.assertEqual(
            json.loads((self.base / "kecocokan_kedua.json").read_text())["n"], 1
        )

    def test_metrics(self):
        records = [
            dict(label_manusia="P", status_aplikasi=s)
            for s in (
                "promosi",
                "nonpromosi",
                "perlu verifikasi",
                "konteks belum cukup",
            )
        ]
        m = metrics(records)
        self.assertEqual(m["recall"]["promosi"]["nilai"], 0.25)
        self.assertEqual(sum(m["persen"].values()), 100)
        self.assertIsNone(m["recall"]["nonpromosi"]["wilson95"])
        self.assertAlmostEqual(recall(44, 44)["wilson95"][0], 0.9197044)
        self.assertEqual(
            agreement({"1": "R", "2": "N"}, {"1": "N", "2": "R"})["kappa"], -1
        )
        self.assertIsNone(agreement({"1": "R"}, {"1": "R"})["kappa"])

    def test_crawl_and_duplicates_without_network(self):
        c = crawler(self.base)
        h = History(c)
        body = (
            " ".join(f"kata{i}" for i in range(30)) + " kajian judi online dan keluarga"
        )
        h.row({"domain": "example.org", "teks": body})
        jobs = [
            dict(url=u, sumber_jenis="lainnya")
            for u in ("https://example.org/", "https://example.net/")
        ]
        with patch.object(
            c.PublicCrawler,
            "fetch",
            return_value=(
                f"<title>Kajian</title><article>{body}</article>".encode(),
                "text/html",
                "utf-8",
            ),
        ) as fetch:
            accepted, logs = c.collect(
                jobs, h.domains, h.hashes, h.index, c.PublicCrawler()
            )
        self.assertFalse(accepted)
        self.assertEqual([r["status"] for r in logs], ["domain_lama", "duplikat"])
        self.assertEqual(fetch.call_count, 1)
        self.assertTrue(h.index.check(body + " kata"))
        self.assertIn("abcabc!", list(historical_strings("s='abc'*2\nx=s+'!'")))


if __name__ == "__main__":
    unittest.main()
