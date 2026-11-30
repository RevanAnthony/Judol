# Evaluasi V4 pada halaman web Indonesia

Penelitian ini menguji apakah isi halaman cukup untuk membedakan ajakan berjudi dari pembahasan judi atau promosi komersial yang sah. **Macro-F1 pada panel uji utama adalah 0,8057.** Model sering menganggap halaman informasi yang memuat istilah taruhan sebagai promosi. Hasil ini belum mendukung penggunaan model sebagai penentu pemblokiran otomatis.

[Buka notebook Kaggle yang telah dieksekusi](Judol_V4_Kaggle.ipynb) · [Unduh dashboard HTML untuk dibuka di peramban](Dashboard.html) · [Lihat seluruh tabel hasil](hasil)

## Korpus dan penelaahan

Arsip laporan berisi 3.814 halaman. V4 menambahkan 550 snapshot negatif baru serta 120 snapshot arsip di luar korpus lama. Gabungan berisi 4.484 halaman. Unit observasi adalah satu URL akhir dan versi isi pada waktu pengambilan. Pengambilan baru menggunakan web penerbit, institusi, dan sumber terarah. Crossref membantu menemukan URL artikel. Bukti isi diambil dari HTML penerbit. Rangkaian ini tidak melakukan crawling X atau YouTube.

| Tahap pengumpulan web baru | Jumlah |
|---|---:|
| URL dalam antrean, termasuk hasil penelusuran satu tingkat | 1.354 |
| Percobaan halaman, termasuk yang ditolak kebijakan akses atau gagal | 1.248 |
| HTML lolos ekstraksi awal dan hash byte terverifikasi | 720 |
| Kandidat kontekstual yang dipilih untuk telaah judul dan kutipan isi | 555 |
| Validasi AI sebagai nonpromosi | 550 |
| Duplikat / di luar konteks sulit / konteks kurang | 2 / 2 / 1 |
| URL tertunda pada host yang telah mencapai batas | 106 |

Ke-550 halaman mencakup 375 host, 347 domain terdaftar, dan 11 konteks pengumpulan. Ada 515 halaman jurnal (93,6%), enam halaman kampus, enam penawaran nonjudi, serta 23 halaman lain yang mencakup berita, blog, kesehatan, pendidikan, hukum, dan pemerintah. Hard negative di sini berarti negatif yang berbagi kosakata topik atau transaksi dengan promosi judi. Pengukuran kesulitan empiris dilaporkan tersendiri. Angka ini tidak menyatakan bahwa 550 halaman telah mengecoh model. Setiap URL memiliki versi, waktu dan hash di checkpoint privat. Hash dari 720 HTML terkompresi diperiksa ulang terhadap byte asli.

Pedoman anotasi menggunakan fungsi komunikasi. Tawaran bermain, mengakses layanan taruhan, atau mendapat keuntungan dari taruhan mendukung label promosi. Pemberitaan penindakan, kajian akademik, dan cashback untuk belanja biasa mendukung nonpromosi. Bukti yang saling bertentangan bisa mendapat label kurang konteks. Penilai AI membaca judul dan cuplikan terpilih dari HTML pada gelombang baru. Panel arsip dibaca sebelum melihat prediksi. Pada arsip awal, mayoritas label latih masih berupa label aturan yang lemah. Belum tersedia adjudikasi dua penilai manusia atau ukuran kesepakatan.

Dua snapshot promosi terdokumentasi pada domain institusi memuat penawaran permainan dan klaim keuntungan, termasuk satu penawaran dengan mekanisme pembayaran. Sebaliknya, konten kampus tentang pencegahan dan penawaran cashback ritel memakai sebagian kosakata yang sama. Bukti berlaku untuk versi halaman yang diarsipkan. Identitas pelaku dan keterlibatan institusi tidak dapat disimpulkan. Empat laporan eksternal tetap berstatus laporan insiden. Kasus institusi yang pernah dibahas serta kelompok terkait dicadangkan dari pengembangan model. [Inventaris kasus terdokumentasi](../pengembangan_2026_11_30)

## Pemisahan dan eksperimen

URL akhir dibandingkan dengan seluruh baseline. Teks identik, judul ternormalisasi, templat dengan merek atau angka disamarkan, domain terdaftar menurut libpsl, 1.109 pasangan Jaccard arsip, serta pasangan dengan cosine minimal 0,80 pada himpunan bigram/trigram membentuk komponen terhubung. Hashing untuk pengelompokan bersifat stateless. Uji otomasi memeriksa irisan ID, domain, komponen, dan hash teks. Tumpang tindih latih–validasi, latih–uji, dan validasi–uji bernilai nol pada kriteria tersebut. Kesamaan semantik yang luput tetap mungkin.

