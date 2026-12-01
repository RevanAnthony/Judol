# Pemulihan label dan penambahan nonpromosi

**Nonpromosi untuk fit naik dari 81 menjadi 104 (+28,4%).** Sebanyak 13 berasal dari pemulihan label arsip train dan 10 dari crawling dengan telaah konteks. Eksperimen V10 memperbaiki cakupan data, sementara V9 tetap model yang lebih baik pada validasi silver dan panel uji historis.

![Pemakaian data dan tambahan nonpromosi](pemakaian_data.png)

## Apa arti data di luar fit dan evaluasi

Pada V9, 482 halaman train berada di luar fit berlabel. Sebanyak 472 sebenarnya dipakai untuk membangun kosakata TF-IDF dan 10 berlabel kurang konteks. Setelah pemulihan V10 terpilih, train berisi 1.350 baris untuk fit berlabel, 459 khusus kosakata, dan 10 kurang konteks. Korpus total naik dari 2.913 menjadi 2.923 halaman.

| Partisi V10 | Total | Panel silver | Diagnostik weak AI | Acuan belum memadai |
|---|---:|---:|---:|---:|
| Validasi | 552 | 81 | 327 | 144 |
| Uji | 552 | 99 | 336 | 117 |

Diagnostik memakai audit AI arsip dengan keyakinan tinggi dan panjang teks minimal. Sebanyak 327 halaman tambahan di validasi mencakup 3 nonpromosi, sedangkan 336 di uji hanya mencakup 1 nonpromosi. Panel ini membantu memeriksa cakupan serta pola model, dengan terlalu sedikit negatif untuk menyimpulkan performa kelas nonpromosi. Panel silver asli tetap menjadi pembanding. Label diagnostik hanya dipakai sesudah model dipilih.

## Empat cara yang dicoba

1. **Pulihkan label arsip lewat ID dan versi snapshot.** Di antara baris train yang belum punya label terpakai, audit lama memberikan 13 nonpromosi dan 175 promosi dengan tingkat keyakinan tinggi setelah penyaringan. Halaman default hosting disisihkan. Label digunakan dengan bobot awal 0,35.
2. **Crawl terbatas dan telaah konteks.** Dari 21 URL, crawler mengekstrak 13 snapshot. Saringan mengecualikan dua judul mirip dan satu URL yang telah masuk V9. Tersisa 10 dari 5 domain, yakni 7 general negative dan 3 hard negative. Bobot awal label tambahan ini 0,50. Deduplikasi, pemeriksaan domain dan panel stress tetap diterapkan.
3. **Uji pemulihan satu kelas dan dua kelas.** Menambahkan seluruh promosi hasil pemulihan menaikkan cakupan fit, sekaligus memperlebar ketimpangan dan menurunkan hasil validasi.
4. **Uji undersampling di train.** Varian ketiga mengurangi separuh weak positive secara deterministik dan mempertahankan acuan silver. Validasi dan uji memakai partisi aslinya.

## Hasil dan keputusan

| Percobaan | Promosi di fit | Nonpromosi di fit | Macro-F1 validasi silver |
|---|---:|---:|---:|
| V9 beku | 1.246 | 81 | **0,9106** |
| V10 · perluas nonpromosi | 1.246 | 104 | 0,8750 |
| V10 · pulihkan dua kelas | 1.421 | 104 | 0,8613 |
| V10 · pulihkan dan undersampling | 789 | 104 | 0,8750 |

Varian perluasan nonpromosi terpilih di antara V10. Skor validasi seri dengan varian undersampling pada kriteria pemilihan, sehingga urutan percobaan memprioritaskan varian yang memakai label lebih banyak. Pada uji historis, V10 mencapai Macro-F1 **0,8888** dan accuracy **95,96%**. Matriksnya TN 8, FP 1, FN 3, TP 87. V9 mencapai Macro-F1 **0,9201** dan accuracy **96,97%**. V9 tetap model utama. Dataset dan hasil V10 tersedia untuk membahas manfaat serta batas pemulihan label tanpa menyamakan weak label dengan label manusia. [Metrik agregat](metrik_agregat.json)

## Reproduksi

Dari direktori `pengembangan_v9`, jalankan dengan artefak V9 beku, paket privat V6/V8, dan CSV audit crawl privat. CSV memuat `url,judul,isi,sumber,izin,kategori,alasan`. Skrip melakukan tiga fit SGD karakter dan memakai ulang model V9. Korpus, model, dan prediksi per halaman tersimpan di `hasil/pemulihan/`.

```bash
python pemulihan_v10.py --audit-crawl hasil/pemulihan/audit_tambahan_PRIVATE.csv
```
