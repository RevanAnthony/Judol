# Dashboard klasifikasi konten promosi

Buka [notebook di Colab](https://colab.research.google.com/github/RevanAnthony/Judol/blob/codex/dashboard-colab/visualisasi/colab/dashboard_visualisasi.ipynb) lalu pilih **Runtime → Run all**. Dari folder ini, jalankan `python buat_dashboard.py` untuk regenerasi lokal. Skrip memerlukan Matplotlib. Atur `TITILLIUM_FONT` ke lokasi TTF Titillium Web jika tersedia. Notebook mencoba mengambil font dari Google Fonts dan mencetak nama font yang dipakai.

`dashboard_utama.png` berukuran 5.760 × 3.600 piksel pada 300 dpi (16:10). Kanvas terpadu ditujukan untuk layar dengan zoom. Jika gambar utuh diperkecil ke lebar 6,3 inci, tulisan efektif turun di bawah 9 pt. Versi panel tunggal 6,3 × 3,6 inci menggunakan ukuran tulisan minimal 9 pt dan tersedia sebagai PNG dan SVG beserta caption dan dua kalimat insight per grafik.

## Rekonsiliasi sumber

Snapshot diagram PR #3 dicatat dengan URL per baris di `data_dashboard.csv`. Tidak ada angka acuan yang dipakai tanpa sumber. Persentase, total, interval Wilson, dan selisih V9 dihitung ulang dari agregat. Data terbitan hanya berisi agregat.

- `gambar_05.csv` dan laporan evaluasi ronde 2 mencatat 701 promosi dan 228 nonpromosi pada sisi latih proyek. Angka 272 mencakup nonpromosi uji. Ukuran sisi latih proyek dan ukuran latih baseline publik punya definisi yang berbeda.
- `gambar_06.csv` mencatat 81, 104, dan 117 untuk fit V9–V11. Nilai kumulatif 249 dan 272 mencakup peruntukan uji, sehingga titik terakhir grafik ini memakai agregat sisi latih 228 dari `gambar_05.csv`.
- `gambar_03.csv` merangkum gelombang 182 URL, 104 kandidat baru, serta 170 kandidat gabungan yang menyisakan 132 sesudah pemeriksaan 38 irisan. Laporan dan log ronde 2 mencatat 245 percobaan dan 138 kandidat lolos untuk proses berbeda. Persentase kandidat baru memakai 182 sebagai penyebut. Persentase irisan dan aktif memakai 170.
- Artefak metrik ronde 2 mengonfirmasi confusion matrix 44, 0, 5, 21 dan skor Macro-F1 0,8977889 serta 0,9199268. Bootstrap per domain untuk ronde 2 saja 0,8083442–0,9790329 dan untuk panel gabungan 0,8444444–0,9832175. Selisih angka yang tampak dari acuan di lampiran berasal dari pembulatan.
- Kontrol V9 memakai rata-rata 0,973275 dan 0,805331. Gunakan skor grup ditahan sebagai acuan generalisasi V9. Baseline memakai model, data, dan protokol berbeda.

[Sumber evaluasi ronde 2](https://github.com/RevanAnthony/Judol/blob/2c954726f8ef94844a5f7cb8ba400102ac20b4af/crawl_tambahan/ronde2/evaluasi_uji/laporan_ronde2.md) · [Log cakupan ronde 2](https://github.com/RevanAnthony/Judol/blob/2c954726f8ef94844a5f7cb8ba400102ac20b4af/crawl_tambahan/ronde2/ringkasan_crawl.json)

## Pemeriksaan visual

1. Periksa dashboard dan delapan panel PNG berdampingan. Judul pertumbuhan terlalu dekat dengan KPI, label kiri grafik crawling dan metrik kelas terlalu dekat dengan tepi, dan anotasi irisan melintasi label nilai. Semua proporsi dimulai dari nol.
2. Tambah margin kiri dan jarak dari KPI. Periksa hasil render kedua serta caption, langsung dari dashboard dan montase seluruh panel. Ubah anotasi crawling agar menyorot URL yang lolos, beri ruang untuk titik pada nilai 1, dan tulis batas bootstrap di panel Macro-F1. Warna diperkuat dengan pola, label, dan posisi.

## Verifikasi

Notebook dieksekusi dari atas ke bawah di kernel Jupyter lokal berbasis CPU. Keluaran tertanam. Titillium Web berhasil dimuat. Dashboard dan grafik tunggal dirender ulang lewat skrip terpisah. Mode unggah manual memakai fasilitas Colab dan belum diuji di sesi Colab yang di-host Google.
