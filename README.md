# Analisis Pola Promosi Judi Online Lintas Situs Web Berdasarkan Isi Pesan dan Nama Merek

Penelitian ini menelaah cara halaman web menawarkan judi online, pengulangan teks lintas situs, dan sebaran nama merek. Halaman pada domain perguruan tinggi Indonesia dibahas sebagai studi kasus jika isi dan afiliasi domainnya dapat diperiksa.

## Posisi penelitian per 28 November 2026

Analisis awal menggunakan 2.000 URL akhir unik dari CSV pengambilan lama. Sebanyak 1.991 rekaman berasal dari indeks urlscan dan sembilan dari Google News serta penerbit. Satu kueri menyumbang 1.848 rekaman. Angka berikut menggambarkan sampel dengan cara pengumpulan tersebut.

| Pertanyaan | Hasil yang tersimpan |
|---|---|
| Penawaran apa yang sering muncul? | Dari 1.156 halaman yang masuk analisis promosi, 719 memuat klaim tepercaya, 481 memuat bonus atau hadiah, dan 430 memuat janji atau kemudahan menang. Satu halaman dapat memuat beberapa pola. |
| Seberapa sering teksnya berulang? | Dari 1.099 halaman yang layak dibandingkan, 63 memiliki pasangan lintas situs. Ditemukan 74 pasangan pada ambang Jaccard 0,75. Sebanyak 57 pasangan juga memiliki potongan penawaran yang sama setelah nama merek disamarkan. |
| Bagaimana sebaran nama merek? | Notebook mengenali 643 usulan nama utama pada 968 halaman. OLXTOTO muncul di 23 situs dan ALEXISTOGEL di 14 situs. Identitas pengelola memerlukan bukti tersendiri. |
| Apa yang ditemukan di domain kampus? | Satu rekaman ditelaah. Isi salinan halaman menonjolkan kemudahan deposit dan bonus. Tanggal pemeriksaan, ringkasan bukti, dan rujukan institusi tersimpan di tabel studi kasus. |

Sebagian besar label dan nama merek masih berasal dari aturan otomatis. Baru **satu halaman** yang diberi label promosi melalui pembacaan khusus pada notebook aktif. Uji crawler baru sudah berhasil mengambil **empat halaman**. Hasil uji kecil ini disimpan terpisah dari analisis 2.000 URL.

## Berkas yang dipakai

| Berkas atau folder | Kegunaan |
|---|---|
| [Notebook utama](Pola_Promosi_Judi_Online_Lintas_Situs.ipynb) | Crawling, penyaringan, pola promosi, kemiripan teks, merek, studi kasus, dan tiga diagram. |
| [CSV utama](data/hasil_deteksi_web.csv) | Masukan asli yang menghasilkan angka di atas. |
| [Hasil eksplorasi](hasil_pola_promosi/csv_6c7b12013de2/eksplorasi) | Diagram PNG, tabel hasil, pasangan teks, bukti, dan ringkasan angka. |
| [Hasil yang sudah ditelaah](hasil_pola_promosi/csv_6c7b12013de2/terverifikasi) | Hasil khusus untuk halaman dengan label hasil pembacaan. |
| [Tabel penelaahan](hasil_pola_promosi/csv_6c7b12013de2/review_halaman.csv) dan [koreksi](hasil_pola_promosi/csv_6c7b12013de2/koreksi.csv) | Sumber bukti per halaman dan tempat menyimpan koreksi berdasarkan ID serta versi isi. Catatan pembacaan kasus kampus awal juga ada dalam notebook. |
| [Uji pengambilan baru](hasil_pola_promosi/crawl_sampel_01) | Empat halaman, asal kueri, waktu, hasil analisis, dan antrean SQLite yang dapat dilanjutkan. |
| [Data historis asli](data/historis) | Dua ekspor web lain masing-masing berisi 2.000 baris. Ada juga 30 rekaman percobaan terdahulu di X. Ketiganya disimpan untuk penelusuran riwayat. |
| [Notebook terdahulu](arsip/notebook) dan [paket hasil asli](arsip/Hasil_Uji_Pola_Promosi.zip) | Versi dari percobaan sebelumnya, termasuk V5 dan V7, serta salinan ZIP hasil pengujian. |

Kedua ekspor web historis saling berkaitan. Seluruh 2.000 baris pada `dataset_web_valid.csv` cocok dengan kolom yang sama di `audit_semua_PRIVATE.csv`. Kolom label, nama, dan catatan manual pada ekspor audit masih kosong. Dari URL akhir pada ekspor historis, 1.865 juga terdapat dalam CSV utama. Menjumlahkan baris ketiga berkas akan menghitung banyak halaman lebih dari sekali.

## Melanjutkan dari workspace baru

1. Jalankan `git clone https://github.com/RevanAnthony/Judol.git`, lalu masuk ke folder `Judol`. Tabel dan gambar tersimpan dapat langsung dibuka.
2. Untuk menjalankan ulang analisis, gunakan Python 3.11 dan jalankan `python -m pip install -r requirements.txt`. Buka notebook utama melalui `jupyter lab`. Dengan `MODE = "csv"`, **Run All** membaca CSV di folder `data` dan membuat kembali hasil eksplorasi. Diagram khusus hasil pembacaan dapat dibuat kembali dengan `HANYA_TERVERIFIKASI = True`.
3. Untuk mengambil halaman baru, gunakan `MODE = "crawl"`. Nama `sampel_01` melanjutkan antrean uji yang tersimpan. Untuk memulai periode pengamatan baru, ganti `NAMA_PENGAMBILAN`, misalnya menjadi `sampel_02`. Batas awal 300 alamat kandidat, maksimal 30 pembacaan baru per eksekusi. Tanggal dan kueri tersimpan bersama hasil.
4. Untuk melanjutkan penelaahan, pilih halaman pada tabel penelaahan, isi ID, versi, dan koreksinya di `koreksi.csv`, lalu jalankan ulang bagian koreksi hingga diagram. Simpan perubahan tabel koreksi dan hasil pengambilan ke Git agar tersedia di workspace berikutnya.

**Pekerjaan yang masih terbuka** adalah memperluas pengambilan di luar empat halaman uji, memeriksa sampel nama merek dan label promosi, serta membaca pasangan teks untuk membedakan pengulangan isi penawaran dari pengulangan menu. Saat melaporkan hasil, bedakan jumlah halaman, pasangan halaman, host, dan situs.
