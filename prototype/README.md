# Prototipe laporan ContentGuard

Lima halaman demo di /demo memakai model, aturan inspeksi dan ambang yang disediakan PR #4. Sumber model dan data penelitian tetap berada di lokasi aslinya.

- **Asumsi alur.** Satu tab mewakili satu sesi demonstrasi. Jumlah dashboard memakai pemeriksaan yang berhasil, termasuk pengulangan atas teks yang sama. Keputusan ragu menutup satu tugas verifikasi dan tersimpan dalam riwayat sesi.
- **Asumsi privasi.** Demo memakai sessionStorage untuk ID, cuplikan maksimum 200 karakter, status, alasan dan keputusan. Pemrosesan teks berlangsung pada layanan model loopback. Mode akun dari aplikasi riset tidak dipakai dalam demo.
- **Asumsi contoh.** demo/data_contoh.csv berisi teks buatan anonim tanpa label. Salinan identik di webapp/public/demo tersedia untuk tombol muat. Contoh hanya untuk demonstrasi.
- **Asumsi laporan.** Angka evaluasi dibaca dari webapp/data/metrics.json, salinan publik terverifikasi yang sudah digunakan PR #4. Jika artefak tidak tersedia saat build, halaman menampilkan [belum tersedia]. Hasil verifikasi sesi tidak mengubah statistik evaluasi.
- **Asumsi navigasi.** Halaman riset lama tetap dapat dibuka di rute asal. Rute demo memiliki navigasi sendiri. Fitur URL tetap dinonaktifkan mengikuti implementasi asal.

[Inventaris](INVENTARIS.md) · [Panduan](PANDUAN.md) · [Alur pengguna](alur_pengguna.md) · [Screenshot](screenshot/)

## Hasil uji lokal

Build produksi Next.js, pemeriksaan TypeScript, ESLint, enam tes Python, tes isolasi RLS dan dua tes browser aplikasi asal lulus. Skrip bukti tambahan lulus pada kedua lebar layar. Skrip menjalankan contoh nyata melalui model, validasi kolom salah, ekspor CSV, keputusan ragu dan pembaruan jumlah antrean. Pemeriksaan browser tidak mendapati permintaan ke origin eksternal atau error JavaScript selama alur ini. Hasil ini menguji perangkat lunak. Evaluasi kinerja klasifikasi tetap mengacu pada artefak penelitian.

## Beranda pemeriksaan

Beranda /demo langsung menerima teks. Alamat /demo/teks mengalihkan pembaca ke beranda. Keempat status memakai ikon, nama dan warna. Pemeriksaan tunggal yang berstatus perlu verifikasi dapat dikirim secara eksplisit ke antrean. Kasus CSV tetap mengikuti alur antrean semula.

API menyimpan alasan dan rentang bukti untuk bagian teks yang dinilai. Rentang ini dapat mencakup seluruh bagian. Kontribusi baseline berupa potongan karakter TF-IDF. Sorotan frasa pemicu yang tepat memerlukan perubahan logika untuk menghasilkan frasa dan posisi yang dapat ditelusuri. Kartu saat ini menyajikan alasan sesuai hasil pemeriksaan dan cuplikan maksimum 200 karakter.
