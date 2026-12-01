# Laporan pengumpulan ronde 2

| Jalur | URL dicoba | Gagal ambil | Gagal saring | Duplikat | Lolos crawl | Masuk manifest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nonpromosi | 185 | 63 | 14 | 0 | 108 | 108 |
| Promosi | 60 | 27 | 1 | 1 | 31 | 30 |
| **Total** | **245** | **90** | **15** | **1** | **139** | **138** |

| Peruntukan beku | Kandidat | Domain unik |
| --- | ---: | ---: |
| uji_baru_np | 24 | 24 |
| uji_baru_promosi | 30 | 30 |
| latih | 84 | 84 |

Pencarian web menyumbang 124 kandidat, Crossref 13 dan seed kurasi 1. Sebelas kueri Crossref menerima HTTP 429. Jalur alternatif memungkinkan target volume percobaan tercapai. Sebanyak 45 dari 108 kandidat nonpromosi (41,67%) memiliki penanda hard negative. Sumber nonpromosi terdiri dari 87 berita atau ulasan, 17 jurnal edukasi dan empat dokumentasi atau edukasi. Bentuk promosi yang terwakili menurut jalur URL adalah 23 landing dan tujuh ulasan atau afiliasi. Artikel bersponsor dan iklan terselubung belum terkonfirmasi sebagai subkategori terpisah.

Domain dan teks diperiksa berdasarkan riwayat yang terbuka. Tidak ada domain berulang pada 245 percobaan atau 138 alokasi. Pemeriksaan Git membaca 353 berkas/anggota arsip. Manifest privat dan enam diagnostik yang belum dapat dibaca membuat domain tetap berstatus `BELUM_DICEK_PENUH`. Satu kandidat promosi cadangan belum dialokasikan.

Rasio aktual sebelum anotasi ronde 2 adalah **249/701 (35,52%)** untuk seluruh peruntukan dan **228/701 (32,52%)** untuk sisi latih. Diperlukan 53 persetujuan N dari 84 calon latih untuk mencapai 281 pada sisi latih. Semua kolom keputusan masih kosong. Evaluasi menunggu keputusan manual, dan tidak ada skor model dalam proses pengumpulan. Uji logika penggabungan mencakup penolakan R, N pada calon uji promosi, dan irisan tambahan. V11 asli tidak ditemukan dan evaluasi akan memakai baseline beku. Seluruh label ronde 2 akan berasal dari satu penilai.

[Ringkasan angka](ringkasan_crawl.json) · [Lembar buta](anotasi_ronde2.csv)
