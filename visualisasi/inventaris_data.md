# Inventaris data visualisasi

Paket ini memakai PR #2 pada commit dasar `2c954726`. Sumber V9–V11 dipatok ke commit `ee336973` pada cabang handoff. Tabel sumber, cakupan, dan kolom dicatat untuk reproduksi. Dataset, model, dan angka laporan yang sudah ada tetap tersedia pada lokasi asalnya.

| Sumber | Cakupan dan kolom yang digunakan |
| --- | --- |
| `crawl_tambahan/anotasi/anotasi_cepat.csv` dan `status_domain_awal.csv` | Kandidat ronde pertama. `id`, `url`, `domain`, `cuplikan_teks`, `keputusan_manual`, `peruntukan`, `status` domain pada ledger audit. |
| `crawl_tambahan/ronde2/metadata_ronde2.csv` dan `peruntukan_terkunci_ronde2.csv` | Kandidat ronde kedua. `id`, `domain`, `sumber_jenis`, `metode_ambil`, `hard_negative`, `jalur`, `peruntukan`. Galeri memakai 108 kandidat jalur nonpromosi sebelum anotasi, termasuk kandidat yang belum ditinjau. |
| `crawl_tambahan/ronde2/evaluasi_uji/data_final_gabungan.csv` | 181 halaman manual pada dua ronde. `id`, `url`, `domain`, `label`, `peruntukan`, `sumber_label`. Panel gabungan adalah 70 baris uji pada ledger ini. |
| `crawl_tambahan/ronde2/evaluasi_uji/metrik_ronde2.json` dan `uji_salah_ronde2.csv` | Matriks, interval, dan metrik panel. CSV hanya menyimpan 5 kesalahan, dengan `id`, `domain`, `label`, `prediksi`, dan `probabilitas_promosi`. Probabilitas lengkap panel **butuh data tambahan**. Gambar 15 memakai matriks yang dilaporkan, dengan verifikasi jumlah acuan dan kesalahan yang tersimpan. Prediksi benar per halaman belum tersedia untuk verifikasi independen. |
| `terpadu_judol/analisis_1779a15145d8/audit_deteksi.csv` dan `preprocessing.csv` | Acuan promosi audit publik berbantuan AI. Gabung `id,versi`, gunakan `label_referensi,url_akhir`. Penghitungan 08–09 mengikuti 149 halaman/143 domain populasi OOF yang tercatat di `baseline_publik/oof/metrik_oof.json`. |
| `pengembangan_v9/uji_kecukupan_v11/metrik_agregat.json` (handoff) | `crawl`, `tambahan`, `fit_v11`, `varian_cv.kontrol_V9.fold`, `held_f1`, `train_anchor_f1` dan rerata empat fold. |
| `pengembangan_v9/pemulihan_v10/metrik_agregat.json` (handoff) | Jumlah kelas fit V9/V10 dari `train_v9`, `terpilih_v10`, `varian.kelas_fit`. |
| `crawl_tambahan/TARGET_40_PERSEN.md` | 182 percobaan dan 104 kandidat baru, 170 kandidat gabungan. Data cocok dengan konteks. |
| `crawl_tambahan/baseline_publik/baseline_publik.joblib.b64` | SHA-256 diverifikasi terhadap `baseline_publik/metrik.json`. Kosakata dan koefisien karakter digunakan untuk gambar 11. Transformasi TF-IDF yang telah dibekukan digunakan untuk PCA. |
| Snapshot ronde 1 dan 2 dari workspace | `id`, `url`, `domain`, `teks`. Digabung secara satu-ke-satu dengan 181 label manual. Panjang diukur sebagai jumlah karakter. Paket GitHub hanya menyimpan data visual yang diturunkan dan dianonimkan. |

Nomor domain anonim dibuat dari urutan domain terdaftar unik. Dua tabel pendamping (gambar 08 dan 13) menerbitkan nama situs yang ditampilkan. Tabel 08 memakai merek pada kolom `merek` dari `review_halaman.csv` yang digabung dengan `id,versi`, serta satu sebutan yang dapat diverifikasi pada judul arsip. Tabel 13 memeriksa contoh merek terhadap teks snapshot halaman salah klasifikasi. Peta lengkap tersedia secara lokal di `_private/peta_domain.csv` dan diabaikan Git. Pada urutan jumlah halaman yang seri di gambar 08, domain dipilih menurut urutan leksikografis sebelum dianonimkan.