Seluruh gelombang audit lama dan panel arsip tambahan dicadangkan. Panel arsip tambahan dipilih dengan urutan hash tetap dari arsip yang memenuhi syarat. Dari 120 contoh, lima berkonteks kurang dan satu berada dalam kelompok pengembangan lama. Sebanyak 114 sisanya bergabung dengan 110 negatif dari seperlima terakhir pengambilan baru. Seluruh positif pada panel berasal dari arsip. Pemisahan waktu dalam satu sesi pengambilan singkat belum menguji perubahan bahasa antarbulan. Dari korpus gabungan, 836 halaman dipisahkan untuk menghindari kebocoran dan 15 berstatus di luar evaluasi. Alokasi lengkap tersedia dalam [tabel partisi](hasil/partisi.csv).

Pelatihan memakai 2.011 halaman setelah mengeluarkan delapan anotasi ragu dari partisi latih. Pada pengembangan, 82 contoh latih dan 100 contoh validasi arsip ditelaah ulang. Untuk pemilihan awal, 96 contoh validasi arsip yang dapat diputuskan dan 183 negatif baru berbagi bobot total sama antarjalur akuisisi. Komposisi 96 tersebut adalah 90 promosi dan enam nonpromosi. Ketimpangan ini membuat skor pemilihan berbobot 0,9528 terlalu optimistis terhadap kasus sulit pada arsip.

Tiga representasi adalah TF-IDF kata dan bigram, gabungan kata dan karakter 3–5, serta gabungan yang menyamarkan token bermerek/berangka dan menambahkan delapan indikator fungsi isi. Judul dan isi dibatasi 3.200 karakter. URL, sebagian nama penerbit, dan alamat surel disaring. Identitas yang tertinggal dalam tulisan atau gaya templat tetap berpotensi memengaruhi prediksi. Vektor dipelajari pada latih saja. Regresi logistik dan LinearSVC diuji dengan C 0,5 atau 2, bobot kelas seimbang, serta tiga ambang keputusan. Pemenang dari 36 kombinasi adalah regresi logistik kata/bigram, C 0,5, ambang skor keputusan −0,3. Konfigurasi dan sidik jari pembagian ditulis sebelum kedua panel dinilai. [Grid validasi](hasil/validation.csv) · [Konfigurasi beku](hasil/pilihan_beku.json)

## Evaluasi dan sumber kesalahan

| Panel | n | TN | FP | FN | TP | Precision promosi | Recall promosi | F1 nonpromosi | Macro-F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Uji V4, 165 domain, 164 kelompok | 224 | 112 | 40 | 2 | 70 | 0,6364 | 0,9722 | 0,8421 | **0,8057** |
| Hanya arsip dalam uji V4 | 114 | 2 | 40 | 2 | 70 | 0,6364 | 0,9722 | 0,0870 | **0,4281** |
| Audit lama dengan acuan AI | 805 | 340 | 3 | 10 | 452 | 0,9934 | 0,9784 | 0,9812 | 0,9835 |

Pada panel utama, 70 dari 72 promosi terdeteksi. Dari 110 halaman yang ditandai promosi, 40 merupakan positif palsu menurut acuan AI. Semua 40 memuat kosakata taruhan, dan tidak satu pun cocok dengan indikator eksplisit ajakan akun atau transaksi yang telah ditentukan di kode. Model mengenali 110/110 artikel ilmiah sebagai negatif, tetapi hanya 2/42 negatif dari sumber arsip yang sama dengan contoh positif. Ke-42 negatif arsip tersebar pada lima komponen saja. Skor sensitif terhadap bobot kelompok. Pembobotan sama per komponen memberi macro-F1 0,9691 pada panel utama, sedangkan sasaran penelitian sejak awal memakai bobot sama per halaman.

Pembanding berbasis mayoritas label latih per nama sumber mencapai 0,8069 pada panel utama, setara secara praktis dengan model isi. Sumber yang tak dikenal memakai mayoritas latih. Nama sumber historis disimpan apa adanya, termasuk variasi penamaan urlscan. Pada audit lama, 338 berita dari dua media seluruhnya negatif dan 462 dari 467 halaman urlscan positif. Orakel deskriptif berbasis sumber saja mencapai 0,9936 pada audit itu. Jadi angka 0,9835 belum memberikan bukti generalisasi yang kuat. Pilot V2 (0,7648 pada 484 label aturan) memiliki acuan dan partisi berbeda. [Metrik kelas lengkap](hasil/metrik.csv) · [Rincian per sumber](hasil/per_sumber.csv) · [Diagnostik bobot dan sumber](hasil/diagnostik.csv) · [Analisis kesalahan](hasil/analisis_error.csv)

