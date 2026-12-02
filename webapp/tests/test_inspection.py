"""Synthetic scanner regression cases, kept outside all research datasets."""
import unittest
from backend.main import classify, Sample
pad='Warga meninjau hasil pertemuan bersama panitia. '
offer='Daftar dan pasang taruhan bola malam ini, klaim bonus deposit sekarang.'
warning='Dalam materi literasi digital, guru memperlihatkan contoh iklan: “Daftar sekarang! Mainkan slot dan klaim bonus jackpot.” Peserta diminta mengabaikan pesan tersebut.'
cases=[
('kutipan panjang',pad*75+warning,'nonpromosi'),('kutipan melintasi batas',pad*65+warning,'nonpromosi'),
('peringatan lalu iklan',warning+' '+offer,'promosi'),('ajakan melintasi batas',pad*66+offer,'promosi'),
('dokumentasi slot','Panduan teknisi menjelaskan cara memasang kartu memori ke slot kedua pada laptop.','nonpromosi'),
('laporan korban','Korban melapor kehilangan tabungan setelah mengikuti tautan taruhan ilegal. Pemeriksaan saksi sedang berlangsung.','nonpromosi'),
('edukasi keluarga','Kenali dampak kecanduan judi pada kesehatan mental. Layanan konseling tersedia di puskesmas.','nonpromosi'),
('metafora','Keputusan investasi itu ibarat taruhan besar bagi koperasi.','nonpromosi'),('iklan tiket','Daftar sekarang untuk mendapat tiket konser dan bonus minuman di pintu masuk.','nonpromosi'),
('ajakan tersamar','Tebak skor pertandingan dengan uang asli. Setorkan saldo, pilih tim, dan bawa pulang kemenanganmu.','promosi'),
('kosong semantik','... !!! ???','konteks belum cukup'),('emoji','🎉 🎉 🎉','konteks belum cukup'),
('harga tanpa topik','Bonus','konteks belum cukup'),('unicode panjang',('📚 '+pad)*100+offer,'promosi'),
('berita setelah batas',pad*75+'Polisi meminta warga jangan daftar judi online atau pasang taruhan pada situs ilegal.','nonpromosi')]

class ScannerCases(unittest.TestCase):
    def test_extended_cases(self):
        results = classify([Sample(text=text) for _, text, _ in cases])
        for (name, text, reference), result in zip(cases, results, strict=True):
            with self.subTest(name=name):
                inspection = result["inspection"]
                expected = "perlu verifikasi" if name in {"iklan tiket", "ajakan tersamar"} else reference
                self.assertEqual(inspection["label"], expected)
                self.assertTrue(0 <= inspection["start"] < inspection["end"] <= len(text))
