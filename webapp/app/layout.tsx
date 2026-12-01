import "./style.css";
import "katex/dist/katex.min.css";
import { Shell } from "@/components/Shell";
export const metadata = {
  title: "ContentGuard | Analisis risiko konten",
  description:
    "Pemeriksaan indikasi promosi judi online dan evaluasi lintas domain.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="id">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
