import { NextRequest, NextResponse } from "next/server";
type Context = { params: Promise<{ action: string }> };
async function proxy(req: NextRequest, { params }: Context) {
  const { action } = await params;
  const allowed =
    req.method === "GET"
      ? ["health", "model-info"]
      : ["predict", "predict-batch"];
  if (!allowed.includes(action))
    return NextResponse.json(
      { detail: "Rute tidak tersedia." },
      { status: 404 },
    );
  const url = process.env.MODEL_API_URL,
    key = process.env.MODEL_API_KEY;
  if (!url || !key)
    return NextResponse.json(
      { detail: "Model tidak tersedia. Layanan inferensi belum terhubung." },
      { status: 503 },
    );
  let body: string | undefined;
  if (req.method === "POST") {
    if (!req.headers.get("content-type")?.startsWith("application/json"))
      return NextResponse.json({ detail: "Gunakan JSON." }, { status: 415 });
    const reader = req.body?.getReader();
    const chunks: Uint8Array[] = [];
    let size = 0;
    if (reader)
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        size += value.length;
        if (size > 256000) {
          await reader.cancel();
          return NextResponse.json(
            { detail: "Permintaan terlalu besar." },
            { status: 413 },
          );
        }
        chunks.push(value);
      }
    body = Buffer.concat(chunks).toString("utf8");
  }
  try {
    const response = await fetch(new URL("/api/" + action, url), {
      method: req.method,
      headers: {
        "Content-Type": "application/json",
        Authorization: "Bearer " + key,
      },
      body,
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(20000),
    });
    if (response.status === 422)
      return NextResponse.json(
        { detail: "Periksa panjang teks, isi dan jumlah baris." },
        { status: 422 },
      );
    return NextResponse.json(await response.json(), {
      status: response.status,
      headers: { "Cache-Control": "no-store" },
    });
  } catch {
    return NextResponse.json(
      { detail: "Layanan model tidak tersedia." },
      { status: 503 },
    );
  }
}
export const GET = proxy,
  POST = proxy;
