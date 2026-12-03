# Radar domain

Aplikasi lokal untuk memprioritaskan domain dan mencatat keputusan penilai. Mulai dari [panduan lima langkah](docs/PANDUAN.md). [Inventaris](docs/INVENTARIS.md) memuat sumber data dan distribusi jumlah halaman. [Alur pengguna](docs/alur_pengguna.md) dapat dipakai untuk diagram laporan.

## Asumsi

- Aplikasi dijalankan pada komputer penilai dari checkout repo lengkap. Server mengimpor `classify` dan `Sample` langsung dari `webapp/backend/main.py` pada dasar `prototype-contentguard-v1`. Font Titillium Web dan metrik panel juga dibaca dari repo. Sesudah dependensi terpasang, pemrosesan berlangsung lokal.
- Satu baris CSV mewakili satu halaman. Kunci domain adalah nama host yang dinormalisasi ke huruf kecil. Subdomain yang berbeda tetap terpisah. Alias Domain 01 dan seterusnya mengikuti urutan alfabet host dalam file saat ini. Nomor halaman mengacu pada urutan masukan di dalam domain tersebut.
- Jika status sudah terisi, Radar memakai status masukan. Tanpa status, teks diproses oleh pemeriksa lama. Skor adalah skor keputusan pada bukti yang diperiksa. Alasan yang didukung berasal dari kode asli `inspection.basis`. Nilai yang tidak tersedia ditandai di panel detail.
- Aturan prioritas berada di `src/config.ts`. Jika tingkat sama, urutan mengikuti jumlah halaman promosi, jumlah yang menunggu pemeriksaan, lalu nama tampilan. Prioritas dan keputusan manusia tidak mengubah hasil pemeriksa.
- Contoh 11 halaman pada lima host fiktif mensimulasikan komposisi beberapa halaman per domain. Contoh tidak berisi situs tujuan aktif. Hasil penelitian di halaman Tentang berasal dari panel baseline publik yang berbeda.
- Keputusan, alias yang diturunkan dari nama host, dan cuplikan tersimpan dalam sesi tab. Impor berhasil mengganti isi sesi. Impor gagal mempertahankan sesi sebelumnya. File CSV ekspor disimpan oleh pengguna. Ekspor halaman menggunakan nomor lokal per domain dan menandai `tidak_buta=ya`. Ringkasan menampilkan perbedaan kategori secara literal, termasuk Ragu dan keputusan pada status tunda.
- Tanggal opsional berformat YYYY-MM-DD. Riwayat mengurutkan halaman bertanggal secara kronologis tanpa menaksir tren. Menampilkan nama asli memerlukan flag khusus pada server. Anonimisasi tampilan domain tidak menyamarkan nama orang atau merek dalam isi tulisan.
