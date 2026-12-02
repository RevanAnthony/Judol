"use client";
import Link from "next/link";
import { TeamReviews } from "./TeamReviews";
import { useEffect, useState } from "react";
import { read, states, update, Review } from "@/lib/reviews";
export function Reviews() {
  const [items, set] = useState<Review[]>([]),
    [msg, say] = useState(""),
    [lo, low] = useState(0.3),
    [hi, high] = useState(0.7);
  useEffect(() => {
    const load = () => {
      try {
        set(read());
      } catch {
        say("Penyimpanan lokal tidak dapat dibaca.");
      }
    };
    queueMicrotask(load);
    window.addEventListener("storage", load);
    return () => window.removeEventListener("storage", load);
  }, []);
  return (
    <>
      <h1>Pusat verifikasi</h1>
      <p>
        Antrean demonstrasi pada browser ini. Teks hanya tersimpan setelah
        pengguna memilih simpan.
      </p>
      <section className="card">
        <h2>Usulan prioritas pemeriksaan</h2>
        <p>
          Skor di bawah batas sedang mendapat prioritas rendah. Skor mulai batas
          tinggi diperiksa terlebih dahulu. Seluruh halaman tetap dapat
          ditinjau.
        </p>
        <div className="filters">
          <label>
            Batas sedang
            <input
              type="number"
              min="0"
              max={hi}
              step=".05"
              value={lo}
              onChange={(e) =>
                low(Math.max(0, Math.min(hi, Number(e.target.value))))
              }
            />
          </label>
          <label>
            Batas tinggi
            <input
              type="number"
              min={lo}
              max="1"
              step=".05"
              value={hi}
              onChange={(e) =>
                high(Math.min(1, Math.max(lo, Number(e.target.value))))
              }
            />
          </label>
        </div>
      </section>
      <TeamReviews />
      <h2>Antrean · {items.length} pemeriksaan</h2>
      <p role="status">{msg}</p>
      {!items.length && (
        <p>
          Antrean kosong. Simpan hasil dari{" "}
          <Link href="/scanner">pemeriksaan konten</Link> untuk memulai.
        </p>
      )}
      {items
        .toSorted((a, b) => b.result.score - a.result.score)
        .map((r) => (
          <details key={r.id} className="card">
            <summary>
              {r.result.inspection?.label ?? r.result.label} · prioritas baseline{" "}
              {r.result.score >= hi
                ? "tinggi"
                : r.result.score >= lo
                  ? "sedang"
                  : "rendah"}{" "}
              · {r.history.at(-1)?.status || states[0]}
            </summary>
            <p>{r.text}</p>{r.result.inspection && <p>Baseline: {r.result.label}. Rentang bukti pemeriksaan: karakter {r.result.inspection.start+1}–{r.result.inspection.end}.</p>}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const f = new FormData(e.currentTarget),
                  status = String(f.get("status"));
                try {
                  update(r.id, {
                    at: new Date().toISOString(),
                    status,
                    manual:
                      status === states[2]
                        ? "P"
                        : status === states[3]
                          ? "N"
                          : status === states[4]
                            ? "R"
                            : "",
                    note: String(f.get("note")),
                    action: String(f.get("action")),
                    evidence: String(f.get("evidence")),
                  });
                  set(read());
                  say("Verifikasi tersimpan.");
                } catch {
                  say("Penyimpanan lokal gagal.");
                }
              }}
            >
              <label>
                Status pemeriksaan
                <select
                  name="status"
                  defaultValue={r.history.at(-1)?.status || states[0]}
                >
                  {states.map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </select>
              </label>
              {[
                ["note", "Catatan analis"],
                ["evidence", "Bukti halaman"],
                ["action", "Tindak lanjut"],
              ].map(([name, label]) => (
                <label key={name}>
                  {label}
                  <input name={name} maxLength={1000} />
                </label>
              ))}
              <button>Simpan verifikasi</button>
            </form>
            <h3>Riwayat perubahan</h3>
            {r.history.map((ev, i) => (
              <p key={i}>
                {new Date(ev.at).toLocaleString("id-ID")} · {ev.status}{" "}
                {ev.manual} ·{" "}
                {[ev.note, ev.evidence, ev.action].filter(Boolean).join(" · ")}
              </p>
            ))}
          </details>
        ))}
    </>
  );
}
