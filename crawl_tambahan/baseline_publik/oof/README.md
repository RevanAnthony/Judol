# Triase out-of-fold per domain

`StratifiedGroupKFold` memakai lima fold, seed 42, dan domain terdaftar sebagai grup. Korpus validasi silang memuat 111 nonpromosi berlabel manual (26 audit latih dan 85 latih) serta 38 promosi dari audit publik berbantuan AI. Total 149 halaman dari 143 domain. Setiap halaman mendapat satu prediksi dari fold yang menahan seluruh domainnya. TF-IDF dan classifier di-fit ulang hanya pada fold latih. Pemeriksaan hash normalisasi dan Jaccard lima kata ≥0,80 diterapkan lintas sisi setiap fold. Ambang skor keputusan +0,25 dipertahankan dari baseline.

## Metrik pada fold yang ditahan

| Kelas / metrik | Hasil | IK 95% |
| --- | ---: | ---: |
| Recall nonpromosi | 111/111 = 100,00% | 96,65%–100,00% |
| Precision nonpromosi | 111/112 = 99,11% | 95,12%–99,84% |
| Recall promosi | 37/38 = 97,37% | 86,51%–99,53% |
| Precision promosi | 37/37 = 100,00% | 90,59%–100,00% |
| Macro-F1 | 0,9911 | 0,9683–1,0000 |

Precision dan recall memakai interval Wilson per halaman sebagai ringkasan binomial. Macro-F1 memakai bootstrap blok domain dengan 5.000 pengulangan atas prediksi out-of-fold yang tetap. Estimasi ini deskriptif untuk campuran sumber ini. Kedua kelas berasal dari sumber dan proses pelabelan berbeda, sehingga model dapat mempelajari ciri sumber. Audit promosi memakai acuan berbantuan AI dan probabilitas belum diuji kalibrasinya. [Metrik, matriks, dan cakupan fold](metrik_oof.json)

Hasil ini terpisah dari panel `uji_baru` 21 artikel. Panel tersebut tidak disertakan dalam fit, pembagian fold, atau prediksi di pekerjaan ini. [Hasil uji baru yang sudah tercatat](../README.md)

## Periksa ulang

[Unduh antrean 15 halaman](periksa_ulang.csv). Urutan memakai probabilitas promosi out-of-fold dari 111 kandidat sisi latih. Kolom `keputusan_ulang` kosong. Skor menentukan prioritas telaah dan label mengikuti keputusan manual.

Untuk reproduksi, gunakan Python 3.11+, dependensi crawler dan scikit-learn 1.8.0. Jalankan `jalankan_oof.py --snapshot /lokasi/snapshot.csv --output /lokasi/folder-baru`. Skrip menolak folder keluaran yang sudah ada.
