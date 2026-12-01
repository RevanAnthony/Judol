# Anotasi kandidat nonpromosi

Buka `anotasi_cepat.csv` dan edit hanya `keputusan_manual` serta `catatan`. Pertanyaan panduan: **Ada ajakan beli, tautan afiliasi, nada iklan, atau konten bersponsor? Jika ya, P.** Pilih **N** bila bukti mendukung nonpromosi dan **R** bila cuplikan kurang konteks. Mulai dari 21 baris `uji_baru` di atas. Isi semua baris uji yang masih aktif. Simpan CSV sebagai UTF-8.

`peruntukan_terkunci.csv` merekam 170 domain dengan seed 42. Alokasi awal tetap 25 uji, 35 audit latih dan 110 latih. Kandidat yang beririsan dicatat di `dibuang.csv`. Barisnya dikeluarkan dari lembar aktif dan alokasi aslinya tetap tercatat.

| Peruntukan | Alokasi beku | IRISAN | BELUM_DICEK_PENUH | BEBAS_TERVERIFIKASI |
| --- | ---: | ---: | ---: | ---: |
| uji_baru | 25 | 4 | 21 | 0 |
| audit_train | 35 | 9 | 26 | 0 |
| train | 110 | 25 | 85 | 0 |
| Total | 170 | 38 | 132 | 0 |

Bukti per domain ada di `status_domain_awal.csv`. Audit membaca 353 berkas dan anggota arsip dari objek Git pada tiga cabang historis yang tersedia, termasuk revisi lama, CSV, notebook, skrip, daftar seed terkompresi, dan agregat. Manifest terenkripsi serta enam diagnostik V11 belum dapat dibandingkan. Riwayat Git yang tersedia pada saat audit juga terbatas pada checkout dangkal. Isi `domain_lama_tambahan.txt` dengan satu domain per baris bila mendapat informasi tambahan. Skrip penggabungan membacanya otomatis.

## Penggabungan

Gunakan Python 3.11+, dependensi `crawl_tambahan/requirements.txt`, dan checkout Git yang memiliki riwayat cabang sumber.

```sh
python -m pip install -r crawl_tambahan/requirements.txt
python crawl_tambahan/anotasi/gabung_anotasi.py
```

Setelah keputusan diisi, skrip mengulang audit dan membuat `nonpromosi_final.csv`, `status_domain_final.csv`, `beda_audit.csv`, dan `laporan_anotasi.md` secara lokal. `dibuang.csv` mempertahankan irisan awal dan menambahkan irisan baru serta keputusan P/R. Bila label AI lama yang autentik tersedia, simpan secara lokal di `kunci_label_ai.csv` dengan seluruh ID. Tanpa label AI, keputusan manual diproses dan kedua metrik berisi “tidak tersedia (label_ai asli tidak ditemukan)”.

## Asumsi

- **Status.** Kemunculan literal domain dalam artefak Git historis, termasuk daftar calon seed, diperlakukan konservatif sebagai irisan. Kemunculan di daftar seed saja tidak membuktikan halaman pernah dipakai model. Domain tanpa temuan berstatus `BELUM_DICEK_PENUH`. Untuk menandai `BEBAS_TERVERIFIKASI`, jalankan dengan `--riwayat-lengkap /privat/riwayat.csv` yang mencakup seluruh dataset, manifest, dan keenam diagnostik. Daftar domain tambahan saja tidak membuktikan kelengkapan.
- **Keputusan.** N yang bebas dari irisan yang ditemukan menghasilkan label manual nonpromosi. P dan R dibuang. Baris latih atau audit yang kosong tetap menunggu telaah. Pengganti uji hanya disarankan dari train berlabel N dan berstatus bebas terverifikasi. Alokasi beku tidak berubah otomatis.
- **Rasio.** Baseline 117 nonpromosi dan 701 promosi. Laporan memisahkan seluruh peruntukan dari sisi latih. Skenario semua kandidat aktif lolos saat ini adalah 249/701 atau 35,52%. Rasio fit maksimum dari 111 kandidat aktif sisi latih adalah 228/701 atau 32,52%. Hasil aktual bergantung pada keputusan manual. [Agregat V11](https://github.com/RevanAnthony/Judol/blob/ee33697369ba53ad63dfc9f85f036f0c0da3c293/pengembangan_v9/uji_kecukupan_v11/metrik_agregat.json)

## Asumsi evaluasi dan triase V11

- **Artefak.** Gunakan `model_v11.joblib` asli yang memuat vektorisator dan model beku. Artefak itu tidak ditemukan dalam sumber yang bisa diperiksa. Agregat V11 mencatat batas keputusan +0,25 pada skor dari `decision_function`. Probabilitas kelas promosi untuk pelaporan dan pengurutan berasal dari `predict_proba` dengan kolom kelas `promosi`. [Kode dan agregat V11](https://github.com/RevanAnthony/Judol/tree/ee33697369ba53ad63dfc9f85f036f0c0da3c293/pengembangan_v9/uji_kecukupan_v11)
- **Masukan.** Pakai snapshot teks sumber yang dicocokkan berdasarkan ID dan peruntukan. Cuplikan 500 karakter ditampilkan untuk peninjauan. Simpan keputusan uji beku. Gunakan 21 uji hanya untuk evaluasi satu kali dan 111 catatan sisi latih untuk triase.
- **Periksa ulang.** Hanya keputusan manual P/R yang mengeluarkan kandidat dari daftar nonpromosi. Label manual N tetap berlaku selama keputusan ulang belum ada.
