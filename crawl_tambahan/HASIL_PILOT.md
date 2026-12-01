# Hasil pilot crawl nonpromosi

Pilot 1 Desember 2026 menguji pengambilan langsung, ekstraksi V4, pemisahan domain dan deduplikasi. Ambang operasional batch ini adalah 20 artikel kandidat. Semua artikel pilot tetap tanpa label dan tanpa alokasi train/uji.

## Data dan hasil

Pemeriksaan riwayat publik membaca 38 CSV di `data/`, `hasil_crawling_3000/`, `hasil_pola_promosi/`, dan `terpadu_judol/`. Ditemukan 3.428 domain terdaftar dan 9.822 sidik jari teks berbeda. Angka ini mencakup kolom URL dan host yang ditemukan, termasuk jejak percobaan ketika tersedia. Pemeriksaan teks menggunakan hash V4 dan Jaccard eksak lima kata pada ambang 0,80, termasuk terhadap kandidat pilot yang telah diterima.

| Sumber seed di repo | URL masuk | Domain historis publik | Gagal ambil | Gagal saring | Domain sudah terpakai | Lolos pilot | Prioritas telaah |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Daftar kandidat V4 | 52 | 1 | 14 | 7 | 4 | 26 | 19 |
| Seed jurnal V3.1 dengan pola topik V4 pada judul | 18 | 0 | 3 | 1 | 0 | 14 | 14 |
| Manifest ensiklopedia V9 | 4 | 0 | 1 | 1 | 0 | 2 | 1 |
| Total | 74 | 1 | 18 | 9 | 4 | 42 | 34 |

Tidak ditemukan duplikat di antara halaman pilot yang bisa diekstrak dan teks historis publik yang diindeks. Satu artikel lolos per domain. Dari 42 artikel, 34 masuk prioritas anotasi dengan penanda judi daring dan tanpa kecocokan pola CTA V3.1. Dua artikel memerlukan pemeriksaan konteks CTA. Enam artikel tidak memuat penanda judi daring eksplisit, termasuk sejumlah promosi perbankan yang berguna sebagai pembanding historis. Ini skrining kandidat, sehingga keputusan label tetap menunggu anotasi manusia.

[Daftar kandidat V4](../pengembangan_2026_11_30) · [Seed dan kode V3.1](https://github.com/RevanAnthony/Judol/tree/d54d98a7851ce3cb0e32aad674f3ec78ffd2e042/pengembangan_v9_2026_12_01/crawler_v3_1) · [Manifest pilot V9](https://github.com/RevanAnthony/Judol/blob/ee33697369ba53ad63dfc9f85f036f0c0da3c293/pengembangan_v9/manifest_pilot.csv)

## Pengujian dan batas cakupan

Dua uji regresi robots.txt pada crawler tambahan lulus. Keduanya mencakup wildcard dan izin yang lebih spesifik, serta jeda `Request-rate` tanpa sufiks unit. Seluruh 20 uji bawaan crawler V3.1 juga lulus. Pilot memakai parser Protego. Penanganan `Request-rate` tanpa sufiks ditambahkan sesudah proses pilot dimulai dan diverifikasi melalui uji regresi.

Uji CLI produksi berhenti ketika `riwayat.csv` privat tidak tersedia. Pemeriksaan akhir perlu seluruh partisi, versi historis yang relevan, dan enam artikel panel diagnostik. [Audit dan paket evaluasi](../evaluasi_domain_2026_12_01/README.md) · [Inventaris privat V9](https://github.com/RevanAnthony/Judol/blob/d54d98a7851ce3cb0e32aad674f3ec78ffd2e042/pengembangan_v9_2026_12_01/private_inputs/README.md)

Snapshot, log per URL, dan lembar anotasi buta pilot disimpan di ruang kerja. GitHub memuat angka agregat. Tidak ada model yang dijalankan.
