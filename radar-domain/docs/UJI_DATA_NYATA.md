# Impor lokal korpus crawling

Sumber: `hasil_crawling_3000/lanjut/halaman_unik.csv` pada branch yang diuji. Chromium mengunggah file asli melalui **Muat CSV → Pilih CSV**. Tidak ada transformasi CSV sebelum unggah. Server lokal menjalankan pemeriksa lama pada halaman yang diterima. Tangkapan layar memakai alias dan tidak membuka panel teks.

| Kebutuhan | Ditemukan | Perlakuan |
|---|---|---|
| Host atau URL | url, final_url | Ambil hostname dari final_url; gunakan url jika final_url kosong. |
| Teks atau status asli aplikasi | doc, label_aturan | Periksa doc secara lokal. Label_aturan tidak dipakai sebagai prediksi aplikasi. |
| Tanggal opsional | checked, recorded | Ambil checked lalu simpan tanggal kalender dari timestamp ISO. |
| ID opsional | Tidak ditemukan | Gunakan nomor baris data sebagai ID. |
| Encoding | UTF-8 dengan BOM | Header pertama terbaca tanpa BOM. Encoding rusak ditolak dengan petunjuk menyimpan ulang UTF-8. |

| Ukuran | Masukan | Dimuat |
|---|---:|---:|
| Baris halaman | 3.000 | 2.977 |
| Host unik | 2.497 | 2.482 |
| Host dengan satu halaman | 2.492 | 2.477 |

Ukuran file 13.844.576 byte. Seluruh baris mempunyai URL akhir dan doc berisi teks. Tidak ada URL akhir berulang. Sebanyak 23 teks melebihi batas 24.000 karakter. Baris tersebut dilewati sebelum inferensi, dengan peringatan dan jumlah yang dapat dibaca penilai. Sebuah domain boleh memiliki beberapa URL berbeda. Pengujian sintetis terpisah mencakup kolom tidak cocok, URL berulang, field ekstra, host kosong dan ID berulang.

Waktu diukur dari pemilihan file hingga dialog impor tertutup, termasuk penguraian, inferensi lokal dan penyimpanan sesi. Iterasi awal memerlukan 31,86 detik. Skrip `scripts/uji_nyata.py` juga memverifikasi pencarian alias, pemuatan dari 100 menjadi 200 domain, dan panel teks kosong ketika tangkapan disimpan.

Iterasi final memerlukan **24,67 detik** untuk hasil yang sama. Kedua waktu berasal dari sesi Chromium terpisah pada komputer pengujian. Waktu dapat berubah menurut perangkat dan beban lokal.
