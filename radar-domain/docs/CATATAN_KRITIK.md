# Dua putaran tinjauan

| Aspek | Putaran pertama | Perubahan dan pemeriksaan akhir |
|---|---|---|
| Hierarki | Titik kecil sesudah nama merek bersaing dengan simbol radar. Pada ponsel jumlah halaman muncul lagi tepat di bawah frasa “1 dari 1 halaman promosi”. | Titik dekoratif dihapus. Pada layar sempit, jumlah yang telah tercantum di kelompok satu atau dua halaman hanya ditampilkan sekali. |
| Komposisi | Empat kategori berurutan di bawah bilah tampak seperti satu kalimat panjang. | Pemisah titik tengah dan jarak antarkategori membantu membedakan nilai saat baris membungkus. Warna dilengkapi label, ikon dan pola pada bilah. |
| Jarak dan fokus | Nama merek pada desktop mempunyai tinggi klik 34,5 px. | Target diperbesar menjadi sekurangnya 44 px. Pembukaan detail melalui Enter, fokus tombol Tutup, dan Escape diuji. |
| Bukti pada ponsel | Tangkapan satu halaman penuh dapat menyertakan latar di bawah panel detail yang tingginya satu layar. | Detail ditangkap sebesar viewport. Tampilan lain menggunakan tangkapan halaman penuh agar bagian bawah terbaca. |
| Umpan balik | Pesan muat CSV masih muncul pada halaman lain. | Pesan keberhasilan muat dibatasi ke Radar. Ringkasan menampilkan hasil sesi setelah keputusan disimpan. |

Masing-masing putaran berisi enam tampilan pada lebar 1440 dan 390 px. Ukuran 360 px juga diuji untuk luapan horizontal. Pengukuran warna teks aktif terhadap latar pada enam tampilan contoh menghasilkan rasio minimum 7,11:1. Perlakuan perangkat bantu di luar Chromium belum diaudit.

## Pengujian

- Radar lulus build produksi, pemeriksaan tipe, lint, tiga tes logika CSV/agregasi dan tiga tes API. Hasil pemeriksaan lokal dicocokkan dengan keluaran langsung modul lama.
- Playwright memeriksa impor valid dan gagal, keempat status, penyimpanan keputusan sesudah reload, dua unduhan, domain anonim, urutan tanggal, font lokal dan batas ukuran layar. Permintaan jaringan selama skenario hanya menuju origin aplikasi.
- ContentGuard lulus build, pemeriksaan tipe, lint, enam tes Python, tes isolasi akses, dan dua tes Playwright. Skrip bukti lama untuk enam tampilan serta empat kondisi pemeriksaan juga lulus pada desktop dan ponsel. Bukti ulang aplikasi lama disimpan di direktori sementara.
- Vite memberi pemberitahuan bahwa lokasi font diselesaikan saat runtime dan direktif pustaka ikon diabaikan saat bundling. Browser memuat font dari server lokal. TestClient Python memberi pemberitahuan deprecasi adaptor httpx.

## Putaran 3 · satu layar kerja

Bukti awal dan final tersedia di [folder putaran 3](../screenshot/putaran-3/). Setiap iterasi mencakup tujuh keadaan pada lebar 1440 dan 390 px. Playwright juga memeriksa lebar 360 px, target kontrol minimal 44 px, fokus keyboard, simulasi impor, empat pintasan tindakan, urungkan, serta dua unduhan CSV.

| Temuan pada iterasi awal | Revisi final |
|---|---|
| Pada ponsel, tombol Berikutnya terpisah jauh dari keputusan di bagian bawah panel. | Berikutnya ditempatkan di samping umpan balik pada area keputusan tetap. Tombol keputusan diperbesar menjadi minimal 48 px. |
| Titik di belakang logo menambah elemen visual tanpa menjelaskan fungsi. | Titik dekoratif dihapus. Ikon dan teks status tetap terbaca. |
| Notifikasi sementara menutupi salah satu baris pada tangkapan pertama. | Tangkapan utama menunggu notifikasi hilang. Banner contoh tetap tampil. |
| Sebelum data dimuat, tombol tinjau dinonaktifkan. | Keadaan kosong menunjuk langsung ke Muat data. Dialog menjelaskan ukuran dan kolom yang diperlukan. |

Uji tugas Chromium menghitung klik tepercaya dari halaman kosong: **Muat data → Muat data contoh → Tinjau berikutnya → Bukan promosi → Ekspor**. Kedua CSV diterima setelah **lima klik**, dengan penanda tidak buta, selisih, ID dan waktu di berkas halaman. Ini pengujian alur dengan skrip. Kemudahan penggunaan oleh penilai baru belum diukur melalui studi pengguna.

Build, tipe, lint, empat tes logika dan tiga tes API Radar lulus. Skenario browser mencakup perbedaan kategori sebelum dan sesudah sepuluh keputusan, buka baris melalui Enter, tombol P/B/R/N/Z, Esc, dan pemulihan sesi setelah reload. Rasio kontras terkecil di antara pasangan warna teks sekunder, label dan ikon status yang diperiksa adalah 6,42:1. Tes lama mencakup alur Radar pada versi tag serta build, tipe, lint, API, isolasi akses dan dua skenario browser ContentGuard.
