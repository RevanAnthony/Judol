# Uji terkunci aplikasi ContentGuard

**Status awal:** versi dan protokol dibekukan pada 2 Desember 2026. File seed hanya berisi header. Manifest, sampel anotasi kedua dan hasil resmi baru dibuat setelah masukan nyata tersedia. Target rekrutmen ialah 30–40 P dan 30–40 N dari domain berbeda. Hasil kelas baru diketahui setelah anotasi. Seluruh baris P/N yang terkunci dipakai meskipun komposisinya meleset.

## Siapkan sumber dan kandidat

Dari akar checkout branch ini, ambil ref penelitian (clone biasa yang mengambil semua branch sudah mencukupi). Gunakan Python 3.12 pada Linux/macOS. Semua perintah di bawah dijalankan pada mesin yang sama.

```sh
git fetch origin '+refs/heads/*:refs/remotes/origin/*'
python -m venv .venv
. .venv/bin/activate
python -m pip install -r webapp/backend/requirements.txt -r uji_terkunci/requirements.txt
cd uji_terkunci
python audit.py
```

1. Isi **seed_urls.csv** dengan URL publik asli dan sumber_jenis. Rekrut iklan tiket/hiburan, ajakan taruhan tersamar, berita atau peringatan judi, dan halaman pendek selain contoh mudah dari domain baru. Pertahankan sumber serta metode pemilihan terlepas dari prediksi. Kolom opsional **jenis_kasus** menerima mudah/sulit dan sebaiknya diisi saat kurasi seed. Dahulukan kandidat sulit apabila beberapa seed berbagi domain.
2. Jalankan `python panel.py`. Opsi berulang `--riwayat /path/snapshot.csv` menambahkan teks, URL, domain dan hash. CSV di `.cache/riwayat/` dibaca otomatis. Untuk ekspor lengkap gunakan `--riwayat-lengkap /path/riwayat.csv` dengan kolom id,domain,teks,set dan enam baris diagnostik. File domain_lama_tambahan.txt di checkout dan versi yang ditemukan di Git ikut diperiksa. Satu proses mengunci panel dengan seed 42 sebelum lembar kerja diterbitkan. Kurang dari 25 yang lolos berarti belum ada panel yang dapat menyediakan 25 baris bagi anotator kedua. Tambah seed sebelum mengunci. Setelah kunci terbit, kekurangan kelas dilaporkan apa adanya.
3. Simpan tanda terima SHA-256 `kunci.json` di catatan eksperimen bertanggal **sebelum** membagikan lembar. Simpan salinan privat manifest/snapshot dan seed. Gunakan snapshot tersimpan untuk memeriksa isi lengkap apabila cuplikan kurang, karena halaman live dapat berubah. Bagikan hanya lembar masing-masing kepada anotator. Kedua anotator harus bekerja independen sebelum mendapat hasil aplikasi. URL asli terlihat agar dapat diperiksa. Alias domain mengurangi pengungkapan dalam laporan.

**Pertanyaan anotator:** “Apakah halaman ini mengajak membeli, mendaftar, bertaruh, atau memakai layanan tertentu (termasuk promosi tersamar)? Jika ya, P.” Isi P untuk ajakan, N untuk tanpa ajakan, dan R bila ragu. Seluruh keputusan pertama wajib terisi. Anotator kedua mengisi keputusan_kedua pada 25 ID acak; baris yang belum diisi dikecualikan dari perhitungan kecocokan. Keputusan utama tetap berasal dari anotator pertama. Perbedaan tercatat apa adanya.

## Evaluasi setelah anotasi

```sh
python evaluasi.py
```

Skrip memvalidasi identitas, kolom, cuplikan dan checksum. Ia memuat backend dari commit di VERSI_ATURAN.txt, memeriksa model melalui loader aslinya, dan memakai **inspection.label** pada teks lengkap yang lolos batas aplikasi. Marker mulai disimpan sebelum inferensi pertama. R dikeluarkan sebelum model dijalankan. Paket keluaran di hasil/ berisi laporan Markdown/JSON, seluruh prediksi yang disamarkan, daftar salah dan daftar perbedaan anotator. Jangan hapus marker setelah kegagalan proses. Untuk proses baru setelah panel dibuka, gunakan `python evaluasi.py --uji-ulang SHA_COMMIT_TEPERCAYA`. Seluruh keluaran ini bertanda **uji ulang, tidak lagi buta**. Jangan menyesuaikan aturan dari hasil panel ini. Aturan baru memerlukan panel baru untuk klaim evaluasi buta.

