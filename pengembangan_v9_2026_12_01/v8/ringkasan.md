# Eksperimen Judol V8 — penambahan data nonpromosi

## Ringkasan
- 50 kandidat V3 + 50 V3.1: 30 URL berulang, 1 artikel duplikat lintas URL, 1 ekstraksi dikarantina. Tersisa 68 kandidat unik (13 hard, 55 general), 24 domain registrabel.
- Dari 68 kandidat, 53 untuk penambahan training dan 15 sebagai stress panel negatif dari 7 domain terpisah. Label merupakan rekomendasi AI berdasarkan ekstraksi judul/abstrak, bukan ground truth manusia.
- Training V6: 1.246 positif (156 anchor AI dan 1.090 weak positive) serta 24 negatif (anchor AI). V8: 1.246 positif dan 77 negatif; bobot sampel negatif baru 0,5 relatif terhadap anchor sebelum normalisasi per kelas dan grup.
- Konfigurasi model tetap: TF-IDF char_wb 2–5, SGD log_loss alpha 0,001, threshold 0, seed 42. Vocabulary dilatih hanya pada train yang eligible; validation/test tidak masuk fit.
- Partisi V6 hash SHA256: 6c304af765e80051b6c9200a98944a1c6e3988a5ea86d08efaac77e3dc7badd8 (cocok dengan V6 asli). Pengecekan URL, judul, teks, hash, domain registrabel, dan cosine hashing n-gram 2–3 >=0,8 terhadap 3.532 arsip lama. Stress panel dipisahkan per domain. Ini bukan jaminan mutlak bebas seluruh near-duplicate semantik.

## Hasil aktual
| Panel | n | V6 macro-F1 | V8 macro-F1 |
|---|---:|---:|---:|
| validasi_V6 | 81 | 0.9671 | 0.8613 |
| uji_V6 | 99 | 0.8778 | 0.9127 |
| arsip_3000 | 71 | 0.8924 | 0.8924 |
| arsip_historis_tambahan | 28 | 0.8542 | 0.9338 |

Uji tetap 99 halaman: 90 promosi, 9 nonpromosi. V6 [[7,2],[2,88]]; V8 [[8,1],[2,88]] (baris aktual 0/1, kolom prediksi 0/1). Recall promosi tetap 88/90; recall nonpromosi naik 7/9 ke 8/9. Bootstrap 1000 resampel (CI 95% macro-F1): V6 0,7119–0,9734; V8 0,7894–1,0000. CI lebar dan bertumpang tindih; tidak ada bukti statistik kuat tentang peningkatan. Stress panel negatif: 14/15 benar pada V6, 15/15 pada V8; macro-F1 dua kelas tidak terdefinisi karena kelas positif tidak ada.

## Keputusan
V8 memenuhi target angka 0,90 pada panel uji yang sama, tetapi validasi turun 0,9671 menjadi 0,8613. V8 merupakan eksperimen penambahan data, bukan pengganti V6 yang dipilih berdasarkan skor uji. Panel V6 adalah arsip yang sudah pernah dievaluasi, bukan test baru yang benar-benar buta. Test hanya 9 negatif dan semua label acuan berasal dari AI; tidak ada nonarsip pada panel V6. Kedua pilot dominan artikel jurnal, sehingga source bias masih ada. Jangan gunakan hasil ini untuk klaim generalisasi independen atau efektivitas produksi.

## Target keseimbangan
Korpus gabungan sementara 3.532 + 68 = 3.600 kandidat (jika menggunakan mapping audit V6, 115 kandidat negatif dan 3.485 positif). Target pengumpulan semula 1.719 kandidat tambahan masih kurang 1.651. Training aktual V8 77 negatif/1.246 positif (5,82% negatif), sehingga diperlukan 1.169 negatif training tambahan untuk mencapai 50:50 jika seluruh 1.246 positif dipertahankan. Perhitungan kuota bukan jaminan label valid atau jumlah akhir. Jangan memindahkan 15 stress-test ke train.

## Reproduksi
Ekstrak paket privat di direktori tersendiri, install pandas numpy scipy scikit-learn threadpoolctl dan libpsl (Linux), lalu jalankan \`python eksperimen.py . ./replikasi\`. Paket menyertakan input persis untuk eksperimen pilot; bukan data live baru. Jangan publikasi isi privat (URL/teks mentah dan label test).
