# Ronde 2

Gunakan [lembar anotasi](anotasi_ronde2.csv) atau [tautan bernomor](TAUTAN_ANOTASI.md). Baris 01–54 adalah uji dalam urutan acak. Sisanya latih. Isi `keputusan_manual` dengan **N**, **P**, atau **R**. Pertanyaan panduan: **Ada ajakan beli, tautan afiliasi, nada iklan, atau konten bersponsor? Jika ya, P.** Pakai R bila konteks tidak cukup. Target kelas disimpan terpisah dalam manifest. Kolom catatan opsional.

## Asumsi

- **Cakupan historis.** Daftar larangan mencakup 170 domain alokasi awal, percobaan crawl terdahulu termasuk kegagalan, snapshot yang tersedia, CSV publik, dan kemunculan domain pada objek Git historis yang bisa dibaca. Skrip membaca `anotasi/domain_lama_tambahan.txt`. Enam `stress_baru` dan versi privat V9–V11 yang tidak bisa dibaca menyisakan status `BELUM_DICEK_PENUH`. Sumber tambahan yang terbuka dapat disertakan melalui `--history`.
- **Sumber.** Crossref, pencarian web, dan seed kurasi dirutekan tanpa model. Penyaringan memakai robots.txt, extractor dan hash V4, serta Jaccard lima kata ≥0,80. HTTP hanya pada URL sumber dan satu kali percobaan per domain dalam antrean, dengan retry sementara sesuai crawler dasar. Tidak ada alihan otomatis. Pencarian mencakup sumber berbahasa Indonesia dan Inggris. Jenis sumber berdasarkan metadata URL. Hard negative adalah kandidat yang memuat penanda merek atau layanan pada snapshot dan lolos skrining ajakan. Label N tetap membutuhkan penilaian manusia.
- **Penguncian.** Setiap gelombang mengacak domain dengan seed 42 sebelum label manual atau skor, lalu ledger digabung tanpa mengubah alokasi. Satu cadangan promosi tidak masuk manifest dan tidak dianotasi. Semua promosi baru hanya untuk uji.
- **Evaluasi.** Pakai baseline beku ber-SHA-256 tercatat dan ambang +0,25. Panel uji gabungan mencakup 21 halaman lama yang sudah pernah dievaluasi. Metrik ronde 2 saja tersedia terpisah di JSON ketika kedua kelas ada. Anotasi berasal dari satu penilai. Rasio nonpromosi dihitung terhadap 701 promosi, tanpa menambah promosi uji ke penyebut latih.

## Setelah keputusan lengkap

Jalankan dari akar repo dengan Python 3.11+, dependensi `crawl_tambahan/requirements.txt` dan scikit-learn 1.8.0. Snapshot penuh, termasuk snapshot ronde 1, disimpan di workspace. GitHub memuat lembar cuplikan, metadata, dan ledger yang bisa dipakai menelusuri sumber. Model tersedia dalam format Base64 di folder baseline publik. Tentukan folder keluaran baru.

```sh
python crawl_tambahan/ronde2/gabung_evaluasi.py \
  --batch /lokal/hasil_lokal --sheet /lokal/anotasi_ronde2_diisi.csv \
  --snapshot-ronde1 /lokal/kandidat_gabungan.csv \
  --final-ronde1 /lokal/nonpromosi_final.csv \
  --forbidden crawl_tambahan/ronde2/domain_tercatat_ronde1.txt \
  --extra-domains crawl_tambahan/anotasi/domain_lama_tambahan.txt \
  --model /lokal/baseline_publik.joblib --output /lokal/evaluasi_ronde2
```

Skrip menolak lembar yang belum lengkap dan pengulangan setelah evaluasi dicatat. Kandidat yang tidak sesuai peruntukan atau beririsan dikeluarkan tanpa pertukaran. Hasil berisi dataset berlabel gabungan, daftar salah, rasio, dan laporan. [Laporan pengumpulan](laporan_ronde2.md)
