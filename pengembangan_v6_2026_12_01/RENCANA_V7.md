# Rencana V7 — ekspansi negatif multisumber
**Status: rencana, belum dieksekusi.** Target 1.000 snapshot nonpromosi baru yang valid dan unik terhadap 3.532 halaman V6, bukan jumlah yang sudah diperoleh.

| Konteks | Target |
|---|---:|
| Berita judi online | 150 |
| Edukasi/pencegahan | 100 |
| Hukum dan penindakan | 100 |
| Blog/informasi netral perjudian | 150 |
| Komersial sah (bonus, cashback, deposit) | 150 |
| Pemerintah/pendidikan | 100 |
| Website biasa/shared hosting | 150 |
| Jurnal ilmiah | 100 |

Ambil halaman dari domain institusional dan umum; label berdasarkan fungsi komunikasi, bukan ekstensi atau reputasi domain. Hindari dominasi jurnal (V4: 515/550 negatif baru). Prioritaskan hard negative dari keluarga templat sejenis promosi dan sumber yang berisi kedua kelas. Jangan mengakses layanan perjudian, melakukan login, melewati pembatasan akses, atau mengunduh data kredensial. Hanya sumber publik yang aman; hormati robots.txt, rate limit, checkpoint, batas per domain. Simpan URL mentah dan bukti HTML privat.
1. Catat manifest, status HTTP, waktu, hash isi, ekstraksi dan alasan eksklusi. Bedakan URL kandidat dari snapshot berhasil.
2. Deduplikasi terhadap seluruh V6 berdasarkan URL, hash isi, domain, judul, templat dan near-duplicate. Telaah isi sebelum menentukan silver label; ambigu tidak dipaksakan ke negatif.
3. Bekukan panel uji konfirmasi baru dengan kedua kelas dan minimal 100 nonpromosi jika memungkinkan, dari sumber yang bertumpang tindih; panel V6 tetap historis, bukan tuning. Kelompok terkait tidak boleh masuk train. 
4. Bandingkan SGD V6 beku, LR, SVM, class weighting, undersampling dan PU/pseudo-labeling jika layak. Pemilihan model pada validation saja.
5. Laporkan confusion matrix, F1 per kelas, macro-F1, recall per sumber, interval bootstrap grup, cakupan serta ketidakpastian anotasi. Target 0,90 tidak dijamin. Uji manusia independen bila memungkinkan.
6. Publikasikan kode dan agregat, simpan data dan audit privat. Jangan ubah laporan utama tanpa hasil aktual dan persetujuan.
