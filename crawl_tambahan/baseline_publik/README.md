# Baseline publik

Artefak V11 asli tetap tidak ditemukan pada GitHub maupun workspace. Model baru ini memakai TF-IDF karakter dan SGD log-loss dengan seed 42 dan ambang tetap +0,25 pada skor keputusan. Model dilatih satu kali. Panel uji dan blok audit tidak dipakai untuk fit vektorisator atau model.

## Cara menjalankan

Gunakan Python 3.11+, dependensi `crawl_tambahan/requirements.txt`, dan scikit-learn 1.8.0.

```sh
base64 -d crawl_tambahan/baseline_publik/baseline_publik.joblib.b64 > baseline_publik.joblib
```

SHA-256 artefak hasil dekode tercantum di [metrik.json](metrik.json). Artefak memuat pasangan vektorisator dan classifier dalam format joblib. Untuk mereproduksi pelatihan pada salinan data yang sama, `jalankan.py` menerima `--snapshot` untuk CSV gabungan snapshot asli dan `--output` untuk folder keluaran baru. Hasil yang tercatat berasal dari 21 halaman uji beku dan tidak dipakai untuk memilih model atau ambang.

## Asumsi dan keterbatasan

- **Label latih.** 38 promosi berasal dari pembacaan awal berbantuan AI pada audit publik. 85 nonpromosi berasal dari anotasi manual `train`. Korpus dan model V11 asli memiliki komposisi lain. Positif historis dipakai ulang untuk baseline ini. Riwayat split privat lama tidak tersedia untuk memeriksa asal setiap positif.
- **Isolasi.** ID, domain, dan duplikat teks diperiksa terhadap 21 uji dan 26 audit yang ditahan. Pemeriksaan teks memakai hash normalisasi dan Jaccard lima kata 0,80 pada dokumen asli dan input 3.200 karakter. Empat domain uji yang beririsan tetap di luar panel. Status 21 domain aktif tetap `BELUM_DICEK_PENUH`.
- **Metrik.** Baseline mengenali 21/21 nonpromosi, recall 100%, Wilson 95% 84,54%–100%. Tidak ada kesalahan pada panel ini. Panel satu kelas tidak mendukung Macro-F1 biner atau estimasi false negative untuk promosi.
- **Triase.** Lima belas skor tertinggi dari 111 kandidat tercantum di [periksa_ulang.csv](periksa_ulang.csv). Sembilan artikel top 15 ikut fit, enam berasal dari audit yang ditahan. Probabilitas dipakai sebagai urutan prioritas, dengan kalibrasi yang belum diuji. Kolom keputusan ulang kosong. Label tetap mengikuti anotasi manusia.
