import { NextRequest } from "next/server";
import { problem, requestJSON, remote, sanitized } from "@/lib/review-api";
export async function GET(req: NextRequest) {
  return sanitized(
    await remote(
      req,
      "rest/v1/review_queue?select=id,scans(*),manual_verifications(*)&order=created_at.desc&limit=100",
      "GET",
    ),
  );
}
export async function POST(req: NextRequest) {
  try {
    const { text, result } = await requestJSON(req);
    if (
      typeof text !== "string" ||
      !text.trim() ||
      Array.from(text).length > 3200 ||
      !result ||
      !["promosi", "nonpromosi"].includes(result.label) ||
      !Number.isFinite(result.score) ||
      result.score < 0 ||
      result.score > 1
    )
      return problem(422, "Data pemeriksaan tidak valid.");
    return sanitized(
      await remote(req, "rest/v1/rpc/enqueue_scan", "POST", {
        sample: text,
        predicted: result.label,
        score: result.score,
        version: result.model,
      }),
    );
  } catch {
    return problem(400, "Permintaan tidak valid.");
  }
}
