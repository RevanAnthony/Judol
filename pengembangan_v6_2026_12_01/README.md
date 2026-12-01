# V6 — Supervised learning pada korpus rekonstruksi

**Status 1 Desember 2026:** hasil eksperimen CPU aktual dari korpus rekonstruksi 3.532 halaman. Ini bukan reproduksi V4 (4.484 halaman). V4 dan laporan utamanya tidak diubah. Tidak ada crawling baru dalam V6.

## Data dan partisi
3.000 halaman arsip dasar + 532 URL historis tambahan; 1.468 URL tumpang tindih dengan arsip dasar dikeluarkan. 2.364 kelompok. Sebanyak 676 halaman dari kelompok audit lama dicadangkan, sehingga 2.856 halaman memenuhi syarat eksperimen (1.752 train, 552 validation, 552 test). Irisan ID, domain terdaftar, grup, hash teks antarpartisi nol menurut pemeriksaan kode. Partisi SHA-256: `6c304af765e80051b6c9200a98944a1c6e3988a5ea86d08efaac77e3dc7badd8`.

382 sampel ditelaah AI tanpa prediksi model: 319 promosi, 41 nonpromosi, 22 kurang konteks. Acuan adalah silver label, bukan ground truth manusia. Panel terarah bukan sampel acak representatif.
| Partisi | Promosi | Nonpromosi | Kurang konteks |
|---|---:|---:|---:|
| Train | 156 | 24 | 10 |
| Validation | 72 | 9 | 3 |
| Test | 90 | 9 | 9 |

## Hasil pada 99 halaman uji yang sama
| Metode | TN | FP | FN | TP | Macro-F1 |
|---|---:|---:|---:|---:|---:|
| Mayoritas | 0 | 9 | 0 | 90 | 0,4762 |
| Aturan lama | 5 | 4 | 35 | 55 | 0,4712 |
| Logistic Regression weak | 3 | 6 | 7 | 83 | 0,6216 |
| Elkan–Noto PU | 4 | 5 | 8 | 82 | 0,6538 |
| SGD terpilih | 7 | 2 | 2 | 88 | **0,8778** |

SGD log_loss, alpha=0,001, TF-IDF char_wb 2–5, threshold=0. Dipilih pada validation (macro-F1 0,9671) dari 54 konfigurasi latih × 5 threshold. Pelatihan memakai 180 anchor AI dan 1.090 weak positive (bobot awal 0,20), pembobotan kelas dan ukuran grup. 472 unlabeled dan 10 ambigu tidak dipaksakan menjadi target. 37,83 detik eksekusi CPU. Accuracy 95,96%; F1 promosi 0,9778, F1 nonpromosi 0,7778. Bootstrap 1.000 resampel grup, CI 95% macro-F1 0,7119–0,9734. Pseudo-label OOF dua pandangan tidak memperoleh kandidat pada ambang 0,90/0,10; tidak digunakan. Target 0,80 tercapai sebagai estimasi titik, bukan jaminan; 0,90 belum. Hanya 9 negatif dalam test dan salah satu negatif pada subset urlscan gagal dikenali. Tidak dapat dibandingkan langsung dengan V4.
- [Metrik per panel dan sumber](hasil/metrik.csv)
- [Grid validasi](hasil/validation_grid.csv)

## Undersampling diagnostik
Rasio promosi:nonpromosi 1:1, 2:1, 4:1, 6,5:1 pada train berlabel AI saja, tanpa weak positive atau bobot kelas. Rasio 2:1 (48:24) dipilih pada validasi, macro-F1 0,8436. Pada panel uji V6 yang digunakan kembali, macro-F1 0,8167 dibandingkan kontrol tanpa undersampling 0,6452 dan V6 beku 0,8778. Tidak mengungguli V6; bukan validasi independen baru. Jangan memilih ulang model berdasarkan test.
- [Validasi](undersampling/validasi.csv)
- [Metrik](undersampling/metrik.csv)

## Reproduksi dan privasi
Paket lokal `Judol_V6_Eksperimen_PRIVATE.zip` berisi partisi, label AI, kode dan hasil. CSV per halaman, URL, prediksi, audit dan anotasi tidak dipublikasikan. Ekstrak secara privat. Jalankan `python train.py .` dari folder paket; undersampling memakai `python undersampling.py /path/ke/paket_v6 /path/ke/hasil_undersampling`. Data sumber perlu tersedia. Tabel publik berasal dari hasil aktual, bukan training ulang saat commit. Lingkungan Python 3.13.5, sklearn 1.8.0, pandas 2.2.3, numpy 2.3.5, scipy 1.17.0. 
## Kelanjutan
[Lihat rencana crawling negatif multisumber](RENCANA_V7.md). Bekukan V6, pertahankan hasil lama. Tidak ada klaim hasil crawling V7 atau peningkatan skor baru.
