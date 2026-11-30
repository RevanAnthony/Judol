# Handoff Codex — perluasan dataset dan evaluasi ML
Tanggal: 30 November 2026. Branch main. Jangan timpa baseline penelitian.

## Mulai dari berkas ini
- ../laporan_final_2026_11_30/Laporan_Penambangan_Data_Revan_Anthony.pdf: laporan final 3814 halaman.
- ../laporan_final_2026_11_30/Paket_Final_Lengkap_AES.zip: paket terenkripsi. Minta pengguna mengekstrak data/data_bersih_3814.csv dan data/audit_814.csv jika belum tersedia. Jangan menebak password atau menyimpan kredensial.
- ../terpadu_judol/analisis_1779a15145d8_hasil.zip: arsip awal 3000 halaman.
- kandidat_hard_negative_v3.csv: manifest 35 kandidat, 32 host; 6 dibaca via ekstraksi web, 6 teks indeks panjang, 23 cuplikan indeks. 0 snapshot HTML baru, 0 label final. Tidak ada URL persis sama dengan arsip 3000, belum dicek terhadap 3814. Manifest V3 dan V2 mungkin bertumpang tindih.
- Judol_Crawl_Hard_Negative_V3.ipynb: notebook pengumpulan CPU, internet aktif, maksimum 120 percobaan, satu tingkat tautan relevan, 5 per host. Parser fixture lulus, HTTP belum berhasil karena DNS. Periksa kode sebelum menjalankan, pertahankan robots.txt dan pembatasan akses, hindari mengakses atau mengikuti tautan layanan judi langsung.
- Judol_ML_Validasi_V2.py / .ipynb: pilot supervised TF-IDF word/char, LR/SVM. Periksa asumsi skema CSV dan nama kolom; bagian evaluasi eksternal belum diuji pada CSV final.
- test_pilot.csv, validasi_pilot.csv, ringkasan_pilot.json: hasil aktual pilot.
- kasus_kampus_arsip.csv dan bukti_insiden_eksternal.csv: dua kasus arsip dan empat laporan eksternal; laporan insiden bukan snapshot promosi. Jangan jadikan berita sebagai positif atau menyimpulkan keterlibatan institusi.

## Baseline dan tujuan
Laporan: 3814 halaman (3000+814); aturan promosi-2 terhadap 805 acuan AI: macro-F1 0.8855, TP403 TN311 FP32 FN59. Pembanding sumber 0.9936 menunjukkan source bias; bukan model produksi. Pilot supervised terpisah memakai pseudo-label aturan dari arsip 3000, grouped holdout 484: macro-F1 0.7648, F1 positif 0.9189, F1 negatif 0.6108, accuracy 0.8657. Kedua skor bukan perbandingan langsung. K-Means, Jaccard, Apriori tetap sebagai cabang eksploratif terpisah. Target macro-F1 >=0.90 jika memungkinkan pada acuan yang benar dan test independen, bukan jaminan.

## Langkah kerja
1. Inventarisasi berkas dan hash, cek skema dataset dan metadata pemilihan lima contoh awal serta empat kurang konteks. Bekukan baseline 3814 dan audit 805; simpan hasil pengembangan dalam folder berversi baru.
2. Perluas kandidat negatif dari edukasi, jurnal, berita lintas penerbit, blog dan promosi nonjudi dengan kosakata mirip. Target usulan 500–1000 snapshot negatif terverifikasi, bukan kuota yang harus dipenuhi dengan duplikat. Gunakan sumber publik yang boleh diakses, rate limit, robots.txt, tanpa login/bypass. Catat status gagal, URL akhir, waktu UTC, hash teks/versi, sumber. Jangan memasukkan snippet/parafrasa atau URL gagal sebagai data HTML. Jangan memperbanyak akses ke situs perjudian; contoh positif institusi gunakan snapshot arsip yang telah tersedia atau bukti publik terdokumentasi. Jaga keseimbangan jenis sumber antarkelas.
3. Verifikasi label berdasarkan fungsi isi: promosi, nonpromosi, kurang konteks. Jangan menebak dari domain/sumber. Bedakan label aturan, anotasi AI dan label manusia; untuk evaluasi kuat gunakan penilaian manusia independen, blind terhadap prediksi, adjudikasi jika memungkinkan. Jangan mengklaim ground truth manusia jika belum ada.
4. Deduplikasi URL akhir terhadap seluruh korpus 3814, simpan teks identik untuk analisis deskriptif jika diperlukan, tetapi kelompokkan domain terdaftar, hash, near-duplicate dan templat sebelum split. Pisahkan gelombang dan kelompok. Gunakan train/validation untuk hard-negative mining, tuning, class weights/threshold, word/char TF-IDF dan LR/LinearSVC; pertimbangkan fitur konteks isi. Jangan memakai URL/host/sumber sebagai fitur prediksi eksplisit; audit sisa identitas/boilerplate. Fit preprocessing hanya pada train. Jangan memilih model atau threshold dari skor test.
5. Uji sekali pada holdout yang sudah dibekukan, laporkan macro-F1, F1 per kelas, precision, recall, confusion matrix, ukuran sampel, distribusi kelas per sumber, uji situs baru dan near-duplicate, dan diagnostik baseline sumber. Bila audit 805 dipakai pengembangan, jangan klaim sebagai test independen. Siapkan batch baru sebagai test akhir jika memungkinkan. Jika target 0.90 gagal, laporkan hasil aktual dan error analysis; jangan ubah label atau keluarkan kasus sulit demi skor.
6. Hasil: notebook Kaggle CPU siap Run All, checkpoint/manifest dan log aktual, tabel metrik, ringkasan perubahan, dashboard/laporan bila ada hasil baru. Jangan mengubah angka laporan sebelum benar-benar menjalankan analisis. Commit kode dan agregat yang aman; data mentah, URL promosi aktif, dan file PRIVATE tetap lokal/privat, tidak di-push. Catat blocker, versi dependensi, seed, konfigurasi dan status eksekusi.

## Kriteria selesai
Bukti snapshot baru dan label tervalidasi tersedia; tidak ada overlap kelompok train/test; hasil aktual dan batasan tercatat; model lama tetap dapat direproduksi. Target skor tidak mengalahkan integritas evaluasi.
