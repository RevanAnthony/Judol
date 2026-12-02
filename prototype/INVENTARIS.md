# Inventaris sebelum perubahan

Dasar pemeriksaan adalah PR #4, commit c374e199d5d9ae4ca7ef2978ca02a69acaabd925. Sumber inventaris meliputi webapp/app, webapp/components, webapp/lib, webapp/backend, webapp/data dan webapp/README.md.

| Rute asal | Fitur yang tersedia |
|---|---|
| / | Tujuan aplikasi dan pintasan analisis |
| /scanner | Judul dan teks, unggah CSV, penjelasan model, ekspor hasil. Tab URL menjelaskan pengambilan dinonaktifkan. Hasil tunggal dapat disimpan ke antrean lokal. |
| /verifikasi | Prioritas, status manual, catatan, bukti dan riwayat. Opsi akun analis memerlukan Supabase. |
| /dashboard | Ringkasan panel penelitian dan penggunaan lokal |
| /evaluasi | Perbandingan fold, panel historis dan domain baru, kesalahan serta interval |
| /data | Cari, filter, urutkan, paginasi dan ekspor metadata publik |
| /pola | Proyeksi SVD, klaster, Jaccard dan aturan Apriori |
| /domain | Studi kasus situs dan merek pada snapshot publik |
| /strategi | Matriks tindakan, checklist dan simulasi |
| /penelitian | Alur penelitian, ETL, model dan batas interpretasi |
| /sumber | Referensi, galeri gambar dan CSV turunan |

Alur asal dimulai dari scanner, dilanjutkan dengan inferensi FastAPI melalui proxy Next.js. Komponen Scanner menampilkan hasil pemeriksaan tambahan dan baseline secara terpisah. Pengguna dapat menyimpan hasil tunggal dan memberikan keputusan manual di Pusat verifikasi. Runtime lokal memakai Node 24, Python 3.12, npm ci, MODEL_API_URL dan MODEL_API_KEY yang sama pada kedua layanan. Panduan asal ada di webapp/README.md.
