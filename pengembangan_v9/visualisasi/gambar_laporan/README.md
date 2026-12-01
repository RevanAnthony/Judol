# Visualisasi untuk isi laporan

[Buka notebook 20 diagram dengan insight dan caption](20_diagram_v9.ipynb)

## Galeri ringkas 10 gambar

Buka gambar untuk ukuran penuh atau ambil tangkapan layar langsung dari galeri. Setiap gambar memakai Titillium Web dan mempunyai usulan caption di bawahnya.

[Unduh PDF, satu gambar per halaman](10_gambar_laporan.pdf)



## 01. Tahapan penelitian dengan KDD

![Tahapan penelitian dengan KDD](01_kdd.png)

**Usulan caption (Metode).** Tahapan penelitian dari seleksi sumber hingga evaluasi pada panel uji beku.


## 02. ETL penyusunan dataset V9

![ETL penyusunan dataset V9](02_etl.png)

**Usulan caption (Metode).** Input, langkah pengolahan, dan keluaran ETL untuk penyusunan korpus V9.


## 03. Aturan keputusan label

![Aturan keputusan label](03_aturan_label.png)

**Usulan caption (Metode).** Alur penetapan kelas promosi, nonpromosi, dan penanganan halaman ambigu.


## 04. Penyaringan kandidat tambahan

![Penyaringan kandidat tambahan](04_penyaringan.png)

**Usulan caption (Dataset).** Penyaringan 59 kandidat hingga 57 halaman nonpromosi masuk ke data pelatihan.


## 05. Komposisi data per partisi

![Komposisi data per partisi](05_proporsi.png)

**Usulan caption (Dataset).** Proporsi kelas promosi, nonpromosi, dan bagian yang tidak dipakai pada setiap partisi.


## 06. Asal label pada data pelatihan

![Asal label pada data pelatihan](06_asal_label.png)

**Usulan caption (Dataset).** Distribusi acuan silver, label aturan, dan telaah AI pada 1.327 halaman pelatihan.


## 07. Alur pelatihan dan evaluasi

![Alur pelatihan dan evaluasi](07_pemodelan.png)

**Usulan caption (Metode pemodelan).** Pemisahan fungsi train, validasi, pembekuan model, dan evaluasi uji.


## 08. Perbandingan Macro-F1 antarmodel

![Perbandingan Macro-F1 antarmodel](08_macro_f1.png)

**Usulan caption (Hasil).** Macro-F1 validasi dan uji untuk model V6, V8, dan V9.


## 09. Matriks kebingungan V9

![Matriks kebingungan V9](09_matriks.png)

**Usulan caption (Hasil).** Perbandingan kelas acuan dan prediksi V9 pada 99 halaman uji.


## 10. Precision, recall, dan F1 per kelas

![Precision, recall, dan F1 per kelas](10_metrik_per_kelas.png)

**Usulan caption (Hasil).** Precision, recall, dan F1 V9 untuk kelas promosi dan nonpromosi pada panel uji.
