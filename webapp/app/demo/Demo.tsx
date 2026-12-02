"use client";
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import Papa from "papaparse";
import {
  ShieldCheck,
  ScanText,
  Files,
  ClipboardCheck,
  ChartColumn,
  BookOpen,
  Home,
  Database,
  LockKeyhole,
} from "lucide-react";
import { base, downloadCSV, fmt } from "@/lib/shared";
import "./demo.css";

const pages = [
  ["", "Beranda", Home],
  ["teks", "Cek teks", ScanText],
  ["csv", "Unggah CSV", Files],
  ["verifikasi", "Verifikasi manual", ClipboardCheck],
  ["dashboard", "Dashboard", ChartColumn],
  ["tentang", "Tentang", BookOpen],
] as const;
const statuses = [
  "promosi",
  "nonpromosi",
  "konteks belum cukup",
  "perlu verifikasi",
] as const;
type Status = (typeof statuses)[number];
const names: Record<Status, string> = {
  promosi: "Promosi",
  nonpromosi: "Nonpromosi",
  "konteks belum cukup": "Konteks belum cukup",
  "perlu verifikasi": "Perlu verifikasi manual",
};
const reasons: Record<string, string> = {
  baseline: "Model menilai pola bahasa pada bagian awal teks.",
  bagian_lanjutan: "Pola bahasa pada bagian lanjutan memengaruhi hasil.",
  kalimat_lanjutan:
    "Model menemukan indikasi ajakan pada kalimat di bagian lanjutan.",
  konteks_peringatan:
    "Penulis mengutip iklan dalam peringatan. Sistem memeriksa kalimat di luar kutipan.",
  teks_singkat: "Isi teks terlalu sedikit untuk menilai maksud penulis.",
  objek_promosi: "Ada bahasa iklan. Objek yang dipromosikan perlu diperiksa.",
  taruhan_tersirat:
    "Teks menyebut pilihan hasil olahraga dan uang. Hubungannya perlu diperiksa.",
};
type Decision = "Promosi" | "Nonpromosi" | "Ragu";
type Row = {
  id: string;
  sample: string;
  status: Status;
  reason: string;
  manual?: Decision;
};
type Panel = { n: number; f1: number; ci: number[] } | null;
const key = "contentguard.prototype.v1";
const url = (slug: string) => "/demo" + (slug ? "/" + slug : "");
const uncertain = (r: Row) =>
  r.status === "perlu verifikasi" || r.status === "konteks belum cukup";
