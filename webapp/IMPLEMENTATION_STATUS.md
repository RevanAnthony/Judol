# Status implementasi ContentGuard

| Bagian | Status dan bukti |
|---|---|
| Dashboard, penjelajah metadata dan 20 gambar | Implementasi menggunakan snapshot terverifikasi PR #2 dan PR #3. Gambar 19 adalah pengganti karena probabilitas 70 halaman tidak tersedia lengkap. |
| Pemindai teks dan CSV | Inferensi Python nyata. Checksum, kedua kelas, ambang beku, pemotongan, penolakan input dan kesetaraan skor dengan jalur referensi diuji. |
| Analisis pola dan konteks domain | Data publik untuk SVD, K-Means, komparasi DBSCAN/HDBSCAN, Jaccard dan 27 aturan Apriori. Tabel studi kasus menyertakan nama situs, merek dan jumlah halaman. |
| Verifikasi | Prototipe browser lokal dengan persetujuan simpan, status manual, bukti, prioritas dan riwayat. Mode akun menyediakan API, login, RLS dan pencatatan perubahan atomik. Migrasi dan isolasi antaridentitas diuji di PostgreSQL WASM. Integrasi dengan tenant Supabase pengguna memerlukan konfigurasi. |
| Strategi dan dokumentasi | Matriks tanggung jawab, checklist dan simulasi adalah usulan operasional penelitian. |
| Pengambilan URL | Dinonaktifkan. Gunakan teks atau CSV. |
| CI dan hosting | Workflow pengujian disediakan. Status aktual CI dan preview tercatat pada PR. Frontend dan backend memerlukan dua root Vercel dan konfigurasi rahasia bersama sebelum penggunaan publik. |

Uji paritas tambahan membandingkan lima snapshot yang memiliki probabilitas arsip pada uji_salah_ronde2.csv. Lima dari lima prediksi kelas cocok dan selisih absolut setiap skor kurang dari 0,000001. Snapshot teks tetap berada di workspace lokal. Pemeriksaan ini menguji reproduksi inferensi pada rekaman yang sudah dievaluasi.
