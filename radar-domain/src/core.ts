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
};
export type Input = Omit<PageRow, "status"> & { status: Status | null };
export function parseCSV(raw: string): Input[] {
  const p = Papa.parse<Record<string, string>>(raw, {
    header: true,
    skipEmptyLines: "greedy",
    transformHeader: (h) => h.trim().toLowerCase(),
  });
  if (p.errors.length || Object.keys(p.meta.renamedHeaders || {}).length)
    throw Error(
      "Struktur CSV tidak valid. Gunakan header unik dan jumlah kolom yang sama di setiap baris.",
    );
  const fields = p.meta.fields || [];
  if (
    !fields.includes("domain") ||
    !fields.some((s) => ["teks", "status"].includes(s))
  )
    throw Error(
      "Kolom belum lengkap. Sertakan domain dan salah satu kolom teks atau status.",
    );
  if (!p.data.length || p.data.length > 300)
    throw Error("Jumlah baris tidak sesuai. Muat 1–300 halaman per file.");
  const ids = new Set<string>();
  return p.data.map((r, i) => {
    function fail(message: string): never {
      throw Error("Baris " + (i + 2) + ". " + message);
    }
    const domain = r.domain.trim().toLowerCase().replace(/\.$/, "");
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
    const teks = r.teks?.trim() || "";
    if (!status && (!teks || Array.from(teks).length > 24000))
      fail("Isi teks 1–24.000 karakter atau sertakan status aplikasi.");
    const id = r.id?.trim() || String(i + 1);
    if (ids.has(id)) fail("ID berulang. Gunakan ID unik untuk setiap halaman.");
    ids.add(id);
    const tanggal = r.tanggal?.trim() || "";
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
    return {
      domain,
      id,
      tanggal,
      teks,
      status,
      skor: val ? Number(val) : null,
      alasan: r.alasan?.trim() || "",
    };
  });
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
        name: show ? key : "Domain " + String(i + 1).padStart(2, "0"),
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
      jumlah_aman: g.counts[1],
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
