# Menjalankan secara lokal

1. Dari checkout branch `codex/radar-domain-baru`, masuk ke `radar-domain/`. Gunakan Node.js 24 dan Python 3.12. Folder saudara `webapp/` menyediakan model, font dan hasil penelitian.
2. Buat lingkungan Python dengan `python -m venv .venv`, aktifkan dengan `source .venv/bin/activate` (Windows PowerShell memakai `.venv\Scripts\Activate.ps1`), lalu jalankan `python -m pip install -r requirements.txt`.
3. Pasang paket frontend dengan `npm ci` lalu bangun aplikasi dengan `npm run build`.
4. Jalankan `npm start` lalu buka http://127.0.0.1:3820. Untuk memperlihatkan nama host asli, jalankan `npm start -- --tampilkan_domain`.
5. Pada desktop pilih **Muat CSV**, **Muat data contoh**, lalu **Tinjau berikutnya (N)**. Tekan P, B atau R untuk menyimpan dan melanjutkan otomatis. Untuk memeriksa domain Tidak terindikasi, gunakan **Periksa sampel**. Pilih **Ekspor** di header untuk mengunduh kedua CSV. Jika browser menanyakan izin unduhan ganda, izinkan pada situs lokal ini. Untuk CSV sendiri pilih **Pilih CSV** di dialog Muat data.

Untuk tes pengembangan, pasang `httpx` dan `playwright` dengan pip, lalu jalankan `npm run typecheck`, `npm run lint`, dan `npm test`. Saat server aktif, jalankan `python scripts/bukti.py /tmp/radar-bukti-baru`. Untuk mengulang pengukuran crawling melalui jalur impor pengguna, jalankan `python scripts/uji_nyata.py /tmp/radar-nyata-baru`. Gunakan variabel `CHROMIUM_EXECUTABLE` jika Chromium berada di luar /usr/bin/chromium. Skrip menolak menimpa gambar yang ada. Server Python diperlukan untuk menjalankan model lokal. Hosting berkas statis saja tidak menyediakan endpoint pemeriksaan.
