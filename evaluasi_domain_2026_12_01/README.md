# Evaluasi lintas domain untuk deteksi promosi judi online

**Penutupan audit pengembangan.** Penilai pertama dan aturan lama sesuai pada 20/24 arsip latih. Empat perbedaan seluruhnya berasal dari enam arsip berlabel awal nonpromosi. Keenam label editorial sesuai dengan penilai pertama. Dasar pembacaan serta kutipan bukti belum tersedia. Data ini tidak digunakan untuk mengukur macro-F1 konfirmasi. [Tabel hasil](audit_agregat.csv) · [Kode audit](audit.py).

Gelombang tambahan mencadangkan sembilan domain yang belum ditemukan pada inventaris lokal maupun daftar domain rekonstruksi historis yang diperiksa. Tiga halaman berhasil diekstrak, empat gagal karena teks tidak mencukupi dan dua respons melampaui batas ukuran. Pemeriksaan komponen terhadap 4.564 halaman menempatkan tiga snapshot pada komponen terpisah. Dua tautan turunan tersimpan dalam antrean. Statusnya calon penilaian prospektif; partisi V9–V11 privat diperlukan untuk konfirmasi independensi. [Checkpoint dan lembar penilaian](Checkpoint_Audit_Prospektif_AES.zip). [Lembar kosong 30 halaman untuk penilai kedua](Validasi_30_Halaman_AES.zip). Penilai kedua menerima lembar kosong saja.

**Audit pengembangan, penilai pertama.** Semua 30 ID memperoleh label manusia: 22 promosi dan 8 nonpromosi. Dari 24 halaman arsip, 2 dinilai nonpromosi; keenam halaman editorial dinilai nonpromosi. Dasar pembacaan (halaman langsung atau snapshot) belum dicatat. Status konfirmasi menunggu penilai kedua. [Excel dan CSV hasil penilaian (ZIP privat)](Hasil_30_Penilai_1_AES.zip)

[Lembar validasi 30 halaman dengan URL asli dan teks snapshot (ZIP privat)](Validasi_30_Halaman_AES.zip)

[Unduh laporan ringkas, PDF 20 halaman](Laporan_Ringkas_Revan_Anthony.pdf) · [Word](Laporan_Ringkas_Revan_Anthony.docx) · [Dashboard sembilan lembar](Dashboard_Laporan.html) · [Notebook dashboard](Dashboard_Laporan_Colab.ipynb)

## 1. Diagnosis

Kontrol V9 dievaluasi ulang dengan empat fold di dalam data pengembangan, dengan skor ambang +0,25. Kumpulan 99 halaman adalah panel uji historis dari 552 halaman uji yang tersedia. Panel itu berbeda dari 180 contoh pengembangan yang menghasilkan angka di bawah. Urutan hipotesis berikut merupakan penilaian metodologis, bukan hasil uji sebab-akibat.

| Urutan | Hipotesis | Pemeriksaan yang membedakannya |
|---|---|---|
| 1 | Contoh yang turut dilatih lebih mudah dikenali. Gaya penerbit, kosakata, dan templat berubah pada grup lain. | Bandingkan hasil latih dan prediksi di luar fold dengan komposisi sumber yang sama. Laporkan hasil menurut genre dan jalur pengambilan. Uji pembanding berbasis sumber hanya sebagai diagnostik. |
| 2 | Ukuran kelompok minoritas memperbesar variasi. Masing-masing fold hanya menahan enam nonpromosi. | Tampilkan empat skor, dukungan per komponen dan hasil jika satu komponen dilepas. Bandingkan versi pada ID identik dan bootstrap selisih berpasangan menurut grup. |
| 3 | Kesalahan label dapat sistematis, misalnya artikel bersponsor dengan ajakan bertaruh atau kutipan iklan di berita. | Minta dua pembaca menilai isi secara buta. Tabulasikan perbedaan terhadap label awal menurut kelas, genre, dan jalur pengambilan. |
| 4 | Kemiripan lintas domain yang tersisa dapat membuat evaluasi terlalu optimistis. | Periksa  pasangan lima kata, templat pendek, salinan lintas penerbit dan teks sindikasi. Kode V11 sudah memblokir grup, domain terdaftar dan hash serta mempelajari kosakata per fold. Adanya gap tidak membuktikan kebocoran. |

