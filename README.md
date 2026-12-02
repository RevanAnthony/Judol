# Evaluasi Regresi Logistik dengan Fitur TF-IDF untuk Deteksi Promosi Judi Online pada Halaman Web

**[Laporan ringkas 20 halaman dan protokol evaluasi lintas domain](evaluasi_domain_2026_12_01/README.md).** Cabang pengembangan V9–V11 mencatat macro-F1 kontrol 0,8053 pada grup ditahan. Konfirmasi manusia pada domain baru masih diperlukan.

**Unduhan proyek.** [Checkpoint dan CSV terenkripsi](data_penelitian_terenkripsi/README.md) · [Laporan, PPT, dan draf artikel](laporan_v4_2026_12_01/README.md) · [Pemetaan rubrik dan audit awal V7](lanjutan_rubrik/README.md).

**Pembaruan V6, 1 Desember 2026.** [Eksperimen pada korpus rekonstruksi 3.532 halaman](pengembangan_v6_2026_12_01/README.md) memperoleh macro-F1 0,8778 pada 99 sampel beracuan AI (9 negatif). V6 bukan reproduksi V4; target 0,90 belum tercapai. [Rencana crawling 1.000 negatif multisumber](pengembangan_v6_2026_12_01/RENCANA_V7.md) belum dijalankan.

**Laporan V4 untuk mata kuliah Penambangan Data.** [PDF 29 halaman, dokumen Word, dan dashboard Colab](laporan_v4_2026_12_01/README.md).

**Pembaruan V4, 30 November 2026.** Sebanyak 550 snapshot nonpromosi baru lolos telaah AI. Pada panel uji V4 (224 halaman), macro-F1 mencapai 0,8057. Rincian bias sumber dan hasil historis tersedia dalam [evaluasi V4 dan notebook Kaggle](pengembangan_v4_2026_11_30/README.md).

**Kelanjutan Codex:** [HANDOFF_CODEX.md](pengembangan_2026_11_30/HANDOFF_CODEX.md) — Hard Negative V3, notebook, target evaluasi independen, dan daftar pekerjaan tersisa.

## Pengembangan pascalaporan final — audit bias dan model supervised (30 November 2026)

[Lihat bukti kasus, kandidat crawling, notebook ML dan metrik pilot](pengembangan_2026_11_30/README.md). Korpus final laporan (3.814 halaman) tetap dibekukan; 17 kandidat baru belum diunduh sebagai snapshot HTML. Model supervised pilot pada arsip awal menghasilkan macro-F1 0,7648 terhadap label aturan; target 0,90 belum tercapai dan evaluasi pada 805 halaman dengan acuan AI belum dijalankan. Tidak ada perubahan terhadap laporan final atau eksperimen clustering sebelumnya.


## Pengembangan terbaru: Unsupervised Learning dan Association Rule Mining (30 November 2026)

**Judul pengembangan:** Analisis Pola Promosi Judi Online Lintas Situs Web Menggunakan Unsupervised Learning dan Association Rule Mining.

Fokus saat ini adalah penemuan struktur dan pola konten, bukan klaim peningkatan akurasi klasifikasi. Penelitian menggunakan 3.000 halaman yang telah dikumpulkan; tidak memerlukan crawling ulang maupun label sebagai target pelatihan clustering.

### Reproduksi eksperimen

1. Buka [notebook Kaggle](Judol_Unsupervised_Apriori_Kaggle.ipynb) atau [notebook dengan keluaran eksekusi aktual](Judol_Unsupervised_Apriori_Teruji.ipynb).
2. Lampirkan [ZIP sumber](terpadu_judol/analisis_1779a15145d8_hasil.zip) melalui Add Input di Kaggle, atau tempatkan di direktori kerja.
3. Gunakan CPU dan scikit-learn >=1.3 (hasil lokal menggunakan versi 1.8.0), lalu Run All. Notebook menghasilkan tabel, dashboard dan ringkasan. Eksekusi lokal berhasil; eksekusi Kaggle belum diverifikasi.
4. Simpan berkas keluaran bertanda PRIVATE secara privat.

### Metodologi dan hasil aktual

