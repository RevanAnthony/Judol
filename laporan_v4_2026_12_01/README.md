# Evaluasi Regresi Logistik dengan Fitur TF-IDF untuk Deteksi Promosi Judi Online pada Halaman Web

**Revan Anthony · 2410102002 · Universitas Pradita**

[Unduh laporan PDF](Laporan_V4_Revan_Anthony.pdf) · [Unduh naskah Word](Laporan_V4_Revan_Anthony.docx)

Laporan V4 mencakup 29 halaman, 15 referensi jurnal terbitan 2023–2026, alur penelitian delapan tahap, delapan lembar visualisasi dan satu awan kata historis. Hasil utama berasal dari 224 halaman yang dipisahkan dari pelatihan dan pemilihan model. Sebanyak 70 dari 72 promosi terdeteksi. Dari 152 halaman nonpromosi, 40 keliru ditandai. Seluruh 40 berasal dari sumber arsip. Macro-F1 pada seluruh panel mencapai 0,8057 dan pada subset arsip dua kelas mencapai 0,4281. Label rujukan diperoleh melalui anotasi otomatis oleh model bahasa dan belum diadjudikasi oleh penilai manusia.

Pada uji tambahan terhadap 62 halaman arsip, macro-F1 naik dari 0,5070 menjadi 0,5169. Dua lembar bisnis menerjemahkan hasil menjadi jumlah peringatan yang diperiksa serta promosi yang terlewat. [Kode dan hasil uji tambahan](eksperimen_tambahan/README.md)

| Berkas | Penggunaan |
|---|---|
| [Dashboard Colab](Dashboard_Laporan_Colab.ipynb) | Jalankan semua sel untuk menghasilkan delapan lembar visualisasi dan dashboard terpadu dari agregat yang sudah tertanam. |
| [Dashboard HTML](Dashboard_Laporan.html) | Unduh berkas, buka dalam peramban, lalu pilih lembar pada menu tampilan. |
| [Notebook penelitian dan metrik](../pengembangan_v4_2026_11_30/README.md) | Telusuri cara pembentukan korpus, pembagian kelompok, pemilihan model, audit sumber, serta eksperimen lanjutan. |

PDF dan Word mengikuti susunan format mata kuliah. Bukti pengumpulan per halaman dan data bersih tersedia dalam checkpoint privat untuk replikasi dan penyerahan terbatas. Repositori memuat hasil agregat.

[Presentasi 10 slide](Presentasi_Penambangan_Data.pptx) · [Draf substansi artikel](Draf_Artikel_Penambangan_Data.docx) · [Data penelitian terenkripsi](../data_penelitian_terenkripsi/README.md) · [Pedoman dan hasil rekonsiliasi](../lanjutan_rubrik/README.md). Bagian 3.6.2 melaporkan hasil V6 pada korpus rekonstruksi tersendiri.
