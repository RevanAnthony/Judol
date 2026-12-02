import { NextRequest, NextResponse } from "next/server";
export const problem = (status: number, detail: string) =>
  NextResponse.json({ detail }, { status });
export async function requestJSON(req: NextRequest) {
  if (
    req.headers.get("origin") &&
    req.headers.get("origin") !== new URL(req.url).origin
  )
    throw Error("Origin berbeda.");
  const reader = req.body?.getReader();
  if (!reader) throw Error("JSON diperlukan.");
  let bytes = 0;
  const chunks: Uint8Array[] = [];
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    bytes += value.length;
    if (bytes > 32000) {
      await reader.cancel();
      throw Error("Data terlalu besar.");
    }
    chunks.push(value);
  }
  return JSON.parse(Buffer.concat(chunks).toString("utf8"));
}
export async function remote(
  req: NextRequest,
  path: string,
  method: string,
  body?: unknown,
) {
  const url = process.env.SUPABASE_URL,
    key = process.env.SUPABASE_ANON_KEY;
  if (!url || !key)
    return problem(
      503,
      "Penyimpanan bersama belum dikonfigurasi. Gunakan antrean lokal.",
    );
  const token = req.cookies.get("cg_session")?.value;
  if (path.startsWith("rest/") && !token)
    return problem(401, "Masuk sebagai analis terlebih dahulu.");
  try {
    return await fetch(new URL("/" + path, url), {
      method,
      headers: {
        apikey: key,
        Authorization: "Bearer " + (token || key),
        "Content-Type": "application/json",
        Prefer: "return=representation",
      },
      body: body === undefined ? undefined : JSON.stringify(body),
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(8000),
    });
  } catch {
    return problem(503, "Penyimpanan tidak tersedia.");
  }
}
export async function sanitized(r: Response) {
  if (!r.ok)
    return problem(
      r.status,
      r.status === 503
        ? "Penyimpanan bersama belum tersedia."
        : r.status === 401
          ? "Sesi analis diperlukan."
          : "Permintaan penyimpanan ditolak.",
    );
  return NextResponse.json(await r.json(), {
    headers: { "Cache-Control": "private, no-store" },
  });
}
