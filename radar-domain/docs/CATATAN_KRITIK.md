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
