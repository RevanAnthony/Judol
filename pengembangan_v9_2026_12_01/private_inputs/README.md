# Input privat untuk Codex

File ini menjelaskan input yang harus dilampirkan secara privat. Jangan mengunggah file mentah berikut ke repository PUBLIC.

## Paket yang perlu dilampirkan ke Codex

- \`Judol_V6_Eksperimen_PRIVATE.zip\` — sumber otoritatif untuk \`partition_PRIVATE.csv\`, \`label_AI_V6_PRIVATE.csv\`, \`partition_meta.json\`, \`hasil/konfigurasi_beku.json\`, dan skrip V6.
- \`Judol_V8_Eksperimen_Hasil_PRIVATE.zip\` — kode V8, metrik, kandidat hasil gabungan V3/V3.1, audit, prediksi privat, serta salinan file V6 yang digunakan pada eksperimen V8.

## File minimum setelah ekstraksi V6

- \`partition_PRIVATE.csv\`
- \`label_AI_V6_PRIVATE.csv\`
- \`partition_meta.json\`
- \`hasil/konfigurasi_beku.json\`

## File minimum dari V8

- \`eksperimen.py\`
- \`metrik.csv\`
- \`metrik.json\`
- \`ringkasan.md\`
- \`kandidat_unik_PRIVATE.csv\` (jangan otomatis dianggap telah disetujui manusia)
- kandidat V3 dan V3.1 yang digunakan oleh skrip reproduksi.

## Pemeriksaan integritas

Partisi V6 yang tercatat memiliki SHA256:
\`6c304af765e80051b6c9200a98944a1c6e3988a5ea86d08efaac77e3dc7badd8\`.

Codex wajib menghitung hash ulang dari file yang diekstrak dan berhenti bila tidak cocok. Jangan mengganti file dengan rekonstruksi lain tanpa mencatat perubahan.
