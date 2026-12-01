# Pengembangan V9

Tujuan eksperimen ini adalah mengukur pengaruh penambahan halaman nonpromosi terverifikasi pada pengenalan promosi judi daring. Baseline V6 dan panel uji beku tetap menjadi acuan. Lihat [audit awal dan hasil pilot](ringkasan.md).

## Prasyarat

Jalankan dari direktori ini dengan Python 3.12 atau 3.13, CPU, dan pustaka sistem Linux `libpsl` yang juga digunakan oleh preprocessing V4. Gunakan Python 3.13.5 untuk reproduksi V6 yang sedekat mungkin dengan lingkungan asalnya.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Ekstrak paket privat V6 ke `input_privat/Judol_V6_Rekonstruksi/` dengan nama asli `partition_PRIVATE.csv` dan `label_AI_V6_PRIVATE.csv`. Direktori input dan hasil diabaikan Git. Bagikan metrik agregat setelah pemeriksaan privasi. Rute privat alternatif dapat ditentukan dengan `--v6` dan `--out`.

## 1. Crawling dan audit label

```bash
python crawl.py manifest_pilot.csv --max-attempts 4 --max-per-domain 2
python data_v9.py audit
```

Untuk memperluas pilot, isi manifest berkolom `url,sumber,izin` dengan URL publik dan rujukan ketentuan/lisensi yang telah diperiksa. Pilih berita, pemerintah, jurnal OJS, kampus, edukasi, dan halaman umum. Gunakan label sumber yang sama untuk URL dari penerbit yang sama. Pertahankan daftar sumber yang seimbang. OJS diproses sebagai abstrak jika blok abstrak terdeteksi. Periksa apakah abstrak cukup untuk menilai konteks.

Crawler berjalan secara serial, menyelingi sumber dengan seed 42, membatasi percobaan per domain terdaftar, dan mengikuti robots.txt. Alihan HTTP serta respons 403, 429, CAPTCHA dan paywall dilewati ketika pembatasan terdeteksi. Untuk meneruskan checkpoint, gunakan direktori hasil yang sama dan naikkan batas total secara bertahap. Batas mencakup percobaan lama. URL yang gagal tetap tercatat. Setelah masalah akses teratasi, percobaan ulang yang diizinkan dapat menggunakan direktori pilot baru. Gunakan satu proses per direktori hasil.

Crawler V3.1 dan tesnya tersedia dari handoff publik. Dekode aset dan jalankan tes tanpa akses web:

```bash
python handoff.py dekode-crawler --out hasil/crawler_v3_1
python hasil/crawler_v3_1/test_crawl_nonpromosi_v3_1.py
```

Jalankan pilot V3.1 lokal untuk empat seed jurnal dari handoff. Pilot memakai referensi publik untuk deduplikasi awal, satu URL per domain, tanpa pengulangan otomatis. Keluaran tercatat di `hasil/crawl_v31/`. Perluasan koleksi V3.1 memakai audit lengkap V6 sebagai `--existing` di launcher Kaggle. Impor hasil ke antrean audit V9:

```bash
python handoff.py pilot-v31
python handoff.py impor-kandidat --kandidat hasil/crawl_v31/nonpromosi_candidates.csv
python data_v9.py audit
```

Periksa isi dan tujuan halaman di `hasil/audit_label.csv`. Kandidat yang disahkan peneliti sebagai nonpromosi memakai `manual_label=nonpromosi`, `keputusan_audit=approve`, `approved_for_training=yes`, dan `penilai` yang terisi. Isi `penilaian_manual` dengan `general_negative` untuk halaman bebas promosi yang tidak membahas judi daring, atau `hard_negative` untuk pembahasan judi daring tanpa ajakan/rujukan bermain. Gunakan `manual_label=review_required` untuk isi ambigu, atau `manual_label=promosi` untuk halaman yang menawarkan judi. Entri telaah manusia dipertahankan berdasarkan ID kandidat yang mengikat URL dan snapshot. Kandidat asal V3.1 diperiksa terhadap daftar domain stress hasil reproduksi V8 sebelum bisa masuk train.

## 2. Preprocessing dan target

```bash
python data_v9.py saring --v6 input_privat/Judol_V6_Rekonstruksi
# Jalankan setelah audit kandidat yang lolos saringan:
python data_v9.py siapkan --v6 input_privat/Judol_V6_Rekonstruksi
```

Perintah `saring` menambahkan status `saringan_data` ke audit dan bekerja sebelum persetujuan manusia. Periksa `audit_preprocessing.json` untuk jumlah anchor, weak positive, dan kebutuhan negatif. Kesenjangan dihitung dari baris yang benar-benar dipakai pelatihan. Selisih anchor dan bobot awal weak positive dilaporkan terpisah. Batas jumlah crawling ditambah sesuai perolehan kandidat valid setelah review. Pertahankan cap per domain.

URL, hash isi, domain terdaftar, judul dan kemiripan teks diperiksa terhadap V6. Kandidat V9 yang berbagi domain dikelompokkan. Kemiripan menggunakan 2–3 gram, ambang cosine 0,80, dan transformasi teks V4. Ini pemeriksaan dengan ambang, sehingga kasus parafrasa masih dapat lolos. Dataset gabungan menyimpan seluruh pembagian V6 untuk reproduksi. Penambahan V9 ditandai hanya pada train.

