import { createRoot } from "react-dom/client";
import { useState, useEffect, useMemo, useRef, type ReactNode } from "react";
import {
  Radar,
  Upload,
  Download,
  X,
  Circle,
  HelpCircle,
  TriangleAlert,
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
  samplePages,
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
type SampleRun = {
  ids: string[];
  done: string[];
  decisions?: Record<string, Choice>;
  seed: number;
  active: boolean;
};
type Session = {
  rows: PageRow[];
  example: boolean;
  sample?: SampleRun;
  warning?: string;
};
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
const visual = ["Promosi", "Perlu ditinjau", "Tidak terindikasi"] as const;
type Label = (typeof visual)[number];
const icons = {
  Promosi: TriangleAlert,
  "Perlu ditinjau": HelpCircle,
  "Tidak terindikasi": Circle,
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
  if (g.pages.length <= 80)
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
type Panel = "data" | "about" | "sample" | null;
function Modal({
  title,
  close,
  children,
}: {
  title: string;
  close: () => void;
  children: ReactNode;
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
      className="modal"
      aria-labelledby="dialog-title"
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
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
    [filter, setFilter] = useState<Risk | "Semua" | "Perlu perhatian">(
      "Perlu perhatian",
    ),
    [msg, say] = useState(""),
    [error, fail] = useState(""),
    [busy, loading] = useState(false),
    [undo, clearUndo] = useState<
      | (Pick<PageRow, "id" | "manual" | "waktu" | "sumber_antrean"> & {
          sample?: SampleRun;
        })
      | null
    >(null);
  const [query, search] = useState(""),
    [limit, setLimit] = useState(100),
    [expanded, expand] = useState(false),
    [processed, setProcessed] = useState(""),
    [count, setCount] = useState(5),
    [seed, setSeed] = useState(0);
  const [config, setConfig] = useState<{
    show_domains: boolean;
    metrics: {
      n: number;
      f1: number;
      recall?: { k: number; n: number; nilai: number };
    } | null;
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
  const sample = session.sample,
    sampling = !!sample?.active;
  const lookup = useMemo(() => new Map(data.map((p) => [p.id, p])), [data]);
  const pending = sampling
    ? sample!.ids
        .filter((i) => !sample!.done.includes(i))
        .map((i) => lookup.get(i)!)
    : queue;
  const categories = ["Perlu perhatian", ...risks, "Semua"] as const;
  function matches(g: Group, f: typeof filter) {
    return (
      f === "Semua" ||
      (f === "Perlu perhatian" ? g.risk !== "Tidak terindikasi" : f === g.risk)
    );
  }
  const filtered = gs.filter(
    (g) =>
      matches(g, filter) &&
      g.name.toLowerCase().includes(query.trim().toLowerCase()),
  );
  function persist(next: Session) {
    sessionStorage.setItem(key, JSON.stringify(next));
    setSession(next);
  }
  async function load(file?: File, example = false) {
    if (!file && !example) return;
    fail("");
    say("");
    loading(true);
    setProcessed("");
    try {
      let raw;
      if (file) {
        if (file.size > 32_000_000)
          throw Error("File terlalu besar. Gunakan CSV hingga 32 MB.");
        try {
          raw = new TextDecoder("utf-8", { fatal: true }).decode(
            await file.arrayBuffer(),
          );
        } catch {
          throw Error(
            "Encoding tidak valid. Simpan CSV sebagai UTF-8 lalu coba lagi.",
          );
        }
      } else {
        const r = await fetch("/contoh.csv");
        if (!r.ok) throw Error("Contoh gagal dibuka. Muat CSV lokal.");
        raw = await r.text();
      }
      const skipped: Record<string, number> = {};
      const items = parseCSV(raw, skipped);
      const missing = items.filter((p) => p.status === null);
      for (let i = 0; i < missing.length; i += 30) {
        const batch = missing.slice(i, i + 30);
        setProcessed(fmt(i) + " dari " + fmt(missing.length) + " halaman");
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
        teks: Array.from(anonymize(p.teks, config.show_domains))
          .slice(0, 1000)
          .join(""),
      }));
      persist({
        rows: next,
        example,
        warning: Object.entries(skipped)
          .map(([reason, n]) => n + " baris dilewati. " + reason)
          .join(" "),
      });
      select("");
      search("");
      setLimit(100);
      clearUndo(null);
      setFilter("Perlu perhatian");
      open(null);

      say(
        "CSV dimuat: " +
          fmt(new Set(next.map((p) => p.domain)).size) +
          " domain, " +
          fmt(next.length) +
          " halaman.",
      );
    } catch (e) {
      if (e instanceof DOMException && e.name === "QuotaExceededError") {
        fail(
          "Ruang sesi browser penuh. Bagi CSV menjadi file yang lebih kecil lalu muat kembali.",
        );
        return;
      }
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
    const g = gs.find((g) => g.key === p.domain)!;
    if (!matches(g, filter)) setFilter(g.risk);
    if (query && !g.name.toLowerCase().includes(query.toLowerCase()))
      search("");
    const index = gs.indexOf(g);
    setLimit((n) => Math.max(n, 100 * Math.ceil((index + 1) / 100)));
    select(p.id);
    expand(false);
  }
  useEffect(() => {
    if (id)
      document
        .querySelector(".item[aria-pressed=true]")
        ?.scrollIntoView({ block: "nearest" });
  }, [id]);
  function advance() {
    const i = pending.findIndex((p) => p.id === id);
    const target = pending[(i + 1) % pending.length];
    if (target) move(target);
  }
  function save(c: Choice) {
    if (!page) return;
    const fromSample = sampling && sample!.ids.includes(id);
    const nextSample = fromSample
      ? {
          ...sample!,
          decisions: { ...sample!.decisions, [id]: c },
          done: [...new Set([...sample!.done, id])],
        }
      : sample;
    try {
      persist({
        ...session,
        sample: nextSample,
        rows: data.map((p) =>
          p.id === id
            ? {
                ...p,
                manual: c,
                waktu: new Date().toISOString(),
                sumber_antrean: fromSample ? "sampel_acak" : "prioritas",
              }
            : p,
        ),
      });
      clearUndo({
        id,
        manual: page.manual,
        waktu: page.waktu,
        sumber_antrean: page.sumber_antrean,
        sample,
      });
      const next = pending.find((p) => p.id !== id);
      if (next) move(next);
      else select("");
      say("Keputusan tersimpan");
    } catch {
      fail("Keputusan gagal disimpan. Periksa ruang penyimpanan tab.");
    }
  }
  function revert() {
    if (!undo) return;
    const { sample: before, ...old } = undo;
    persist({
      ...session,
      sample: before,
      rows: data.map((p) => (p.id === old.id ? { ...p, ...old } : p)),
    });
    move(lookup.get(old.id)!);
    clearUndo(null);
    say("Keputusan diurungkan");
  }
  function close() {
    if (!busy) {
      open(null);
      fail("");
    }
  }
  function pickGroup(g: Group) {
    move(
      g.pages.find((p) => p.status === "promosi") ||
        g.pages.find((p) => p.status !== "nonpromosi") ||
        g.pages[0],
    );
  }
  function domainStep(step: number) {
    const i = filtered.findIndex((g) => g.key === group?.key);
    const g = filtered[Math.max(0, Math.min(filtered.length - 1, i + step))];
    if (g) pickGroup(g);
  }
  function pageStep(step: number) {
    if (group && page) {
      const p = group.pages[group.pages.indexOf(page) + step];
      if (p) move(p);
    }
  }
  function startSample() {
    const ids = samplePages(gs, count, seed);
    if (!ids.length) return;
    persist({ ...session, sample: { ids, seed, done: [], active: true } });
    clearUndo(null);
    search("");
    setFilter("Tidak terindikasi");
    move(lookup.get(ids[0])!);
    open(null);
  }
  useEffect(() => {
    function press(e: globalThis.KeyboardEvent) {
      if (
        panel ||
        e.ctrlKey ||
        e.metaKey ||
        e.altKey ||
        e.repeat ||
        e.target instanceof HTMLInputElement ||
        e.target instanceof HTMLTextAreaElement
      )
        return;
      const k = e.key.toLowerCase(),
        i = ["p", "b", "r"].indexOf(k);
      if (i >= 0) save(choices[i]);
      else if (k === "n") advance();
      else if (k === "z") revert();
      else if (k === "escape") select("");
      else if (k === "arrowdown" || k === "arrowup")
        domainStep(k === "arrowdown" ? 1 : -1);
      else if (k === "arrowleft" || k === "arrowright")
        pageStep(k === "arrowright" ? 1 : -1);
      else return;
      e.preventDefault();
    }
    window.addEventListener("keydown", press);
    return () => window.removeEventListener("keydown", press);
  });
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
  const alert = error && <p role="alert">{error}</p>;
  const position = group && page ? group.pages.indexOf(page) : -1;
  return (
    <>
      <header>
        <div className="mast">
          <span className="brand">
            <Radar />
            Radar domain
          </span>
          <div className="actions">
            <button
              className="primary"
              disabled={!pending.length}
              onClick={advance}
            >
              Tinjau berikutnya (N)
            </button>
            <button onClick={() => open("data")}>
              <Upload size={17} />
              Muat CSV
            </button>
            {exportButton}
          </div>
        </div>
      </header>
      <main>
        <div className="heading">
          <h1>Domain</h1>
          {session.example && (
            <p className="banner">
              Data contoh (ilustrasi), bukan hasil pengukuran
            </p>
          )}
        </div>
        <section className="control">
          <div className="filters">
            {categories.map((f) => (
              <button
                key={f}
                aria-pressed={filter === f}
                onClick={() => {
                  setFilter(f);
                  setLimit(100);
                  select("");
                }}
              >
                {f}{" "}
                <strong>{fmt(gs.filter((g) => matches(g, f)).length)}</strong>
              </button>
            ))}
            <button
              disabled={!gs.some((g) => g.risk === "Tidak terindikasi")}
              onClick={() => {
                setSeed(
                  sample?.seed ?? crypto.getRandomValues(new Uint32Array(1))[0],
                );
                open("sample");
              }}
            >
              Periksa sampel
            </button>
          </div>
          <div className="progres">
            <b>
              Ditinjau {fmt(reviewed)} dari {fmt(data.length)} halaman
            </b>
            <progress
              value={reviewed}
              max={data.length || 1}
              aria-label="Kemajuan tinjauan"
            />
            <small>
              {reviewed < 10
                ? "Selisih akan dihitung setelah 10 keputusan"
                : fmt(data.filter(different).length) + " keputusan berbeda"}
            </small>
          </div>
        </section>
        {session.warning && (
          <p className="warning" role="status">
            {session.warning}
          </p>
        )}
        {sample && (
          <section className="samplebar">
            <div>
              <b>Ringkasan sampel</b> · Seed {sample.seed} · Ditinjau{" "}
              {sample.done.length} dari {sample.ids.length}
              <p>
                Dari {sample.ids.length} halaman sampel,{" "}
                {
                  sample.done.filter(
                    (i) =>
                      (sample.decisions?.[i] ?? lookup.get(i)?.manual) ===
                      "Promosi",
                  ).length
                }{" "}
                diputuskan Promosi. Sampel kecil dan keputusan tidak buta, bukan
                estimasi akurasi.
              </p>
            </div>
            <button
              onClick={() => {
                persist({
                  ...session,
                  sample: { ...sample, active: !sampling },
                });
                select("");
                setFilter(sampling ? "Perlu perhatian" : "Tidak terindikasi");
              }}
            >
              {sampling ? "Kembali ke prioritas" : "Lanjutkan sampel"}
            </button>
          </section>
        )}
        <div className="workspace">
          <section className="listpane" aria-label="Daftar domain">
            <div className="listhead">
              <label>
                Cari domain{" "}
                <input
                  type="search"
                  placeholder="Nama domain"
                  value={query}
                  onChange={(e) => {
                    search(e.target.value);
                    setLimit(100);
                  }}
                />
              </label>
              <div className="legend">
                {visual.map((v) => (
                  <Mark key={v} label={v} />
                ))}
              </div>
            </div>
            <div className="thead drow">
              <span>Domain</span>
              <span>Halaman</span>
              <span>Status domain</span>
            </div>
            {filtered.slice(0, limit).map((g) => (
              <button
                className="item drow"
                key={g.key}
                aria-pressed={group?.key === g.key}
                onClick={() => pickGroup(g)}
              >
                <span className="name">
                  {g.name}
                  <small>{g.pages.length} halaman</small>
                </span>
                <Composition g={g} />
                <span className={"risk r" + risks.indexOf(g.risk)}>
                  {g.risk}
                </span>
              </button>
            ))}
            {filtered.length > limit && (
              <button onClick={() => setLimit(limit + 100)}>
                Muat 100 domain berikutnya
              </button>
            )}
            {!filtered.length && (
              <div className="empty">
                <h2>
                  {gs.length
                    ? "Tidak ada domain yang cocok"
                    : "Belum ada halaman"}
                </h2>
                <p>
                  {gs.length
                    ? "Ubah filter atau kata pencarian."
                    : "Muat CSV atau coba data contoh untuk mulai meninjau."}
                </p>
                {!gs.length && (
                  <button onClick={() => open("data")}>Muat data contoh</button>
                )}
              </div>
            )}
          </section>
          <section className="review" aria-label="Panel tinjau">
            <div className="reviewhead">
              <h2>{group ? group.name : "Panel tinjau"}</h2>
              <div className="actions">
                <button
                  aria-label="Domain sebelumnya (↑)"
                  onClick={() => domainStep(-1)}
                  disabled={!filtered.length}
                >
                  ↑
                </button>
                <button
                  aria-label="Domain berikutnya (↓)"
                  onClick={() => domainStep(1)}
                  disabled={!filtered.length}
                >
                  ↓
                </button>
                <button disabled={!id} onClick={() => select("")}>
                  Kosongkan (Esc)
                </button>
              </div>
            </div>
            {page && group ? (
              <div className="reading" key={id}>
                <span className={"risk r" + risks.indexOf(group.risk)}>
                  {group.risk}
                </span>
                <p className="advice">
                  <b>Tindakan disarankan</b> · Usulan penulis
                  <br />
                  {advice[group.risk]}
                </p>
                <div className="pagebar">
                  <b>
                    Halaman {position + 1} dari {group.pages.length}
                  </b>
                  <div className="actions">
                    <button
                      aria-label="Halaman sebelumnya (←)"
                      disabled={!position}
                      onClick={() => pageStep(-1)}
                    >
                      ←
                    </button>
                    <button
                      aria-label="Halaman berikutnya (→)"
                      disabled={position + 1 >= group.pages.length}
                      onClick={() => pageStep(1)}
                    >
                      →
                    </button>
                  </div>
                </div>
                <div className="pagetiles">
                  {group.pages.map((p, i) => (
                    <button
                      key={p.id}
                      aria-label={
                        "Halaman " +
                        (i + 1) +
                        ", " +
                        displayStatus[p.status] +
                        (p.manual ? ", sudah ditinjau" : "")
                      }
                      aria-pressed={id === p.id}
                      className={p.manual ? "done" : ""}
                      onClick={() => move(p)}
                    >
                      <Mark label={displayStatus[p.status]} box />
                    </button>
                  ))}
                </div>
                <Mark label={displayStatus[page.status]} />
                {displayStatus[page.status] === "Perlu ditinjau" && (
                  <small>
                    {" "}
                    ·{" "}
                    {page.status === "perlu verifikasi"
                      ? "perlu verifikasi manual"
                      : page.status}
                  </small>
                )}
                <blockquote>
                  {(expanded ? page.teks : snippet(page.teks)) ||
                    "Cuplikan belum tersedia."}
                </blockquote>
                {Array.from(page.teks).length > 200 && (
                  <button onClick={() => expand(!expanded)}>
                    {expanded ? "Ringkas cuplikan" : "Perluas cuplikan"}
                  </button>
                )}
                <details>
                  <summary>Detail teknis</summary>
                  <dl>
                    <dt>Status asli</dt>
                    <dd>{page.status}</dd>
                    <dt>Skor keputusan</dt>
                    <dd>
                      {page.skor?.toLocaleString("id-ID", {
                        maximumFractionDigits: 4,
                      }) ?? "[belum tersedia]"}
                    </dd>
                    {page.tanggal && (
                      <>
                        <dt>Tanggal</dt>
                        <dd>{page.tanggal}</dd>
                      </>
                    )}
                    {page.alasan && (
                      <>
                        <dt>Dasar pemeriksaan</dt>
                        <dd>{page.alasan}</dd>
                      </>
                    )}
                  </dl>
                </details>
                <div className="decision">
                  <b>Keputusan manusia</b>
                  <div className="choices">
                    {choices.map((c, i) => (
                      <button
                        key={c}
                        aria-pressed={c === page.manual}
                        onClick={() => save(c)}
                      >
                        {c} <kbd>{["P", "B", "R"][i]}</kbd>
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              <p className="panelhint">
                Pilih domain atau tekan N untuk halaman prioritas berikutnya
              </p>
            )}
            <div className="reviewfoot">
              <button disabled={!undo} onClick={revert}>
                Urungkan (Z)
              </button>
              <button
                disabled={!pending.some((p) => p.id !== id)}
                onClick={advance}
              >
                Lewati (N)
              </button>
            </div>
          </section>
        </div>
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
              Pilih CSV UTF-8 hingga 32 MB. Pemuatan berhasil mengganti data dan
              keputusan sesi ini.
            </p>
            <p>
              Sertakan domain atau URL serta teks atau status. Kolom host,
              hostname, final_url, doc, text, isi, content dan tanggal ISO
              dikenali otomatis. Teks tanpa status diperiksa secara lokal.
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
            {busy && <p role="status">Memeriksa teks… {processed}</p>}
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
              semua halaman Tidak terindikasi, domain juga berstatus Tidak
              terindikasi. Aturan prioritas ini belum diuji independen.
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
            <p>
              Recall promosi pada panel uji:{" "}
              {config.metrics?.recall
                ? config.metrics.recall.k +
                  " dari " +
                  config.metrics.recall.n +
                  " (" +
                  (config.metrics.recall.nilai * 100).toLocaleString("id-ID", {
                    maximumFractionDigits: 2,
                  }) +
                  "%)"
                : "[belum tersedia]"}
              . Model dapat melewatkan halaman promosi.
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
      {panel === "sample" && (
        <Modal title="Periksa sampel" close={close}>
          <form
            className="body"
            onSubmit={(e) => {
              e.preventDefault();
              startSample();
            }}
          >
            <p>Pilih halaman acak dari domain Tidak terindikasi.</p>
            <label>
              Jumlah halaman{" "}
              <input
                type="number"
                min={3}
                max={20}
                required
                value={count || ""}
                onChange={(e) => setCount(e.target.valueAsNumber || 0)}
              />
            </label>
            <label>
              Seed{" "}
              <input
                type="number"
                min={0}
                max={4294967295}
                required
                value={Number.isFinite(seed) ? seed : ""}
                onChange={(e) => setSeed(e.target.valueAsNumber)}
              />
            </label>
            <p>Jika halaman tersedia lebih sedikit, seluruhnya diambil.</p>
            <button className="primary">Mulai sampel</button>
          </form>
        </Modal>
      )}
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
