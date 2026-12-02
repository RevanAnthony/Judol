# Menjalankan prototipe dalam lima langkah

1. Checkout branch dan masuk ke folder aplikasi. Gunakan Node 24 dan Python 3.12.

   ```sh
   git fetch origin codex/prototype-web
   git switch codex/prototype-web
   cd webapp
   ```

2. Instal dependensi lokal.

   ```sh
   python -m venv .venv
   . .venv/bin/activate
   python -m pip install -r backend/requirements.txt
   npm ci
   ```

3. Di terminal pertama tetapkan alamat loopback dan salin kunci acak yang sama ke konfigurasi Next.js. Perintah ini dijalankan pada checkout baru.

   ```sh
   export MODEL_API_URL=http://127.0.0.1:8000
   export MODEL_API_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
   (set -C; printf 'MODEL_API_URL=%s\nMODEL_API_KEY=%s\n' "$MODEL_API_URL" "$MODEL_API_KEY" > .env.local)
   ```

   Jika .env.local sudah ada, gunakan nilai MODEL_API_KEY yang sudah dikonfigurasi pada kedua proses dan pastikan MODEL_API_URL mengarah ke 127.0.0.1 atau [::1].

4. Jalankan backend dari terminal pertama dan frontend dari terminal kedua, keduanya di webapp.

   ```sh
   python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```

   ```sh
   npm run build
   npm start -- --hostname 127.0.0.1
   ```

5. Buka http://127.0.0.1:3000/demo. Pada **Unggah CSV**, pilih **Muat data contoh**, kemudian **Periksa sekarang**. Buka **Verifikasi manual**, simpan keputusan, dan tinjau **Dashboard**. Tab baru memulai sesi demo tersendiri.

## Deployment

Hosting statis murni hanya dapat menyajikan berkas dan gambar. Pemeriksaan memerlukan endpoint Next.js serta layanan inferensi Python yang memuat model beku. Demo ini mensyaratkan backend pada loopback server aplikasi untuk menjaga privasi. Untuk demo offline, instal dependensi lebih dahulu dan jalankan kedua proses di mesin yang sama. Screenshot dapat dibagikan tanpa menjalankan server.

## Reproduksi screenshot

Dengan aplikasi sudah berjalan, pasang Playwright Python dan Chromium. Dari akar repository jalankan `python prototype/bukti.py`. Variabel DEMO_URL dapat mengganti origin default http://127.0.0.1:3000 dan CHROMIUM_EXECUTABLE dapat menunjuk ke Chromium lokal. Berkas bukti berisi halaman penuh pada lebar 1440 dan 390 piksel. Gunakan direktori baru melalui SCREENSHOT_DIR jika ingin menyimpan hasil percobaan terpisah.

Untuk bukti beranda terbaru, jalankan `python prototype/bukti_status.py`. Hasil 07–10 memuat empat status pada lebar 1440 dan 390 piksel. Jika nama file sudah ada, pilih SCREENSHOT_DIR baru. Bukti 01–06 berasal dari rancangan sebelumnya.
