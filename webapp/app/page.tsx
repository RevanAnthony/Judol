import { Button } from "@/components/ui/button";
import Link from "next/link";
import { ScanText, ChartColumn, ClipboardCheck } from "lucide-react";
import metrics from "@/data/metrics.json";
export default function Home() {
  const m = metrics.panel.gabungan;
  return (
    <>
      <section className="hero">
        <div>
          <h1>Deteksi promosi judi online</h1>
          <p>
            Periksa isi halaman web, telusuri bukti model, lalu tentukan tindak
            lanjut melalui verifikasi manusia.
          </p>
          <div className="actions">
            <Button asChild>
              <Link className="btn" href="/scanner">
                Mulai analisis
              </Link>
            </Button>
            <Link className="btn" href="/dashboard">
              Lihat dashboard
            </Link>
          </div>
        </div>
        <svg
          viewBox="0 0 300 250"
          role="img"
          aria-label="Ilustrasi pemeriksaan isi dokumen"
        >
          <g
            transform="rotate(-7 145 125)"
            fill="none"
            stroke="#87ae98"
            strokeWidth="2"
          >
            <rect x="58" y="22" width="164" height="207" rx="9" />
            <rect
              x="72"
              y="35"
              width="164"
              height="207"
              rx="9"
              fill="#204d3b"
            />
            <path d="M92 64h74m-74 20h115m-115 18h98m-98 18h111m-111 18h74m-74 18h62m-62 18h100" />
          </g>
          <circle
            cx="192"
            cy="141"
            r="39"
            stroke="#c9eabf"
            strokeWidth="8"
            fill="#245d46"
          />
          <path
            d="m219 172 37 40"
            stroke="#c9eabf"
            strokeWidth="12"
            strokeLinecap="round"
          />
          <path
            d="m174 141 11 11 25-26"
            fill="none"
            stroke="#edd35e"
            strokeWidth="6"
          />
        </svg>
      </section>
      <h2>Alur pemeriksaan halaman</h2>
      <div className="grid">
        {[
          {
            Icon: ScanText,
            title: "Analisis isi",
            body: "Nama domain hanya memberi petunjuk awal. Model membaca teks untuk membedakan promosi dari berita atau edukasi.",
            href: "/scanner",
          },
          {
            Icon: ChartColumn,
            title: "Tinjau kinerja",
            body:
              "Pada panel " +
              m.grup +
              " domain baru, " +
              m.cm[1][0] +
              " halaman promosi terlewat. Telusuri kesalahan dan interval estimasinya.",
            href: "/evaluasi",
          },
          {
            Icon: ClipboardCheck,
            title: "Verifikasi bukti",
            body: "Analis menilai konteks iklan dan menyimpan keputusan manual terpisah dari prediksi.",
            href: "/verifikasi",
          },
        ].map(({ Icon, title, body, href }) => (
          <section className="card" key={title}>
            <Icon color="#0e6333" />
            <h3>
              <Link href={href}>{title}</Link>
            </h3>
            <p>{body}</p>
          </section>
        ))}
      </div>
      <p>
        Prototipe penelitian untuk pengelola situs, analis dan penyedia iklan.
        Keputusan moderasi dan penilaian hukum memerlukan pemeriksaan manusia.{" "}
        <Link href="/penelitian">Pelajari penelitian</Link>
      </p>
    </>
  );
}
