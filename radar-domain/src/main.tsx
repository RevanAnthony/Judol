import { createRoot } from "react-dom/client";
import { useEffect, useMemo, useRef, useState } from "react";
import {
  Radar,
  Upload,
  FileSpreadsheet,
  Layers3,
  TriangleAlert,
  CircleCheck,
  CircleHelp,
  ClipboardList,
  X,
  Download,
  CalendarDays,
  SlidersHorizontal,
  FolderOpen,
} from "lucide-react";
import { statuses, risks, type Risk, type Status } from "./config.ts";
import {
  parseCSV,
  snippet,
  anonymize,
  groups,
  different,
  exportData,
  download,
  type PageRow,
  type Group,
  type Choice,
} from "./core.ts";
import "./style.css";

const nav = ["Radar", "Tindak lanjut", "Ringkasan", "Muat data", "Tentang"];
const titles = [
  "Promosi",
  "Nonpromosi",
  "Konteks belum cukup",
  "Perlu verifikasi",
];
const icons = [TriangleAlert, CircleCheck, CircleHelp, ClipboardList];
const fmt = (v: number, places = 0) =>
  v.toLocaleString("id-ID", {
    minimumFractionDigits: places,
    maximumFractionDigits: places,
  });
const reasons: Record<string, string> = {
  baseline: "Skor keputusan pada bagian awal teks.",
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
const sessionKey = "radar-domain.sesi.v1";
type Config = {
  show_domains: boolean;
  metrics: null | { n: number; f1: number; ci: number[] };
};
function current() {
  try {
    const s = decodeURIComponent(location.hash.slice(1));
    return nav.includes(s) ? s : "Radar";
  } catch {
    return "Radar";
  }
}
function StatusLabel({ i }: { i: number }) {
  const Icon = icons[i];
  return (
    <span className={"status s" + i}>
      <Icon size={16} aria-hidden />
      {titles[i]}
    </span>
  );
}
function RiskLabel({ risk }: { risk: Risk }) {
  return <span className={"risk r" + risks.indexOf(risk)}>{risk}</span>;
}
function Composition({ g }: { g: Group }) {
  const n = g.pages.length;
  return (
    <div className="comp">
      <div className="track" aria-hidden>
        {g.counts.map(
          (v, i) =>
            v > 0 && (
              <span className={"seg seg" + i} key={i} style={{ flex: v }} />
            ),
        )}
      </div>
      <div className="compositionText">
        {g.counts.map(
          (v, i) =>
            v > 0 && (
              <span key={i} title={titles[i]}>
                {n < 3
                  ? `${v} dari ${n} halaman ${statuses[i]}`
                  : `${v} ${statuses[i]}`}
              </span>
            ),
        )}
      </div>
    </div>
  );
}
function Detail({
  group: g,
  show,
  close,
  save,
}: {
  group: Group;
  show: boolean;
  close: () => void;
  save: (id: string, c: Choice) => boolean;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  const [choice, choose] = useState<Record<string, Choice>>({}),
    [msg, say] = useState("");
  useEffect(() => {
    const d = ref.current!;
    d.showModal();
    return () => d.close();
  }, []);
  const dated = g.pages
    .filter((p) => p.tanggal)
    .sort((a, b) => a.tanggal.localeCompare(b.tanggal));
  return (
    <dialog
      className="drawer"
      ref={ref}
      aria-labelledby="domain-title"
      onCancel={close}
    >
      <div className="drawerhead">
        <span>Detail domain</span>
        <button
          className="iconbtn"
          autoFocus
          aria-label="Tutup detail"
          onClick={close}
        >
          <X />
        </button>
      </div>
      <div className="drawerbody">
        <h2 id="domain-title">{g.name}</h2>
        <div className="inrow">
          <RiskLabel risk={g.risk} /> {g.pages.length} halaman
        </div>
        <Composition g={g} />
        {dated.length > 0 && (
          <details>
            <summary>
              <CalendarDays size={16} /> Riwayat tanggal halaman
            </summary>
            <ol>
              {dated.map((p) => (
                <li key={p.id}>
                  <time>{p.tanggal}</time> · Halaman {g.pages.indexOf(p) + 1}
                </li>
              ))}
            </ol>
          </details>
        )}
        <h3>Halaman yang diperiksa</h3>
        {g.pages.map((p, i) => (
          <article key={p.id} className="pageitem">
            <div className="inrow spread">
              <b>Halaman {i + 1}</b>
              <StatusLabel i={statuses.indexOf(p.status)} />
            </div>
            <p>{anonymize(p.teks, show) || "Cuplikan tidak tersedia."}</p>
            <dl>
              <dt>Skor keputusan</dt>
              <dd>{p.skor === null ? "[belum tersedia]" : fmt(p.skor, 4)}</dd>
              <dt>Alasan aplikasi</dt>
              <dd>{reasons[p.alasan] || "[belum tersedia]"}</dd>
            </dl>
            <div className="actions">
              <label>
                Keputusan manusia
                <select
                  value={choice[p.id] || p.manual || ""}
                  onChange={(e) =>
                    choose({ ...choice, [p.id]: e.target.value as Choice })
                  }
                >
                  <option value="" disabled>
                    Pilih keputusan
                  </option>
                  {["Promosi", "Nonpromosi", "Ragu"].map((v) => (
                    <option key={v}>{v}</option>
                  ))}
                </select>
              </label>
              <button
                disabled={!choice[p.id] && !p.manual}
                onClick={() => {
                  if (save(p.id, choice[p.id] || p.manual!))
                    say("Keputusan tersimpan");
                  else say("Penyimpanan penuh. Sediakan ruang pada browser.");
                }}
              >
                Simpan keputusan
              </button>
            </div>
            {p.manual && <small>Keputusan tersimpan · {p.manual}</small>}
          </article>
        ))}
        <p role="status">{msg}</p>
      </div>
    </dialog>
  );
}
function Bars({
  title,
  labels,
  counts,
  styles,
}: {
  title: string;
  labels: readonly string[];
  counts: number[];
  styles: string[];
}) {
  return (
    <section className="chart">
      <h2>{title}</h2>
      {labels.map((v, i) => (
        <div className="barrow" key={v}>
          <div className="inrow spread">
            <span>{v}</span>
            <b>{fmt(counts[i])}</b>
          </div>
          <div className="barbg">
            <div
              className={styles[i]}
              style={{
                width: (100 * counts[i]) / Math.max(1, ...counts) + "%",
              }}
            />
          </div>
        </div>
      ))}
    </section>
  );
}
function App() {
  const [page, setPage] = useState(current),
    [data, setData] = useState<PageRow[]>(() => {
      try {
        return JSON.parse(sessionStorage.getItem(sessionKey) || "[]");
      } catch {
        return [];
      }
    }),
    [config, setConfig] = useState<Config>({
      show_domains: false,
      metrics: null,
    }),
    [filter, setFilter] = useState("Semua"),
    [selected, select] = useState(""),
    [msg, say] = useState(""),
    [error, fail] = useState(""),
    [busy, loading] = useState(false);
  const upload = useRef<HTMLInputElement>(null);
  useEffect(() => {
    const onHash = () => {
      setPage(current());
      select("");
      fail("");
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", onHash);
    fetch("/api/config")
      .then((r) => r.json())
      .then(setConfig)
      .catch(() =>
        fail(
          "Konfigurasi tidak terbaca. Jalankan server lokal lalu muat ulang.",
        ),
      );
    return () => window.removeEventListener("hashchange", onHash);
  }, []);
  const gs = useMemo(
    () => groups(data, config.show_domains),
    [data, config.show_domains],
  );
  const visible = gs.filter((g) => filter === "Semua" || filter === g.risk);
  const active = gs.find((g) => g.key === selected);
  function persist(next: PageRow[]) {
    sessionStorage.setItem(sessionKey, JSON.stringify(next));
    setData(next);
  }
  async function load(file?: File, example = false) {
    if (!file && !example) return;
    fail("");
    say("");
    loading(true);
    try {
      let raw;
      if (file) {
        if (file.size > 1_000_000)
          throw Error("File terlalu besar. Gunakan CSV hingga 1 MB.");
        raw = await file.text();
      } else {
        const r = await fetch("/contoh.csv");
        if (!r.ok) throw Error("Contoh gagal dibuka. Muat CSV lokal.");
        raw = await r.text();
      }
      const items = parseCSV(raw);
      const missing = items.filter((p) => p.status === null);
      for (let i = 0; i < missing.length; i += 30) {
        const batch = missing.slice(i, i + 30);
        const r = await fetch("/api/periksa", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ items: batch.map((p) => ({ text: p.teks })) }),
        });
        if (!r.ok)
          throw Error(
            "Model lokal gagal memeriksa teks. Periksa dependensi Python atau sediakan kolom status.",
          );
        const predictions: { status: Status; skor: number; alasan: string }[] =
          await r.json();
        if (
          predictions.length !== batch.length ||
          predictions.some((v) => !statuses.includes(v.status))
        )
          throw Error(
            "Respons model tidak lengkap. Periksa server lokal lalu coba lagi.",
          );
        predictions.forEach((v, j) => Object.assign(batch[j], v));
      }
      const next = items.map((p) => ({
        ...p,
        status: p.status!,
        teks: snippet(anonymize(p.teks, config.show_domains)),
      }));
      persist(next);
      setFilter("Semua");
      select("");
      location.hash = encodeURIComponent("Radar");
      say(
        "CSV dimuat: " +
          fmt(new Set(next.map((p) => p.domain)).size) +
          " domain, " +
          fmt(next.length) +
          " halaman.",
      );
    } catch (e) {
      fail(
        e instanceof Error
          ? e.message
          : "CSV gagal dimuat. Periksa file dan coba lagi.",
      );
    } finally {
      loading(false);
      if (upload.current) upload.current.value = "";
    }
  }
  function save(id: string, c: Choice) {
    try {
      persist(data.map((p) => (p.id === id ? { ...p, manual: c } : p)));
      return true;
    } catch {
      return false;
    }
  }
  const importButtons = (
    <div className="actions">
      <button
        className="primary"
        disabled={busy}
        onClick={() => upload.current?.click()}
      >
        <Upload size={17} />
        Muat CSV
      </button>
      <button disabled={busy} onClick={() => void load(undefined, true)}>
        <FileSpreadsheet size={17} />
        Muat data contoh
      </button>
    </div>
  );
  const exports = exportData(gs);
  return (
    <>
      <header>
        <div className="mast">
          <a className="brand" href="#Radar">
            <Radar size={32} strokeWidth={1.8} />
            Radar domain
          </a>
          <nav aria-label="Menu utama">
            {nav.map((n) => (
              <a
                key={n}
                href={"#" + encodeURIComponent(n)}
                aria-current={page === n ? "page" : undefined}
              >
                {n}
              </a>
            ))}
          </nav>
        </div>
      </header>
      <main>
        <input
          ref={upload}
          type="file"
          accept=".csv,text/csv"
          hidden
          onChange={(e) => void load(e.target.files?.[0])}
        />
        {error && <p role="alert">{error}</p>}
        {page === "Radar" && (
          <>
            <div className="heading">
              <div>
                <h1>Radar domain</h1>
                <p>Prioritaskan situs berdasarkan hasil pemeriksaan halaman.</p>
              </div>
              {importButtons}
            </div>
            <div className="toolbar">
              <label>
                <SlidersHorizontal size={17} /> Tingkat risiko
                <select
                  value={filter}
                  onChange={(e) => setFilter(e.target.value)}
                >
                  {["Semua", ...risks].map((v) => (
                    <option key={v}>{v}</option>
                  ))}
                </select>
              </label>
              <span>
                {fmt(visible.length)} domain ·{" "}
                {fmt(visible.reduce((n, g) => n + g.pages.length, 0))} halaman
              </span>
            </div>
            {!gs.length ? (
              <section className="empty">
                <FolderOpen size={36} />
                <h2>Muat CSV atau data contoh</h2>
                <p>Daftar domain akan muncul setelah halaman dimuat.</p>
              </section>
            ) : !visible.length ? (
              <p>
                Tidak ada domain pada tingkat risiko ini. Pilih filter lain.
              </p>
            ) : (
              <div
                className="domainTable"
                role="table"
                aria-label="Prioritas domain"
              >
                <div role="row" className="thead drow">
                  {[
                    "Domain",
                    "Komposisi halaman",
                    "Halaman",
                    "Tingkat risiko",
                  ].map((v) => (
                    <span role="columnheader" key={v}>
                      {v}
                    </span>
                  ))}
                </div>
                {visible.map((g) => (
                  <div
                    role="row"
                    className="drow item"
                    key={g.key}
                    onClick={() => select(g.key)}
                  >
                    <div role="cell" className="domain">
                      <button onClick={() => select(g.key)}>{g.name}</button>
                    </div>
                    <div role="cell" className="composition">
                      <Composition g={g} />
                    </div>
                    <div
                      role="cell"
                      className={
                        g.pages.length < 3 ? "number redundant" : "number"
                      }
                    >
                      {fmt(g.pages.length)}
                    </div>
                    <div role="cell" className="riskcell">
                      <RiskLabel risk={g.risk} />
                    </div>
                  </div>
                ))}
              </div>
            )}
            <div className="legend">
              {statuses.map((s, i) => (
                <StatusLabel key={s} i={i} />
              ))}
            </div>
          </>
        )}
        {page === "Muat data" && (
          <>
            <h1>Muat data</h1>
            <p className="lead">
              Impor daftar halaman untuk membentuk Radar sesi ini.
            </p>
            <div className="importzone">
              <Upload size={32} />
              <h2>Pilih file CSV</h2>
              <p>
                Hingga 300 halaman dan 1 MB per file. Pemuatan berhasil
                mengganti data dan keputusan sesi sebelumnya.
              </p>
              {importButtons}
            </div>
            <h2>Kolom masukan</h2>
            <dl className="schema">
              {[
                ["domain", "Wajib. Nama host, satu halaman per baris."],
                [
                  "teks atau status",
                  "Sertakan setidaknya satu. Teks tanpa status diperiksa oleh model lokal.",
                ],
                ["id, tanggal", "Opsional. ID unik dan tanggal YYYY-MM-DD."],
                [
                  "skor, alasan",
                  "Opsional untuk hasil aplikasi yang diimpor. Gunakan skor keputusan dan kode inspection.basis asli.",
                ],
              ].map(([a, b]) => (
                <div key={a}>
                  <dt>{a}</dt>
                  <dd>{b}</dd>
                </div>
              ))}
            </dl>
            <a href="/contoh.csv" download>
              Unduh CSV contoh
            </a>
          </>
        )}
        {page === "Ringkasan" && (
          <>
            <div className="heading">
              <div>
                <h1>Ringkasan</h1>
                <p>
                  {gs.length} domain dan {data.length} halaman dalam sesi ini.
                </p>
              </div>
              <div className="actions">
                <button
                  disabled={!data.length}
                  onClick={() =>
                    download("ringkasan_domain.csv", exports.domains)
                  }
                >
                  <Download size={16} />
                  Ekspor domain
                </button>
                <button
                  disabled={!data.length}
                  onClick={() =>
                    download("keputusan_halaman.csv", exports.pages)
                  }
                >
                  <Download size={16} />
                  Ekspor keputusan
                </button>
              </div>
            </div>
            <div className="charts">
              <Bars
                title="Domain per tingkat risiko"
                labels={risks}
                counts={risks.map((r) => gs.filter((g) => g.risk === r).length)}
                styles={["seg0", "seg3", "seg1"]}
              />
              <Bars
                title="Halaman per status"
                labels={titles}
                counts={statuses.map(
                  (s) => data.filter((p) => p.status === s).length,
                )}
                styles={["seg0", "seg1", "seg2", "seg3"]}
              />
            </div>
            <div className="measure">
              <b>{data.filter(different).length}</b>
              <div>
                <h2>Keputusan berbeda dari status aplikasi</h2>
                <p>
                  Dari {data.filter((r) => r.manual).length} keputusan
                  tersimpan. Perbandingan memakai nama kategori; keputusan ragu
                  dan keputusan pada status tunda ikut dihitung sebagai berbeda.
                </p>
              </div>
            </div>
          </>
        )}
        {page === "Tindak lanjut" && (
          <>
            <h1>Tindak lanjut</h1>
            <p className="lead">
              Usulan penulis untuk mengatur urutan pemeriksaan. Keputusan akhir
              ada pada manusia.
            </p>
            {risks.map((r, i) => (
              <section className="guide" key={r}>
                <RiskLabel risk={r} />
                <div>
                  <h2>
                    {
                      [
                        "Periksa halaman berstatus promosi",
                        "Lengkapi konteks halaman",
                        "Tinjau sampel secara berkala",
                      ][i]
                    }
                  </h2>
                  <p>
                    {
                      [
                        "Baca halaman yang memicu prioritas tinggi. Periksa objek promosi, ajakan dan konteks kutipan.",
                        "Baca isi lengkap di sumber yang diizinkan. Catat konteks yang hilang atau hubungan komersial yang belum jelas.",
                        "Pilih sampel halaman nonpromosi dan periksa ajakan tersamar yang mungkin terlewat.",
                      ][i]
                    }
                  </p>
                  <small>
                    {
                      [
                        "Penilai mencatat bukti. Pengelola memutuskan tindak lanjut.",
                        "Penilai menyimpan keputusan atau menandai ragu untuk dibahas dengan pengelola.",
                        "Pengelola menetapkan jadwal dan penilai memeriksa sampel.",
                      ][i]
                    }
                  </small>
                </div>
              </section>
            ))}
            <p className="note">
              Panduan ini merupakan rancangan operasional penulis. Kebijakan
              resmi mengikuti keputusan pengelola masing-masing.
            </p>
          </>
        )}
        {page === "Tentang" && (
          <>
            <h1>Tentang Radar domain</h1>
            <p className="lead">
              Penyaring awal untuk menentukan urutan peninjauan banyak situs.
            </p>
            <section className="textsection">
              <h2>Bagaimana prioritas ditetapkan</h2>
              <p>
                Minimal satu halaman promosi menempatkan domain pada tingkat
                Tinggi. Tanpa promosi, status tunda menempatkannya pada Perlu
                dicek. Semua halaman nonpromosi menghasilkan tingkat Rendah.
                Aturan penyajian tingkat domain ini belum diuji secara
                independen.
              </p>
              <p>
                Jumlah halaman mencerminkan file yang dimuat. Satu atau dua
                halaman belum cukup untuk menyimpulkan tren domain.
              </p>
            </section>
            <section className="textsection">
              <h2>Evaluasi penelitian</h2>
              <p>
                {config.metrics
                  ? `Baseline publik memperoleh Macro-F1 ${fmt(config.metrics.f1, 4)} pada panel ${fmt(config.metrics.n)} domain (interval bootstrap 95% ${config.metrics.ci.map((n) => fmt(n, 4)).join("–")}).`
                  : "[belum tersedia]"}
              </p>
              <p>
                Panel kecil ini bersifat indikatif. Model V11 asli tidak
                tersedia. Akurasi pemeriksaan tambahan pada halaman baru belum
                terbukti.
              </p>
              <small>Sumber: webapp/data/metrics.json · panel.gabungan</small>
            </section>
            <section className="textsection">
              <h2>Keputusan manusia dan privasi</h2>
              <p>
                Penilai melihat status aplikasi sebelum memberi keputusan.
                Keputusan tidak buta ini tidak boleh dipakai sebagai bukti
                akurasi. Data contoh merupakan simulasi pengelompokan anonim.
              </p>
              <p>
                Nama domain{" "}
                {config.show_domains
                  ? "asli diaktifkan lewat flag peluncuran"
                  : "disamarkan dalam tampilan dan ekspor"}
                .
              </p>
            </section>
          </>
        )}
        <p role="status" className="feedback">
          {busy ? "Memeriksa halaman…" : page === "Radar" ? msg : ""}
        </p>
        <footer>
          <Layers3 size={16} /> Data dan keputusan tersimpan di tab browser ini
          selama sesi. Teks tanpa status diproses di server lokal.
        </footer>
      </main>
      {active && (
        <Detail
          key={active.key}
          group={active}
          show={config.show_domains}
          close={() => select("")}
          save={save}
        />
      )}
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
