import Papa from "papaparse";
import {
  displayStatus,
  choices,
  riskFor,
  risks,
  statuses,
  type Status,
} from "./config.ts";
export type Choice = (typeof choices)[number];
export type PageRow = {
  id: string;
  domain: string;
  teks: string;
  tanggal: string;
  status: Status;
  skor: number | null;
  alasan: string;
  manual?: Choice;
  waktu?: string;
  sumber_antrean?: "prioritas" | "sampel_acak";
};
export type Input = Omit<PageRow, "status"> & { status: Status | null };
export function parseCSV(
  raw: string,
  skipped?: Record<string, number>,
): Input[] {
  const p = Papa.parse<Record<string, string>>(raw, {
    header: true,
    skipEmptyLines: "greedy",
    transformHeader: (h) => h.trim().toLowerCase(),
  });
  const badRows = new Set(
    p.errors
      .filter((e) => e.type === "FieldMismatch" && e.row !== undefined)
      .map((e) => e.row),
  );
  if (
    p.errors.some(
      (e) => !skipped || e.type !== "FieldMismatch" || e.row === undefined,
    ) ||
    Object.keys(p.meta.renamedHeaders || {}).length
  )
    throw Error(
      "Struktur CSV tidak valid. Gunakan header unik dan jumlah kolom yang sama di setiap baris.",
    );
  const fields = p.meta.fields || [];
  const column = (...names: string[]) =>
    names.find((n) => fields.includes(n)) || "";
  const domainKey = column("domain", "hostname", "host"),
    urlKeys = ["final_url", "url", "alamat_url"].filter((n) =>
      fields.includes(n),
    );
  const textKey = column("teks", "doc", "text", "isi", "content"),
    dateKey = column("tanggal", "checked", "recorded", "date");
  if (
    (!domainKey && !urlKeys.length) ||
    (!textKey && !fields.includes("status"))
  )
    throw Error(
      "Kolom belum lengkap. Sertakan domain atau URL, serta teks atau status.",
    );
  if (!p.data.length)
    throw Error("File kosong. Sertakan minimal satu halaman.");
  const ids = new Set<string>(),
    urls = new Set<string>(),
    rows: Input[] = [];
  p.data.forEach((r, i) => {
    try {
      function fail(message: string): never {
        throw Error(message);
      }
      if (badRows.has(i))
        fail(
          "Jumlah kolom berbeda dari header. Periksa pemisah atau tanda kutip.",
        );
      const address = urlKeys.map((k) => r[k]?.trim()).find(Boolean) || "";
      let host = "",
        url = "";
      if (address) {
        try {
          const u = new URL(address);
          if (!["http:", "https:"].includes(u.protocol)) throw Error();
          u.hash = "";
          host = u.hostname;
          url = u.href;
        } catch {
          fail("URL tidak valid. Gunakan URL HTTP atau HTTPS lengkap.");
        }
      }
      const domain = (r[domainKey]?.trim() || host)
        .toLowerCase()
        .replace(/\.$/, "");
      if (
        !domain ||
        domain.length > 253 ||
        !domain
          .split(".")
          .every((s) => /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(s))
      )
        fail("Isi nama host tanpa protokol, spasi atau jalur URL.");
      const status = (r.status?.trim().toLowerCase() || null) as Status | null;
      if (status && !statuses.includes(status))
        fail("Gunakan salah satu dari empat status aplikasi.");
      const teks = r[textKey]?.trim() || "";
      if (!status && (!teks || Array.from(teks).length > 24000))
        fail("Isi teks 1–24.000 karakter atau sertakan status aplikasi.");
      const id = r.id?.trim() || String(i + 1);
      if (ids.has(id))
        fail("ID berulang. Gunakan ID unik untuk setiap halaman.");
      if (url && urls.has(url))
        fail("URL berulang. Periksa duplikasi halaman.");
      const value = r[dateKey]?.trim() || "";
      const tanggal =
        /^\d{4}-\d{2}-\d{2}T/.test(value) && Number.isFinite(Date.parse(value))
          ? value.slice(0, 10)
          : value;
      if (
        tanggal &&
        (!/^\d{4}-\d{2}-\d{2}$/.test(tanggal) ||
          !Number.isFinite(Date.parse(tanggal)) ||
          new Date(tanggal).toISOString().slice(0, 10) !== tanggal)
      )
        fail("Perbaiki tanggal ke format YYYY-MM-DD atau kosongkan.");
      const val = r.skor?.trim().replace(",", ".") || "";
      if (val && !Number.isFinite(Number(val)))
        fail("Isi skor keputusan numerik atau kosongkan.");
      ids.add(id);
      if (url) urls.add(url);
      rows.push({
        domain,
        id,
        tanggal,
        teks,
        status,
        skor: val ? Number(val) : null,
        alasan: r.alasan?.trim() || "",
      });
    } catch (e) {
      const reason = e instanceof Error ? e.message : "Baris tidak valid.";
      if (!skipped) throw Error("Baris " + (i + 2) + ". " + reason);
      skipped[reason] = (skipped[reason] || 0) + 1;
    }
  });
  if (!rows.length)
    throw Error(
      "Semua " +
        p.data.length +
        " baris dilewati. " +
        Object.keys(skipped || {}).join(" "),
    );
  return rows;
}
export function anonymize(text: string, show: boolean) {
  return show
    ? text
    : text.replace(
        /(?:https?:\/\/|www\.)\S+|\b(?:[\w-]+\.)+[a-z]{2,}(?:\/\S*)?/gi,
        "[situs]",
      );
}
export function snippet(text: string) {
  const a = Array.from(text);
  return a.length > 200 ? a.slice(0, 199).join("") + "…" : text;
}
export function groups(rows: PageRow[], show: boolean) {
  const map = new Map<string, PageRow[]>();
  for (const r of rows) {
    if (!map.has(r.domain)) map.set(r.domain, []);
    map.get(r.domain)!.push(r);
  }
  return Array.from(map.keys())
    .sort()
    .map((key, i) => {
      const pages = map.get(key)!;
      const counts = statuses.map(
        (s) => pages.filter((r) => r.status === s).length,
      );
      return {
        key,
        name: show ? key : "Domain " + String(i + 1).padStart(3, "0"),
        pages,
        counts,
        risk: riskFor(pages.map((r) => r.status)),
      };
    })
    .sort(
      (a, b) =>
        risks.indexOf(a.risk) - risks.indexOf(b.risk) ||
        b.counts[0] - a.counts[0] ||
        b.counts[2] + b.counts[3] - (a.counts[2] + a.counts[3]) ||
        a.name.localeCompare(b.name, "id", { numeric: true }),
    );
}
export type Group = ReturnType<typeof groups>[number];
export function different(r: PageRow) {
  return Boolean(
    r.manual &&
    !(
      (r.manual === "Promosi" && r.status === "promosi") ||
      (r.manual === "Bukan promosi" && r.status === "nonpromosi")
    ),
  );
}
export function exportData(gs: Group[]) {
  return {
    domains: gs.map((g) => ({
      domain: g.name,
      jumlah_halaman: g.pages.length,
      jumlah_promosi: g.counts[0],
      jumlah_tidak_terindikasi: g.counts[1],
      jumlah_perlu_ditinjau: g.counts[2] + g.counts[3],
      status_domain: g.risk,
      keputusan_manusia: choices
        .map((c) => c + "=" + g.pages.filter((p) => p.manual === c).length)
        .join(" | "),
    })),
    pages: gs.flatMap((g) =>
      g.pages.map((p) => ({
        id: p.id,
        domain: g.name,
        status_asli: p.status,
        status_tampilan: displayStatus[p.status],
        keputusan_manusia: p.manual || "",
        selisih: p.manual ? (different(p) ? "ya" : "tidak") : "",
        tidak_buta: "ya",
        waktu: p.waktu || "",
        sumber_antrean: p.sumber_antrean || (p.manual ? "prioritas" : ""),
      })),
    ),
  };
}
export function download(name: string, items: object[]) {
  const u = URL.createObjectURL(
    new Blob(["\uFEFF" + Papa.unparse(items, { escapeFormulae: true })], {
      type: "text/csv;charset=utf-8",
    }),
  );
  const a = document.createElement("a");
  a.href = u;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(u), 1000);
}

export function samplePages(gs: Group[], count: number, seed: number) {
  const ids = gs
    .filter((g) => g.risk === "Tidak terindikasi")
    .flatMap((g) => g.pages.map((p) => p.id))
    .sort();
  let state = seed >>> 0;
  for (let i = ids.length - 1; i > 0; i--) {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    const j = Math.floor((state / 4294967296) * (i + 1));
    [ids[i], ids[j]] = [ids[j], ids[i]];
  }
  return ids.slice(0, count);
}
