# Sumber yang diperiksa sebelum implementasi

Commit dasar 6e30d1dc95d45f0085aea105b8da7fa83eb67cbe. Backend yang dirujuk oleh commit ini memuat aturan pemeriksaan-konteks-v2 dari PR #4.

| Sumber | Kolom atau keluaran yang dipakai |
|---|---|
| webapp/backend/main.py dan inspection.py | inspection.label (empat status), inspection.decision (skor keputusan pada bukti), inspection.basis (kode alasan), start/end, covered. Hasil luar memiliki label, score (skor sigmoid baseline belum terkalibrasi), decision, threshold, checked dan model. |
| webapp/data/records.json | id, domain, peruntukan, label manual, sumber_label, jenis dan eksperimen. Tanggal, teks lengkap dan status aplikasi tidak tersedia. |
| hasil_crawling_3000/lanjut/halaman_unik.csv | url, final_url, doc (teks), checked, recorded, pertama_diperoleh, label_aturan. Host dapat diturunkan dari URL. |
| webapp/data/metrics.json | panel.gabungan.grup, macro_f1 dan ci_macro untuk evaluasi baseline. |
| demo/data_contoh.csv | judul dan teks anonim. Tidak ada domain, tanggal atau skor. |

| Cakupan | Halaman | Domain/host | Min | Median | Maks | n=1 | n=2 | n=1–2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ledger manual records.json, kolom domain |181|181|1|1|1|181|0|181|
| Korpus eksploratif halaman_unik.csv, hostname final_url atau url jika kosong |3.000|2.497|1|1|246|2.492|0|2.492|

Perhitungan mengelompokkan baris menurut kunci masing-masing sumber dan mengambil median atas jumlah baris setiap kelompok. Host di korpus eksploratif dapat mencakup subdomain. Kedua populasi tidak dijumlahkan. Dominasi kelompok kecil mendasari penyajian jumlah saat n < 3. Ringkasan Radar hanya mencerminkan CSV yang dimuat.