## 3. Reproduksi dan pelatihan

```bash
python model_v9.py repro-v6 --v6 input_privat/Judol_V6_Rekonstruksi
python handoff.py repro-v8 --input-root input_privat
python model_v9.py latih --v6 input_privat/Judol_V6_Rekonstruksi
```

Reproduksi menjalankan kode asli V6 pada salinan sementara input. V9 memakai fitur TF-IDF historis pada kata (1–2 gram) dan karakter (`char_wb`, 2–5 gram), dikombinasikan dengan tiga estimator linear. Bobot awal weak positive adalah 0,20. Pembobotan grup dan kelas mengikuti logika V6. Enam fit CPU menghasilkan grid 30 kombinasi model dan threshold. Model dipilih menurut Macro-F1 validasi, recall nonpromosi, recall promosi, kemudian jarak threshold dari nol. Eksperimen undersampling publik V6 memberi hasil di bawah model beku sehingga V9 memprioritaskan pembobotan.

Perintah reproduksi V8 memakai skrip asli dari handoff. Siapkan input V8 di `input_privat/` mengikuti struktur [handoff](../pengembangan_v9_2026_12_01/HANDOFF_CODEX.md). Setelah memvalidasi hash V6, perintah menjalankan dua model beku V6/V8, membandingkan matriks dengan hasil historis, dan menyiapkan prediksi V8 untuk evaluator. Skor keputusan V8 opsional dan harus naik menuju kelas promosi. Evaluator memeriksa ID, label, dan versi jika kolom versi tersedia.

## 4. Evaluasi beku

```bash
python model_v9.py evaluasi --v6 input_privat/Judol_V6_Rekonstruksi
# Saat hasil reproduksi V8 dan audit tipe negatif test tersedia:
python model_v9.py evaluasi --v6 input_privat/Judol_V6_Rekonstruksi \
  --prediksi-v8 input_privat/prediksi_v8.csv --audit-test input_privat/audit_test.csv
```

Audit test opsional berkolom `id,versi,status_verifikasi,penilaian_manual,pemeriksa`. Audit ini hanya menambahkan diagnosis subtype pada acuan nonpromosi V6. Skrip melaporkan metrik penuh dan per kelompok, termasuk domain di luar training. Skor Macro-F1, ROC-AUC dan PR berbasis average precision hanya didefinisikan ketika dua kelas hadir. Bootstrap 95% menggunakan 1.000 resampel grup V6. Kelompok subtype negatif dilaporkan menggunakan recall negatif dan CI bila tersedia. Berdasarkan hasil historis, kedua gelombang panel V6 termasuk arsip dan domain V6 telah dipisah sebelum pembentukan panel. Akibatnya, subset domain di luar train dapat identik dengan panel V6. Panel konfirmasi independen memerlukan koleksi dan label baru.

Keluaran lokal `hasil/` mencakup `dataset_nonpromosi_baru.csv`, `audit_label.csv`, `crawl_log.csv`, `distribusi_domain.csv`, `dataset_gabungan_v9.csv`, `metrik.json`, `confusion_matrix.png`, `perbandingan_model.csv` dan `prediksi_test.csv` sesuai tahap yang selesai. Laporan pilot saat ini tersedia di `ringkasan.md`. Notebook menjalankan skrip yang sama tanpa membuat implementasi kedua.

## Jalur eksperimen dengan anotasi AI

Untuk eksperimen V9 berbantuan AI, simpan keputusan secara privat dalam CSV dengan kolom `candidate_id,label_audit_v9,kategori_audit_v9,alasan_ai`. Gunakan label `nonpromosi` dengan kategori `hard_negative` atau `general_negative`, label dan kategori `promosi` pada penawaran atau ajakan bermain yang jelas, atau label dan kategori `review_required` ketika konteks meragukan. Kandidat ambigu dikeluarkan dari pelatihan. Audit manusia yang tersedia memiliki prioritas.

```bash
python model_v9.py latih --audit-ai hasil/audit_ai_PRIVATE.csv
python model_v9.py evaluasi
```

Skrip mencatat hash audit AI dan sumber label pada konfigurasi beku. Bobot awal label AI V9 adalah 0,50 sebelum normalisasi. Tanpa `--audit-ai`, pelatihan memakai jalur persetujuan manusia yang dijelaskan di atas. Penetapan label didasarkan pada kandungan halaman sebelum pemilihan model dan evaluasi.

## Visualisasi untuk laporan

[Lihat audit komposisi dataset, proporsi kelas, hasil evaluasi, dan diagram ETL/KDD](visualisasi/README.md).

## Eksperimen pemulihan data V10

[Audit data yang belum dipakai, penambahan nonpromosi, dan perbandingan tiga varian V10](pemulihan_v10/README.md).

## Audit kecukupan data V11

[Validasi berbasis grup, audit overfitting, dan pilot nonpromosi dari domain baru](uji_kecukupan_v11/README.md).
