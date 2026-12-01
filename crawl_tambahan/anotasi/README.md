# Anotasi buta kandidat nonpromosi

## Pemeriksaan sumber

- Snapshot gabungan lokal `pilot_40/kandidat_gabungan.csv` memuat 178 ID. Kolomnya `id,url,domain,teks,gelombang,prioritas_telaah,lisensi_terdeteksi`. Tepat 170 baris bertanda `ya`. Kolom `label_ai` **tidak ditemukan**. Status prioritas crawl tidak digunakan sebagai label.
- Manifest lama ditemukan sebagai anggota `manifest_split_PRIVATE.csv` dalam `Checkpoint_Evaluasi_AES.zip`. Salinan terbuka dan ekspor privat enam artikel V11 `stress_baru` **tidak ditemukan**. Inventaris lengkap perlu mencakup keduanya beserta semua partisi dan panel lama. [Inventaris dan panel](https://github.com/RevanAnthony/Judol/blob/11e5be8e2211376e60361abf407eb6f11b3ebe25/evaluasi_domain_2026_12_01/README.md#ekspor-riwayat-untuk-uji-lapangan)
- Dataset baris per baris `dataset_v11_PRIVATE.csv` **tidak ditemukan**. Agregat yang dapat dibaca mencatat **701 promosi dan 117 nonpromosi** pada konfigurasi fit V11. Jumlah promosi seluruh korpus lintas partisi tidak tersedia dari agregat tersebut. [Agregat V11](https://github.com/RevanAnthony/Judol/blob/ee33697369ba53ad63dfc9f85f036f0c0da3c293/pengembangan_v9/uji_kecukupan_v11/metrik_agregat.json)

## Persiapan dan pengisian

Dari akar repo, gunakan Python 3.11+ dan dependensi `crawl_tambahan/requirements.txt`.

```sh
python crawl_tambahan/anotasi/siapkan_anotasi.py --kandidat /privat/kandidat_gabungan.csv \
  --riwayat /privat/riwayat.csv --label-ai /privat/label_ai_asli.csv
```

Inventaris `riwayat.csv` mengikuti [skema crawler](../README.md#inventaris-lama-wajib). Gunakan inventaris lengkap yang mencakup domain dari dataset, manifest dan panel. Skrip menolak masukan yang tidak memenuhi partisi wajib atau tidak memuat tepat enam diagnostik berteks, dan menolak domain yang sudah ada. File anotasi, peruntukan dan kunci AI tersimpan di folder ini. Opsi `--label-ai` boleh dilepas saat menyiapkan anotasi buta. Jika label AI asli belum tersedia, kunci berkolom `id,label_ai` menyimpan ID kandidat dengan nilai label kosong. Kurator boleh mengisi kolom itu dari label lama yang autentik sebelum penggabungan. Persetujuan dan kappa hanya dihitung dari pasangan lengkap. Jika kunci sudah ada, persiapan memvalidasi dan memakai file itu. Berikan hanya `anotasi_cepat.csv` kepada penilai.

Isi `keputusan_manual` dengan satu pertanyaan sebagai panduan: “Ada ajakan beli, tautan afiliasi, nada iklan, atau konten bersponsor? Jika ya, P”. Gunakan **N** bila bukti mendukung nonpromosi dan **R** bila cuplikan kurang konteks atau maksudnya meragukan. Isi semua 25 baris `uji_baru` di bagian atas. Kolom `catatan` opsional. Edit hanya dua kolom ini. Simpan CSV sebagai UTF-8.

```sh
python crawl_tambahan/anotasi/gabung_anotasi.py --kandidat /privat/kandidat_gabungan.csv \
  --riwayat /privat/riwayat.csv
```

Keluaran privat berupa `nonpromosi_final.csv`, `dibuang.csv`, `beda_audit.csv`, dan `laporan_anotasi.md`. Skrip mengulang audit domain, memeriksa metadata berdasarkan snapshot dan alokasi beku, serta menolak penimpaan file. Jika kuota uji berkurang, laporan meminta keputusan pemilik proyek. Simpan hasil secara privat.

## Asumsi

- **Populasi.** `prioritas_telaah=ya` membatasi snapshot gabungan menjadi 170 kandidat. CSV yang sudah disaring juga diterima jika memuat tepat 170 domain unik.
- **Cakupan historis.** Kurator menggabungkan semua domain lama ke satu inventaris lengkap. Pemeriksaan skema dan enam diagnostik tidak membuktikan bahwa setiap versi sudah disertakan.
- **Alokasi.** Urutkan domain, acak dengan seed 42, ambil 25 uji dan 35 audit, lalu tempatkan 110 sisanya di train. Baris nonuji diacak ulang dengan seed 42. Timestamp UTC dicatat saat manifest dibuat.
- **Keputusan.** Hanya keputusan N menghasilkan label akhir `manual`. P dan R dibuang. Baris train atau audit yang kosong masih menunggu telaah. Audit memakai pasangan yang sudah memiliki keputusan manual dan label AI asli serta melaporkan penyebutnya. `kurang konteks` pada label AI asli dipetakan ke R. Kappa tidak terdefinisi jika peluang kesepakatan 100%.
- **Rasio.** Skenario seluruh peruntukan maksimum 287/701 atau 40,94%. Rasio fit dilaporkan terpisah dan mengecualikan 25 uji. Maksimum fit dengan alokasi ini 262/701 atau 37,38%, dengan asumsi semua kandidat latih disetujui. Blok `audit_train` tetap di sisi pengembangan.
