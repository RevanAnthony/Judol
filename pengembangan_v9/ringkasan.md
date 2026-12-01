# Audit penelitian dan pilot V9

Audit dilakukan terhadap GitHub `RevanAnthony/Judol` pada commit `2e55e1d17bd7eb2b5c7f70574e8b0734633e9198`. Repositori publik menampilkan branch `main`, dua tag laporan, dan tidak menampilkan aset rilis atau artefak Actions berisi data V6/V8. Pengembangan dipisahkan ke branch lokal `pengembangan/v9`.

## Kondisi awal dan data

Inventaris 20 notebook mencakup crawling dan analisis terpadu, Apriori, eksperimen Kaggle, pilot hard negative V3, validasi V2, V4, dan dashboard laporan. Kode `pengembangan_v4_2026_11_30/siapkan.py` menormalkan teks, menyamarkan URL, penerbit dan merek untuk pemeriksaan kemiripan, lalu mengelompokkan sebelum pembagian. `model.py` memuat fitur dan estimator V4. `pengembangan_v6_2026_12_01/train.py` melatih model supervised, PU, dan diagnosis pseudo-label. V6 menggunakan seed 42, acuan AI, weak positive, dan partisi berbasis kelompok.

| Berkas yang diperiksa langsung | Baris | Kelebihan URL identik | Kelebihan teks identik | Catatan |
|---|---:|---:|---:|---|
| Arsip 3.000 (`halaman_unik.csv`) | 3.000 | 0 | 297 | 2.418 indikasi promosi, 357 perlu ditinjau, 190 tanpa indikasi, 35 perlu tinjau konteks berita. Semuanya keluaran aturan. |
| Historis (`dataset_web_valid.csv`) | 2.000 | 0 | 0 | 1.468 URL dan 3 isi teks berbeda yang identik dengan arsip 3.000. |
| Audit historis (`audit_semua_PRIVATE.csv`) | 2.000 | 0 | 0 | Seluruh sel `label_manual` kosong. |
| Manifest hard negative awal | 17 | 0 | — | 17 belum memiliki kelas acuan, 17 belum diunduh HTML lokal. |
| Manifest hard negative V3 | 35 | 0 | — | 35 belum memiliki label final dan belum diunduh HTML langsung. Catatan telaah mencakup 23 cuplikan indeks, 6 ekstraksi teks web, dan 6 teks indeks panjang. |

Hitungan duplikat memakai URL akhir atau URL cadangan dengan fragmen dibuang dan kelebihan baris terhadap nilai unik. Perbandingan teks memakai `doc` yang dinormalisasi NFKC, casefold, dan spasi tunggal. Manifest tidak menyimpan isi artikel. Dalam keluaran crawling sebelumnya, `crawl_lanjutan_19/hasil_crawl.csv` memuat 974 percobaan dengan status 931 sukses dan 43 gagal. `crawl_sampel_01/hasil_crawl.csv` memuat empat percobaan sukses. Status sukses menunjukkan pengambilan, sehingga klasifikasi memerlukan pemeriksaan isi.

## Pembagian dan kebutuhan negatif

Agregat V6 mencatat 3.532 halaman rekonstruksi, 2.364 grup, 676 baris dari grup telaah lama yang dikeluarkan, dan 2.856 baris yang memenuhi syarat. Matriks ukuran berikut berasal dari metadata dan README V6 yang dipublikasikan. File privat diperlukan untuk menghitung ulang seluruh hitungan dan pemeriksaan tumpang tindih.

| Partisi | Semua baris | Silver promosi | Silver nonpromosi | Kurang konteks | Tanpa anotasi silver |
|---|---:|---:|---:|---:|---:|
| Train | 1.752 | 156 | 24 | 10 | 1.562 |
| Validation | 552 | 72 | 9 | 3 | 468 |
| Test | 552 | 90 | 9 | 9 | 444 |

Konfigurasi publik menyebut 1.090 weak positive di train, dengan bobot awal 0,20. Dengan 156 silver positif dan 24 silver negatif, selisih aritmetika anchor adalah 132. Selisih jumlah baris untuk menyeimbangkan semua contoh yang dipakai SGD historis adalah 1.222, yaitu 156 + 1.090 − 24. Selisih bobot awal sebelum pembobotan grup dan kelas adalah 350. Ketiga angka memberi skala kebutuhan yang berbeda. Pipeline menghitung ulang dari partisi sebenarnya sebelum menggabungkan data. Target ekspansi bukan pengganti audit dan pembobotan.

