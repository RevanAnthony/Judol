# Crawl tambahan kandidat nonpromosi

Gunakan Python 3.11+ di Linux dari akar repositori.

```sh
python -m pip install -r crawl_tambahan/requirements.txt
python crawl_tambahan/crawl_nonpromosi.py --seed-urls seed_urls.csv --riwayat /lokasi/privat/riwayat.csv
```

`seed_urls.csv` memerlukan `url,sumber_jenis`. Nilai sumber yang diterima ialah `berita`, `blog`, `dokumentasi`, `edukasi`, dan `lainnya`. Default dan `--semua_uji` menempatkan seluruh artikel di `uji_baru`. Gunakan `--split-60-40` untuk mengacak domain dengan seed 19 dan membulatkan kuota uji ke bilangan bulat terdekat.

## Inventaris lama wajib

Gabungkan semua teks historis dan baru yang sudah ada sebelum batch ini, termasuk halaman tanpa label, seluruh versi train/validasi/uji, semua panel, dan enam artikel diagnostik. Simpan salinan CSV privat dengan kolom `id,domain,teks,set`. Pakai ID unik lintas sumber dan nilai `train`, `validasi`, `uji`, serta `diagnostik` untuk enam artikel itu. Set lain boleh ditambahkan. Sertakan `url`, `url_akhir`, dan `hash_teks` jika tersedia. Jika metadata split dan teks tersimpan terpisah, gabungkan berdasarkan ID sebelum menjalankan skrip. Pertahankan semua versi teks yang berbeda dengan ID masing-masing.

Sumber yang ditemukan di repo:

- Snapshot publik ada di `data/`, `hasil_crawling_3000/`, `hasil_pola_promosi/`, dan `terpadu_judol/`.
- `evaluasi_domain_2026_12_01/Checkpoint_Evaluasi_AES.zip` memuat `input_PRIVATE.csv` dan `manifest_split_PRIVATE.csv`. Paket audit prospektif berada di folder yang sama. Cek reservasi `diagnostik` terhadap daftar enam artikel yang dibekukan.
- `data_penelitian_terenkripsi/` memuat checkpoint V4, data gabungan dan panel arsip tambahan. V6 membaca `partition_PRIVATE.csv`. README evaluasi mencatat bahwa manifest privat V9–V11 belum tersedia untuk audit menyeluruh.

## Asumsi

- **Cakupan historis.** Kurator menyediakan dan memeriksa inventaris lengkap, termasuk arsip privat yang dipakai dalam evaluasi. Skrip hanya bisa memvalidasi skema, partisi wajib, ID, teks, dan jumlah panel diagnostik dari berkas yang diberikan. Ia tidak bisa membuktikan kelengkapan arsip privat. Entri tanpa snapshot teks tetap diblokir berdasarkan domain. Teks wajib untuk keenam artikel diagnostik dan harus tersedia di setiap partisi train, validasi, dan uji.
- **Penyaringan.** Pakai parser dan hash V4 dari `pengembangan_v4_2026_11_30/crawl.py` serta pola topik dan halaman tantangan dari `validasi.py`. Parser memerlukan judul dan minimal 15 kata isi. Pada jalur Crossref, kandidat dipilih menggunakan kueri dan pola judul berbahasa Indonesia. Pada alur V4 yang diperiksa, tidak ditemukan tahap verifikasi bahasa pada isi setiap halaman. Klaim bahwa seluruh 4.484 halaman lolos filter bahasa Indonesia belum didukung. Teks yang lolos masih berstatus kandidat sampai anotasi manusia. [Kode penemuan V4](https://github.com/RevanAnthony/Judol/blob/47df829803e69e5ea4e75cbc8ba3faefc3063681/pengembangan_v4_2026_11_30/penemuan.py) · [Catatan audit](https://github.com/RevanAnthony/Judol/blob/47df829803e69e5ea4e75cbc8ba3faefc3063681/evaluasi_domain_2026_12_01/README.md#cakupan-bahasa-pada-pengumpulan)
- **Kemiripan.** Pakai normalisasi kata dan Jaccard eksak ≥0,80 atas himpunan rangkaian lima kata seperti `evaluasi_domain_2026_12_01/split_grouped.py`, terhadap riwayat dan artikel yang sudah lolos pada batch ini. Teks baru terdiri dari judul dan isi. Panjang dihitung dalam karakter. Domain terdaftar memakai snapshot PSL bawaan tldextract termasuk sufiks privat.
- **HTTP.** Gunakan URL publik yang sudah ditelaah, tanpa login atau pengalihan. Crawler mengikuti robots.txt, menolak kegagalan baca selain 404, memberi jeda minimal 1,5 detik, dan dapat mencoba ulang satu kali untuk gangguan sementara. Deteksi tambahan menolak penanda login atau paywall umum. Tanggal dicatat dalam UTC.
- **Kuota domain.** URL diproses sesuai urutan file. Artikel pertama yang lolos mengambil satu slot domain. Seed pelabelan buta adalah 20.

## Keluaran

Semua berkas ada di `crawl_tambahan/hasil_lokal/`, yang diabaikan Git. Skrip menolak folder keluaran yang sudah ada. Simpan manifest sebagai catatan alokasi tetap dan gunakan `label_buta.csv` untuk anotasi. Jika proses terputus, periksa isi folder sebelum menjalankan ulang. `ringkasan_batch.json` ditulis terakhir dan merekam sidik jari inventaris serta mode alokasi.

- `crawl_baru.csv` memuat artikel lolos dengan dua kolom label kosong.
- `crawl_log.csv` memuat satu status per baris masukan, termasuk alasan untuk setiap URL yang ditolak.
- `manifest_split.csv` memuat ID, domain, hash, dan peruntukan yang dibekukan. `label_buta.csv` hanya memuat ID dan teks dalam urutan acak.
- `domain_larangan.csv` memuat daftar domain historis yang dipakai pada eksekusi.

## Audit ulang snapshot pilot tanpa HTTP

Gunakan CSV snapshot lokal dengan kolom `url,teks`. Laporan privat memuat hasil per URL. Perbandingan menggunakan teks snapshot yang disimpan, sehingga pilot yang hanya menyimpan judul dan isi gabungan tidak memiliki pembanding isi saja. Proses ini tidak menetapkan label atau alokasi.

```sh
python crawl_tambahan/audit_pilot.py --riwayat /lokasi/privat/riwayat_parsial.csv \
  --kandidat /lokasi/privat/kandidat_pilot.csv \
  --laporan /lokasi/privat/audit_pilot_parsial.csv --riwayat-parsial
```

Opsi parsial hanya tersedia pada audit offline. Untuk audit akhir, gunakan inventaris yang sudah direkonsiliasi dengan semua versi yang relevan dan hilangkan opsi `--riwayat-parsial`. Dari `dataset_v11_PRIVATE.csv`, pilih tepat enam ID unik dengan teks pada `split == "stress_baru"`. Simpan keenam artikel itu sekali dengan `set=diagnostik` di inventaris. [Cakupan ekspor parsial dan sumber diagnostik V11](https://github.com/RevanAnthony/Judol/blob/11e5be8e2211376e60361abf407eb6f11b3ebe25/evaluasi_domain_2026_12_01/README.md#ekspor-riwayat-untuk-uji-lapangan)
