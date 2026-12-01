"use client";
import Image from "next/image";
import { Projection } from "./Projection";
import Link from "next/link";
import { useState } from "react";
import {
  ResponsiveContainer,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";
import metrics from "@/data/metrics.json";
import records from "@/data/records.json";
import patterns from "@/data/patterns.json";
import figures from "@/data/figures.json";
import { fmt, base, vis, main, downloadCSV } from "@/lib/shared";
type Row = Record<string, string | number>;
export function Table({
  rows,
  columns,
}: {
  rows: Row[];
  columns: Record<string, string>;
}) {
  const [key, sort] = useState(""),
    [dir, order] = useState(1),
    [page, go] = useState(0);
  const list = key
    ? [...rows].sort(
        (a, b) =>
          String(a[key]).localeCompare(String(b[key]), "id", {
            numeric: true,
          }) * dir,
      )
    : rows;
  const pages = Math.max(1, Math.ceil(list.length / 12)),
    index = Math.min(page, pages - 1);
  return (
    <>
      <div className="wrap">
        <table>
          <thead>
            <tr>
              {Object.entries(columns).map(([k, name]) => (
                <th
                  key={k}
                  aria-sort={
                    key === k
                      ? dir === 1
                        ? "ascending"
                        : "descending"
                      : "none"
                  }
                >
                  <button
                    onClick={() => {
                      sort(k);
                      order(key === k ? -dir : 1);
                      go(0);
                    }}
                  >
                    {name}
                    {key === k ? (dir === 1 ? " ↑" : " ↓") : ""}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {list.slice(index * 12, index * 12 + 12).map((r, i) => (
              <tr key={i}>
                {Object.keys(columns).map((k) => (
                  <td key={k}>{r[k]}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="actions">
        <span>
          {rows.length} baris · Halaman {index + 1}/{pages}
        </span>
        <button disabled={!index} onClick={() => go(index - 1)}>
          Sebelumnya
        </button>
        <button disabled={index >= pages - 1} onClick={() => go(index + 1)}>
          Berikutnya
        </button>
      </div>
    </>
  );
}
export function Figure({ no }: { no: string }) {
  const r = figures.find((f) => f.no === no)!;
  return (
    <figure>
      <h3>{r.caption.replace(/^Gambar \d+. /, "").replaceAll("*", "")}</h3>
      <a href={"/figures/" + r.file} target="_blank" rel="noreferrer">
        <Image
          unoptimized
          width={900}
          height={480}
          src={"/figures/" + r.file}
          alt={r.caption.replaceAll("*", "")}
        />
      </a>
      <figcaption>
        {r.insight} {r.catatan}{" "}
        <a href={vis + "/data/gambar_" + no + ".csv"}>
          Data PR #3 · gambar {no}
        </a>
        <details>
          <summary>Cakupan dan sumber</summary>
          {r.sumber_data}
        </details>
      </figcaption>
    </figure>
  );
}
export function DataExplorer() {
  const [q, search] = useState(""),
    [filters, filter] = useState<Record<string, string>>({});
  const cols = {
    id: "ID",
    domain: "Domain",
    label: "Label manual",
    jenis: "Jenis sumber",
    eksperimen: "Eksperimen",
    peruntukan: "Peruntukan",
    sumber_label: "Sumber label",
  };
  type K = keyof typeof cols;
  const rows = records.filter(
    (r) =>
      (r.id + " " + r.domain).toLowerCase().includes(q.toLowerCase()) &&
      Object.entries(filters).every(([k, v]) => !v || r[k as K] === v),
  );
  return (
    <>
      <h1>Penjelajah data</h1>
      <p>
        Metadata {records.length} halaman beranotasi manual pada dua ronde.
        Daftar mencakup bagian latih, audit dan uji.{" "}
        <a href={base + "/ronde2/evaluasi_uji/data_final_gabungan.csv"}>
          Ledger publik
        </a>
      </p>
      <section className="card">
        <div className="filters">
          <label>
            Cari ID atau domain
            <input value={q} onChange={(e) => search(e.target.value)} />
          </label>
          {(
            [
              "label",
              "jenis",
              "eksperimen",
              "domain",
              "sumber_label",
              "peruntukan",
            ] as K[]
          ).map((k) => (
            <label key={k}>
              {cols[k]}
              <select
                value={filters[k] || ""}
                onChange={(e) => filter({ ...filters, [k]: e.target.value })}
              >
                <option value="">Semua</option>
                {Array.from(new Set(records.map((r) => r[k])))
                  .sort()
                  .map((v) => (
                    <option key={v}>{v}</option>
                  ))}
              </select>
            </label>
          ))}
        </div>
        <button
          disabled={!rows.length}
          onClick={() => downloadCSV(rows, "metadata-panel.csv")}
        >
          Ekspor hasil filter
        </button>
        <Table rows={rows} columns={cols} />
      </section>
    </>
  );
}
export function Dashboard({ full = false }: { full?: boolean }) {
  const [selection, choose] = useState<"gabungan" | "hanya_uji_ronde2">(
      "gabungan",
    ),
    m = metrics.panel[selection];
  return (
    <>
      <h1>{full ? "Evaluasi model" : "Dashboard penelitian"}</h1>
      <p>
        Seberapa sering baseline mengenali promosi pada halaman dari domain
        baru?
      </p>
      <label>
        Panel evaluasi
        <select
          value={selection}
          onChange={(e) => choose(e.target.value as typeof selection)}
        >
          <option value="gabungan">Gabungan dua ronde</option>
          <option value="hanya_uji_ronde2">Ronde kedua</option>
        </select>
      </label>
      <div className="kpis">
        {[
          ["Halaman uji", m.cm.flat().reduce((a, b) => a + b)],
          ["Domain unik", m.grup],
          ["Macro-F1", fmt(m.macro_f1, 4)],
          ["Promosi terlewat", m.cm[1][0]],
        ].map(([k, v]) => (
          <div className="card" key={k}>
            {k}
            <b>{v}</b>
          </div>
        ))}
      </div>
      <div className="grid">
        <section className="card">
          <h2>Hasil klasifikasi</h2>
          <table className="matrix">
            <thead>
              <tr>
                <th>Label manual ↓</th>
                <th>Prediksi nonpromosi</th>
                <th>Prediksi promosi</th>
              </tr>
            </thead>
            <tbody>
              {m.cm.map((r, i) => (
                <tr key={i}>
                  <th>{i ? "Promosi" : "Nonpromosi"}</th>
                  {r.map((v, j) => (
                    <td key={j} className={i === j ? "right" : "wrong"}>
                      {v}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          <p>
            Nonpromosi {m.nonpromosi.recall.n} halaman · Promosi{" "}
            {m.promosi.recall.n} halaman.
          </p>
        </section>
        <section className="card">
          <h2>Kinerja per kelas</h2>
          {(["promosi", "nonpromosi"] as const).map((c) => (
            <div key={c}>
              <h3>{c}</h3>
              {(["recall", "precision"] as const).map((k) => (
                <p key={k}>
                  <abbr
                    title={
                      k === "recall"
                        ? "Bagian halaman berlabel kelas ini yang berhasil ditemukan."
                        : "Bagian prediksi kelas ini yang sesuai label manual."
                    }
                  >
                    {k}
                  </abbr>{" "}
                  <b>{fmt(m[c][k].nilai * 100)}%</b> · {m[c][k].k}/{m[c][k].n} ·
                  Wilson 95%{" "}
                  {m[c][k].wilson.map((v) => fmt(v * 100, 1) + "%").join("–")}
                </p>
              ))}
            </div>
          ))}
        </section>
      </div>
      <p className="notice">
        Interval bootstrap Macro-F1 per domain (95%){" "}
        {m.ci_macro.map((x) => fmt(x, 4)).join("–")}. Panel kecil dengan satu
        anotator dan pemeriksaan irisan historis yang belum lengkap.{" "}
        <a href={base + "/ronde2/evaluasi_uji/metrik_ronde2.json"}>
          Metrik panel
        </a>
      </p>
      {full ? (
        <>
          <h2>Validasi silang dan panel historis</h2>
          <p>
            Kontrol V9 menggunakan empat fold berkelompok. Acuan generalisasinya
            adalah skor grup ditahan. Panel historis V9 memuat{" "}
            {metrics.historical.n} halaman dan memiliki Macro-F1{" "}
            {fmt(metrics.historical.macro_f1, 4)}. Protokol dan data berbeda
            dari baseline publik.
          </p>
          <div className="grid">
            {["14", "06", "13", "18"].map((no) => (
              <Figure no={no} key={no} />
            ))}
          </div>
          <p>
            Panel diagnostik V11 berisi {metrics.stress.n} contoh negatif dengan
            label berbantuan AI. Interval recall{" "}
            {metrics.stress.ci95.map((x) => fmt(x * 100, 1) + "%").join("–")}.
          </p>
        </>
      ) : (
        <div className="grid">
          <Figure no="14" />
          <section className="card">
            <h2>Penggunaan aplikasi</h2>
            <p>
              Hasil pemindaian yang Anda simpan tersedia pada perangkat ini.
              Pemeriksaan operasional terpisah dari panel penelitian.
            </p>
            <Link href="/verifikasi">Buka antrean verifikasi</Link>
          </section>
        </div>
      )}
    </>
  );
}
export function Patterns() {
  const [tab, set] = useState("Klaster"),
    [lift, setLift] = useState(0);
  const { summary: s, rules, clusters } = patterns;
  const selected = rules.filter((r) => Number(r.lift) >= lift);
  return (
    <>
      <h1>Analisis pola konten</h1>
      <p>
        Korpus eksploratif · {fmt(s.quality.halaman, 0)} halaman dari{" "}
        {fmt(s.quality.situs, 0)} situs.{" "}
        <a href={main + "/hasil_unsupervised"}>Artefak eksperimen</a>
      </p>
      <div className="tabs">
        {["Klaster", "Kemiripan", "Asosiasi"].map((t) => (
          <button key={t} aria-pressed={tab === t} onClick={() => set(t)}>
            {t}
          </button>
        ))}
      </div>
      <section className="card">
        {tab === "Klaster" ? (
          <>
            <h2>Reduksi dimensi dan pengelompokan</h2>
            <p>
              Truncated SVD merangkum fitur ke 60 komponen dengan varians
              terjelaskan {fmt(100 * s.svd_explained_variance)}%. K-Means
              membentuk {s.model_utama.cluster} klaster, cakupan{" "}
              {fmt(s.model_utama.coverage * 100, 0)}% dan silhouette{" "}
              {fmt(s.model_utama.silhouette, 3)}. Pemisahan kelompok masih
              lemah. Klaster terbesar memuat {s.model_utama.cluster_terbesar}{" "}
              halaman.
            </p>
            <Projection />
            <h3>Perbandingan konfigurasi</h3>
            <Table
              rows={clusters.map((r) => ({
                ...r,
                silhouette: r.silhouette ? fmt(Number(r.silhouette), 3) : "—",
                coverage: fmt(Number(r.coverage) * 100, 1) + "%",
              }))}
              columns={{
                model: "Konfigurasi",
                algoritma: "Algoritma",
                cluster: "Klaster",
                noise: "Noise",
                coverage: "Cakupan",
                silhouette: "Silhouette",
              }}
            />
          </>
        ) : tab === "Kemiripan" ? (
          <>
            <h2>Pasangan serupa menurut Jaccard</h2>
            <p>
              <b>
                {fmt(s.jaccard_profile.cluster_sama, 0)} dari{" "}
                {fmt(s.jaccard_profile.pasangan, 0)} pasangan
              </b>{" "}
              berada pada klaster yang sama (
              {fmt(s.jaccard_profile.proporsi_cluster_sama * 100)}%). Ini
              mengukur keselarasan deskriptif dua metode pada sampel yang sama.
            </p>
          </>
        ) : (
          <>
            <h2>Aturan Apriori</h2>
            <p>
              {rules.length} aturan menggambarkan indikator yang muncul bersama.
              Support menunjukkan frekuensi gabungan, confidence peluang
              kondisional, dan lift kekuatan asosiasi terhadap frekuensi dasar.
              Hubungan kausal memerlukan bukti lain.
            </p>
            <label>
              Lift minimum
              <input
                type="number"
                min="0"
                step=".1"
                value={lift}
                onChange={(e) => setLift(Number(e.target.value))}
              />
            </label>
            <div className="chart">
              <ResponsiveContainer width="100%" height="100%">
                <ScatterChart margin={{ bottom: 20, left: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis
                    type="number"
                    dataKey="support"
                    name="Support"
                    label={{ value: "Support", position: "bottom" }}
                  />
                  <YAxis
                    type="number"
                    dataKey="confidence"
                    name="Confidence"
                    label={{
                      value: "Confidence",
                      angle: -90,
                      position: "insideLeft",
                    }}
                  />
                  <Tooltip />
                  <Scatter
                    fill="#0e6333"
                    data={selected.map((r) => ({
                      support: +r.support,
                      confidence: +r.confidence,
                    }))}
                  />
                </ScatterChart>
              </ResponsiveContainer>
            </div>
            <Table
              rows={selected}
              columns={{
                antecedent: "Jika muncul",
                consequent: "Sering disertai",
                support: "Support",
                confidence: "Confidence",
                lift: "Lift",
                n: "Halaman subset",
              }}
            />
          </>
        )}
      </section>
    </>
  );
}
