export const states = [
  "Belum diperiksa",
  "Menunggu verifikasi",
  "Terkonfirmasi promosi",
  "Tidak terbukti sebagai promosi",
  "Perlu pemeriksaan ulang",
] as const;
export type Result = {
  inspection?: {policy:string;label:string;basis:string;decision:number;start:number;end:number;covered:number;passages:number};
  label: string;
  score: number;
  decision: number;
  threshold: number;
  positive: [string, number][];
  negative: [string, number][];
  length: number;
  truncated: boolean;
  model: string;
  checked: string;
  review: string;
};
export type Event = {
  at: string;
  status: string;
  manual: string;
  note: string;
  evidence: string;
  action: string;
};
export type Review = {
  id: string;
  text: string;
  result: Result;
  history: Event[];
};
const key = "contentguard.reviews.v1";
export function read(): Review[] {
  const s = localStorage.getItem(key);
  return s ? JSON.parse(s) : [];
}
export function add(text: string, result: Result) {
  const items = read();
  if (items.length >= 80) throw Error("Antrean lokal penuh (80 pemeriksaan).");
  items.unshift({
    id: crypto.randomUUID(),
    text,
    result,
    history: [],
  });
  localStorage.setItem(key, JSON.stringify(items));
}
export function update(id: string, event: Event) {
  const items = read(),
    item = items.find((i) => i.id === id);
  if (!item) throw Error("Pemeriksaan tidak ditemukan.");
  item.history.push(event);
  localStorage.setItem(key, JSON.stringify(items));
}
