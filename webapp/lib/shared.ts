import Papa from "papaparse";
export const git = "https://github.com/RevanAnthony/Judol";
export const vis =
  git + "/tree/eb920406f7ef881d55a9ef1178a1a29e7328ee4d/visualisasi";
export const base =
  git + "/tree/2c954726f8ef94844a5f7cb8ba400102ac20b4af/crawl_tambahan";
export const main = git + "/tree/2b888124a690ee46d3646222aed61c0a1b7e087f";
export const fmt = (n: number, d = 2) =>
  n.toLocaleString("id-ID", {
    maximumFractionDigits: d,
    minimumFractionDigits: d,
  });
export function downloadCSV(rows: object[], name: string) {
  const url = URL.createObjectURL(
    new Blob(["\uFEFF" + Papa.unparse(rows, { escapeFormulae: true })], {
      type: "text/csv;charset=utf-8",
    }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
export const sections = {
  dashboard: "Dashboard",
  scanner: "Pemeriksaan konten",
  evaluasi: "Evaluasi model",
  data: "Penjelajah data",
  pola: "Analisis pola",
  domain: "Konteks domain",
  verifikasi: "Pusat verifikasi",
  strategi: "Strategi bisnis",
  penelitian: "Metode penelitian",
  sumber: "Data dan sumber",
};
