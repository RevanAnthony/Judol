# ContentGuard

ContentGuard mengimplementasikan **Deteksi Promosi Judi Online pada Halaman Web Menggunakan TF-IDF dan Regresi Logistik**. Scanner mengukur indikasi promosi pada isi halaman. Analis memeriksa bukti dan menentukan tindak lanjut. Aplikasi menyediakan dashboard penelitian, analisis pola dan panduan operasional.

## Jalankan lokal

Gunakan Node 24 dan Python 3.12. Dari direktori webapp, buat lingkungan Python, instal dependensi dan salin contoh konfigurasi.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r backend/requirements.txt httpx==0.28.1
npm ci
cp .env.example .env.local
```

Isi MODEL_API_KEY pada .env.local dengan rahasia acak. Gunakan kunci yang sama di layanan Python. Frontend meneruskan permintaan pengguna ke layanan Python dengan kunci khusus server. Jalankan kedua proses di terminal terpisah dari webapp.

```sh
set -a
. ./.env.local
set +a
python -m uvicorn backend.main:app --port 8000
```

```sh
npm run dev
```

Buka http://localhost:3000. Untuk demonstrasi, pilih Pemeriksaan konten, isi teks, periksa prediksi serta kontribusi karakter, lalu pilih Simpan teks dan hasil ke antrean lokal. Di Pusat verifikasi pilih status dan simpan bukti. CSV menerima kolom judul atau teks, maksimum 30 baris dan 240 kB. Ekspor CSV menetralkan awalan formula spreadsheet. Akun Supabase opsional.

## Model dan sumber

Backend memeriksa SHA-256 artefak dan versi scikit-learn 1.8.0 sebelum deserialisasi. Model char_wb memakai n-gram 2–5, hingga 30.000 fitur, sublinear TF, SGD log_loss, bobot kelas seimbang dan seed 42. Input berupa judul dan isi yang disambung dengan baris baru bila keduanya diberikan. Inferensi membaca 3.200 karakter pertama, memakai transform beku dan ambang decision_function +0,25. Sigmoid ambang sekitar 56,22%. Skor belum dikalibrasi. Penjelasan mengambil hasil kali nilai fitur dan koefisien aktif.

| Sumber | Cakupan |
|---|---|
| main 2b888124 | Notebook dan artefak eksploratif, 3.000 halaman, 24 klaster, 27 aturan asosiasi |
| pengembangan/v9-handoff ee336973 | Evaluasi V9, panel historis dan diagnostik V11 |
| PR #2 2c954726 | Model baseline dilatih pada 38 promosi dan 85 nonpromosi. Ledger beranotasi manual memuat 181 halaman termasuk 70 uji |
| PR #3 eb920406 | 20 grafik, CSV turunan, caption, font Titillium Web berlisensi OFL |

Manifest lengkap dengan commit dan SHA-256 setiap masukan ada di data/manifest.json. Skrip scripts/prepare.py mereproduksi snapshot dari objek Git setelah fetch branch terkait. Skrip menyalin kolom publik terpilih, membaca koordinat agregat/plot sebagai JSON dan memvalidasi checksum model. Pemetaan privat tidak diperlukan. Pembuatan ulang bersifat opsional. Build web dan inferensi menggunakan salinan beku. app berisi rute Next.js, components berisi antarmuka, backend memuat FastAPI dan model, supabase berisi migrasi, dan tests berisi pemeriksaan otomatis.

## Pengujian

```sh
npm test
node tests/rls.mjs
npm run lint
npm run build
npm run typecheck
npx playwright install chromium
npx playwright test
```

Playwright membutuhkan frontend dan backend aktif. TEST_BASE_URL dapat mengganti localhost port 3000. Tes RLS memakai PostgreSQL WASM dalam memori dan dua identitas uji. Fixture untuk klasifikasi hanya menguji perangkat lunak. Workflow ContentGuard menjalankan rangkaian pengujian untuk PR terkait aplikasi.

## Deployment Vercel

1. Impor repository ke dua proyek Vercel dari branch fitur untuk Preview. Frontend memakai Root Directory **webapp**, preset Next.js, Node 24, install `npm ci`, build `npm run build`. Backend memakai **webapp/backend**, preset FastAPI, Python 3.12, entri main.py dengan variabel app dan requirements.txt. Python dan frontend memiliki bundle terpisah.
2. Pada backend, tetapkan MODEL_API_KEY. Pada frontend, tetapkan MODEL_API_URL ke origin HTTPS backend yang benar dan MODEL_API_KEY yang sama. Atur keduanya untuk lingkungan Preview, lalu redeploy. Jika Deployment Protection menutup backend, konfigurasikan akses antarlayanan sebelum menguji. Cek /api/health dan satu pemindaian pada frontend. Batas body internal 256 kB, timeout proxy 20 detik dan batas 60 permintaan terautentikasi per menit per instans. Untuk deployment publik dengan banyak instans, atur rate limiting terdistribusi di Vercel Firewall. Kuota dan penggunaan aktual perlu dipantau pada proyek Anda.
3. Opsional untuk akun analis, jalankan supabase/001_reviews.sql sekali pada basis data baru, buat pengguna analis di Supabase Auth, isi SUPABASE_URL dan SUPABASE_ANON_KEY pada frontend. Gunakan kunci anon, aktifkan akses akun sesuai kebijakan organisasi dan uji dengan dua akun. Mode browser lokal tetap dapat digunakan tanpa akun. Browser mengirim teks ke penyimpanan akun hanya setelah tindakan salin eksplisit. Tutup sesi setelah memakai perangkat bersama.

Dokumentasi Vercel yang diperiksa mencantumkan bundle Python tanpa kompresi hingga 500 MB dan batas payload fungsi 4,5 MB. Ukuran bundle terpasang, timeout paket dan preview harus diperiksa pada deployment sebenarnya. [Runtime Python](https://vercel.com/docs/functions/runtimes/python) · [FastAPI](https://vercel.com/docs/frameworks/backend/fastapi) · [Batas fungsi](https://vercel.com/docs/functions/limitations) · [Monorepo](https://vercel.com/docs/monorepos) · [Next.js](https://vercel.com/docs/frameworks/full-stack/nextjs) · [Environment variables](https://vercel.com/docs/environment-variables).

## Asumsi dan keterbatasan

- **Asumsi operasional.** Prioritas lokal memakai dua batas yang dapat diubah analis. Ambang model tetap beku. Pemeriksaan baru hanya menambah riwayat operasional.
- **Asumsi privasi.** Mode lokal untuk satu analis di browser pribadi. Penyimpanan lokal dapat dibersihkan melalui pengaturan data situs. Pada mode akun, RLS membatasi baris per pemilik.
- **Asumsi penelitian.** Dashboard memakai panel beranotasi yang diterbitkan. Kontrol V9 mencapai Macro-F1 0,8053 pada grup ditahan. Panel domain baru memiliki satu anotator, ukuran kecil, dan sisa ketidakpastian irisan dengan manifest lama. V11 asli tidak tersedia. Ukuran korpus V11, korpus eksploratif dan ledger publik memiliki penyebut berbeda.
- **Asumsi keamanan.** Scanner URL dinonaktifkan sampai keamanan pengambilan jaringan, robots.txt, dan redirect diverifikasi. Artefak pickle/joblib dari pengguna tidak diterima. Halaman domain menampilkan bukti snapshot sebagai teks.

### Pemeriksaan konteks dan halaman panjang

Scanner menyajikan hasil aplikasi di atas prediksi baseline penelitian. Kebijakan pemeriksaan-konteks-v2 menilai blok berurutan hingga batas masukan 24.000 karakter. Untuk kalimat lanjutan yang memuat penanda ajakan dan perjudian, scanner juga menilai kalimat lengkap dengan model beku. Pada bagian yang mengutip ajakan perjudian dan memuat peringatan eksplisit, scanner menilai kembali narasi di luar kutipan bila tidak menemukan penanda ajakan lain di narasi itu. Bukti promosi di bagian lain tetap diperhitungkan. Kebijakan ini dapat melewatkan sindiran, kutipan tanpa tanda baca, dan ajakan tersamar. Hasil tambahan belum dievaluasi pada panel independen. Kolom prediksi dan skor pada CSV mempertahankan makna baseline historis. Antrean lokal menyimpan teks lengkap setelah pengguna memilih simpan, sedangkan salinan akun menyimpan bagian pertama dan hasil baseline.

Versi 2 mengenali kutipan peringatan sebelum teks dibagi. Input berupa simbol atau satu kata mendapat status konteks belum cukup. Iklan tanpa penanda perjudian yang diberi skor promosi dan pilihan hasil olahraga yang menyebut uang dapat diteruskan ke verifikasi manual. Dua status ini tidak dihitung sebagai klasifikasi biner benar.