- ETL dan integritas data: 3.000 URL akhir unik, 2.480 situs dan 2.718 teks deteksi unik.
- TF-IDF unigram/bigram (50.000 fitur), Truncated SVD (60 komponen), normalisasi L2; dua representasi diuji: teks dan teks dengan fitur penawaran.
- K-Means, DBSCAN dan HDBSCAN: 26 konfigurasi. K-Means k=24 dipilih secara eksploratif menggunakan gabungan silhouette dan coverage. Silhouette 0,252; coverage 100%; Davies–Bouldin 1,837. Pemisahan kelompok masih lemah.
- Stabilitas K-Means: Adjusted Rand Index 0,720 setelah deduplikasi teks dan 0,740 saat seed berubah.
- Jaccard: 1.090 dari 1.109 pasangan berada pada cluster sama (98,29%). Ini keselarasan deskriptif, bukan validasi independen.
- Apriori: 27 association rules pada 2.497 halaman berindikasi promosi; support >=5%, confidence >=60%, lift >1. Label aturan hanya dipakai untuk pemilihan subset Apriori dan profil cluster, bukan target pelatihan.
- Dashboard interaktif: delapan grafik. Unduh HTML dan buka di browser dengan koneksi internet (Plotly CDN); notebook juga menghasilkan dashboard mandiri.

### Hasil dan dokumentasi

| Berkas | Kegunaan |
|---|---|
| [Metrik clustering](hasil_unsupervised/metrik_clustering.csv) | Hasil 26 konfigurasi |
| [27 aturan Apriori utama](hasil_unsupervised/aturan_apriori_utama.csv) | Hasil subset indikasi promosi; tabel lengkap semua subset dihasilkan notebook |
| [Sensitivitas Apriori](hasil_unsupervised/sensitivitas_apriori.csv) | Pengaruh ambang support dan deduplikasi |
| [Hubungan Jaccard dan cluster](hasil_unsupervised/hubungan_jaccard_cluster.json) | Ringkasan pasangan teks |
| [Ringkasan hasil](hasil_unsupervised/ringkasan_unsupervised.json) | Metrik utama dan jejak sumber |
| [Dashboard](hasil_unsupervised/dashboard.html) | Delapan visualisasi interaktif |
| [Blueprint dan batasan](hasil_unsupervised/README_Hasil.md) | Usulan sistem pemantauan dan prioritas pemeriksaan |

**Batasan:** dataset terarah, bukan sampel representatif internet; cluster dapat mencerminkan templat atau menu situs, bukan hanya pesan promosi. Metrik internal tidak mengukur akurasi deteksi. Tidak ada klaim peningkatan performa klasifikasi tanpa ground truth independen. Interpretasi cluster dan kajian literatur masih perlu diperdalam sebelum publikasi. Blueprint adalah usulan dan belum diimplementasikan di instansi.

---

## Dokumentasi penelitian awal (dipertahankan)


Penelitian ini menelaah cara halaman web menawarkan judi online, pengulangan teks lintas situs, dan sebaran nama merek. Halaman pada domain perguruan tinggi Indonesia dibahas sebagai studi kasus jika isi dan afiliasi domainnya dapat diperiksa.

## Arah jurnal yang disepakati

**Judul:** Analisis Pola Promosi Judi Online Lintas Situs Web Berdasarkan Isi Pesan dan Nama Merek

**Tujuan utama:** Menggambarkan bagaimana halaman web dalam sampel menawarkan judi online, bagaimana pesan promosi berulang pada situs berbeda, dan seberapa luas nama merek yang sama muncul lintas situs.

Pertanyaan yang dijawab dalam hasil penelitian:

1. Penawaran apa yang paling sering ditonjolkan, seperti bonus, kemudahan pembayaran, klaim kemenangan, atau akses alternatif? Ukur jumlah dan proporsi halaman untuk tiap pola.
2. Berapa halaman dan pasangan lintas situs memuat teks penawaran yang identik atau mirip? Periksa cuplikan isi agar pengulangan menu tidak disimpulkan sebagai pengulangan pesan promosi.
3. Nama merek apa yang muncul pada beberapa situs, dan bagaimana hubungan antara nama merek dan kemiripan teks promosi?
4. Jika ada temuan pada domain perguruan tinggi, apa yang terlihat pada salinan halaman bertanggal tersebut? Jelaskan afiliasi domain dari sumber institusi dan bahas kasusnya secara terpisah.

