export const statuses = [
  "promosi",
  "nonpromosi",
  "konteks belum cukup",
  "perlu verifikasi",
] as const;
export type Status = (typeof statuses)[number];
export const risks = [
  "Ada promosi",
  "Perlu ditinjau",
  "Tidak terindikasi",
] as const;
export type Risk = (typeof risks)[number];
export const riskPolicy: Record<Status, Risk> = {
  promosi: "Ada promosi",
  nonpromosi: "Tidak terindikasi",
  "konteks belum cukup": "Perlu ditinjau",
  "perlu verifikasi": "Perlu ditinjau",
};
export function riskFor(states: Status[]): Risk {
  return risks.find((r) => states.some((s) => riskPolicy[s] === r))!;
}

export const displayStatus = {
  promosi: "Promosi",
  nonpromosi: "Tidak terindikasi",
  "konteks belum cukup": "Perlu ditinjau",
  "perlu verifikasi": "Perlu ditinjau",
} as const;
export const advice: Record<Risk, string> = {
  "Ada promosi": "Periksa halaman promosi dan catat buktinya.",
  "Perlu ditinjau": "Baca isi lengkap di sumber yang diizinkan.",
  "Tidak terindikasi":
    "Tinjau sampel secara berkala. Model dapat melewatkan halaman promosi.",
};
export const choices = ["Promosi", "Bukan promosi", "Ragu"] as const;
