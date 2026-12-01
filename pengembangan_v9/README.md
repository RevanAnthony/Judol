# Pengembangan V9

Tujuan eksperimen ini adalah mengukur pengaruh penambahan halaman nonpromosi terverifikasi pada pengenalan promosi judi daring. Baseline V6 dan panel uji beku tetap menjadi acuan. Lihat [audit awal dan hasil pilot](ringkasan.md).

## Prasyarat

Jalankan dari direktori ini dengan Python 3.12 atau 3.13, CPU, dan pustaka sistem Linux `libpsl` yang juga digunakan oleh preprocessing V4. Gunakan Python 3.13.5 untuk reproduksi V6 yang sedekat mungkin dengan lingkungan asalnya.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Ekstrak paket privat V6 ke `input_privat/v6/` dengan nama asli `partition_PRIVATE.csv` dan `label_AI_V6_PRIVATE.csv`. Direktori input dan hasil diabaikan Git. Bagikan metrik agregat setelah pemeriksaan privasi. Rute privat alternatif dapat ditentukan dengan `--v6` dan `--out`.

## 1. Crawling dan audit label

```bash
python crawl.py manifest_pilot.csv --max-attempts 4 --max-per-domain 2
python data_v9.py audit
```

Untuk memperluas pilot, isi manifest berkolom `url,sumber,izin` dengan URL publik dan rujukan ketentuan/lisensi yang telah diperiksa. Pilih berita, pemerintah, jurnal OJS, kampus, edukasi, dan halaman umum. Gunakan label sumber yang sama untuk URL dari penerbit yang sama. Pertahankan daftar sumber yang seimbang. OJS diproses sebagai abstrak jika blok abstrak terdeteksi. Periksa apakah abstrak cukup untuk menilai konteks.

Crawler berjalan secara serial, menyelingi sumber dengan seed 42, membatasi percobaan per domain terdaftar, dan mengikuti robots.txt. Alihan HTTP serta respons 403, 429, CAPTCHA dan paywall dilewati ketika pembatasan terdeteksi. Untuk meneruskan checkpoint, gunakan direktori hasil yang sama dan naikkan batas total secara bertahap. Batas mencakup percobaan lama. URL yang gagal tetap tercatat. Setelah masalah akses teratasi, percobaan ulang yang diizinkan dapat menggunakan direktori pilot baru. Gunakan satu proses per direktori hasil.

Periksa isi dan tujuan halaman satu per satu di `hasil/audit_label.csv`. Set `status_verifikasi` ke `terverifikasi_manusia` dan isi `pemeriksa` hanya setelah telaah. Isi `penilaian_manual` dengan `general_negative` bila halaman bebas promosi dan tidak membahas judi daring, atau `hard_negative` bila membahas judi daring tanpa ajakan atau rujukan untuk bermain. Gunakan `review_required` untuk isi ambigu. Tandai halaman yang ternyata menawarkan judi sebagai `promosi`. Hanya dua kategori negatif terverifikasi masuk train. Kolom isi snapshot dibangun kembali dari hasil crawl. Entri telaah sebelumnya dipertahankan jika URL dan hash snapshot cocok.

## 2. Preprocessing dan target

```bash
python data_v9.py siapkan --v6 input_privat/v6
```

Periksa `audit_preprocessing.json` untuk jumlah anchor, weak positive, dan kebutuhan negatif. Kesenjangan dihitung dari baris yang benar-benar dipakai pelatihan. Selisih anchor dan bobot awal weak positive dilaporkan terpisah. Batas jumlah crawling ditambah sesuai perolehan kandidat valid setelah review. Pertahankan cap per domain.

URL, hash isi, domain terdaftar, judul dan kemiripan teks diperiksa terhadap V6. Kandidat V9 yang berbagi domain dikelompokkan. Kemiripan menggunakan 2–3 gram, ambang cosine 0,80, dan transformasi teks V4. Ini pemeriksaan dengan ambang, sehingga kasus parafrasa masih dapat lolos. Dataset gabungan menyimpan seluruh pembagian V6 untuk reproduksi. Penambahan V9 ditandai hanya pada train.

## 3. Reproduksi dan pelatihan

```bash
python model_v9.py repro-v6 --v6 input_privat/v6
python model_v9.py latih --v6 input_privat/v6
```

Reproduksi menjalankan kode asli V6 pada salinan sementara input. V9 memakai fitur TF-IDF historis pada kata (1–2 gram) dan karakter (`char_wb`, 2–5 gram), dikombinasikan dengan tiga estimator linear. Bobot awal weak positive adalah 0,20. Pembobotan grup dan kelas mengikuti logika V6. Enam fit CPU menghasilkan grid 30 kombinasi model dan threshold. Model dipilih menurut Macro-F1 validasi, recall nonpromosi, recall promosi, kemudian jarak threshold dari nol. Eksperimen undersampling publik V6 memberi hasil di bawah model beku sehingga V9 memprioritaskan pembobotan.

Jalankan V8 menggunakan kode, dataset, konfigurasi dan partisi V8 asli setelah tersedia. Simpan prediksi untuk ID panel V6 berupa `id,label_AI,prediksi,skor_keputusan` dan dokumentasikan sumber kode, dataset, seed serta threshold. Skor keputusan opsional dan harus naik menuju kelas promosi. File prediksi dapat diperiksa kesesuaian ID dan labelnya oleh evaluator. Verifikasi cara pelatihan V8 memerlukan artefak V8.

## 4. Evaluasi beku

```bash
python model_v9.py evaluasi --v6 input_privat/v6
# Saat hasil reproduksi V8 dan audit tipe negatif test tersedia:
python model_v9.py evaluasi --v6 input_privat/v6 \
  --prediksi-v8 input_privat/prediksi_v8.csv --audit-test input_privat/audit_test.csv
```

Audit test opsional berkolom `id,versi,status_verifikasi,penilaian_manual,pemeriksa`. Audit ini hanya menambahkan diagnosis subtype pada acuan nonpromosi V6. Skrip melaporkan metrik penuh dan per kelompok, termasuk domain di luar training. Skor Macro-F1, ROC-AUC dan PR berbasis average precision hanya didefinisikan ketika dua kelas hadir. Bootstrap 95% menggunakan 1.000 resampel grup V6. Kelompok subtype negatif dilaporkan menggunakan recall negatif dan CI bila tersedia. Berdasarkan hasil historis, kedua gelombang panel V6 termasuk arsip dan domain V6 telah dipisah sebelum pembentukan panel. Akibatnya, subset domain di luar train dapat identik dengan panel V6. Panel konfirmasi independen memerlukan koleksi dan label baru.

Keluaran lokal `hasil/` mencakup `dataset_nonpromosi_baru.csv`, `audit_label.csv`, `crawl_log.csv`, `distribusi_domain.csv`, `dataset_gabungan_v9.csv`, `metrik.json`, `confusion_matrix.png`, `perbandingan_model.csv` dan `prediksi_test.csv` sesuai tahap yang selesai. Laporan pilot saat ini tersedia di `ringkasan.md`. Notebook menjalankan skrip yang sama tanpa membuat implementasi kedua.
