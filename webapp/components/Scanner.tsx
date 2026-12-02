"use client";
import { useState } from "react";
import Papa from "papaparse";
import { downloadCSV, fmt } from "@/lib/shared";
import { add, Result } from "@/lib/reviews";
export function Scanner() {
  const [mode, select] = useState("Teks"),
    [title, setTitle] = useState(""),
    [text, setText] = useState(""),
    [batch, setBatch] = useState<string[]>([]),
    [results, setResults] = useState<Result[]>([]),
    [original, setOriginal] = useState<string[]>([]),
    [busy, loading] = useState(false),
    [msg, say] = useState(""),
    [saved, save] = useState(false);
  function reset() {
    setResults([]);
    say("");
    save(false);
  }
  async function file(f?: File) {
    reset();
    setBatch([]);
    if (!f) return;
    try {
      if (f.size > 240000) throw Error("Ukuran maksimum CSV adalah 240 kB.");
      const parsed = Papa.parse<Record<string, string>>(await f.text(), {
        header: true,
        skipEmptyLines: "greedy",
        transformHeader: (h) => h.trim().toLowerCase(),
      });
      if (
        parsed.errors.some((error) => error.code !== "UndetectableDelimiter") ||
        !parsed.meta.fields?.some((k) => ["judul", "teks"].includes(k))
      )
        throw Error("Gunakan CSV valid dengan kolom judul atau teks.");
      const strings = parsed.data.map((r) =>
        [r.judul, r.teks].filter(Boolean).join("\n"),
      );
      if (
        !strings.length ||
        strings.length > 30 ||
        strings.some((t) => !t.trim() || Array.from(t).length > 24000)
      )
        throw Error(
          "CSV harus memuat 1–30 baris berisi teks, maksimum 24.000 karakter per baris.",
        );
      setBatch(strings);
    } catch (e) {
      say((e as Error).message);
    }
  }
  async function run() {
    reset();
    loading(true);
    const strings =
      mode === "CSV" ? batch : [[title, text].filter(Boolean).join("\n")];
    try {
      if (
        !strings.length ||
        strings.some((t) => !t.trim() || Array.from(t).length > 24000)
      )
        throw Error("Isi teks hingga 24.000 karakter atau pilih CSV valid.");
      const r = await fetch(
        "/api/" + (mode === "CSV" ? "predict-batch" : "predict"),
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(
            mode === "CSV"
              ? { items: strings.map((text) => ({ text })) }
              : { text: strings[0] },
          ),
        },
      );
      const data = await r.json();
      if (!r.ok)
        throw Error(
          typeof data.detail === "string"
            ? data.detail
            : "Layanan tidak tersedia.",
        );
      setOriginal(strings);
      setResults(mode === "CSV" ? data.results : [data]);
    } catch (e) {
      say((e as Error).message);
    } finally {
      loading(false);
    }
  }
  return (
    <>
      <h1>Pemeriksaan konten</h1>
      <p>
        Periksa teks halaman dengan baseline publik TF-IDF karakter dan regresi
        logistik.
      </p>
      <div className="tabs">
        {["Teks", "CSV", "URL"].map((m) => (
          <button
            disabled={busy}
            key={m}
            aria-pressed={m === mode}
            onClick={() => {
              select(m);
              reset();
            }}
          >
            {m}
          </button>
        ))}
      </div>
      <section className="card">
        {mode === "URL" ? (
          <p className="notice">
            Pengambilan URL dinonaktifkan karena perlindungan jaringan dan
            robots.txt belum diverifikasi. Salin isi halaman ke tab Teks.
          </p>
        ) : (
          <>
            {mode === "Teks" ? (
              <>
                <label>
                  Judul halaman (opsional)
                  <input
                    maxLength={24000}
                    disabled={busy}
                    value={title}
                    onChange={(e) => {
                      setTitle(e.target.value);
                      reset();
                    }}
                  />
                </label>
                <label>
                  Teks halaman
                  <textarea
                    aria-label="Teks halaman"
                    disabled={busy}
                    value={text}
                    maxLength={24000}
                    onChange={(e) => {
                      setText(e.target.value);
                      reset();
                    }}
                  />
                </label>
              </>
            ) : (
              <label>
                CSV dengan kolom judul atau teks
                <input
                  type="file"
                  disabled={busy}
                  accept=".csv,text/csv"
                  onChange={(e) => file(e.target.files?.[0])}
                />
                {batch.length} baris siap diperiksa
              </label>
            )}
            <p className="meta">
              Baseline membaca 3.200 karakter pertama. Aplikasi juga memeriksa bagian lanjutan dan konteks peringatan yang mengutip iklan. Teks dikirim ke layanan
              inferensi untuk pemeriksaan ini.
            </p>
            <button
              className="primary"
              disabled={
                busy ||
                (mode === "CSV" ? !batch.length : !(title + text).trim())
              }
              onClick={run}
            >
              {busy ? "Memeriksa…" : "Analisis konten"}
            </button>
          </>
        )}
      </section>
      <p role="status">{msg}</p>
      {results.length > 0 && (
        <section className="card">
          <h2>Hasil pemeriksaan</h2>
          {results.map((r, i) => (
            <details key={i} open={results.length === 1}>
              <summary>
                Baris {i + 1} · {r.inspection?.label ?? r.label} · hasil pemeriksaan
              </summary>
              {r.inspection && <p>{({
                objek_promosi:"Teks memuat bahasa iklan. Periksa apakah produk yang ditawarkan terkait perjudian.",
                taruhan_tersirat:"Ada penyebutan pilihan hasil olahraga dan uang dalam konteks berdekatan. Periksa kemungkinan ajakan bertaruh.",
                teks_singkat:"Masukkan setidaknya satu kalimat agar konteks halaman dapat diperiksa.",
                baseline:"Dasar hasil: bagian pertama.",
                bagian_lanjutan:"Dasar hasil: bagian lanjutan.",
                kalimat_lanjutan:"Dasar hasil: kalimat ajakan pada bagian lanjutan.",
                konteks_peringatan:"Dasar hasil: penulis memperingatkan pembaca. Skor konteks dihitung kembali dengan mengeluarkan kutipan iklan."
              } as Record<string,string>)[r.inspection.basis]} Rentang bukti: karakter {r.inspection.start+1}–{r.inspection.end} dari {r.inspection.covered}. Skor keputusan pada bukti: {fmt(r.inspection.decision,4)}.</p>}
              <p>
                Baseline penelitian: {r.label} ({fmt(r.score*100)}%). Skor promosi belum terkalibrasi. Skor keputusan{" "}
                {fmt(r.decision, 4)} dengan ambang +{fmt(r.threshold)}.{" "}
                {r.length} karakter dianalisis
                {r.truncated ? " (teks terpotong)" : ""}.
              </p>
              <p>
                {r.model} · {new Date(r.checked).toLocaleString("id-ID")} ·{" "}
                {r.review}
              </p>
              <h3>Kontribusi karakter pada skor baseline</h3>
              <p>
                Bobot model dikalikan nilai TF-IDF. Nilai positif mendorong skor
                ke arah promosi.
              </p>
              {[r.positive, r.negative].map((terms, j) => (
                <p key={j}>
                  <b>{j ? "Menurunkan" : "Menaikkan"} skor:</b>{" "}
                  {terms
                    .map(
                      ([s, v]) =>
                        s.replaceAll(" ", "·") + " (" + fmt(v, 3) + ")",
                    )
                    .join(", ") || "Tidak ada fitur aktif."}
                </p>
              ))}
              <p>
                Tindak lanjut: periksa konteks ajakan, hubungan komersial, dan
                bukti halaman.
              </p>
            </details>
          ))}
          <div className="actions">
            <button
              onClick={() =>
                downloadCSV(
                  results.map((r, i) => ({
                    baris: i + 1,
                    prediksi: r.label,
                    hasil_pemeriksaan: r.inspection?.label ?? r.label,
                    dasar: r.inspection?.basis,
                    skor_keputusan_bukti: r.inspection?.decision,
                    awal_bukti: (r.inspection?.start ?? 0)+1,
                    akhir_bukti: r.inspection?.end ?? r.length,
                    skor: r.score,
                    keputusan: r.decision,
                    ambang: r.threshold,
                    model: r.model,
                    waktu: r.checked,
                    status: r.review,
                    karakter: r.length,
                    terpotong: r.truncated,
                  })),
                  "hasil-contentguard.csv",
                )
              }
            >
              Unduh hasil CSV
            </button>
            {results.length === 1 && (
              <button
                disabled={saved}
                onClick={() => {
                  try {
                    add(original[0], results[0]);
                    save(true);
                    say("Tersimpan pada perangkat ini.");
                  } catch (e) {
                    say((e as Error).message);
                  }
                }}
              >
                {saved ? "Tersimpan" : "Simpan teks dan hasil ke antrean lokal"}
              </button>
            )}
          </div>
        </section>
      )}
    </>
  );
}
