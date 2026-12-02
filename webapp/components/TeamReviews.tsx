"use client";
import { useState } from "react";
import { read, states } from "@/lib/reviews";
type Entry = {
  id: string;
  scans: { sample: string; predicted: string };
  manual_verifications: {
    id: string;
    created_at: string;
    status: string;
    note: string;
    evidence: string;
    action: string;
  }[];
};
async function api(path: string, method = "GET", body?: unknown) {
  const r = await fetch(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
    cache: "no-store",
  });
  const d = await r.json();
  if (!r.ok) throw Error(d.detail || "Permintaan gagal.");
  return d;
}
export function TeamReviews() {
  const [entries, set] = useState<Entry[]>([]),
    [message, say] = useState(""),
    [logged, login] = useState(false),
    [chosen, choose] = useState("");
  async function refresh() {
    set(await api("/api/reviews"));
  }
  return (
    <details className="card">
      <summary>Penyimpanan akun analis (Supabase)</summary>
      <p>
        Mode akun menyimpan teks pada basis data yang dikonfigurasi. Setiap
        analis mengakses pemeriksaannya sendiri.
      </p>
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          const f = new FormData(e.currentTarget);
          try {
            await api("/api/session", "POST", Object.fromEntries(f));
            await refresh();
            login(true);
            say("Sesi aktif.");
          } catch (e) {
            say((e as Error).message);
          }
        }}
      >
        {!logged && (
          <>
            <label>
              Email analis
              <input
                required
                name="email"
                type="email"
                autoComplete="username"
              />
            </label>
            <label>
              Kata sandi
              <input
                required
                name="password"
                type="password"
                autoComplete="current-password"
              />
            </label>
            <button>Masuk</button>
          </>
        )}
      </form>
      {logged && (
        <>
          <div className="actions">
            <select
              aria-label="Pemeriksaan lokal untuk disalin"
              value={chosen}
              onChange={(e) => choose(e.target.value)}
            >
              <option value="">Pilih pemeriksaan lokal</option>
              {read().map((r) => (
                <option key={r.id} value={r.id}>
                  {r.result.label} · {r.result.checked}
                </option>
              ))}
            </select>
            <button
              disabled={!chosen}
              onClick={async () => {
                try {
                  const r = read().find((i) => i.id === chosen);
                  if (!r) return;
                  await api("/api/reviews", "POST", {
                    text: Array.from(r.text).slice(0,3200).join(""),
                    result: r.result,
                  });
                  choose("");
                  await refresh();
                  say("Salinan tersimpan di akun analis.");
                } catch (e) {
                  say((e as Error).message);
                }
              }}
            >
              Salin 3.200 karakter pertama dan prediksi baseline ke akun
            </button>
            <button
              onClick={async () => {
                try {
                  await api("/api/session", "DELETE");
                  login(false);
                  set([]);
                  say("Sesi ditutup.");
                } catch (e) {
                  say((e as Error).message);
                }
              }}
            >
              Keluar
            </button>
          </div>
          {entries.map((r) => (
            <details className="card" key={r.id}>
              <summary>
                {r.scans.predicted} · {r.id}
              </summary>
              <p>{r.scans.sample}</p>
              <form
                onSubmit={async (e) => {
                  e.preventDefault();
                  const f = new FormData(e.currentTarget);
                  try {
                    await api(
                      "/api/reviews/" + r.id,
                      "PATCH",
                      Object.fromEntries(f),
                    );
                    await refresh();
                    say("Perubahan tersimpan.");
                  } catch (e) {
                    say((e as Error).message);
                  }
                }}
              >
                <select name="status" aria-label="Status verifikasi">
                  {states.map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </select>
                {[
                  ["note", "Catatan"],
                  ["evidence", "Bukti"],
                  ["action", "Tindak lanjut"],
                ].map(([n, l]) => (
                  <label key={n}>
                    {l}
                    <input name={n} maxLength={1000} />
                  </label>
                ))}
                <button>Simpan perubahan</button>
              </form>
              <h3>Riwayat</h3>
              {r.manual_verifications
                .toSorted((a, b) => a.created_at.localeCompare(b.created_at))
                .map((v) => (
                  <p key={v.id}>
                    {v.created_at} · {v.status} ·{" "}
                    {[v.note, v.evidence, v.action].filter(Boolean).join(" · ")}
                  </p>
                ))}
            </details>
          ))}
        </>
      )}
      <p role="status">{message}</p>
    </details>
  );
}
