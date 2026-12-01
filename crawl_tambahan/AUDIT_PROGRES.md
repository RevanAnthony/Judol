# Audit progres GitHub dan perluasan pilot nonpromosi

Audit 1 Desember 2026 memeriksa pohon empat branch, riwayat perubahan, protokol evaluasi, agregat, dan jalur crawl V4–V11. Rujukan audit utama adalah `main` pada commit `11e5be8` dan handoff V9–V11 pada `ee336973`.

## Progres yang sudah ada

| Jalur | Bukti dan keputusan yang masih berlaku |
| --- | --- |
| V4–V8 | V4 memiliki 4.484 halaman pada inventaris proyek. Pencarian Crossref memakai kueri dan pola judul berbahasa Indonesia, dengan cakupan verifikasi bahasa isi yang belum dibuktikan. V6–V8 melaporkan eksperimen undersampling dan stress tambahan. Ancaman utamanya tetap ketimpangan acuan manusia dan pergeseran domain. |
| V9–V11 | Nonpromosi yang tersedia untuk fit bertambah dari 81 ke 104 lalu 117. Macro-F1 validasi silver V9 sebesar 0,9106, sedangkan varian baru terbaik V11 sebesar 0,8750. Pada kontrol V9, macro-F1 rata-rata turun dari 0,9733 di train fold ke 0,8053 pada grup yang ditahan. Recall nonpromosi 9/9 pada uji historis memiliki batas bawah interval eksak 95% sebesar 66,4%. Enam hasil stress V11 semuanya nonpromosi silver dari jurnal OJS. V9 tetap kontrol beku. |
| Audit manusia dan pemisahan | Audit pengembangan memuat 30 label penilai pertama. Empat dari enam arsip train yang semula nonpromosi berubah menjadi promosi. Enam editorial disetujui penilai pertama sebagai nonpromosi. Persetujuan penilai kedua dan adjudikasi belum tersedia. Inventaris parsial arsip AES dilaporkan memuat 4.567 ID. Inventaris itu belum mencakup semua versi atau enam diagnostik V11. |

[Protokol, audit manusia, dan inventaris parsial](https://github.com/RevanAnthony/Judol/blob/11e5be8e2211376e60361abf407eb6f11b3ebe25/evaluasi_domain_2026_12_01/README.md) · [Rincian V11](https://github.com/RevanAnthony/Judol/blob/ee33697369ba53ad63dfc9f85f036f0c0da3c293/pengembangan_v9/uji_kecukupan_v11/README.md)

## Crawl dan verifikasi yang dikerjakan

Crossref mengembalikan 360 rekaman metadata dari tiga kueri yang berfokus pada pencegahan, dampak, dan penegakan hukum terkait judi online. Sebanyak 36 URL penerbit dijadwalkan setelah penyaringan judul, domain, dan jalur artikel. Penelusuran editorial terpisah membawa 17 URL berita, edukasi, atau kesehatan, dengan 13 URL yang bisa dijadwalkan setelah penyaringan domain. Kedua jalur memakai robots.txt dan aturan ekstraksi V4. Skrining tambahan memakai penanda judi daring dan CTA V3.1.

| Jalur | URL masuk | Tertahan sebelum HTTP | Gagal ambil | Gagal saring | Domain sudah punya hasil | Snapshot lolos | Prioritas telaah |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pilot awal dari seed GitHub | 74 | 1 | 18 | 9 | 4 | 42 | 34 |
| Penemuan Crossref | 36 | 0 | 8 | 2 | 0 | 26 | 26 |
| Penemuan editorial | 17 | 4 | 5 | 2 | 0 | 6 | 6 |
| **Total** | **127** | **5** | **31** | **13** | **4** | **74** | **66** |

Tidak ada domain berulang atau irisan Jaccard ≥0,80 antarsnapshot gabungan. tldextract dan libpsl sepakat atas 74 domain terdaftar. Pemeriksaan historis mencakup 3.428 domain dan 9.822 sidik jari teks dari 38 CSV publik. Pada 26 hasil Crossref, 19 memiliki penanda lisensi CC BY atau CC BY-SA pada halaman. Status lisensi tujuh sisanya serta enam hasil editorial belum terdeteksi. Snapshot, log, dan lembar anotasi buta 66 baris disimpan lokal. Uji fixture protokol pengelompokan dan dua uji robots.txt lulus.

## Pekerjaan evaluasi yang masih terbuka

- **Audit kebocoran.** Arsip riwayat parsial telah diunduh, tetapi isinya belum bisa diperiksa dari workspace tanpa akses dekripsi. Enam snapshot `stress_baru` berasal dari ekspor privat `dataset_v11_PRIVATE.csv`. Repositori berisi kode ekspor dan agregatnya. Audit offline pada snapshot yang sudah ada bisa berjalan ketika riwayat tersedia.
- **Anotasi dan kecukupan.** Ke-66 kandidat belum dinilai manusia dan belum dialokasikan ke train/uji. Sebanyak 40 berasal dari dua jalur jurnal, sehingga variasi penerbit dan genre masih penting. Bahkan jika seluruh 66 menjadi negatif independen, masih diperlukan setidaknya 27 untuk mencapai 93 pada sisi nonpromosi. Protokol gold juga membutuhkan 93 komponen kelas promosi, reservasi prospektif, dan anotasi manusia. Kuota operasional awal 20 kandidat sudah terlampaui.
- **Kontrol.** Dataset lama dan partisi beku tetap utuh. Tidak ada model yang dimuat, dieksekusi, atau disetel ulang pada pilot ini.

[Hasil pilot awal](HASIL_PILOT.md) · [Cara mengaudit snapshot tanpa crawl ulang](README.md#audit-ulang-snapshot-pilot-tanpa-http)
