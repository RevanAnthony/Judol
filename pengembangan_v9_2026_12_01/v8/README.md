# Artefak V8

Folder ini berisi kode reproduksi dan ringkasan metrik agregat. Dataset mentah, partisi, label per halaman, audit, dan prediksi test tetap berada di paket privat yang dilampirkan terpisah.

\`eksperimen.py\` adalah skrip eksperimen V8 yang dipakai untuk membandingkan replikasi V6 dengan penambahan kandidat negatif dari pilot V3/V3.1. Skrip menggunakan input layout yang dijelaskan di \`../HANDOFF_CODEX.md\`.

\`konfigurasi_v8.json\` mencatat parameter model dan pembobotan yang digunakan. \`metrik.csv\`, \`metrik.json\`, dan \`ringkasan.md\` merupakan hasil yang tercatat pada run sebelumnya, bukan hasil eksekusi branch ini.

**Catatan metodologis:** V8 mencapai Macro-F1 0,9127 pada panel uji V6 (n=99, hanya 9 nonpromosi), tetapi Macro-F1 validasi turun menjadi 0,8613. Label acuan dibantu AI dan bukan adjudikasi manusia. Jangan menganggap V8 model final atau menyimpulkan generalisasi internet.
