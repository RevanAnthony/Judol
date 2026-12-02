import { NextRequest, NextResponse } from "next/server";
import { POST as predict } from "../../[action]/route";

export async function POST(
  req: NextRequest,
  ctx: { params: Promise<{ action: string }> },
) {
  let local = false;
  try {
    const url = new URL(process.env.MODEL_API_URL || "");
    local =
      ["http:", "https:"].includes(url.protocol) &&
      ["127.0.0.1", "[::1]"].includes(url.hostname);
  } catch {
    /* An unconfigured demo cannot accept scans. */
  }
  if (!local)
    return NextResponse.json(
      { detail: "Demo memerlukan layanan model lokal pada alamat loopback." },
      { status: 503 },
    );
  return predict(req, ctx);
}
