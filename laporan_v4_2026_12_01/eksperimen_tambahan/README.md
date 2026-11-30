# Uji tambahan dan dampak operasional

Uji baru hanya memakai snapshot arsip. Dari 272 calon dengan domain yang belum ada dalam korpus gabungan, 72 dipilih menurut kosakata judul serta urutan hash tetap. Sebanyak 24 memuat istilah informatif dan 48 berasal dari kelompok judul lainnya. Anotasi otomatis oleh model bahasa dilakukan tanpa prediksi dan tanpa adjudikasi manusia. Dari 72 anotasi, 10 berstatus ragu. Sebanyak 50 promosi dan 12 nonpromosi dapat dinilai.

Pemilihan konfigurasi selesai sebelum penilaian panel. Kedua model diuji terhadap 62 halaman yang sama. Regresi logistik berbobot menemukan satu promosi tambahan dengan 11 positif palsu pada kedua konfigurasi. Macro-F1 meningkat dari 0,5070 menjadi 0,5169. Ketimpangan kelas serta asal arsip yang sama membatasi penerapan hasil pada lalu lintas web aktual. Uji ini merupakan suplemen terhadap hasil V4 pada 224 halaman.

## Reproduksi CPU

Jalankan dari akar repositori. Letakkan isi folder `input/` dari checkpoint privat V4 di direktori kerja privat, bersama `review_PRIVATE.csv` dari paket panel tambahan. File `model.py` dan `siapkan.py` berasal dari pengembangan V4. Tetapkan dua lokasi berikut dan jalankan kedua perintah secara berurutan.

```bash
STUDI=laporan_v4_2026_12_01/eksperimen_tambahan
DATA=/path/ke/data_privat
export PYTHONPATH="$PWD/pengembangan_v4_2026_11_30"
python "$STUDI/optimasi.py" "$DATA/gabungan_PRIVATE.csv" "$DATA/label_dev.csv" "$DATA/label_dev2.csv" hasil_replikasi
python "$STUDI/optimasi.py" "$DATA/gabungan_PRIVATE.csv" "$DATA/label_dev.csv" "$DATA/label_dev2.csv" hasil_replikasi "$DATA/review_PRIVATE.csv"
```

`panel_baru.py` menerima CSV gabungan V4, tujuan berkas privat, dan dua CSV sumber arsip. Skrip menggunakan domain terdaftar, hash isi, normalisasi judul dan templat, serta cosine bigram/trigram sebagaimana dijelaskan pada laporan. Panel yang diberikan kepada penilai berisi teks halaman. Kolom `label` dan `alasan` ditambahkan sebelum penilaian model. Dokumentasi kode mempertahankan nama kolom asli agar checkpoint lama tetap dapat dibaca.

Data per halaman disimpan dalam paket privat. Direktori ini memuat skrip dan agregat untuk audit. Grafik kapasitas pada laporan memperlihatkan jumlah pemeriksaan berdasarkan data terarah. Pengukuran waktu petugas dan arus halaman aktual diperlukan untuk memperkirakan biaya operasional.