const excerpt = (s: string) => {
  const chars = Array.from(s);
  return chars.length <= 200 ? s : chars.slice(0, 199).join("") + "…";
};
function Badge({ s }: { s: Status }) {
  return <span className={"badge tone" + statuses.indexOf(s)}>{names[s]}</span>;
}
function Summary({ rows }: { rows: Row[] }) {
  return (
    <div className="stats">
      {statuses.map((s, i) => {
        const n = rows.filter((r) => r.status === s).length;
        return (
          <div className={"stat tone" + i} key={s}>
            <span>{names[s]}</span>
            <b>{n}</b>
            <small>
              {rows.length ? fmt((n * 100) / rows.length, 1) + "%" : "—"}
            </small>
          </div>
        );
      })}
    </div>
  );
}
function parseCSV(raw: string) {
  const p = Papa.parse<Record<string, string>>(raw, {
    header: true,
    skipEmptyLines: "greedy",
    transformHeader: (h) => h.trim().toLowerCase(),
  });
  if (
    p.errors.some((e) => e.code !== "UndetectableDelimiter") ||
    !p.meta.fields?.some((h) => ["teks", "judul"].includes(h)) ||
    Object.keys(p.meta.renamedHeaders || {}).length
  )
    throw Error(
      "CSV harus memiliki kolom teks atau judul dengan nama kolom unik.",
    );
  const texts = p.data.map((r) => [r.judul, r.teks].filter(Boolean).join("\n"));
  if (
    !texts.length ||
    texts.length > 30 ||
    texts.some((t) => !t.trim() || Array.from(t).length > 24000)
  )
    throw Error(
      "Gunakan 1–30 baris terisi, maksimum 24.000 karakter per baris.",
    );
  return texts;
}
export default function Demo({ page, panel }: { page: string; panel: Panel }) {
  const [rows, setRows] = useState<Row[]>([]),
    [last, setLast] = useState<Row[]>([]),
    [text, setText] = useState(""),
    [batch, setBatch] = useState<string[]>([]),
    [fileName, fileLabel] = useState(""),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(false),
    [msg, say] = useState(""),
    [choices, choose] = useState<Record<string, Decision | "">>({});
  const selection = useRef(0);
  useEffect(() => {
    queueMicrotask(() => {
      try {
        setRows(JSON.parse(sessionStorage.getItem(key) || "[]"));
      } catch {
        setError(true);
        say("Riwayat sesi tidak dapat dibaca.");
      }
    });
  }, []);
  function persist(next: Row[]) {
    sessionStorage.setItem(key, JSON.stringify(next));
    setRows(next);
  }
  async function load(f?: File, example = false) {
    const token = ++selection.current;
    setBatch([]);
    setLast([]);
    fileLabel("");
    setError(false);
    say("");
    try {
      if (f && f.size > 240000) throw Error("Batas ukuran CSV adalah 240 kB.");
      let raw;
      if (example) {
        const res = await fetch("/demo/data_contoh.csv");
        if (!res.ok) throw Error("Contoh tidak tersedia.");
        raw = await res.text();
      } else if (f) raw = await f.text();
      else return;
      const texts = parseCSV(raw);
      if (token !== selection.current) return;
      setBatch(texts);
      fileLabel(example ? "data_contoh.csv" : f!.name);
      say(texts.length + " baris siap diperiksa.");
    } catch (e) {
      if (token === selection.current) {
        setError(true);
        say((e as Error).message);
      }
    }
  }
  async function scan() {
    const texts = page === "csv" ? batch : [text];
    setError(false);
    say("");
    setLast([]);
    setBusy(true);
    try {
      if (
        !texts.length ||
        texts.some((t) => !t.trim() || Array.from(t).length > 24000)
      )
        throw Error("Masukkan teks hingga 24.000 karakter.");
      const isBatch = page === "csv";
      const r = await fetch(
        "/api/demo/" + (isBatch ? "predict-batch" : "predict"),
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(
            isBatch
              ? { items: texts.map((text) => ({ text })) }
              : { text: texts[0] },
          ),
        },
      );
      const data = await r.json();
      if (!r.ok)
        throw Error(
          typeof data.detail === "string" ? data.detail : "Pemeriksaan gagal.",
        );
      const out: Row[] = (isBatch ? data.results : [data]).map(
        (item: { inspection: { label: Status; basis: string } }, i: number) => {
          const s = item.inspection.label;
          if (!statuses.includes(s))
            throw Error("Respons status tidak dikenali.");
          return {
            id: crypto.randomUUID(),
            sample: excerpt(texts[i]),
            status: s,
            reason:
              reasons[item.inspection.basis] || "Baca kembali konteks halaman.",
          };
        },
      );
      persist([...out, ...rows]);
      setLast(out);
      say(out.length + " pemeriksaan selesai.");
    } catch (e) {
      setError(true);
      say((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  const pending = rows.filter((r) => uncertain(r) && !r.manual);
  function decision(row: Row) {
    setError(false);
    const selected = choices[row.id];
    if (!selected) return;
    try {
      persist(
        rows.map((r) => (r.id === row.id ? { ...r, manual: selected } : r)),
      );
      say("Keputusan " + selected + " tersimpan.");
    } catch {
      setError(true);
      say("Keputusan gagal disimpan di browser.");
    }
  }
  function list(items: Row[], edit = false) {
    return (
      <div>
        {items.map((r) => (
          <article className="entry" key={r.id}>
            <Badge s={r.status} />
            <p>{r.sample}</p>
            {edit ? (
              <>
                <small>{r.reason}</small>
                <div className="tools">
                  <label>
                    Keputusan manual
                    <select
                      value={choices[r.id] || ""}
                      onChange={(e) =>
                        choose({
                          ...choices,
                          [r.id]: e.target.value as Decision,
                        })
                      }
                    >
                      <option value="">Pilih keputusan</option>
                      {["Promosi", "Nonpromosi", "Ragu"].map((d) => (
                        <option key={d}>{d}</option>
                      ))}
                    </select>
                  </label>
                  <button disabled={!choices[r.id]} onClick={() => decision(r)}>
                    Simpan keputusan
                  </button>
                </div>
              </>
            ) : (
              <small>
                {r.manual ? "Keputusan manual · " + r.manual : r.reason}
              </small>
            )}
          </article>
        ))}
      </div>
    );
  }
  return (
    <div className="demoapp">
      <div className="demotop">
        <Link href="/demo" className="logotype">
          <ShieldCheck size={30} /> ContentGuard
        </Link>
        <span>
          <LockKeyhole size={15} /> Sesi lokal
        </span>
      </div>
      <div className="demogrid">
        <div
          className="demomenu"
          role="navigation"
          aria-label="Navigasi prototipe"
        >
          {pages.map(([p, label, Icon]) => (
            <Link
              key={p}
              href={url(p)}
              aria-current={page === p ? "page" : undefined}
            >
              <Icon size={18} />
              {label}
            </Link>
          ))}
        </div>
        <div className="demobody">
          <div className="crumb">
            ContentGuard &nbsp;/&nbsp; {pages.find(([p]) => p === page)?.[1]}
          </div>
          {page === "" ? (
            <>
              <div className="welcome">
                <ShieldCheck size={42} />
                <h1>Pemeriksaan konten web</h1>
                <p>
                  Temukan indikasi promosi judi online pada teks halaman dan
                  tinjau kasus yang memerlukan keputusan manusia.
                </p>
                <div className="tools">
                  <Link className="solid" href={url("teks")}>
                    Cek satu teks
                  </Link>
                  <Link className="outline" href={url("csv")}>
                    Unggah CSV
                  </Link>
                </div>
              </div>
              <h2>Alur pemeriksaan</h2>
              <div className="stepsdemo">
                {[
                  [ScanText, "Periksa", "Masukkan teks atau unggah CSV."],
                  [
                    ClipboardCheck,
                    "Verifikasi",
                    "Tinjau konteks dan simpan keputusan.",
                  ],
                  [
                    ChartColumn,
                    "Ringkas",
                    "Lihat proporsi hasil dalam sesi ini.",
                  ],
                ].map(([I, t, b]) => {
                  const Icon = I as typeof ScanText;
                  return (
                    <div key={String(t)}>
                      <Icon size={22} />
                      <h3>{String(t)}</h3>
                      <p>{String(b)}</p>
                    </div>
                  );
                })}
              </div>
              <p className="caution">
                Alat ini adalah penyaring awal. Keputusan akhir memerlukan
                pemeriksaan manusia.
              </p>
            </>
          ) : null}
          {(page === "teks" || page === "csv") && (
            <>
              <h1>{page === "teks" ? "Cek satu teks" : "Unggah CSV"}</h1>
              <p className="lead">
                {page === "teks"
                  ? "Salin isi halaman yang ingin diperiksa."
                  : "Periksa sejumlah halaman sekaligus dan unduh hasilnya."}
              </p>
              <div className="paper">
                {page === "teks" ? (
                  <>
                    <label>
                      Teks halaman
                      <textarea
                        value={text}
                        disabled={busy}
                        onChange={(e) => {
                          setText(e.target.value);
                          setLast([]);
                          say("");
                        }}
                      />
                    </label>
                    <small>
                      Hingga 24.000 karakter. Pengambilan URL dinonaktifkan.
                    </small>
                  </>
                ) : (
                  <>
                    <label>
                      File CSV
                      <input
                        type="file"
                        accept=".csv,text/csv"
                        disabled={busy}
                        onChange={(e) => load(e.target.files?.[0])}
                      />
                    </label>
                    <small>
                      Kolom teks atau judul · 1–30 baris · maksimum 240 kB
                    </small>
                    <div className="tools">
                      <button
                        disabled={busy}
                        onClick={() => load(undefined, true)}
                      >
                        Muat data contoh
                      </button>
                      {fileName && <span>{fileName}</span>}
                    </div>
                  </>
                )}
                <p className="privacy">
                  Teks diproses di server model lokal. Cuplikan dan keputusan
                  disimpan di tab browser ini selama sesi.
                </p>
                <button
                  className="solid"
                  disabled={
                    busy || (page === "csv" ? !batch.length : !text.trim())
                  }
                  onClick={scan}
                >
                  {busy ? "Memeriksa…" : "Periksa sekarang"}
                </button>
              </div>
              {last.length > 0 && (
                <>
                  <h2>Hasil pemeriksaan</h2>
                  {page === "csv" && <Summary rows={last} />}
                  <div className="paper">{list(last)}</div>
                  <div className="tools">
                    {page === "csv" && (
                      <button
                        onClick={() =>
                          downloadCSV(
                            last.map((r, i) => ({
                              baris: i + 1,
                              id: r.id,
                              cuplikan: r.sample,
                              status: names[r.status],
                              alasan: r.reason,
                            })),
                            "hasil-demo.csv",
                          )
                        }
                      >
                        Unduh hasil CSV
                      </button>
                    )}
                    <Link href={url("verifikasi")}>
                      Buka antrean verifikasi
                    </Link>
                  </div>
                </>
              )}
            </>
          )}
          {page === "verifikasi" && (
            <>
              <h1>Verifikasi manual</h1>
              <p className="lead">
                Periksa kembali cuplikan yang perlu konteks atau penilaian
                manusia.
              </p>
              <section className="paper">
                <h2>Menunggu verifikasi · {pending.length}</h2>
                {pending.length ? list(pending, true) : <p>Antrean kosong.</p>}
              </section>
              <details className="paper">
                <summary>
                  Keputusan tersimpan · {rows.filter((r) => r.manual).length}
                </summary>
                {list(rows.filter((r) => r.manual))}
              </details>
              <p className="privacy">
                Keputusan disimpan di tab browser ini selama sesi dan dicatat
                terpisah dari hasil alat.
              </p>
            </>
          )}
          {page === "dashboard" && (
            <>
              <h1>Dashboard sesi</h1>
              <p className="lead">
                Distribusi hasil alat dari {rows.length} pemeriksaan dalam sesi
                ini.
              </p>
              <Summary rows={rows} />
              <section className="paper">
                <h2>Menunggu verifikasi · {pending.length}</h2>
                {pending.length ? (
                  list(pending)
                ) : (
                  <p>Belum ada halaman yang menunggu verifikasi.</p>
                )}
                <Link href={url("verifikasi")}>Buka verifikasi manual</Link>
              </section>
            </>
          )}
          {page === "tentang" && (
            <>
              <h1>Tentang dan keterbatasan</h1>
              <p className="lead">
                Cara membaca hasil prototipe dan bukti penelitian.
              </p>
              <section className="paper">
                <Database size={24} />
                <h2>Panel domain baru</h2>
                {panel ? (
                  <>
                    <div className="metric">
                      {fmt(panel.f1, 4)} <small>Macro-F1 baseline publik</small>
                    </div>
                    <p>
                      {panel.n} domain · Interval bootstrap 95%{" "}
                      {panel.ci.map((v) => fmt(v, 4)).join("–")}.
                    </p>
                  </>
                ) : (
                  <p>[belum tersedia]</p>
                )}
                <a href={base + "/ronde2/evaluasi_uji/metrik_ronde2.json"}>
                  Sumber evaluasi panel
                </a>
              </section>
              <section className="paper">
                <h2>Batas interpretasi</h2>
                <p>
                  Kelulusan uji perangkat lunak menunjukkan alur yang diuji
                  berjalan. Akurasi pemeriksaan tambahan pada halaman baru belum
                  terbukti.
                </p>
                <p>
                  Hasil panel baseline bersifat indikatif karena ukuran sampel
                  kecil, anotasi dilakukan oleh satu orang, dan pemeriksaan
                  irisan domain historis belum lengkap.
                </p>
              </section>
            </>
          )}
          <p aria-live="polite" role={error ? "alert" : "status"}>
            {msg}
          </p>
        </div>
      </div>
    </div>
  );
}
