# Audit overfitting, proporsi data, dan tambahan nonpromosi

## Apakah train terlalu besar?

Partisi V9 berisi 1.809 train, 552 validasi, dan 552 uji. Proporsinya sekitar 62% / 19% / 19%. Ukuran tersebut wajar untuk pelatihan. Persoalan utamanya adalah hanya 99 dari 552 baris uji yang memiliki acuan biner silver dan hanya 9 di antaranya nonpromosi. V9 mencapai recall nonpromosi 9/9, dengan CI binomial eksak 95% sekitar **0,664–1,000**. Interval ini menggambarkan ketidakpastian jumlah contoh kecil pada panel, tanpa menyatakan panel tersebut mewakili seluruh situs baru.

Pada pelatihan V9, 1.327 contoh dipakai untuk fit berlabel, 472 halaman tanpa label biner ikut membentuk kosakata TF-IDF, dan 10 kurang konteks disisihkan. Diagnostik weak AI V10 memberi cakupan tambahan untuk validasi dan uji. Panel diagnostik masih didominasi promosi dan dilaporkan terpisah. [Rincian pemakaian data V10](../pemulihan_v10/README.md)

## Bukti kesenjangan generalisasi

V9 beku mendapat Macro-F1 **0,9447** pada 180 label silver train, **0,9106** pada validasi tetap, dan **0,9201** pada uji historis. Untuk menguji grup yang ditahan dari awal, kontrol V9 dilatih ulang pada empat fold dalam train. Setiap fold menahan semua anggota komponen yang berbagi grup, domain terdaftar atau hash dengan anchor yang ditahan. Kosakata dan model dilatih ulang pada data fold yang tersisa. Semua varian memakai threshold tetap +0,25.

![Perbandingan Macro-F1 di dalam dan di luar fold](gap_train_validasi.png)

| Varian | Rata-rata Macro-F1 di train fold | Rata-rata Macro-F1 grup ditahan | Macro-F1 dari seluruh prediksi out-of-fold | Recall nonpromosi out-of-fold |
|---|---:|---:|---:|---:|
| Kontrol V9 | 0,9733 | 0,8053 | 0,8058 | 0,7083 |
| Tambah nonpromosi | 0,9625 | 0,8045 | 0,8039 | 0,7500 |
| Tambah dan perkuat regularisasi | 0,8460 | 0,7725 | 0,7720 | 0,8333 |
| Tambah dan kurangi separuh weak positive berbasis aturan | 0,9769 | 0,8116 | 0,8119 | 0,7500 |

Gap kontrol sekitar 0,168 konsisten dengan risiko overfitting atau pergeseran antargrup. Skor train yang tinggi tidak mendukung dugaan bahwa model secara umum kurang belajar. Regularisasi lebih kuat mengecilkan gap dan menaikkan recall nonpromosi, namun menurunkan Macro-F1 pada grup yang ditahan. Undersampling memberi kenaikan Macro-F1 out-of-fold kecil. Bukti ini belum cukup untuk menyimpulkan bahwa pengurangan data train adalah solusi umum.

## Crawling dan keputusan model

Penelusuran metadata Crossref mengambil kandidat artikel CC BY atau CC BY-SA tentang hukum perjudian, perlindungan konsumen, dan keamanan digital. Percobaan memakai 32 URL dari 32 domain terdaftar yang belum ada dalam korpus atau stress V8. Blok train atau stress ditetapkan sebelum pengambilan. Crawler memeriksa robots.txt, halaman artikel, dan bukti lisensi. Untuk menjaga ruang lingkup, alihan, penolakan akses, dan halaman tanpa ekstraksi yang memadai tidak dilanjutkan. [Dokumentasi API Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/)

Sebanyak 19 artikel berhasil diambil dan lolos telaah konteks. **13** masuk pool train (7 hard dan 6 general negative), sehingga tersedia **117 nonpromosi untuk fit**, naik dari 104 di V10 dan 81 di V9. Enam artikel dari domain lain (2 hard dan 4 general) dipakai untuk stress baru. Semua tambahan memakai label berbantuan AI. V9 dan V11 sama-sama mengenali 6 dari 6 nonpromosi pada panel ini. Panel hanya satu kelas, bertipe akademik OJS, dan terlalu kecil untuk menggantikan uji biner.

Varian V11 terbaik dalam audit grup memakai 701 promosi dan 117 nonpromosi, karena sebagian weak positive diambil keluar dari fit berlabel. Jumlah train yang tersedia tetap 1.832. Pada varian itu, 818 baris dipakai untuk fit berlabel, 1.004 untuk kosakata saja, dan 10 disisihkan karena kurang konteks. Varian dengan seluruh weak positive tersedia sebagai pembanding. Uji V6 tetap utuh dengan nol irisan ID, grup, domain, hash, dan URL dengan partisi lain pada pemeriksaan ini.

**V9 tetap model utama.** Varian baru terbaik mencapai Macro-F1 **0,8750** pada validasi silver tetap, di bawah V9 **0,9106**. V11 tidak dievaluasi ulang pada uji historis demi menjaga fungsi panel tersebut. Prioritas untuk memperkuat klaim penelitian adalah memperbesar panel konfirmasi berlabel manusia, terutama nonpromosi dari sumber di luar jurnal akademik. [Metrik agregat dan hasil per fold](metrik_agregat.json)

## Reproduksi

Jalankan dari direktori `pengembangan_v9` dengan data V10, model V9, paket privat V6/V8 dan hasil audit crawl privat. Kolom tambahan `blok` pada CSV audit menyimpan alokasi yang dibuat sebelum crawling, yaitu `train` atau `stress_baru`.

```bash
python uji_kecukupan_v11.py --audit-crawl hasil/uji_kecukupan/audit_crossref_PRIVATE.csv
```
