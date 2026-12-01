# Perluasan kandidat menuju rasio nonpromosi 40%

Acuan hitung adalah konfigurasi latih V11 yang mencatat 701 promosi dan 117 nonpromosi. Targetnya `ceil(0,40 × 701) = 281` nonpromosi. Kekurangan awal 164. Rasio ini menghitung nonpromosi terhadap promosi. [Agregat V11](https://github.com/RevanAnthony/Judol/blob/ee33697369ba53ad63dfc9f85f036f0c0da3c293/pengembangan_v9/uji_kecukupan_v11/metrik_agregat.json)

| Indikator | Jumlah |
| --- | ---: |
| Prioritas anotasi sebelum gelombang ini | 66 |
| URL dari domain baru yang dicoba pada gelombang ini | 182 |
| Gagal ambil | 64 |
| Gagal saring | 14 |
| Kandidat baru | 104 |
| Prioritas anotasi gabungan | 170 |
| Snapshot gabungan, termasuk 8 yang ditahan dari prioritas | 178 |

Gelombang ini memakai metadata Crossref untuk menemukan artikel kajian hukum, literasi digital, kesehatan, pencegahan, dan dampak sosial. Crawler menerapkan robots.txt dan ekstraksi V4. Skrining menyaring penanda ajakan bermain V3.1 dan memeriksa domain, hash, serta Jaccard lima kata ≥0,80 terhadap 38 CSV historis publik dan snapshot pilot. Satu artikel dari satu domain terdaftar. Pada pemeriksaan ulang gabungan, tldextract dan libpsl sepakat atas 178 domain dan tidak ada duplikat atau near-duplicate antarsnapshot. Dari 104 hasil gelombang baru, 68 menampilkan penanda CC BY atau CC BY-SA dan 36 belum memiliki penanda lisensi yang terdeteksi. Snapshot dan lembar anotasi buta 170 baris disimpan lokal. [Audit gelombang sebelumnya](AUDIT_PROGRES.md)

**Kuota kandidat untuk acuan V11 tercapai.** Jika minimal 164 dari 170 kandidat lulus anotasi manusia dan audit historis lengkap serta layak dipakai di train, rasio mencapai sedikitnya 40%. Jika semua 170 lolos dan masuk train, proyeksinya 287/701 atau 40,94%. Sampai verifikasi selesai angka yang tercatat pada konfigurasi beku adalah 117/701 atau 16,69%. Kutipan ajakan dalam teks editorial, kurangnya lisensi yang terdeteksi, dan irisan riwayat privat bisa mengurangi hasil yang layak.

Kandidat belum diberi label atau alokasi train/uji. Konfigurasi lama, model, dan split lama tetap utuh. V9 memakai penyebut berbeda, yaitu 1.246 promosi untuk fit. Dengan acuan V9, 40% berarti minimal 499 nonpromosi. [Rincian jumlah fit V9](https://github.com/RevanAnthony/Judol/blob/ee33697369ba53ad63dfc9f85f036f0c0da3c293/pengembangan_v9/pemulihan_v10/README.md)
