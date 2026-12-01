# Audit penelitian dan pilot V9

Audit dilakukan terhadap GitHub `RevanAnthony/Judol` pada commit `2e55e1d17bd7eb2b5c7f70574e8b0734633e9198`. Audit lanjutan mengambil branch GitHub `codex/v9-handoff-20261201` pada commit `d54d98a7851ce3cb0e32aad674f3ec78ffd2e042`, lalu menerapkan pipeline awal ke branch lokal `pengembangan/v9-handoff`. Handoff menyediakan crawler V3.1, 65 seed URL, 33 sumber arsip, tes crawler, kode V8, metrik agregat, dan template audit dengan nol baris penilaian. Paket riset privat disebut dalam dokumentasi handoff dan disediakan lewat jalur terpisah.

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

Crawler pilot mempertahankan normalisasi URL dan kebijakan HTTP V3, serta menambahkan checkpoint SQLite, cap domain, round-robin deterministik, pencatatan status HTTP dan penanganan blok abstrak OJS. Ekstraksi OJS lulus uji HTML sintetis. Pilot Wikimedia mencakup halaman ensiklopedia dan dokumen hukum. Crawler V3.1 kemudian lulus 20 tes bawaannya, termasuk deteksi lisensi, deduplikasi, ekstraksi dan round-robin. Pilot V3.1 mencoba empat seed artikel akademik, satu per domain, dengan referensi publik dan tanpa pengulangan otomatis. Keempatnya berhasil sebagai kandidat hard negative. Tiga halaman memakai ekstraksi `.obj_article_details`, satu memakai `main article`. Tiga mencantumkan CC BY 4.0 dan satu CC BY-SA 4.0. Log dan checkpoint tersimpan di `hasil/crawl_v31/`. Antrean gabungan berisi tujuh snapshot, yaitu lima kandidat hard negative, satu general negative dan satu perlu ditinjau. Belum ada persetujuan manusia. Baris stress dikeluarkan dan kandidat asal V3.1 memerlukan daftar domain stress sebelum masuk training.

## Preprocessing dan pemodelan

Pemeriksaan V9 membandingkan input V6 dengan hash label dan hash ID/grup/split dari konfigurasi publik. URL, domain, hash, judul dan kemiripan teks digunakan untuk menyeleksi kandidat baru. Seluruh penambahan yang lolos masuk train. Audit test terpisah dipakai hanya untuk analisis tipe negatif. Rancangan yang diuji mencakup enam fit CPU dengan TF-IDF kata/karakter, LR, Linear SVM dan SGD, serta pembobotan kelas dan grup. Konfigurasi dan threshold dibekukan berdasarkan validation. Undersampling tetap tersedia di eksperimen V6 sebagai diagnosis historis.

## Hasil eksperimen dan keterbatasan

| Model | Macro-F1 pada panel V6 | Status |
|---|---:|---|
| V6 | 0,8778 | Dihitung ulang dari matriks historis yang dipublikasikan. Pelatihan ulang menunggu file privat V6. |
| V8 | 0,9127 | Dihitung ulang dari matriks historis dalam handoff. Pelatihan ulang menunggu data privat. |
| V9 | — | Alur diverifikasi dengan data sintetis. Pelatihan penelitian menunggu paket V6 dan kandidat negatif terverifikasi manusia. |

Panel V6 historis berisi 99 halaman, yaitu 90 promosi dan 9 nonpromosi. Matriks model SGD adalah TN 7, FP 2, FN 2 dan TP 88. Accuracy 0,9596, precision dan recall nonpromosi masing-masing 0,7778, precision dan recall promosi masing-masing 0,9778. Interval bootstrap Macro-F1 95% yang dipublikasikan adalah 0,7119–0,9734. Panel historis tersebut berisi dua gelombang arsip, 71 baris arsip dasar dan 28 baris arsip historis tambahan. Sembilan negatif dan acuan silver membatasi kesimpulan. Keluaran evaluasi V9, prediksi, korpus gabungan, dan visualisasi penelitian menunggu input asli.

Pada validasi 81 halaman, Macro-F1 historis adalah 0,9671 untuk V6 dan 0,8613 untuk V8. Pada uji V6, matriks V8 adalah TN 8, FP 1, FN 2, TP 88. Dengan sembilan negatif, selisih uji berasal dari satu false positive lebih sedikit. CI bootstrap historis uji V8 adalah 0,7894–1,0000 dan bertumpang tindih dengan CI V6. Stress panel berisi 15 negatif saja. V6 mengenali 14 dan V8 mengenali 15, sehingga Macro-F1 dua kelas tidak terdefinisi. Histori V8 mencatat 100 kandidat awal, 68 unik setelah penyaringan, 53 kandidat latih dan 15 stress holdout. Angka ini berasal dari agregat handoff. Label kandidat tambahan V8 belum disahkan manusia.

## Kelanjutan

Lampirkan privat `Judol_V6_Eksperimen_PRIVATE.zip` dan `Judol_V8_Eksperimen_Hasil_PRIVATE.zip`, atau letakkan isi yang diperlukan pada struktur input README. Verifikasi hash partisi V6, jalankan reproduksi V8 terhadap kandidat V3/V3.1, dan pertahankan domain stress di luar train. Kandidat V9 yang masuk model memerlukan persetujuan peneliti. File audit lokal memuat formulir handoff dan tipe negatif yang dapat diisi peneliti.