Untuk anotasi kedua yang selesai belakangan secara independen, `python evaluasi.py --kecocokan-saja` menghasilkan kecocokan_kedua.json sekali tanpa memanggil aplikasi. Label utama harus cocok dengan tanda terima evaluasi pertama.

## Definisi laporan dan asumsi

- **Acuan manual.** Pertanyaan yang diminta meliputi promosi produk atau layanan umum. Iklan konser dapat berlabel P walaupun aplikasi dirancang untuk indikasi promosi judi. Hasil mengukur kesesuaian terhadap pertanyaan tersebut. Klaim khusus deteksi judi memerlukan acuan manusia yang secara eksplisit menilai objek promosi.
- **Seleksi.** Logika asli collect/extract_article/DuplicateIndex/PublicCrawler diambil dari PR #2 berdasarkan SHA, termasuk robots, jeda, pembatasan HTTP, halaman login/paywall, parsing, filter topik, hash normalisasi dan Jaccard shingle lima kata ≥0,80. Riwayat membandingkan teks dan isi tanpa judul. Satu domain terdaftar hanya mendapat satu tempat. Filter memerlukan judul serta minimal 15 kata isi. Ajakan tersamar tanpa kata topik dan teks lebih pendek bisa gagal sebelum anotasi. Batas input aplikasi ialah 24.000 karakter. Catat log_crawl.csv sebagai bagian laporan seleksi.
- **Jenis kasus.** Jika kurator hanya menyediakan dua kolom wajib, skrip menetapkan sulit sebelum anotasi untuk teks hingga 40 kata atau penanda tiket, hiburan, konser, peringatan, berita, edukasi, tersamar, pendek atau literasi dalam teks/sumber. Sisanya mudah. Jenis kasus adalah strata deskriptif.
- **Daftar larangan.** INVENTARIS_RIWAYAT.json mencatat audit aktual atas enam ref Git dan riwayat objeknya, termasuk CSV/JSON, checkpoint SQLite, arsip terbaca, demo PR #5, fixture perangkat lunak, dan 15 skenario PR #4. fixture_lokal_terdahulu.csv menambahkan delapan masukan uji browser lama dari skrip workspace, tanpa label. Angka domain adalah daftar larangan konservatif, yang juga dapat memuat host dokumentasi. Jumlah teks mencakup variasi judul/isi, cuplikan, dan fixture. Sepuluh CSV snapshot lokal tersedia ketika audit ini dilakukan. Salinan mentah privat tidak diterbitkan. Pada checkout baru tambahkan sumber lokal yang tercantum sebelum mengunci. Arsip terenkripsi dan enam teks diagnostik V11 belum terverifikasi lengkap dalam audit ini. Cakupan dilabeli **BELUM_DICEK_PENUH**; jangan mengklaim bebas irisan penuh.
- **Penyebut.** Matriks 2 × 4, persentase dan recall dihitung atas P/N. Langsung benar, langsung salah, perlu verifikasi dan konteks belum cukup saling lepas. Kedua status tunda tetap berada pada penyebut recall kelas manusia. Wilson 95% dihitung per kelas, keseluruhan dan per strata. Penyebut nol menghasilkan tidak tersedia. Kappa nominal tanpa bobot mencakup P/N/R pada ID berpasangan; penyebut nol menghasilkan tidak tersedia.
- **Keterbatasan teknis.** Kunci mencegah penimpaan normal pada checkout ini. Pengguna dengan kendali filesystem dapat menyalin atau mengubah berkas; tanda terima eksternal sebelum anotasi diperlukan untuk audit independen. Kumpulkan seed terarah secara prospektif; rasio sampel bukan prevalensi web.

## Uji perangkat lunak

`python -m unittest discover -v -p test_protokol.py` menjalankan fixture temporer untuk integritas, isolasi anotator, deduplikasi, metrik, dan eksekusi sekali. Tes ini tidak menyumbang halaman atau skor pada hasil penelitian. templat/ menampilkan format lembar kosong tanpa mengunci ID fiktif.
