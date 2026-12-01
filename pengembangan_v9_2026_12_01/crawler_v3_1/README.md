# Crawler V3.1 — aset dan notebook Kaggle

File \`.gz.b64\` di folder ini adalah aset asli V3.1 yang dikompresi lalu di-Base64 agar hemat ukuran Git. Notebook \`Judol_Crawling_Nonpromosi_V3_1_Kaggle.ipynb\` mengunduh, mendekode, lalu mengekstraknya otomatis dari branch ini.

Aset:
- \`crawl_nonpromosi_v3_1.py.gz.b64\`: crawler V3.1.
- \`test_crawl_nonpromosi_v3_1.py.gz.b64\`: regression tests.
- \`Nonpromosi_Seed_URLs_V3_minimal.csv.gz.b64\`: 65 seed URL dan judul (kolom minimum yang dipakai crawler).
- \`Nonpromosi_Crawl_Sources_V3.csv.gz.b64\`: 33 sumber arsip beserta bukti lisensi yang dicatat sebelumnya.

Notebook membutuhkan \`Audit_V6_3532_Label_Biner_AI.csv\` sebagai input privat Kaggle untuk deduplikasi URL/hash. File tersebut tidak disimpan di repository publik. Aktifkan Internet di Kaggle. Mulai dengan mode pilot; jangan full crawl sebelum audit manusia.

Aset seed/source adalah daftar URL publik, tetapi tetap hormati robots.txt, lisensi, ketentuan situs, dan pembatasan akses. Semua hasil crawler adalah kandidat weak-label, bukan ground truth.