**Bahan artikel:** tabel jumlah halaman, diagram pola promosi, diagram pengulangan teks, diagram sebaran merek, contoh pasangan yang sudah dibaca, studi kasus kampus, serta evaluasi aturan dengan label acuan yang jelas asalnya. Penyebut setiap angka adalah halaman atau pasangan dalam sampel hasil crawling. Jumlah situs dan nama merek tidak menunjukkan jumlah pengelola atau jumlah seluruh situs judi di Indonesia.

**Status:** 3.000 halaman unik berhasil dikumpulkan. Aturan deteksi revisi menandai 2.497 halaman sebagai indikasi promosi. Penelaahan manusia untuk sampel evaluasi yang lebih berimbang masih diperlukan sebelum melaporkan kinerja deteksi sebagai hasil jurnal. [Ringkasan analisis terkini](terpadu_judol/analisis_1779a15145d8/ringkasan.json)

## Mulai dengan satu notebook di Kaggle

[Notebook terpadu](Judol_Terpadu_Crawling_Preprocessing_Analisis_Evaluasi.ipynb) memuat crawling opsional, preprocessing, tabel penelitian, diagram dan evaluasi aturan. Untuk mengulang analisis 3.000 halaman yang sudah tersedia, pilih CPU, biarkan `MODE = "tersimpan"`, dan klik **Run All**. Di Kaggle, lampirkan [ZIP sumber](hasil_crawling_3000/hasil_crawling_3000_lanjut.zip) melalui **Add Input**, atau aktifkan internet untuk satu unduhan sumber dari GitHub. Preprocessing berjalan otomatis. Untuk menambah data, ganti mode menjadi `"crawl"` dan naikkan target di atas 3.000.

[Paket hasil siap diunduh](terpadu_judol/analisis_1779a15145d8_hasil.zip) memuat 23 berkas, termasuk teks hasil preprocessing, tabel pola penawaran, pasangan teks, sebaran merek, studi kasus kampus, dan empat diagram. [Ringkasan hasil](terpadu_judol/analisis_1779a15145d8/ringkasan.json)

Evaluasi awal membandingkan keputusan aturan dengan pembacaan berbantuan AI atas sampel acak tetap 40 halaman. Satu halaman kurang konteks. Pada 39 halaman yang dapat dinilai, aturan revisi menandai 38 halaman promosi dan satu halaman nonpromosi tidak ditandai. Dukungan kelas nonpromosi hanya satu halaman. Notebook menyediakan template tanpa prediksi dan pilihan `REFERENSI_MANUSIA` untuk penilaian peneliti secara terpisah. [Tabel audit dan alasan](terpadu_judol/analisis_1779a15145d8/audit_deteksi.csv)

### Revisi aturan deteksi

Enam contoh promosi yang terlewat menunjukkan empat pola. Judul atau deskripsi memakai sebutan *situs toto* tanpa kata yang dikenali aturan lama. Halaman lain memperlihatkan permainan dan transaksi di isi, sementara judul hanya menawarkan akses login. Ada halaman bermerek yang menonjolkan jackpot dan menyediakan menu akun, serta halaman hasil undian yang mengarahkan pembaca ke bandar. Aturan baru mensyaratkan gabungan bukti yang saling menguatkan. [Tabel perubahan label dengan alasan](terpadu_judol/analisis_1779a15145d8/perubahan_deteksi.csv)

Pada 3.000 halaman yang sama, **79** label berubah menjadi indikasi promosi sehingga totalnya **2.497**. Pada 39 contoh evaluasi awal, keputusan aturan berubah dari 32 benar positif, enam terlewat, nol salah positif, satu benar negatif menjadi 38 benar positif, nol terlewat, nol salah positif, satu benar negatif. **Macro-F1 naik dari 0,582 menjadi 1,000 pada contoh yang dipakai untuk memperbaiki aturan**. Angka setelah revisi adalah pemeriksaan perubahan kode pada sampel pengembangan, bukan ukuran kinerja pada data independen. Kelas nonpromosi hanya memiliki satu contoh dan satu contoh kurang konteks dikeluarkan dari metrik. [Perbandingan evaluasi](terpadu_judol/analisis_1779a15145d8/perbandingan_evaluasi.csv)

## Notebook khusus crawling 3.000 halaman

[Buka notebook pengumpulan 3.000 halaman di Kaggle atau Jupyter](Crawling_3000_Halaman_Unik_Kaggle.ipynb). Jalankan **Run All** dengan CPU dan internet aktif. Target awal dihitung dari **URL akhir berbeda** dengan respons HTML berhasil dan sekurangnya 15 kata pada isi. Jumlah percobaan, halaman valid, indikasi promosi, dan URL yang benar-benar baru bagi penelitian dicatat terpisah.

