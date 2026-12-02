import { notFound } from "next/navigation";
import { sections } from "@/lib/shared";
import { Dashboard, DataExplorer, Patterns } from "@/components/Analytics";
import { Scanner } from "@/components/Scanner";
import { Reviews } from "@/components/Reviews";
import { Docs } from "@/components/Docs";
export function generateStaticParams() {
  return Object.keys(sections).map((section) => ({ section }));
}
export default async function Page({
  params,
}: {
  params: Promise<{ section: string }>;
}) {
  const { section } = await params;
  if (!Object.hasOwn(sections, section)) notFound();
  switch (section) {
    case "scanner":
      return <Scanner />;
    case "dashboard":
      return <Dashboard />;
    case "evaluasi":
      return <Dashboard full />;
    case "data":
      return <DataExplorer />;
    case "pola":
      return <Patterns />;
    case "verifikasi":
      return <Reviews />;
    default:
      return <Docs section={section} />;
  }
}
