import { createRoot } from "react-dom/client";
import {
  useState,
  useEffect,
  useMemo,
  useRef,
  type ReactNode,
  type KeyboardEvent,
} from "react";
import {
  Radar,
  Upload,
  Download,
  ChevronRight,
  X,
  Check,
  HelpCircle,
  TriangleAlert,
  FolderOpen,
  Undo2,
} from "lucide-react";
import {
  displayStatus,
  statuses,
  risks,
  choices,
  advice,
  type Risk,
  type Status,
} from "./config.ts";
import {
  parseCSV,
  groups,
  snippet,
  anonymize,
  different,
  exportData,
  download,
  type PageRow,
  type Group,
  type Choice,
} from "./core.ts";
import "./style.css";

const fmt = (n: number) => n.toLocaleString("id-ID");
const key = "radar-domain.sesi.v3";
type Session = { rows: PageRow[]; example: boolean };
function readSession(): Session {
  try {
    const stored = sessionStorage.getItem(key);
    if (stored) return JSON.parse(stored);
    const old = JSON.parse(
      sessionStorage.getItem("radar-domain.sesi.v1") || "[]",
    ) as (Omit<PageRow, "manual"> & { manual?: Choice | "Nonpromosi" })[];
    return {
      rows: old.map((p) => ({
        ...p,
        manual: p.manual === "Nonpromosi" ? "Bukan promosi" : p.manual,
      })),
      example:
        old.length === 11 &&
        old.every((p) => /^contoh-[a-e]\.invalid$/.test(p.domain)),
    };
  } catch {
    return { rows: [], example: false };
  }
}
const visual = ["Promosi", "Perlu ditinjau", "Aman"] as const;
type Label = (typeof visual)[number];
const icons = {
  Promosi: TriangleAlert,
  "Perlu ditinjau": HelpCircle,
  Aman: Check,
};
function Mark({ label, box = false }: { label: Label; box?: boolean }) {
  const Icon = icons[label];
  return (
    <span
      className={(box ? "box " : "marker ") + "c" + visual.indexOf(label)}
      role="img"
      aria-label={label}
      title={label}
    >
      <Icon size={box ? 15 : 18} aria-hidden />
      {!box && label}
    </span>
  );
}
function Composition({ g }: { g: Group }) {
  if (g.pages.length <= 24)
    return (
      <div className="boxes">
        {g.pages.map((p) => (
          <Mark key={p.id} label={displayStatus[p.status]} box />
        ))}
      </div>
    );
  const values = [g.counts[0], g.counts[2] + g.counts[3], g.counts[1]];
  return (
    <div className="aggregate">
      <div className="track" aria-hidden>
        {values.map(
          (v, i) =>
            v > 0 && <i className={"fill" + i} key={i} style={{ flex: v }} />,
        )}
      </div>
      {visual.map(
        (v, i) =>
          values[i] > 0 && (
            <span key={v}>
              {values[i]} {v}
            </span>
          ),
      )}
    </div>
  );
}
type Panel = "data" | "about" | "detail" | null;
function Modal({
  title,
  close,
  children,
  wide = false,
  onKey,
}: {
  title: string;
  close: () => void;
  children: ReactNode;
  wide?: boolean;
  onKey?: (e: KeyboardEvent) => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const el = ref.current!;
    el.showModal();
    return () => el.close();
  }, []);
  return (
    <dialog
      ref={ref}
      className={wide ? "drawer" : "modal"}
      aria-labelledby="dialog-title"
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
      onKeyDown={onKey}
    >
      <div className="modalhead">
        <h2 id="dialog-title">{title}</h2>
        <button className="iconbtn" onClick={close} aria-label="Tutup (Esc)">
          <X size={20} />
        </button>
      </div>
      {children}
    </dialog>
  );
}
function App() {
  const [session, setSession] = useState(readSession),
    [panel, open] = useState<Panel>(null),
    [id, select] = useState(""),
    [filter, setFilter] = useState<Risk | "Semua">("Semua"),
    [msg, say] = useState(""),
    [error, fail] = useState(""),
    [busy, loading] = useState(false),
    [undo, clearUndo] = useState<Pick<
      PageRow,
      "id" | "manual" | "waktu"
    > | null>(null);
  const [config, setConfig] = useState<{
    show_domains: boolean;
    metrics: { n: number; f1: number } | null;
  }>({ show_domains: false, metrics: null });
  const upload = useRef<HTMLInputElement>(null);
  useEffect(() => {
    fetch("/api/config")
      .then((r) => r.json())
      .then(setConfig)
      .catch(() =>
        fail(
          "Konfigurasi gagal dimuat. Jalankan server lokal lalu muat ulang.",
        ),
      );
  }, []);
  useEffect(() => {
    if (msg) {
      const timer = setTimeout(() => say(""), 4000);
      return () => clearTimeout(timer);
    }
  }, [msg]);
  const data = session.rows,
    gs = useMemo(
      () => groups(data, config.show_domains),
      [data, config.show_domains],
    );
  const page = data.find((p) => p.id === id),
    group = gs.find((g) => g.key === page?.domain);
  const reviewed = data.filter((p) => p.manual).length;
  const queue = gs
    .flatMap((g) => g.pages)
    .filter((p) => !p.manual && p.status !== "nonpromosi")
    .sort(
      (a, b) => Number(b.status === "promosi") - Number(a.status === "promosi"),
    );
  function persist(rows: PageRow[], example = session.example) {
    const next = { rows, example };
    sessionStorage.setItem(key, JSON.stringify(next));
    setSession(next);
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
      persist(next, example);
      clearUndo(null);
      setFilter("Semua");
      open(null);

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
  function move(p: PageRow) {
    select(p.id);
    say("");
    open("detail");
  }
  function next() {
    const target = queue.find((p) => p.id !== id);
    if (target) move(target);
  }
  function save(c: Choice) {
    if (!page) return;
    try {
      persist(
        data.map((p) =>
          p.id === id
            ? { ...p, manual: c, waktu: new Date().toISOString() }
            : p,
        ),
      );
      clearUndo({ id, manual: page.manual, waktu: page.waktu });
      say("Keputusan tersimpan");
    } catch {
      fail("Penyimpanan sesi gagal. Ekspor data sebelum mencoba lagi.");
    }
  }
  function revert() {
    if (!undo) return;
    try {
      persist(data.map((p) => (p.id === undo.id ? { ...p, ...undo } : p)));
      select(undo.id);
      clearUndo(null);
      say("Keputusan diurungkan");
    } catch {
      fail("Keputusan gagal diurungkan. Periksa ruang browser.");
    }
  }
  function close() {
    if (!busy) {
      open(null);
      select("");
      say("");
      fail("");
    }
  }
  function exportFiles() {
    const out = exportData(gs);
    download("ringkasan_domain.csv", out.domains);
    download("keputusan_halaman.csv", out.pages);
  }
  const exportButton = (
    <button disabled={!gs.length} onClick={exportFiles}>
      <Download size={17} />
      Ekspor
    </button>
  );
  function keypress(e: KeyboardEvent) {
    if (
      e.ctrlKey ||
      e.metaKey ||
      e.altKey ||
      e.repeat ||
      e.target instanceof HTMLSelectElement
    )
      return;
    const k = e.key.toLowerCase();
    const i = ["p", "b", "r"].indexOf(k);
    if (i >= 0) {
      e.preventDefault();
      save(choices[i]);
    } else if (k === "n") {
      e.preventDefault();
      next();
    } else if (k === "z") {
      e.preventDefault();
      revert();
    }
  }
  const pos = group && page ? group.pages.indexOf(page) : 0;
  const alert = error && <p role="alert">{error}</p>;
  return (
    <>
      <header>
        <div className="mast">
          <div className="brand">
            <Radar /> Radar domain
          </div>
          <div className="actions">
            <button onClick={() => open("data")}>
              <Upload size={17} />
              Muat data
            </button>
            {exportButton}
          </div>
        </div>
      </header>
      <main>
        <div className="heading">
          <div>
            <h1>Domain yang perlu ditinjau</h1>
            <p>Prioritaskan halaman promosi dan halaman yang perlu ditinjau.</p>
          </div>
          <button className="primary" disabled={!queue.length} onClick={next}>
            Tinjau berikutnya
          </button>
        </div>
        {session.example && (
          <p className="banner">
            Data contoh (ilustrasi), bukan hasil pengukuran
          </p>
        )}
        <div className="control">
          <div className="filters" aria-label="Filter status domain">
            {(["Semua", ...risks] as const).map((r) => (
              <button
                key={r}
                aria-pressed={filter === r}
                onClick={() => setFilter(r)}
              >
                {r}
                <strong>
                  {r === "Semua"
                    ? gs.length
                    : gs.filter((g) => g.risk === r).length}
                </strong>
              </button>
            ))}
          </div>
          <div className="progress">
            <b>
              Ditinjau {reviewed} dari {data.length} halaman
            </b>
            <progress
              value={reviewed}
              max={data.length || 1}
              aria-label="Progres tinjauan"
            />
          </div>
        </div>
        <div className="legend">
          <b>Status halaman</b>
          {visual.map((v) => (
            <Mark label={v} key={v} />
          ))}
        </div>
        {gs.length ? (
          <section aria-label="Daftar domain">
            <div className="thead drow" aria-hidden>
              <span>Domain</span>
              <span>Halaman</span>
              <span>Status domain</span>
              <span />
            </div>
            {gs
              .filter((g) => filter === "Semua" || g.risk === filter)
              .map((g) => (
                <button
                  className="item drow"
                  key={g.key}
                  onClick={() =>
                    move(
                      g.pages.find((p) => p.status === "promosi") ||
                        g.pages.find((p) => p.status !== "nonpromosi") ||
                        g.pages[0],
                    )
                  }
                >
                  <span className="name">
                    {g.name}
                    <small>{g.pages.length} halaman</small>
                  </span>
                  <Composition g={g} />
                  <span className={"risk r" + risks.indexOf(g.risk)}>
                    {g.risk}
                  </span>
                  <ChevronRight size={18} aria-hidden />
                </button>
              ))}
            {filter !== "Semua" && !gs.some((g) => g.risk === filter) && (
              <p>Tidak ada domain dengan status ini. Pilih Semua.</p>
            )}
          </section>
        ) : (
          <section className="empty">
            <FolderOpen size={31} />
            <h2>Mulai dengan daftar halaman</h2>
            <p>Pilih Muat data untuk membuka CSV atau mencoba data contoh.</p>
            <button className="primary" onClick={() => open("data")}>
              Muat data
            </button>
          </section>
        )}
        <p className="diff">
          {reviewed < 10
            ? "Selisih akan dihitung setelah 10 keputusan"
            : fmt(data.filter(different).length) +
              " keputusan berbeda dari status aplikasi."}
        </p>
        <footer>
          Data dan keputusan tersimpan di tab ini selama sesi.
          <button className="link" onClick={() => open("about")}>
            Tentang dan keterbatasan
          </button>
        </footer>
        {!panel && alert}
        <p className="toast" role="status">
          {!panel && msg}
        </p>
      </main>
      {panel === "data" && (
        <Modal title="Muat data" close={close}>
          <div className="body">
            <p>
              Pilih satu CSV hingga 300 halaman dan 1 MB. Pemuatan berhasil
              mengganti data dan keputusan sesi ini.
            </p>
            <p>
              Sertakan <b>domain</b> dan <b>teks</b> atau <b>status</b>. Teks
              tanpa status diperiksa secara lokal.
            </p>
            <details>
              <summary>Format CSV</summary>
              <p>
                Status asli yang diterima: {statuses.join(", ")}. Kolom
                opsional: id, tanggal (YYYY-MM-DD), skor, alasan. Gunakan ID
                unik tanpa nama situs atau data pribadi.
              </p>
            </details>
            <input
              ref={upload}
              hidden
              type="file"
              accept=".csv,text/csv"
              onChange={(e) => void load(e.target.files?.[0])}
            />
            <div className="actions">
              <button
                className="primary"
                disabled={busy}
                onClick={() => upload.current?.click()}
              >
                Pilih CSV
              </button>
              <button
                disabled={busy}
                onClick={() => void load(undefined, true)}
              >
                Muat data contoh
              </button>
            </div>
            {busy && <p role="status">Memeriksa teks…</p>}
            {alert}
          </div>
        </Modal>
      )}
      {panel === "about" && (
        <Modal title="Tentang dan keterbatasan" close={close}>
          <div className="body">
            <h3>Prioritas domain</h3>
            <p>
              Satu halaman Promosi memberi status Ada promosi. Tanpa promosi,
              halaman yang perlu ditinjau memberi status Perlu ditinjau. Jika
              semua halaman Aman, domain berstatus Bersih. Aturan prioritas ini
              belum diuji independen.
            </p>
            <h3>Hasil penelitian</h3>
            <p>
              {config.metrics
                ? "Baseline publik memperoleh Macro-F1 " +
                  config.metrics.f1.toLocaleString("id-ID", {
                    maximumFractionDigits: 4,
                  }) +
                  " pada panel " +
                  config.metrics.n +
                  " domain."
                : "[belum tersedia]"}{" "}
              Panel kecil ini bersifat indikatif. Model V11 asli tidak tersedia.
              Akurasi pada halaman baru belum terbukti.
            </p>
            <h3>Keputusan dan privasi</h3>
            <p>
              Penilai melihat status sebelum memutuskan. Keputusan tidak buta
              ini tidak dapat dipakai sebagai bukti akurasi. Teks diproses di
              komputer lokal. Ekspor menyimpan dua CSV ke perangkat.
            </p>
          </div>
        </Modal>
      )}
      {panel === "detail" && group && page && (
        <Modal title={group.name} wide close={close} onKey={keypress}>
          <div className="detailbody" key={page.id}>
            <span className={"risk r" + risks.indexOf(group.risk)}>
              {group.risk}
            </span>
            <p className="advice">
              <b>Tindakan disarankan</b> · Usulan penulis
              <br />
              {advice[group.risk]}
            </p>
            <div className="pagebar">
              <label>
                Halaman{" "}
                <select
                  aria-label="Pilih halaman domain"
                  value={id}
                  onChange={(e) => select(e.target.value)}
                >
                  {group.pages.map((p, i) => (
                    <option key={p.id} value={p.id}>
                      {i + 1} dari {group.pages.length}
                    </option>
                  ))}
                </select>
              </label>
              <Mark label={displayStatus[page.status]} />
            </div>
            {displayStatus[page.status] === "Perlu ditinjau" && (
              <p className="why">
                {page.status === "perlu verifikasi"
                  ? "Perlu verifikasi manual"
                  : "Konteks belum cukup"}
              </p>
            )}
            <blockquote>
              {anonymize(page.teks, config.show_domains) ||
                "Cuplikan belum tersedia."}
            </blockquote>
            <details>
              <summary>Detail teknis</summary>
              <dl>
                <dt>Status asli</dt>
                <dd>{page.status}</dd>
                <dt>Skor keputusan</dt>
                <dd>
                  {page.skor === null
                    ? "[belum tersedia]"
                    : page.skor.toLocaleString("id-ID", {
                        maximumFractionDigits: 4,
                      })}
                </dd>
                {page.alasan &&
                  group.pages.some((p) => p.alasan !== page.alasan) && (
                    <>
                      <dt>Dasar pemeriksaan</dt>
                      <dd>{page.alasan}</dd>
                    </>
                  )}
                {page.tanggal && (
                  <>
                    <dt>Tanggal halaman</dt>
                    <dd>{page.tanggal}</dd>
                  </>
                )}
              </dl>
            </details>
            {group.pages.some((p) => p.tanggal) && (
              <details>
                <summary>Riwayat tanggal</summary>
                {group.pages
                  .map((p, i) => ({ p, i }))
                  .filter((x) => x.p.tanggal)
                  .sort((a, b) => a.p.tanggal.localeCompare(b.p.tanggal))
                  .map(({ p, i }) => (
                    <p key={p.id}>
                      {p.tanggal} · Halaman {i + 1}
                    </p>
                  ))}
              </details>
            )}
            <div className="actions lower">{exportButton}</div>
          </div>
          <div className="decision">
            <div className="decisionhead">
              <b>Keputusan manusia</b>
              <button onClick={revert} disabled={!undo}>
                <Undo2 size={15} />
                Urungkan (Z)
              </button>
            </div>
            <div className="choices">
              {choices.map((c, i) => (
                <button
                  aria-pressed={page.manual === c}
                  onClick={() => save(c)}
                  key={c}
                >
                  {c} <kbd>{["P", "B", "R"][i]}</kbd>
                </button>
              ))}
            </div>
            <div className="decisionfoot">
              <small role="status">
                {msg ||
                  (page.manual
                    ? "Keputusan: " + page.manual
                    : "Halaman " + (pos + 1) + " belum ditinjau")}
              </small>
              <button disabled={!queue.some((p) => p.id !== id)} onClick={next}>
                Berikutnya (N)
              </button>
            </div>
            {alert}
          </div>
        </Modal>
      )}
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