- `AWAL = "lanjut"` memakai kembali halaman valid dari checkpoint results (19) beserta delapan pembacaan lanjutannya. Dua CSV historis menyediakan alamat untuk dikunjungi kembali. Teks dari kedua CSV tersebut tidak ditambahkan ke target.
- `AWAL = "nol"` memulai pengukuran dengan nol halaman dan tetap menggunakan alamat awal yang sama. Antrean untuk kedua mode disimpan di folder berbeda.
- Untuk mengumpulkan **3.000 halaman berindikasi promosi**, pilih `SATUAN = "indikasi_promosi"`. Label ini adalah hasil aturan otomatis. Target bawaan `SATUAN = "halaman"` mencakup semua halaman yang memenuhi syarat teknis.
- Setiap pengambilan disimpan di SQLite. Jika sesi Kaggle berakhir sebelum ekspor, simpan folder `hasil_crawling_3000` dengan **Save Version**. Saat pindah sesi, isi `PULIHKAN_DARI` dengan paket ZIP hasil atau `checkpoint.sqlite` yang telah disimpan. Batas sesi dan kuota indeks ditampilkan di ringkasan.
- Untuk membuat diagram dari data baru, buka [notebook analisis](Pola_Promosi_Judi_Online_Lintas_Situs.ipynb), pilih `MODE = "csv"`, lalu isi `CSV_LAMA` dengan lokasi `halaman_unik.csv` keluaran notebook pengumpulan.

### Hasil eksekusi pada 28 November 2026

Target tercapai pada CPU. Ekspor berisi **3.000 URL akhir unik**, masing-masing dengan sedikitnya 15 kata isi. Sebanyak **823** halaman berasal dari checkpoint dan **2.177** ditambahkan lewat pembacaan notebook baru. Sebanyak **754** URL akhir belum pernah ditemukan pada gabungan arsip sebelumnya. Pengambilan lanjutan membutuhkan 3.176 percobaan HTTP tingkat halaman dan 23 permintaan pencarian indeks. Angka percobaan tingkat halaman tidak mencakup permintaan robots.txt atau langkah pengalihan. [Data CSV](hasil_crawling_3000/lanjut/halaman_unik.csv) · [Ringkasan pengambilan](hasil_crawling_3000/lanjut/ringkasan.json) · [Paket data dan checkpoint siap dilanjutkan](hasil_crawling_3000/hasil_crawling_3000_lanjut.zip)

Pada perhitungan awal sebelum revisi aturan, 2.418 halaman berindikasi promosi. Dari jumlah itu, 1.528 memuat klaim tepercaya, 1.202 memuat bonus atau hadiah, dan 922 memuat kemudahan pembayaran. Satu halaman dapat memuat beberapa pola. Sebanyak 306 dari 2.329 halaman yang layak dibandingkan memiliki pasangan teks serupa lintas situs. Pemeriksaan dua salinan halaman kampus dan rujukan afiliasinya tersimpan di tabel studi kasus. Angka penelitian terkini ada pada ringkasan notebook terpadu di bagian atas. [Arsip perhitungan awal](hasil_pola_promosi/csv_1779a15145d8/eksplorasi)

## Hasil gabungan sebelum pengambilan 3.000 halaman

Notebook utama sudah dijalankan pada CPU dalam mode `gabungan`. Ada **2.915 URL akhir unik**, termasuk **1.894 halaman yang masuk analisis promosi**. Aturan menemukan klaim tepercaya pada 1.219 halaman, bonus atau hadiah pada 870, serta janji atau kemudahan menang pada 610. Dari 1.720 halaman yang isinya cukup untuk dibandingkan, 113 memiliki pasangan lintas situs. Ada 168 pasangan teks serupa, termasuk 76 pasangan dengan potongan penawaran yang sama. Satu halaman kampus telah ditelaah. [Tabel, diagram dan ringkasan gabungan](hasil_pola_promosi/gabungan_lanjutan_19/eksplorasi)