## Crawling dan validasi

Pilot pada 1 Desember 2026 memakai tiga sumber Wikimedia dengan ketentuan penggunaan yang tercantum pada manifest. Empat URL dicoba dalam pilot yang dilaporkan. Tiga lolos ekstraksi dan deduplikasi terhadap URL dan hash referensi publik. Satu URL Wikibooks mengembalikan HTTP 404. Dua domain menyumbang snapshot, yaitu Wikipedia (2) dan Wikisource (1). Perubahan ekstraksi diuji pada pilot pendahuluan dengan URL yang sama. Uji resume dari checkpoint mempertahankan log tanpa menambah permintaan.

| Kategori aturan | Snapshot | Diverifikasi manusia |
|---|---:|---:|
| `general_negative` | 1 | 0 |
| `hard_negative` | 1 | 0 |
| `review_required` | 1 | 0 |

Halaman hukum tentang perjudian umum masuk antrean tinjau karena konteks daring kurang jelas. Semua kategori awal adalah weak label. Confidence adalah indikator aturan yang rendah. Audit menyimpan URL, domain, judul, isi, kategori, alasan, confidence, status, penilaian dan pemeriksa. Isi sumber dan data per halaman disimpan lokal di `hasil/`.

Crawler mempertahankan normalisasi URL dan kebijakan HTTP V3 yang tersedia, serta menambahkan checkpoint SQLite, cap domain, round-robin deterministik, pencatatan status HTTP dan penanganan blok abstrak OJS. Ekstraksi OJS lulus uji HTML sintetis. Pilot ini tidak mencakup OJS, berita, universitas atau institusi pemerintah. Gunakan sumber tersebut dalam tahap berikutnya setelah memeriksa akses dan lisensi.

## Preprocessing dan pemodelan

Pemeriksaan V9 membandingkan input V6 dengan hash label dan hash ID/grup/split dari konfigurasi publik. URL, domain, hash, judul dan kemiripan teks digunakan untuk menyeleksi kandidat baru. Seluruh penambahan yang lolos masuk train. Audit test terpisah dipakai hanya untuk analisis tipe negatif. Rancangan yang diuji mencakup enam fit CPU dengan TF-IDF kata/karakter, LR, Linear SVM dan SGD, serta pembobotan kelas dan grup. Konfigurasi dan threshold dibekukan berdasarkan validation. Undersampling tetap tersedia di eksperimen V6 sebagai diagnosis historis.

## Hasil eksperimen dan keterbatasan

| Model | Macro-F1 pada panel V6 | Status |
|---|---:|---|
| V6 | 0,8778 | Dihitung ulang dari matriks historis yang dipublikasikan. Pelatihan ulang menunggu file privat V6. |
| V8 | — | Angka 0,9127 dan penurunan validasi yang disebut dalam brief belum terverifikasi. Kode, konfigurasi, partisi, data V8 dan notebook crawler V3.1 tidak ditemukan. |
| V9 | — | Alur diverifikasi dengan data sintetis. Pelatihan penelitian menunggu paket V6 dan kandidat negatif terverifikasi manusia. |

Panel V6 historis berisi 99 halaman, yaitu 90 promosi dan 9 nonpromosi. Matriks model SGD adalah TN 7, FP 2, FN 2 dan TP 88. Accuracy 0,9596, precision dan recall nonpromosi masing-masing 0,7778, precision dan recall promosi masing-masing 0,9778. Interval bootstrap Macro-F1 95% yang dipublikasikan adalah 0,7119–0,9734. Panel historis tersebut berisi dua gelombang arsip, 71 baris arsip dasar dan 28 baris arsip historis tambahan. Sembilan negatif dan acuan silver membatasi kesimpulan. Keluaran evaluasi V9, prediksi, korpus gabungan, dan visualisasi penelitian menunggu input asli.

## Kelanjutan

Sediakan `partition_PRIVATE.csv` dan `label_AI_V6_PRIVATE.csv` dari paket V6 asli, serta kode atau notebook V8, crawler V3.1, data, partisi dan konfigurasi V8. Tinjau audit kandidat agar rute pelatihan memakai label negatif yang disahkan. Perluas koleksi ke penerbit berbeda dan siapkan panel konfirmasi independen dengan sejumlah negatif yang memadai, termasuk hard negative yang mirip sumber serta templat promosi. Pertahankan hasil dan definisi panel historis V6 sebagai pembanding.
