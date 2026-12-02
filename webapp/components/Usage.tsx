"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { read } from "@/lib/reviews";
export function Usage() {
  const [counts, set] = useState<{
    total: number;
    reviewed: number;
    confirmed: number;
  } | null>(null);
  useEffect(() => {
    function refresh() {
      try {
        const rows = read();
        set({
          total: rows.length,
          reviewed: rows.filter((r) => r.history.length > 0).length,
          confirmed: rows.filter((r) => r.history.at(-1)?.manual === "P")
            .length,
        });
      } catch {
        set(null);
      }
    }
    queueMicrotask(refresh);
    window.addEventListener("storage", refresh);
    return () => window.removeEventListener("storage", refresh);
  }, []);
  return (
    <section className="card">
      <h2>Penggunaan aplikasi</h2>
      <p>Antrean yang disimpan pada browser ini.</p>
      {counts ? (
        <table>
          <tbody>
            {[
              ["Pemeriksaan tersimpan", counts.total],
              ["Sudah ditinjau", counts.reviewed],
              ["Promosi dikonfirmasi analis", counts.confirmed],
            ].map(([k, v]) => (
              <tr key={k}>
                <th>{k}</th>
                <td>{v}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <p>Penyimpanan lokal belum terbaca.</p>
      )}
      <p>
        <Link href="/verifikasi">Buka antrean verifikasi</Link>
      </p>
    </section>
  );
}