| Sumber sesuai urutan penggabungan | URL akhir unik dalam sumber | Tambahan terhadap sumber sebelumnya |
|---|---:|---:|
| CSV utama | 2.000 | 2.000 |
| CSV web historis | 2.000 | 135 |
| Arsip results (19) | 921 | 772 |
| Checkpoint setelah uji lanjutan | 929 | 8 |
| **Total URL unik** | | **2.915** |

Penggabungan memilih salinan berhasil paling baru per URL akhir. Semua asal rekaman tetap tercatat. Nama merek otomatis tersedia pada 1.600 halaman, dengan 973 usulan nama berbeda. OLXTOTO muncul pada 35 situs. Seluruh angka mencerminkan cakupan kueri dan periode masing-masing sumber. [Rincian irisan sumber](hasil_pola_promosi/gabungan_lanjutan_19/cakupan_sumber.csv)

### Diagnosis results (19)

Seluruh 966 kandidat dalam antrean sempat dicoba. Ada 923 respons berhasil, 921 URL akhir unik, 728 halaman terindikasi promosi, dan 610 halaman layak untuk perbandingan teks. Dari 43 kegagalan, 20 tercatat sebagai HTTP 403 saat membaca robots.txt dan 13 respons melebihi batas ukuran. Keempat kursor pencarian tersimpan dalam keadaan belum selesai. Arsip tidak merekam alasan terakhir indeks berhenti, sehingga kemungkinan pembatasan kuota saat itu belum dapat dipastikan. Di sampel ini, 481 dari 728 halaman memuat klaim tepercaya, 351 memuat bonus atau hadiah. Belum ditemukan host akhir berakhiran .ac.id. [Arsip pengambilan asli](arsip/results%20%2819%29.zip)

Notebook revisi memulihkan checkpoint, melewati alamat historis yang sudah berhasil dibaca saat menemukan kandidat di indeks, dan mengutamakan antrean tersimpan sebelum meminta hasil pencarian tambahan. Uji langsung membutuhkan satu pencarian indeks, menemukan 28 kandidat tambahan dan berhasil membaca delapan dari delapan alamat yang dicoba. Antrean lanjutan berisi 994 kandidat, 974 sudah dicoba, dan 20 menunggu. [Progres dan alasan berhenti](hasil_pola_promosi/crawl_lanjutan_19/progres_crawl.json)

## Acuan awal dari CSV utama

Analisis awal menggunakan 2.000 URL akhir unik dari CSV pengambilan lama. Sebanyak 1.991 rekaman berasal dari indeks urlscan dan sembilan dari Google News serta penerbit. Satu kueri menyumbang 1.848 rekaman. Angka berikut menggambarkan sampel dengan cara pengumpulan tersebut.

| Pertanyaan | Hasil yang tersimpan |
|---|---|
| Penawaran apa yang sering muncul? | Dari 1.156 halaman yang masuk analisis promosi, 719 memuat klaim tepercaya, 481 memuat bonus atau hadiah, dan 430 memuat janji atau kemudahan menang. Satu halaman dapat memuat beberapa pola. |
| Seberapa sering teksnya berulang? | Dari 1.099 halaman yang layak dibandingkan, 63 memiliki pasangan lintas situs. Ditemukan 74 pasangan pada ambang Jaccard 0,75. Sebanyak 57 pasangan juga memiliki potongan penawaran yang sama setelah nama merek disamarkan. |
| Bagaimana sebaran nama merek? | Notebook mengenali 643 usulan nama utama pada 968 halaman. OLXTOTO muncul di 23 situs dan ALEXISTOGEL di 14 situs. Identitas pengelola memerlukan bukti tersendiri. |
| Apa yang ditemukan di domain kampus? | Satu rekaman ditelaah. Isi salinan halaman menonjolkan kemudahan deposit dan bonus. Tanggal pemeriksaan, ringkasan bukti, dan rujukan institusi tersimpan di tabel studi kasus. |

Sebagian besar label dan nama merek berasal dari aturan otomatis. Baru **satu halaman** yang diberi label promosi melalui pembacaan khusus pada notebook aktif. Uji crawler pertama mengambil empat halaman dan disimpan tersendiri.

## Berkas yang dipakai

