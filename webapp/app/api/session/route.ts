import { NextRequest, NextResponse } from "next/server";
import { problem, requestJSON, remote } from "@/lib/review-api";
export async function POST(req: NextRequest) {
  try {
    const { email, password } = await requestJSON(req);
    if (typeof email !== "string" || typeof password !== "string")
      return problem(400, "Email dan kata sandi diperlukan.");
    const r = await remote(req, "auth/v1/token?grant_type=password", "POST", {
      email,
      password,
    });
    if (!r.ok)
      return problem(r.status, "Login tidak tersedia atau kredensial ditolak.");
    const data = await r.json();
    const res = NextResponse.json({ ok: true });
    res.cookies.set("cg_session", data.access_token, {
      httpOnly: true,
      secure: new URL(req.url).protocol === "https:",
      sameSite: "strict",
      path: "/api",
      maxAge: data.expires_in,
    });
    return res;
  } catch {
    return problem(400, "Permintaan tidak valid.");
  }
}
export async function DELETE() {
  const res = NextResponse.json({ ok: true });
  res.cookies.set("cg_session", "", { maxAge: 0, path: "/api" });
  return res;
}
