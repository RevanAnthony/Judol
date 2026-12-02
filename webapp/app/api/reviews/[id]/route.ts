import { NextRequest } from "next/server";
import { states } from "@/lib/reviews";
import { problem, requestJSON, remote, sanitized } from "@/lib/review-api";
export async function PATCH(
  req: NextRequest,
  { params }: { params: Promise<{ id: string }> },
) {
  try {
    const { id } = await params;
    const { status, note, evidence, action } = await requestJSON(req);
    if (
      !/^[a-f0-9-]{36}$/i.test(id) ||
      !states.includes(status) ||
      [note, evidence, action].some(
        (s) => typeof s !== "string" || s.length > 1000,
      )
    )
      return problem(422, "Verifikasi tidak valid.");
    return sanitized(
      await remote(req, "rest/v1/manual_verifications", "POST", {
        review_id: id,
        status,
        note,
        evidence,
        action,
      }),
    );
  } catch {
    return problem(400, "Permintaan tidak valid.");
  }
}
