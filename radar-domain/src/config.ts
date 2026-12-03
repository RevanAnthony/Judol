export const statuses = [
  "promosi",
  "nonpromosi",
  "konteks belum cukup",
  "perlu verifikasi",
] as const;
export type Status = (typeof statuses)[number];
export const risks = ["Tinggi", "Perlu dicek", "Rendah"] as const;
export type Risk = (typeof risks)[number];
export const riskPolicy: Record<Status, Risk> = {
  promosi: "Tinggi",
  nonpromosi: "Rendah",
  "konteks belum cukup": "Perlu dicek",
  "perlu verifikasi": "Perlu dicek",
};
export function riskFor(states: Status[]): Risk {
  return risks.find((r) => states.some((s) => riskPolicy[s] === r))!;
}
