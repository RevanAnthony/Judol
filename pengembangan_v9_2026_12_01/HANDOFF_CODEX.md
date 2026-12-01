# HANDOFF CODEX — lanjutkan Judol V6/V8 ke V9

Repository: https://github.com/RevanAnthony/Judol  
Branch handoff: \`codex/v9-handoff-20261201\`

## 1. Mulai dengan audit, bukan langsung training

Baca folder ini dan repository utama. Catat versi file, jumlah baris, skema kolom, SHA256, dan dependensi. Jangan mengasumsikan hasil yang tertulis sudah direproduksi pada mesin Codex.

## 2. Input privat wajib

Sediakan secara privat (jangan commit ke repo public):

1. \`partition_PRIVATE.csv\` dari \`Judol_V6_Eksperimen_PRIVATE.zip\`.
2. \`label_AI_V6_PRIVATE.csv\` dari paket V6 asli.
3. \`Audit_V6_3532_Label_Biner_AI.csv\` (dibutuhkan oleh skrip V8 untuk deduplikasi/overlap).
4. Kandidat V3 dan V3.1: \`pilot_results20/hasil_crawl_nonpromosi_v3_pilot/nonpromosi_candidates.csv\` serta \`hasil_crawl_nonpromosi_v3_1_pilot/nonpromosi_candidates.csv\` (file V3.1 ada di \`results (21).zip\` pada paket V8 privat).
5. Artefak V8 privat jika diperlukan untuk membandingkan prediksi dan audit.

Paket \`Judol_V8_Eksperimen_Hasil_PRIVATE.zip\` memuat salinan partisi V6, label AI V6, audit V6, kandidat V3/V3.1, kode dan hasil V8. Paket V6 asli tetap menjadi sumber otoritatif untuk file partisi dan label.

## 3. Struktur direktori input yang diharapkan skrip V8

Letakkan file sehingga struktur berikut tersedia pada direktori input yang sama:

\`\`\`text
INPUT_ROOT/
  results (21).zip
  pilot_results20/
    hasil_crawl_nonpromosi_v3_pilot/
      nonpromosi_candidates.csv
  Judol_V6_Rekonstruksi/
    partition_PRIVATE.csv
    label_AI_V6_PRIVATE.csv
  Audit_V6_3532_Label_Biner_AI.csv
  eksperimen.py
\`\`\`

Skrip \`v8/eksperimen.py\` menerima argumen direktori input dan direktori output. Periksa dan dokumentasikan semua path sebelum menjalankannya.

## 4. V8 yang harus direproduksi

- Partisi V6: SHA256 \`6c304af765e80051b6c9200a98944a1c6e3988a5ea86d08efaac77e3dc7badd8\`.
- V6: TF-IDF \`char_wb\` n-gram 2–5, \`min_df=3\`, \`max_features=30000\`, \`sublinear_tf=True\`, \`float32\`; \`SGDClassifier(loss='log_loss', alpha=0.001, max_iter=2000, tol=1e-4, random_state=42)\`; threshold keputusan 0.
- Bobot awal V6: anchor AI 1, weak positive 0,2; bobot disesuaikan akar ukuran grup dan dinormalisasi per kelas/grup.
- V8 menambah kandidat negatif dengan bobot awal 0,5, tetap menahan 15 kandidat dari domain terpisah sebagai stress panel. Jangan pindahkan stress panel ke training.
- Metrik tercatat: V6/V8 \`uji_V6\` Macro-F1 0,8778/0,9127; \`validasi_V6\` 0,9671/0,8613. Periksa ulang dari eksekusi asli.

## 5. Audit manusia sebelum kandidat masuk train

Gunakan \`hasil/audit_label.csv\`. File tersebut sengaja hanya berisi header. Codex boleh menyiapkan baris kandidat untuk ditinjau, tetapi **tidak boleh mengisi \`manual_label\`, \`keputusan_audit\`, \`penilai\`, atau \`approved_for_training\` atas nama manusia**.

Aturan:
- \`promosi\`: halaman menawarkan/mengarahkan pengguna untuk bermain atau melakukan transaksi judi online.
- \`nonpromosi\`: berita, edukasi, penelitian, hukum, pencegahan, atau informasi tanpa penawaran bermain.
- \`review_required\`: konteks tidak cukup, konten campuran, ekstraksi rusak, atau keputusan meragukan.
- Hanya baris dengan \`keputusan_audit=approve\` dan \`approved_for_training=yes\` yang boleh dipertimbangkan untuk training setelah diperiksa oleh peneliti.
- Simpan data audit berisi teks/URL mentah secara privat.

## 6. Evaluasi dan batas metodologis

- Pertahankan test set V6; jangan gunakan untuk fitting vocabulary, pemilihan threshold, pseudo-label, atau training.
- Gunakan validation untuk pemilihan model/threshold.
- Laporkan precision, recall, F1 per kelas, Macro-F1, confusion matrix, dan interval bootstrap.
- Pisahkan arsip/nonarsip, sumber, dan domain bila ukuran memadai.
- Sertakan group/domain holdout bila mungkin.
- Jangan klaim kenaikan performa jika hanya satu panel kecil yang membaik; V8 validation turun dan CI bootstrap bertumpang tindih.
- Target Macro-F1 0,90 adalah target eksperimen, bukan hasil yang boleh dipaksakan.

## 7. Perintah replikasi V8

Dari direktori yang memuat struktur input di atas:

\`\`\`bash
python -m pip install -r requirements.txt
python v8/eksperimen.py INPUT_ROOT OUTPUT_DIR
\`\`\`

Pastikan \`libpsl\` tersedia di OS karena kode V8 menggunakan Public Suffix List melalui \`ctypes\`. Jika tidak tersedia, laporkan kendala dan buat implementasi fallback yang diuji; jangan diam-diam mengganti definisi registrable domain.

## 8. Output V9 yang diminta

- \`hasil/dataset_gabungan_v9.csv\` (simpan privat bila berisi teks/URL mentah)
- \`hasil/audit_label.csv\` (data audit privat setelah diisi manusia)
- \`hasil/metrik.json\`, \`hasil/perbandingan_model.csv\`
- confusion matrix, prediksi uji privat, ringkasan metodologi, log, dan hash partisi.

Jangan commit data privat ke branch ini. Kode, dokumentasi, konfigurasi, dan metrik agregat boleh di-commit setelah diperiksa.
