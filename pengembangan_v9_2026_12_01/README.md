# Pengembangan V9 — handoff Codex (1 Desember 2026)

Folder ini mengonsolidasikan artefak publik yang diperlukan untuk melanjutkan eksperimen Judol dari V6/V8 menuju V9.

## Isi yang tersedia di branch ini

- \`crawler_v3_1/\`: crawler V3.1, regression tests, seed URL dan sumber arsip (aset \`.gz.b64\` agar ukuran Git lebih kecil), serta notebook Kaggle launcher yang mengunduh dan mengekstraknya otomatis.
- \`v8/\`: kode eksperimen V8, konfigurasi model, metrik agregat, dan ringkasan metodologis.
- \`hasil/audit_label.csv\`: template kosong untuk pengesahan kandidat baru oleh manusia. Tidak ada kandidat yang otomatis dianggap disetujui.
- \`private_inputs/README.md\`: daftar file privat yang wajib disediakan secara terpisah.

## Peringatan akses dan privasi

Repository \`RevanAnthony/Judol\` berstatus **PUBLIC**. Karena itu, file berikut tidak dimasukkan sebagai CSV mentah:

- \`partition_PRIVATE.csv\`
- \`label_AI_V6_PRIVATE.csv\`
- \`Audit_V6_3532_Label_Biner_AI.csv\`
- \`blind_PRIVATE.csv\`, \`blind_extra_PRIVATE.csv\`
- \`audit_100_PRIVATE.csv\`, \`prediksi_uji_PRIVATE.csv\`, \`kandidat_unik_PRIVATE.csv\`
- data teks mentah hasil crawling dan label per halaman.

Lampirkan \`Judol_V6_Eksperimen_PRIVATE.zip\` dan \`Judol_V8_Eksperimen_Hasil_PRIVATE.zip\` secara privat ke workspace Codex, atau sediakan file hasil ekstraksinya melalui direktori lokal yang tidak dilacak Git. Petunjuk nama file dan struktur folder ada di \`private_inputs/README.md\`.

## Status validasi

Metrik V8 di folder ini adalah hasil yang tercatat pada artefak eksperimen sebelumnya; bukan klaim bahwa eksperimen sudah dijalankan ulang pada branch ini. Macro-F1 V8 pada panel \`uji_V6\` tercatat 0,9127, sedangkan validasi turun menjadi 0,8613. Panel uji hanya 99 halaman (9 nonpromosi) dan label acuannya berbantuan AI, bukan adjudikasi manusia. Jangan mengklaim generalisasi independen atau kesiapan produksi dari angka tersebut.

## Langkah Codex berikutnya

1. Baca \`HANDOFF_CODEX.md\`.
2. Verifikasi SHA256 partisi V6 terhadap \`v8/partition_meta.json\` dan konfigurasi beku.
3. Reproduksi V6 dan V8 sebelum membuat perubahan.
4. Audit kandidat baru dan isi \`hasil/audit_label.csv\` hanya setelah penilaian manusia.
5. Buat branch eksperimen V9 terpisah; jangan ubah test set V6.