Setelah pengukuran utama, optimasi dilanjutkan hanya pada data pengembangan. Tambahan 60 latih dan 60 validasi dipilih dari kelompok berbeda berdasarkan kepadatan istilah penjelasan, lalu ditelaah AI. Pada subset validasi arsip yang diperluas menjadi 154 contoh (12 nonpromosi), pembobotan lima kali untuk contoh latih negatif hasil telaah, bersamaan dengan perubahan ambang menjadi 0, meningkatkan macro-F1 dari 0,6639 menjadi 0,6747. Recall negatif berubah dari 5/12 ke 10/12, sementara promosi terlewat naik dari 9 ke 23. Varian ini belum memperoleh skor uji independen. Prioritas ilmiah berikutnya adalah negatif arsip dari lebih banyak keluarga templat serta pasangan promosi/nonpromosi dalam setiap jalur akuisisi, dianotasi manusia sebelum membuka panel baru. [Eksperimen lanjutan](hasil/pengembangan_lanjutan.csv)

## Eksplorasi korpus

Eksplorasi memakai seluruh 4.484 halaman dan dijalankan terpisah setelah evaluasi supervised. MiniBatch K-Means pada TF-IDF dan SVD 48 dimensi menghasilkan 24 klaster dengan silhouette 0,2337 pada sampel tetap 1.200 halaman. Jaccard eksak pada himpunan kata judul dengan sedikitnya lima kata berbeda dan ambang 0,75 menghasilkan 3.322 pasangan, termasuk 3.194 pasangan dalam klaster sama. Apriori pada delapan indikator fungsi isi menghasilkan 20 aturan dengan support minimal 0,05, confidence 0,70, dan lift 1,15. Frekuensi pola tidak mengukur ketepatan prediksi. Arsip 3.000 halaman mempertahankan hasil metode aslinya, termasuk 27 aturan Apriori dan 1.090 dari 1.109 pasangan serupa dalam klaster sama. [Hasil eksplorasi V4](hasil/eksplorasi.json) · [Aturan Apriori](hasil/aturan_apriori.csv)

## Reproduksi dan checkpoint privat

Untuk Kaggle CPU, unggah `Checkpoint_V4_PRIVAT.zip` sebagai dataset **privat**. Buka satu notebook `Judol_V4_Kaggle.ipynb`, lampirkan dataset, kemudian pilih **Run All**. Notebook berisi kode model dan eksplorasi, mendukung ZIP maupun folder input hasil ekstraksi, dan dapat berjalan tanpa internet. Eksekusi yang disimpan dilakukan pada kernel Python lokal di CPU. Perbandingan berkas memverifikasi bahwa replikasi notebook menghasilkan tabel yang sama dengan skrip CLI. Lingkungan terukur menggunakan Python 3.12, scikit-learn 1.8.0, pandas 2.2.3, NumPy 2.3.5, SciPy 1.17.0, dan lxml 6.1.1.

Untuk melanjutkan crawling, ekstrak paket di folder kerja privat dengan subfolder `private/`, `input/`, dan `baseline/`. Jalankan perintah berikut dari folder tersebut. Sesuaikan `V4` dengan lokasi kode. Tambahkan kandidat editorial yang telah diperiksa pada manifest privat sebelum mencoba gelombang baru. Seluruh 106 kandidat tertunda saat rilis berada pada host yang telah mencapai batas. SQLite mencatat status dan bukti mentah. Untuk proses lanjutan, crawler mereservasi percobaan sebelum HTTP dan menulis hasil setiap halaman. Maksimum 120 percobaan per gelombang dan lima per host secara kumulatif. Crawler menghormati robots.txt, jeda minimal 1,5 detik, tanpa login, pengalihan, atau kunjungan ke layanan judi. Gunakan hanya daftar sumber publik editorial yang ditelaah. Skrip penemuan ulang memakai Crossref dan manifest V2/V3. Cache indeks terpisah dari bukti HTML.

```bash
V4=/path/ke/Judol/pengembangan_v4_2026_11_30
python "$V4/crawl.py" private/manifest.csv baseline/data_bersih_3814.csv private --waves 1
python "$V4/validasi.py" private/checkpoint.sqlite baseline/data_bersih_3814.csv private/usulan_baru.csv
python "$V4/bukti.py" private/checkpoint.sqlite private/review_baru.csv input/gabungan_PRIVATE.csv hasil_audit
```

Untuk mereproduksi penggabungan, gunakan keputusan tinjauan yang telah dibekukan dalam paket. Kandidat tambahan memerlukan telaah judul dan fungsi isi terhadap snapshot, pemeriksaan duplikat melawan baseline dan gelombang baru, serta pencatatan penilai, hash versi, dan alasan. Simpan keputusan dan versi pembagian baru di lokasi berbeda.

```bash
python "$V4/siapkan.py" baseline/data_bersih_3814.csv baseline/audit_814.csv private/review_baru.csv private/panel_review.csv baseline/pasangan_teks.csv baseline/audit_40_pengembangan.csv hasil_etl
python "$V4/model.py" input/gabungan_PRIVATE.csv input/label_dev.csv hasil_model
python "$V4/eksplorasi.py" input/gabungan_PRIVATE.csv hasil_model
```

Repositori publik berisi kode, notebook dengan keluaran agregat, dashboard, dan metrik. Paket privat berisi materi penelitian yang perlu disimpan dengan akses terbatas.
