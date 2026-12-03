import unittest
from fastapi.testclient import TestClient
from server import Sample, classify, create_app


class TestRadar(unittest.TestCase):
    def test_config(self):
        for flag in [True, False]:
            response = TestClient(create_app(flag)).get("/api/config")
            self.assertEqual(response.json()["show_domains"], flag)

    def test_detector_parity(self):
        client = TestClient(create_app())
        texts = ["Bonus", "Panduan ini menjelaskan cara meminjam buku di perpustakaan."]
        result = client.post("/api/periksa", json={"items": [{"text": t} for t in texts]})
        expected = [r["inspection"] for r in classify([Sample(text=t) for t in texts])]
        self.assertEqual(result.json(), [dict(status=e["label"], skor=e["decision"], alasan=e["basis"]) for e in expected])

    def test_validation(self):
        client = TestClient(create_app())
        self.assertEqual(client.post("/api/periksa", json={"items": []}).status_code, 422)
        self.assertEqual(client.post("/api/periksa", headers={"origin":"https://outside.invalid"}).status_code, 403)
