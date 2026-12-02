import { notFound, redirect } from "next/navigation";
import { readFile } from "node:fs/promises";
import { join } from "node:path";
import Demo from "../Demo";
export const dynamicParams = false;
export function generateStaticParams() {
  return [
    [],
    ["teks"],
    ["csv"],
    ["verifikasi"],
    ["dashboard"],
    ["tentang"],
  ].map((bagian) => ({ bagian }));
}
export default async function Page({
  params,
}: {
  params: Promise<{ bagian?: string[] }>;
}) {
  const { bagian = [] } = await params;
  if (
    bagian.length > 1 ||
    !["", "teks", "csv", "verifikasi", "dashboard", "tentang"].includes(
      bagian.join("/"),
    )
  )
    notFound();
  if(bagian.join("/")==="teks")redirect("/demo");
  let panel = null;
  try {
    const json = JSON.parse(
      await readFile(join(process.cwd(), "data/metrics.json"), "utf8"),
    );
    const { grup, macro_f1, ci_macro } = json.panel.gabungan;
    if (
      Number.isInteger(grup) &&
      Number.isFinite(macro_f1) &&
      Array.isArray(ci_macro) &&
      ci_macro.length === 2 &&
      ci_macro.every(Number.isFinite)
    )
      panel = { n: grup, f1: macro_f1, ci: ci_macro };
  } catch {
    /* Render the stated fallback when the public artifact is missing. */
  }
  return <Demo key={bagian.join("/")} page={bagian.join("/")} panel={panel} />;
}
