# Laporan ronde 2

URL dicoba: 245. Kandidat lolos crawl: 138.
Lolos anotasi ronde 2: 49 domain unik. Dibuang: 5.
Peruntukan lolos: {'uji_baru_np': 23, 'uji_baru_promosi': 26}. Kandidat latih dilewati tanpa label: 84.
Kekurangan baru: 0 nonpromosi uji, 0 promosi uji, 53 nonpromosi latih.
Rasio seluruh nonpromosi 272/701 (38.80%). Rasio sisi latih 228/701 (32.52%).

## Panel nonpromosi saja

Recall 44/44 (100.00%). Wilson 95% 91.97%–100.00%.

## Panel gabungan

Matriks acuan × prediksi (nonpromosi, promosi): [[44, 0], [5, 21]].
Recall promosi 0.8076923076923077. Precision promosi 1.0.
Macro-F1 0.9199. IK bootstrap domain 95% [0.8444444444444444, 0.9832174538479981].

Daftar kesalahan ada di `uji_salah_ronde2.csv`.
Status historis BELUM_DICEK_PENUH. V11 asli tidak ditemukan. Label tambahan berasal dari satu anotator. Panel gabungan mencakup 21 uji yang sudah pernah dievaluasi.

## Rumusan untuk laporan penelitian

Karena artefak model V11 asli tidak tersedia, evaluasi tambahan menggunakan baseline yang telah dibekukan. Baseline dilatih pada 38 contoh promosi dari audit publik berbantuan AI dan 85 contoh nonpromosi berlabel manual, lalu diterapkan tanpa pelatihan ulang atau penyesuaian ambang. Panel gabungan mencakup 70 halaman berlabel manual oleh penulis, terdiri dari 21 halaman uji ronde pertama dan 49 halaman ronde kedua. Seluruh domain panel disisihkan dari pelatihan baseline. Lima dari 54 halaman yang dianotasi pada ronde kedua dikeluarkan karena label manual berbeda dari alokasi awal. [Metode baseline](../../baseline_publik/README.md)

Pada panel gabungan, baseline mengenali seluruh halaman nonpromosi (44/44, recall 100%, interval Wilson 95% 91,97%–100%) dan memperoleh Macro-F1 0,9199 (interval bootstrap per domain 95% 0,8444–0,9832). Kelima kesalahan berupa halaman promosi yang diprediksi sebagai nonpromosi, dengan recall promosi 21/26 (80,77%). Pada 49 halaman ronde kedua saja, Macro-F1 adalah 0,8978. Hasil ini bersifat indikatif karena ukuran panel terbatas dan pemeriksaan irisan dengan manifest historis belum lengkap. Skor rata-rata 0,8053 dari validasi silang berkelompok pada kontrol V9 dilaporkan terpisah karena berasal dari model dan protokol evaluasi yang berbeda. [Metrik ronde 2](metrik_ronde2.json) · [Protokol evaluasi V9](https://github.com/RevanAnthony/Judol/blob/11e5be8e2211376e60361abf407eb6f11b3ebe25/evaluasi_domain_2026_12_01/README.md#1-diagnosis)
