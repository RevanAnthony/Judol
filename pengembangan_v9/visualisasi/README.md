# Visualisasi dan audit dataset V9

[Galeri 10 gambar siap dimasukkan ke laporan](gambar_laporan/README.md)

**Pemisahan data lolos pemeriksaan kebocoran langsung yang dilakukan.** Tidak ditemukan irisan antarpartisi pada ID, grup, domain terdaftar, hash teks, dan URL akhir. Korpus memiliki 44 baris berlebih dengan hash teks berulang di dalam partisi dan tidak ada konflik kelas pada hash yang sama di antara label yang dipakai. Seluruh 57 tambahan V9 berada di train. Cakupan pemeriksaan bergantung pada URL, domain, hash dan metode kemiripan yang dipakai. [Data audit agregat](audit_agregat.json)

**Kualitas dan keseimbangan label masih membatasi kesimpulan.** Dari 1.327 contoh yang benar-benar dipakai untuk fit, 1.246 promosi (93,9%) dan 81 nonpromosi (6,1%). Dari 1.246 promosi, 156 memakai acuan silver dan 1.090 berasal dari aturan. Dari 81 nonpromosi, 24 adalah acuan silver V6 dan 57 label tambahan AI. Dua domain menyumbang 28 dari 57 tambahan. Panel uji hanya memiliki 9 nonpromosi dan seluruh halamannya arsip. Data mendukung perbandingan eksperimen, dengan keterbatasan untuk generalisasi ke halaman baru, sumber lain, dan keputusan berisiko tinggi.

[Unduh paket visual PDF berfont Titillium Web](visualisasi_v9.pdf)

## 1. Proporsi dan asal label

| Partisi | Semua baris | Promosi yang dipakai | Nonpromosi yang dipakai | Di luar fit atau evaluasi |
|---|---:|---:|---:|---:|
| Train | 1.809 | 1.246 | 81 | 482 |
| Validasi | 552 | 72 | 9 | 471 |
| Uji | 552 | 90 | 9 | 453 |

Kelas 1 berarti halaman menawarkan atau mengarahkan orang untuk bermain judi daring. Kelas 0 mencakup halaman biasa serta kajian yang membahas judi tanpa menawarkan layanan. V9 menambah 44 general negative dan 13 hard negative berlabel AI. Satu kandidat ambigu dikeluarkan. Pembobotan kelas membantu saat fit, sedangkan distribusi panel uji tetap utuh.

![Proporsi dataset V9](01_proporsi_data.png)

## 2. Performa dan jenis kesalahan

| Model | Macro-F1 validasi | Macro-F1 uji | Accuracy uji |
|---|---:|---:|---:|
| V6 | **0,9671** | 0,8778 | 95,96% |
| V8 | 0,8613 | 0,9127 | 96,97% |
| V9 | 0,9106 | **0,9201** | 96,97% |

Accuracy V9 adalah **96,97%**, atau 96 prediksi benar dari 99 halaman. Macro-F1 **0,9201** memberi bobot sama kepada kedua kelas. Model mengenali 9 dari 9 nonpromosi dan 87 dari 90 promosi. Sebagai ilustrasi ketimpangan panel uji, model yang selalu memilih promosi sudah mencapai accuracy 90,91%. Kenaikan Macro-F1 V9 terhadap V8 sebesar 0,0074 masih belum meyakinkan. [Metrik agregat V9](../metrik_v9.json)

![Perbandingan Macro-F1](02_macro_f1.png)

![Matriks kebingungan dan hasil per kelas V9](03_matriks_kebingungan.png)

## 3. Metodologi KDD dan ETL

KDD cocok sebagai kerangka laporan karena mencakup seleksi data, praolah, transformasi fitur, data mining, serta evaluasi dan interpretasi. ETL menjelaskan bagaimana snapshot dan arsip masuk ke korpus. Tahap Transform pada ETL membersihkan dan menyaring data, sedangkan transformasi fitur pada KDD mengubah teks yang sudah siap menjadi representasi TF-IDF. [Fayyad, Piatetsky-Shapiro, dan Smyth, 1996](https://doi.org/10.1609/aimag.v17i3.1230)

| Langkah | Input dan operasi | Keluaran |
|---|---|---|
| Extract | Partisi V6 beku, anotasi silver, arsip dan kandidat V3/V3.1. Ekstraksi judul dan isi artikel, dengan log status HTTP disimpan terpisah. | Snapshot dan metadata sumber. |
| Transform ETL | Sanitasi, deduplikasi URL dan hash, pemeriksaan kemiripan, saringan domain dan audit konteks promosi. Kandidat ambigu dikeluarkan. | 57 tambahan berlabel AI untuk train. |
| Load | Gabungkan tambahan dengan partisi asli V6 dalam CSV privat. | 2.913 halaman, dengan partisi validasi dan uji dipertahankan. |
| Transformasi fitur | Fit TF-IDF n-gram kata dan karakter pada train. Transformasikan validasi dengan kosakata yang sama. | Matriks fitur. |
| Data mining | Bandingkan Logistic Regression, Linear SVM dan SGD. Pilih model serta threshold pada validasi. | SGD karakter dengan threshold 0,25. |
| Evaluasi dan interpretasi | Terapkan model beku ke panel uji V6. Hitung confusion matrix, accuracy, precision, recall, F1, ROC-AUC, average precision dan CI bootstrap. | Skor uji dan batas kesimpulan. |

![Diagram proses ETL dan KDD](04_alur_etl_kdd.png)
