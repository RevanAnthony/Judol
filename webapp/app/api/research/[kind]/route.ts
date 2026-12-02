import metrics from "@/data/metrics.json";
import patterns from "@/data/patterns.json";
export async function GET(
  _: Request,
  { params }: { params: Promise<{ kind: string }> },
) {
  const { kind } = await params;
  return kind === "metrics"
    ? Response.json(metrics)
    : kind === "patterns"
      ? Response.json(patterns)
      : Response.json({ detail: "Tidak ditemukan." }, { status: 404 });
}