| Kontrol V9 | Latih | Grup ditahan | Perbedaan |
|---|---:|---:|---:|
| Fold 1 | 0,9843 | 0,8000 | 0,1843 |
| Fold 2 | 0,9694 | 0,7115 | 0,2578 |
| Fold 3 | 0,9550 | 0,8446 | 0,1104 |
| Fold 4 | 0,9843 | 0,8651 | 0,1192 |
| Rata-rata | 0,9733 | 0,8053 | 0,1680 |

Macro-F1 pada gabungan 180 prediksi di luar fold adalah 0,8058. Sebanyak 17 dari 24 negatif dikenali. Ke-117 negatif V11 adalah jumlah tersedia untuk fit pada versi tersebut. Hanya 24 negatif merupakan anchor penilaian silang kontrol. Varian dengan separuh weak positive mencapai rata-rata grup ditahan 0,8116. Selisih kecil dan pemilihan varian pada data pengembangan tidak mendukung peringkat antarversi yang stabil. Angka 0,8053 menjadi acuan pengembangan sementara.

[Sumber kode, definisi panel dan agregat V9–V11](https://github.com/RevanAnthony/Judol/tree/ee33697369ba53ad63dfc9f85f036f0c0da3c293/pengembangan_v9/uji_kecukupan_v11)

## 2. Rancangan pembagian

| Set | Pengambilan dan pemakaian | Target | Nonpromosi | Asal label |
|---|---|---:|---:|---|
| Latih | Silver V9–V11 yang sah untuk latih, ditambah contoh manusia pengembangan pada sisi latih fold | Sisa sesudah seluruh komponen uji, historis, diagnostik dan validasi disingkirkan | 117 tersedia menurut V11 sebelum audit ulang | Silver atau manusia pengembangan |
| Validasi pengembangan | Tiga fold berkelompok, dua seed tetap; tiap ID manusia menjadi validasi satu kali per seed | ≥186 halaman dari komponen beragam, ≥93 per kelas secara gabungan | ≥93 kelompok secara gabungan; ≥30 di setiap fold sebagai batas awal | Manusia pengembangan, terpisah dari gold |
| Uji akhir prospektif | Daftar calon domain dibekukan sebelum crawl, komponen baru, prediksi dikunci sebelum membuka label | ≥186 halaman dari ≥93 komponen per kelas, kedua kelas wajib hadir | ≥93, diutamakan satu per komponen untuk inferensi utama | Gold manusia, satu kali setelah pembekuan |
| Audit historis V9 | 99 dari 552 halaman uji historis | 99, termasuk 90 promosi | 9, periksa ulang semuanya | Silver historis sampai diverifikasi |
| Diagnostik enam artikel | Pertahankan alokasi sebelum pengambilan. Laporkan hitungan per kasus | 6, seluruhnya negatif | 6 | Silver, deskriptif |

Asumsi desain: unit prediksi ialah halaman; unit independensi yang diupayakan ialah komponen. Sasaran estimasi adalah dua kelas pada domain Indonesia baru dalam kerangka pengambilan yang didokumentasikan. Proporsi lama 62/19/19 bukan batas rancangan. Sisihkan dahulu kelompok yang diperlukan untuk evaluasi. Rekrut hingga kuota kedua kelas dan komponen tercapai dengan aturan kelayakan yang ditulis sebelum melihat prediksi. Catat seluruh URL gagal, abstain, serta penggantian; pilih representatif per komponen dengan urutan acak beku. Jika mengambil semua baris dalam komponen untuk analisis sekunder, tampilkan bobot per halaman dan per komponen. Jangan menganggap dua halaman pada templat sama menambah dua observasi independen.

| Opsi | Penilaian untuk proyek ini |
|---|---|
| Satu pembagian tetap | Murah dan mudah diaudit untuk gold. Sebagai satu-satunya validasi pengembangan, sangat sensitif terhadap beberapa domain. |
| Validasi silang berkelompok berulang | Direkomendasikan untuk pengembangan setelah tersedia label manusia cukup. Tambahkan gold tetap sekali pakai. Tetapkan tiga fold dan seed 19 serta 43. Lapor sebaran per seed tanpa menggabungkan pengulangan menjadi sampel yang lebih besar. |
| Nested grouped CV | Cocok bila perlu menaksir seluruh proses pencarian model tanpa gold eksternal. Fold inner dan outer sama-sama membutuhkan grup minoritas dan biaya fit lebih besar. Tunda sampai dukungan memadai. |

Utamakan stratifikasi label × jenis domain jika setiap sel tersebar pada cukup komponen. Jika sel langka, gunakan label saja, laporkan tabulasi tiap fold serta ketidakseimbangan genre yang tersisa. Tambahkan sumber dan periode sebagai diagnostik. Kode menolak fold yang gagal kuota. Jika dibutuhkan lebar interval ≤20 poin untuk **setiap fold** tanpa asumsi recall, perlukan ≥93 negatif independen per fold, sehingga tiga fold memerlukan ≥279 negatif pengembangan. Target 93 pada tabel hanya berlaku pada validasi gabungan satu seed. Minimum 30 per fold memberi pemeriksaan awal yang lebih murah.

## 3. Kode, manifest dan status eksekusi

- [Pembentukan komponen, deduplikasi dan pembagian](split_grouped.py)
- [Wilson, confusion matrix, bootstrap komponen dan pemeriksaan gold](metrik.py)
- [Uji regresi pembagian dan blokir evaluasi](test_protokol.py)
- [Agregat eksekusi CPU](audit_aktual.json) · [Checkpoint privat terlindungi untuk pemilik](Checkpoint_Evaluasi_AES.zip)

Input CSV privat memakai kolom berikut. Baca semua kolom sebagai string. Jalankan pada Linux/Kaggle CPU dengan pandas, NumPy, scikit-learn dan libpsl. Rekam versi paket, pustaka daftar sufiks, seed, hash input, keluaran, definisi teks serta tanggal reservasi tiap gelombang agar alokasi dapat direproduksi.

| Kolom | Isi |
|---|---|
| id, domain, grup_asal | ID unik; URL/host yang dikonversi ke domain terdaftar termasuk sufiks privat; ID keluarga templat/kelompok lintas situs dari ETL, kosong jika tidak diketahui. Gunakan namespace konsisten antarversi. |
| teks, jenis | Teks isi yang telah dibersihkan dari navigasi, pertahankan snapshot aslinya; jenis domain/genre berdasarkan metadata sampling. |
| label, mutu | promosi, nonpromosi, ragu, atau kosong; mutu manusia, silver atau belum. Hanya kurator independen dapat menetapkan mutu manusia sesudah adjudikasi. |
| reservasi | dev; gold_baru untuk kelompok prospektif yang dicadangkan sebelum observasi; diagnostik untuk enam artikel; historis untuk seluruh komponen yang sudah terekspos dan tidak boleh diambil sebagai gold. |

```bash
python test_protokol.py
python split_grouped.py input_PRIVATE.csv manifest_split_PRIVATE.csv
```

Gabungkan semua partisi dan gelombang, termasuk contoh tanpa label, untuk memeriksa kebocoran. Hubungkan domain, grup lama, hash SHA-256 atas teks ternormalisasi dan pasangan dengan Jaccard ≥0,80 pada himpunan rangkaian lima kata. Indeks terbalik memastikan seluruh pasangan yang memenuhi ambang diperiksa dengan perhitungan eksak. Komponen transitif dibentuk sebelum duplikat identik disisihkan. Pertentangan label pada teks identik atau benturan reservasi ditahan untuk pemeriksaan. Tiap salinan identik hanya berkontribusi sekali. Parafrasa dan templat serupa secara visual bisa lolos.

Manifest privat memuat id, domain, grup, hash, label, mutu, jenis, reservasi, status, set, seed, fold. Silver satu komponen dengan validasi disisihkan pada fold tersebut. Kode menguji nol irisan ID, domain, komponen dan hash antarsisi aktif serta memastikan satu prediksi validasi per ID per seed. Simpan master manifest dan label gold pada evaluator terpisah. Berikan pengembang hanya baris latih/validasi yang diizinkan. Jika data manusia kurang, kode menulis inventaris dengan seed/fold kosong, tanpa membuat skor CV.

**Hasil eksekusi aktual.** Inventaris mencakup 4.484 halaman V4, 72 anggota panel arsip tambahan (termasuk kasus ragu), serta delapan snapshot editorial dari tujuh domain. Hasilnya 4.564 baris, 2.943 komponen, dan 624 pasangan hampir duplikat antarwakil hash. Dari 23 percobaan mengambil halaman, delapan sukses; dua tautan turunan masih menunggu. Satu snapshot editorial tersambung ke data historis; tujuh menjadi calon latih sementara. Angka tersebut bukan tambahan untuk 42 nonpromosi arsip pada panel V4. Tiga puluh dua calon arsip latih dan delapan halaman editorial disiapkan pada lembar telaah. Lembar ini belum berlabel manusia. Tidak tersedia manifest privat V9–V11 untuk audit semesta ID V11 atau prediksi per grupnya. Sebelum ketujuh calon digunakan, gabungkan manifest V9–V11 dan ulangi pemeriksaan. Cabang 'CV siap' diuji terpisah pada fixture; data penelitian aktual belum memiliki fold manusia atau gold yang dapat dinilai.

**Kontrak fit.** Bekukan daftar ID per komponen sebelum eksperimen; gunakan hanya baris dengan set=latih pada seed/fold yang bersangkutan untuk fit kosakata, normalisasi statistik, seleksi fitur, bobot dan model. Keluarkan juga teks tanpa label dari grup validasi untuk fit kosakata. Gunakan pipeline sklearn agar transformasi dipelajari setelah pemisahan. Seleksi representasi, class weighting, hyperparameter dan threshold memakai prediksi validasi manusia dalam pengembangan saja. Jika nanti membandingkan banyak konfigurasi, gunakan inner grouped CV di sisi latih, atau nyatakan skor pemilihan sebagai validasi dan gunakan gold beku untuk konfirmasi. Catat ID seluruh fit, tegaskan `fit_ids <= train_ids`, serta `fit_ids.isdisjoint(held_ids | gold_ids | diagnostic_ids)`. Uji kegagalan untuk subdomain, rantai grup lintas domain, duplikat bertentangan dan silver yang bertumpang tindih dengan gold. Jangan menyeimbangkan kelas sebelum split. Bekukan hash model, konfigurasi, manifest dan daftar ID penilaian. Evaluator memeriksa kesamaan himpunan prediksi dan gold dengan `report_gold`.

## 4. Pelaporan dan ketidakpastian

Laporkan matriks dengan baris acuan dan kolom prediksi dalam urutan nonpromosi, promosi. Sertakan dukungan setiap kelas, jumlah grup, precision/recall per kelas, macro-F1, skor latih, skor grup ditahan dan selisih. Untuk OOF, tampilkan rata-rata fold serta skor atas gabungan prediksi satu kali per ID per seed. Simpangan antar-seed bukan interval populasi. Untuk membandingkan model pada set identik, bootstrap selisih dengan menarik grup yang sama untuk kedua model.

| V9 historis, n=99 | Diprediksi nonpromosi | Diprediksi promosi |
|---|---:|---:|
| Acuan nonpromosi | 9 | 0 |
| Acuan promosi | 3 | 87 |

| Kelas | Precision (Wilson 95%) | Recall (Wilson 95%) |
|---|---|---|
| Nonpromosi | 9/12 = 75,0% (46,8–91,1%) | 9/9 = 100% (70,1–100%) |
| Promosi | 87/87 = 100% (95,8–100%) | 87/90 = 96,7% (90,7–98,9%) |

Macro-F1 historis 0,9201. Agregat V9 melaporkan interval bootstrap 0,8166–1,0000. Untuk recall 9/9, interval binomial eksak adalah 66,4–100%, sedangkan Wilson menghasilkan 70,1–100%. Bootstrap empiris pada sembilan keberhasilan sempurna dapat berulang kali menghasilkan 100%; interval itu mengabaikan kemungkinan gagal pada domain lain. Pada kontrol di luar fold, 17/24 menghasilkan Wilson 50,8–85,1%. Angka gold baru belum tersedia.

**Asumsi ukuran sampel.** Pada titik terburuk p=0,5, lebar Wilson dua sisi 95% adalah z/√(n+z²), dengan z=1,96. Agar lebarnya ≤0,20 diperlukan n≥93 unit independen untuk penyebut metrik. Contoh 15/30 memberi lebar 33,7 poin; contoh 46/93 memberi 39,5–59,4%, lebar 19,9 poin. Ini perencanaan recall; penyebut precision adalah jumlah prediksi untuk kelas tersebut, yang baru diketahui setelah pengujian. Korelasi intragrup mengurangi ukuran efektif. Jika beberapa halaman per komponen tetap dipakai, tampilkan juga interval bootstrap per komponen dan lakukan estimasi ulang kebutuhan grup. Ketika panel dibuat seimbang secara sengaja, precision dan macro-F1 bergantung pada komposisi tersebut. Untuk klaim operasional, catat probabilitas sampling atau sediakan panel terpisah yang merefleksikan prevalensi sasaran.

Untuk macro-F1, resampling seluruh komponen dengan pengembalian 5.000 kali dan gunakan persentil 2,5/97,5. Catat jumlah pengulangan yang memiliki kedua kelas; jika banyak yang kehilangan satu kelas atau hanya ada sedikit komponen, laporkan interval sebagai tidak stabil. Jalankan pada prediksi model beku. Interval bersyarat pada cakupan pengambilan dan label. Agregat confusion matrix tanpa keanggotaan grup tidak cukup untuk menghitung ulang interval ini.

## 5. Risiko dan urutan pekerjaan

1. Dua penilai manusia memeriksa ulang semua sembilan nonpromosi historis, buta terhadap label awal dan prediksi. Audit tambahan atas sebagian promosi diperlukan untuk menemukan nonpromosi yang sebelumnya salah diberi label promosi. Apabila isi bersponsor berisi ajakan bermain atau transaksi, gunakan bukti ajakan; untuk berita yang mengutip kalimat promosi, identifikasi siapa yang menawarkan kepada siapa. Catat ragu jika bukti kurang, kutipan pendukung serta alasan. Laporkan persetujuan mentah, Cohen κ, perselisihan per kelas, dan hasil adjudikasi penilai ketiga. Verifikasi ulang historis tidak mengubah status paparan.
2. Rekrut domain baru dari beberapa jalur, termasuk berita, penindakan, edukasi, cek fakta, komersial nonjudi, dan arsip informatif satu jalur dengan promosi. Masukkan hard negative berbahasa iklan, pertahankan penyebut kandidat/gagal/lolos menurut strata. Hindari pengayaan hanya dari jurnal OJS. Untuk gold, bekukan daftar sebelum crawl dan periksa overlap dengan seluruh arsip, termasuk V9–V11. Kumpulkan kedua kelas. Tandai evaluasi dengan <30 negatif sebagai deskriptif.
3. Audit acak berstrata 20–30% silver latih menurut kelas awal, sumber dan gelombang. Tambah audit tersendiri atas seluruh kasus ragu, label berselisih dan artikel bersponsor. Hitung matriks silver vs konsensus, tingkat kesalahan per strata serta estimasi tertimbang menurut ukuran populasi strata untuk sampel probabilitas. Jangan gabungkan temuan dari kasus ragu terpilih ke tingkat galat populasi tanpa bobot inklusi.
4. Sesudah dukungan manusia memadai, jalankan evaluasi berkelompok. Class weighting atau regularisasi dapat dibandingkan pada sisi pengembangan. Laporkan selisih berpasangan, false positive pada arsip informatif, dan ketidakpastian sebelum mempertimbangkan perubahan model. Sampai saat itu, pertahankan kontrol V9 dan bedakan hasil historis, diagnostik dan konfirmasi.

## Cakupan bahasa pada pengumpulan

Pada pengembangan V4, penelusuran Crossref memakai kueri dan pola judul berbahasa Indonesia. Tidak ditemukan pemeriksaan bahasa eksplisit atas isi setiap halaman pada alur tersebut. Untuk alur Google Custom Search terdahulu, [Judol_Web_Crawling_2000_Kaggle.ipynb](../arsip/notebook/Judol_Web_Crawling_2000_Kaggle.ipynb) menetapkan `lr="lang_id"` pada permintaan API. Parameter ini membatasi hasil pencarian menurut bahasa di Google. [Judol_Web_Only_Kaggle_V5.ipynb](../arsip/notebook/Judol_Web_Only_Kaggle_V5.ipynb) memakai pembatas yang sama pada jalur Custom Search, sementara jalur Serper mengirim parameter lokal `gl` dan `hl`. Pada [notebook multisumber](../arsip/notebook/Judol_Multisource_Kaggle_V4_1.ipynb), operator `lang:id` berlaku pada kueri X. Kode historis ini menjelaskan konfigurasi masing-masing jalur. Untuk menetapkan cakupan aktual suatu gelombang diperlukan log sumber pengambilannya.

## Ekspor riwayat untuk uji lapangan

[Unduh riwayat parsial terenkripsi](Riwayat_Parsial_AES.zip). CSV privat memuat 4.567 ID unik dengan teks, domain dan set: 4.484 halaman V4, 72 anggota panel arsip tambahan, delapan editorial, serta tiga snapshot prospektif. Partisi V4 mengikuti arsip V4. Inventaris ini belum mencakup seluruh versi lama atau enam diagnostik V11. Jika menggunakannya untuk pilot, tandai independensi sebagai belum diverifikasi.

Ekspor sumber untuk enam artikel adalah `pengembangan_v9/hasil/uji_kecukupan/dataset_v11_PRIVATE.csv` pada mesin pembuat eksperimen (lokasi default saat dijalankan dari folder pengembangan_v9). Filter `split == "stress_baru"`; harus ada enam ID unik dengan teks. Sumber audit masukan ialah `hasil/uji_kecukupan/audit_crossref_PRIVATE.csv` dengan `blok == "stress_baru"`. [Kode penulis ekspor](https://github.com/RevanAnthony/Judol/blob/ee33697369ba53ad63dfc9f85f036f0c0da3c293/pengembangan_v9/uji_kecukupan_v11.py#L176-L177). Untuk inventaris lengkap, rekonsiliasi semua versi dan panel; pertahankan ID per versi, beri enam artikel beku nilai set diagnostik tepat sekali, serta petakan validation/test menjadi validasi/uji. [Skema dan pemeriksaan crawler](https://github.com/RevanAnthony/Judol/blob/f57a051504f8d0cefdabf7e009a2f271cb3ef64b/crawl_tambahan/README.md).