| Berkas atau folder | Kegunaan |
|---|---|
| [Notebook utama](Pola_Promosi_Judi_Online_Lintas_Situs.ipynb) | Crawling, penyaringan, pola promosi, kemiripan teks, merek, studi kasus, dan tiga diagram. |
| [CSV utama](data/hasil_deteksi_web.csv) | Masukan asli yang menghasilkan angka di atas. |
| [Hasil eksplorasi](hasil_pola_promosi/csv_6c7b12013de2/eksplorasi) | Diagram PNG, tabel hasil, pasangan teks, bukti, dan ringkasan angka. |
| [Hasil yang sudah ditelaah](hasil_pola_promosi/csv_6c7b12013de2/terverifikasi) | Hasil khusus untuk halaman dengan label hasil pembacaan. |
| [Tabel penelaahan](hasil_pola_promosi/csv_6c7b12013de2/review_halaman.csv) dan [koreksi](hasil_pola_promosi/csv_6c7b12013de2/koreksi.csv) | Sumber bukti per halaman dan tempat menyimpan koreksi berdasarkan ID serta versi isi. Catatan pembacaan kasus kampus awal juga ada dalam notebook. |
| [Uji pengambilan baru](hasil_pola_promosi/crawl_sampel_01) | Empat halaman, asal kueri, waktu, hasil analisis, dan antrean SQLite yang dapat dilanjutkan. |
| [Data historis asli](data/historis) | Dua ekspor web lain masing-masing berisi 2.000 baris. Ada juga 30 rekaman percobaan terdahulu di X. Ketiganya disimpan untuk penelusuran riwayat. |
| [Notebook terdahulu](arsip/notebook) dan [paket hasil asli](arsip/Hasil_Uji_Pola_Promosi.zip) | Versi dari percobaan sebelumnya, termasuk V5 dan V7, serta salinan ZIP hasil pengujian. |

Kedua ekspor web historis saling berkaitan. Seluruh 2.000 baris pada `dataset_web_valid.csv` cocok dengan kolom yang sama di `audit_semua_PRIVATE.csv`. Kolom label, nama, dan catatan manual pada ekspor audit masih kosong. Dari URL akhir pada ekspor historis, 1.865 juga terdapat dalam CSV utama. Menjumlahkan baris ketiga berkas akan menghitung banyak halaman lebih dari sekali.

## Melanjutkan dari workspace baru

1. Jalankan `git clone https://github.com/RevanAnthony/Judol.git`, lalu masuk ke folder `Judol`. Tabel dan gambar tersimpan dapat langsung dibuka.
2. Gunakan Python 3.11, jalankan `python -m pip install -r requirements.txt`, lalu buka notebook utama melalui `jupyter lab`. **Run All** dalam mode awal `gabungan` membaca sumber yang ada, termasuk pembaruan antrean lanjutan. `MODE = "csv"` menjalankan ulang CSV utama saja. Untuk hasil halaman yang sudah ditelaah, pilih `HANYA_TERVERIFIKASI = True`.
3. Untuk mengambil halaman berikutnya, gunakan `MODE = "crawl"` dan `NAMA_PENGAMBILAN = "lanjutan_19"`. SQLite menyimpan kemajuan per halaman. Batas awal adalah 3.000 kandidat termasuk isi checkpoint, maksimal 100 percobaan baru dan empat permintaan pencarian per eksekusi. Untuk periode baru, ganti nama pengambilan dan setel `PULIHKAN_CHECKPOINT = False`. Setelah crawling, jalankan mode `gabungan` lagi untuk memperbarui diagram.
4. Untuk melanjutkan penelaahan, pilih halaman pada tabel penelaahan, isi ID, versi, dan koreksinya di `koreksi.csv`, lalu jalankan ulang bagian koreksi hingga diagram. Simpan perubahan tabel koreksi dan hasil pengambilan ke Git agar tersedia di workspace berikutnya.

**Pekerjaan yang masih terbuka** adalah melanjutkan antrean secara bertahap, memeriksa sampel nama merek dan label promosi, serta membaca pasangan teks untuk membedakan pengulangan isi penawaran dari pengulangan menu. Saat melaporkan hasil, bedakan jumlah halaman, pasangan halaman, host, dan situs.

## ContentGuard

Aplikasi web interaktif untuk memeriksa indikasi promosi judi online, membaca bukti kontribusi fitur, menelusuri evaluasi lintas domain, dan mencatat verifikasi manual. Aplikasi memakai baseline publik beku dari PR #2. Grafik penelitian berasal dari PR #3. [Panduan aplikasi dan Vercel](webapp/README.md) · [Status implementasi](webapp/IMPLEMENTATION_STATUS.md).
