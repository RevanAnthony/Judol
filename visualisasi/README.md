# Kandidat diagram laporan klasifikasi

Buka [pratinjau A4 dengan caption](pratinjau_laporan.pdf), [galeri 20 gambar](galeri.png) atau [caption dan sumber data](captions.csv). PNG dan SVG tersedia di [pilihan/](pilihan/), sedangkan tabel untuk Tableau tersedia di [data/](data/). [Tabel nama situs, label, dan merek](situs_dan_merek.md) mendampingi gambar 08 dan 13.

## Rekomendasi untuk laporan

1. **15 · Matriks konfusi panel gabungan.** Empat sel memperlihatkan langsung bahwa semua lima kesalahan berasal dari kelas promosi.
2. **16 · Recall dan precision per kelas.** Penyebut dan interval menempatkan hasil tiap kelas dalam konteks ukuran sampelnya.
3. **17 · Macro-F1 dua panel.** Ketidakpastian kedua panel baseline terlihat, dengan skor V9 ditempatkan pada panel terpisah.
4. **14 · Macro-F1 per fold.** Empat pasangan memperlihatkan variasi antara skor dalam fold dan skor grup yang ditahan.
5. **04 · Alokasi dan irisan.** Jumlah aktif dan irisan menjelaskan perubahan cakupan sejak peruntukan dibekukan.
6. **07 · Rasio terhadap promosi.** Sisi latih dan cakupan termasuk uji memakai penyebut yang sama, yaitu 701 promosi.
7. **18 · Batas bawah Wilson.** Kurva memperlihatkan kenapa recall sempurna pada sampel kecil tetap memiliki ketidakpastian.

## Reproduksi

Dari akar repositori, gunakan Python 3.11+, Matplotlib 3.10+, pandas, numpy dan Pillow. Render memakai CSV yang sudah tersedia.

```sh
python visualisasi/buat_gambar.py
```

Untuk ikut menyusun PDF A4, pasang ReportLab lalu jalankan `python visualisasi/buat_gambar.py --pratinjau_pdf`.

Untuk membangun ulang data turunan dari input asli, ambil ref handoff `ee33697369ba53ad63dfc9f85f036f0c0da3c293` (misalnya dengan `git fetch origin pengembangan/v9-handoff`). Tambahkan dependensi joblib, scikit-learn 1.8.0 dan tldextract. Gunakan kedua snapshot penuh lokal yang cocok dengan ledger ronde 1 dan ronde 2.

```sh
python visualisasi/ambil_data.py \
  --snapshot-ronde1 /lokal/kandidat_gabungan.csv \
  --snapshot-ronde2 /lokal/snapshot_ronde2.csv
```

Gambar 08 dan 13 menampilkan nama situs yang diterbitkan pada tabel pendamping. Untuk membuka pemetaan lokal lainnya, gunakan `python visualisasi/buat_gambar.py --tampilkan_domain`. Mode ini memerlukan `visualisasi/_private/peta_domain.csv` dan menyimpan hasil di `_private/`.

## Font dan asumsi

- **Font.** Titillium Web dipakai pada hasil yang dipublikasikan. `fonts/` memuat `TitilliumWeb-Regular.ttf`, `TitilliumWeb-SemiBold.ttf`, `TitilliumWeb-Bold.ttf`, dan `TitilliumWeb-Italic.ttf` dari Google Fonts beserta lisensi OFL. Jika berkas tidak ada, renderer mencetak peringatan dan memakai DejaVu Sans. SVG memakai jalur font agar dapat ditampilkan tanpa instalasi font.
- **Palet.** Revisi warna mengambil empat nilai dari logo Pradita pada PDF referensi pengguna. Hijau `#0E6333` untuk nonpromosi, oranye `#F26E21` untuk promosi, kuning `#F2D30F` untuk aksen, dan merah `#EC1C24` untuk kesalahan atau irisan. Abu tetap dipakai untuk elemen netral. Pola, bentuk penanda, dan label mendukung tampilan hitam-putih.
- **Cakupan.** Gambar 05 dan 07 adalah subtotal dengan acuan 701 promosi V11. Gambar 06 menggabungkan tiga angka fit historis dan dua angka lintas peruntukan setelah penambahan manual. Gambar 08–09 menggambarkan populasi OOF yang dapat direkonstruksi, sedangkan gambar 10 dan 20 menggunakan 181 snapshot manual gabungan.
- **Model.** Gambar 11 memakai koefisien baseline publik untuk fitur potongan karakter, termasuk spasi yang diberi tanda titik tengah. Gambar 20 memakai vektorisator yang sudah tersimpan dan PCA untuk visualisasi. Tidak ada classifier yang dilatih, disetel, atau dipakai untuk membuat prediksi baru. Ambang pada gambar 13 adalah sigmoid dari skor keputusan tetap +0,25.
- **Gambar pengganti.** Gambar 19 menggunakan hasil anotasi sesuai alokasi. Histogram probabilitas panel penuh memerlukan probabilitas untuk semua 70 halaman. Repo hanya menyimpan probabilitas lima kesalahan pada panel itu.
- **Selisih konteks.** Tidak ada selisih substantif pada angka yang dapat diperiksa. Nilai 0,973 dan 0,805 adalah pembulatan dari 0,973275 dan 0,805331. Interval bootstrap ronde 2 saja, 0,8083–0,9790, ditambahkan dari JSON karena konteks hanya menyebut Macro-F1 ronde 2.

- **Hierarki visual.** Referensi terutama berupa tabel dan rumus dalam laporan. Titillium Web Bold digunakan untuk angka utama, nama tahapan, dan penanda “Gambar N.” di bawah plot. Isi caption, tick, kategori, dan penjelasan memakai Regular, dengan Italic untuk istilah yang sudah ditandai pada CSV. File PNG dan SVG tetap tanpa judul internal.
