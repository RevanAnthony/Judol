# Hasil aktual eksplorasi Judol
Sumber: analisis_1779a15145d8_hasil.zip (3000 halaman). Notebook dieksekusi penuh pada CPU lokal dengan scikit-learn 1.8.0; Kaggle belum diuji langsung.

Model utama eksploratif: K-Means k=24, silhouette 0,252, coverage 100%. Pilihan berdasarkan grid awal, bukan optimum global. ARI deduplikasi 0,720 dan seed berbeda 0,740. Jaccard sebelumnya: 1090/1109 pasangan masuk cluster yang sama; bukan validasi independen karena berbasis data yang sama. Apriori: 27 aturan pada subset indikasi promosi (2497 halaman), dengan support >=5%, confidence >=60%, lift >1.

Unduh dashboard.html dan buka di browser dengan internet (Plotly CDN). Notebook menghasilkan dashboard mandiri yang dapat dibuka offline. File keluaran PRIVATE mengandung metadata/salinan konten dan perlu disimpan privat; tidak ditambahkan ke repository publik. Label aturan bukan ground truth. Tidak ada klaim akurasi klasifikasi, kausalitas, atau prevalensi internet.

## Blueprint solusi (usulan, belum diterapkan)
Pengumpulan snapshot publik -> ETL dan penyeragaman teks -> pengelompokan konten dan analisis asosiasi -> dashboard kelompok dan pasangan mirip -> prioritas peninjauan -> verifikasi manusia -> pelaporan ke pihak berwenang. Jangan memblokir otomatis atas dasar cluster. Evaluasi dampak usulan dengan waktu penelaahan, jumlah kasus terverifikasi dan tingkat kesalahan terhadap acuan independen.
