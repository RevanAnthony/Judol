"use client";
import Link from "next/link";
import { useState } from "react";
import katex from "katex";
import cases from "@/data/case.json";
import figures from "@/data/figures.json";
import { base, vis, main, git } from "@/lib/shared";
import { Table, Figure } from "./Analytics";
const strategy = [
  [
    "Promosi terlewat",
    "Lima promosi terlewat pada panel gabungan",
    "Audit sampel prediksi nonpromosi",
    "Analis konten",
    "Promosi terlewat pada audit",
  ],
  [
    "Nama domain menyesatkan",
    "Snapshot kuliner memuat indikator promosi",
    "Periksa halaman dan salinan iklan pihak ketiga",
    "Pengelola situs",
    "Halaman dengan bukti terarsip",
  ],
  [
    "Risiko penempatan merek",
    "Label situs belum mewakili setiap halaman",
    "Telaah materi mitra dan penempatan iklan berkala",
    "Tim merek dan periklanan",
    "Penempatan yang telah diverifikasi",
  ],
  [
    "Tindak lanjut sulit ditelusuri",
    "Prediksi perlu verifikasi manusia",
    "Catat bukti, keputusan dan peninjauan ulang",
    "Pengelola platform",
    "Kasus dengan tindak lanjut terdokumentasi",
  ],
];
export function Docs({ section }: { section: string }) {
  const [figure, set] = useState("15"),
    [step, go] = useState(0);
  const stages = [
    "Kumpulkan halaman",
    "Saring isi",
    "Verifikasi bukti",
    "Tentukan tindak lanjut",
    "Evaluasi hasil",
  ];
  if (section === "domain")
    return (
      <>
        <h1>Konteks domain</h1>
        <section className="card">
          <h2>bumbudapurkita.com</h2>
          <p>
            Nama situs bertema kuliner. Pada snapshot penelitian, ekstraksi
            mencatat merek berikut. Jumlah menunjukkan halaman yang menyebut
            tiap merek. Satu halaman dapat menyebut beberapa merek. Bukti ini
            terbatas pada saat pengumpulan.
          </p>
          <Table
            rows={cases}
            columns={{
              merek: "Merek pada snapshot",
              halaman: "Halaman",
              situs: "Situs",
            }}
          />
          <a
            href={
              main + "/terpadu_judol/analisis_1779a15145d8/merek_per_situs.csv"
            }
          >
            Sumber dan ID halaman
          </a>
        </section>
      </>
    );
  if (section === "strategi")
    return (
      <>
        <h1>Strategi pengelolaan risiko</h1>
        <p>
          Usulan operasional untuk pemeriksaan konten digital dan keamanan
          merek.
        </p>
        <section className="card">
          <div className="wrap">
            <table>
              <thead>
                <tr>
                  {[
                    "Masalah",
                    "Temuan",
                    "Tindakan",
                    "Penanggung jawab",
                    "Indikator",
                  ].map((t) => (
                    <th key={t}>{t}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {strategy.map((r) => (
                  <tr key={r[0]}>
                    {r.map((t) => (
                      <td key={t}>{t}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <a href={base + "/ronde2/evaluasi_uji"}>Bukti evaluasi domain baru</a>
        </section>
        <section className="card">
          <h2>Checklist analis</h2>
          {[
            "Identifikasi ajakan, tautan afiliasi dan konten bersponsor.",
            "Periksa konteks berita, edukasi atau kutipan.",
            "Catat bukti dan waktu pemeriksaan.",
            "Tetapkan status dan jadwalkan tindak lanjut.",
          ].map((t) => (
            <label key={t} style={{ display: "block" }}>
              <input type="checkbox" /> {t}
            </label>
          ))}
        </section>
        <section className="card">
          <h2>Simulasi alur kerja</h2>
          <b>
            {step + 1}. {stages[step]}
          </b>
          <p>
            {
              [
                "Simpan snapshot halaman yang diizinkan.",
                "Gunakan scanner untuk memprioritaskan pembacaan.",
                "Analis menilai ajakan dan hubungan komersial.",
                "Catat keputusan serta penanggung jawab.",
                "Audit sampel untuk mencari promosi terlewat.",
              ][step]
            }
          </p>
          <button onClick={() => go((step + 1) % stages.length)}>
            {step === 4 ? "Ulangi simulasi" : "Tahap berikutnya"}
          </button>
        </section>
      </>
    );
  if (section === "sumber")
    return (
      <>
        <h1>Data dan sumber penelitian</h1>
        <section className="card">
          <ul className="panel-list">
            {[
              [git, "Repository dan README utama"],
              [
                main + "/Judol_Unsupervised_Apriori_Teruji.ipynb",
                "Notebook eksperimen pola",
              ],
              [base + "/baseline_publik", "Kode inferensi, model dan checksum"],
              [
                base + "/ronde2/evaluasi_uji",
                "Metadata berlabel manual dan hasil evaluasi",
              ],
              [vis + "/data", "CSV turunan untuk visualisasi"],
              [
                vis + "/situs_dan_merek.md",
                "Nama situs, merek dan label yang dipublikasikan",
              ],
              [git + "/pull/2", "PR #2 · baseline dan panel uji"],
              [git + "/pull/3", "PR #3 · grafik penelitian"],
            ].map(([href, t]) => (
              <li key={href}>
                <a href={href}>{t}</a>
              </li>
            ))}
          </ul>
          <p>
            Metadata menyimpan identitas halaman dan label. CSV gambar menyimpan
            besaran yang diplot. Teks lengkap hanya tersedia melalui sumber
            dengan izin yang sesuai.
          </p>
        </section>
        <label>
          Pilih gambar laporan
          <select value={figure} onChange={(e) => set(e.target.value)}>
            {figures.map((r) => (
              <option key={r.no} value={r.no}>
                {r.caption.replaceAll("*", "")}
              </option>
            ))}
          </select>
        </label>
        <Figure no={figure} />
      </>
    );
  return (
    <>
      <h1>Metode penelitian</h1>
      <p>
        Deteksi Promosi Judi Online pada Halaman Web Menggunakan TF-IDF dan
        Regresi Logistik
      </p>
      <section className="card">
        <h2>Tujuan dan alur penelitian</h2>
        <p>
          Apakah teks promosi dapat dibedakan dari berita, edukasi dan teks
          nonpromosi ketika halaman berasal dari domain lain?
        </p>
        <div className="steps">
          {[
            "Rumuskan masalah",
            "Kumpulkan data",
            "Siapkan dan bagi data",
            "Latih model",
            "Evaluasi model",
            "Analisis hasil",
          ].map((s, i) => (
            <span key={s}>
              {i + 1}. {s}
            </span>
          ))}
        </div>
      </section>
      <Figure no="01" />
      <section className="card">
        <h2>ETL dan pelabelan</h2>
        <div className="steps">
          {[
            "Ekstrak teks halaman",
            "Bersihkan dan periksa duplikat",
            "Simpan snapshot serta manifest domain",
          ].map((s) => (
            <span key={s}>{s}</span>
          ))}
        </div>
        <p>
          Label aturan menggambarkan indikator permukaan. Label berbantuan AI
          digunakan pada panel historis tertentu. Panel domain baru memakai
          keputusan manual satu anotator. Pada jalur Crossref V4, kueri dan pola
          judul berbahasa Indonesia digunakan dalam pemilihan kandidat.
          Pemeriksaan bahasa isi setiap halaman belum ditemukan.
        </p>
      </section>
      <section className="card">
        <h2>Model dan evaluasi</h2>
        <p>
          TF-IDF memberi bobot pada potongan karakter. Regresi logistik
          menjumlahkan kontribusinya dengan intersep. Linear SVM merupakan
          pembanding penelitian. Baseline publik memakai SGD dengan loss
          logistik dan ambang keputusan tetap +0,25.
        </p>
        <div
          dangerouslySetInnerHTML={{
            __html: katex.renderToString("s(x)=b+\\sum_j w_j x_j"),
          }}
        />
        <p>
          Dalam validasi silang berkelompok, halaman satu domain berada pada
          bagian yang sama. Vektorisator dilatih di bagian latih setiap fold.
          Panel domain baru dipakai untuk mengukur generalisasi baseline beku.
        </p>
        <Link href="/evaluasi">Hasil, interval dan keterbatasan evaluasi</Link>
      </section>
      <section className="card">
        <h2>Pola dan penerapan</h2>
        <p>
          SVD mereduksi dimensi, K-Means mengelompokkan teks, Jaccard mengukur
          kemiripan, dan Apriori mencari indikator yang sering muncul bersama.
          Hasil ini membantu analis menelusuri konteks halaman.
        </p>
        <Link href="/pola">Eksperimen pola</Link> ·{" "}
        <Link href="/strategi">Strategi pemeriksaan</Link> ·{" "}
        <Link href="/sumber">Referensi penelitian</Link>
      </section>
    </>
  );
}
