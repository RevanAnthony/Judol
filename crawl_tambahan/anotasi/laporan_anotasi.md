# Laporan anotasi

| Peruntukan | Domain unik awal | N | P | R | Irisan | Belum diisi |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| uji_baru | 25 | 21 | 0 | 0 | 4 | 0 |
| audit_train | 35 | 26 | 0 | 0 | 9 | 0 |
| train | 110 | 85 | 0 | 0 | 25 | 0 |

Total lolos 132 domain unik. Dibuang 38.
Cakupan Git: 353 berkas historis terbaca.
Status domain uji: BEBAS_TERVERIFIKASI 0, IRISAN 4, BELUM_DICEK_PENUH 21.
Risiko sisa: manifest terenkripsi dan enam diagnostik V11 belum bisa dibandingkan.
Audit train memakai 0/35 pasangan. Kecocokan: tidak tersedia (label_ai asli tidak ditemukan). Kappa: tidak tersedia (label_ai asli tidak ditemukan).

- Skenario semua kandidat tanpa irisan lolos: 249/701 = 35.52%.
- Aktual seluruh peruntukan: 249/701 = 35.52%.
- Aktual sisi latih: 228/701 = 32.52%.

Uji baru kurang 4 nonpromosi dari kuota 25.
Usulan dari train yang berlabel N dan bebas terverifikasi: belum tersedia. Usulan memerlukan keputusan pemilik proyek.

## Evaluasi V11 dan triase

**Model beku V11 (`model_v11.joblib`): tidak ditemukan.** Kode V11 menulis pasangan vektorisator dan model ke `hasil/uji_kecukupan/model_v11.joblib`. Artefak yang dapat dimuat tidak ditemukan di workspace, objek Git cabang yang tersedia, daftar anggota ZIP, aset rilis, atau artefak Actions. Pemeriksaan arsip terenkripsi terbatas pada nama anggota yang dapat dibaca. [Kode ekspor V11](https://github.com/RevanAnthony/Judol/blob/ee33697369ba53ad63dfc9f85f036f0c0da3c293/pengembangan_v9/uji_kecukupan_v11.py#L165)

- **Uji baru:** 21 ID dan snapshot teks cocok dengan anotasi manual. Prediksi, recall nonpromosi, interval Wilson 95%, dan daftar kesalahan belum tersedia. Panel ini terdiri dari satu kelas, sehingga Macro-F1 tidak dihitung.
- **Triase:** 111 ID dan snapshot sisi latih cocok dengan anotasi manual, meliputi 26 audit latih dan 85 latih. Urutan probabilitas dan `periksa_ulang.csv` belum tersedia. Tidak ada model yang dimuat, dilatih ulang, atau disetel.
- **Anotasi dan rasio:** 132 label N tetap tercatat. Belum ada keputusan ulang P/R, sehingga jumlah yang dibuang karena periksa ulang adalah 0, terpisah dari 38 irisan historis. Rasio saat ini 249/701 (35,52%) pada seluruh peruntukan dan 228/701 (32,52%) pada sisi latih. Empat domain uji beririsan sudah dikeluarkan. Ke-21 domain uji aktif masih `BELUM_DICEK_PENUH`. Label AI asli tidak ditemukan.

## Baseline publik pengganti

Model V11 asli tetap tidak ditemukan. Baseline baru dilatih satu kali dengan 38 promosi dari audit publik berbantuan AI dan 85 nonpromosi manual dari blok latih, setelah pemeriksaan irisan terhadap uji dan audit. Pada 21 halaman uji, baseline mengenali 21/21 nonpromosi (100%, Wilson 95% 84,54%–100%) tanpa kesalahan. Panel satu kelas, sehingga Macro-F1 tidak dihitung. Empat domain uji yang beririsan tetap dikeluarkan dan 21 domain aktif masih `BELUM_DICEK_PENUH`.

Triase menyajikan 15 skor tertinggi dari 111 artikel sisi latih. Dari 15 artikel itu, sembilan ikut fit dan enam berada di luar fit. Belum ada keputusan ulang atau artikel yang dibuang pada putaran itu. Rasio tetap 249/701 (35,52%) untuk seluruh peruntukan dan 228/701 (32,52%) untuk sisi latih. Label AI asli untuk kandidat ini tidak ditemukan.

[Model, metrik, asumsi, dan antrean periksa ulang](../baseline_publik/README.md)
