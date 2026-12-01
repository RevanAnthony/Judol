"use client";
import { useState } from "react";
import data from "@/data/projection.json";
import { Table } from "./Analytics";
import { fmt, main } from "@/lib/shared";
const points = data.groups.flatMap((g) => g.points);
const xs = points.map((p) => p[0]),
  ys = points.map((p) => p[1]);
const xmin = Math.min(...xs),
  xmax = Math.max(...xs),
  ymin = Math.min(...ys),
  ymax = Math.max(...ys);
export function Projection() {
  const [group, set] = useState("");
  return (
    <>
      <h3>Proyeksi dua komponen SVD</h3>
      <label>
        Tampilkan klaster
        <select value={group} onChange={(e) => set(e.target.value)}>
          <option value="">Semua</option>
          {data.profiles.map((g) => (
            <option key={g.group}>{g.group}</option>
          ))}
        </select>
      </label>
      <svg
        viewBox="0 0 620 230"
        width="100%"
        role="img"
        aria-label="Proyeksi SVD 1 dan SVD 2 menurut klaster"
      >
        <path d="M32 8v194h576" fill="none" stroke="#71867b" />
        <text x="295" y="226">
          SVD 1
        </text>
        <text transform="translate(16 130) rotate(-90)">SVD 2</text>
        {data.groups
          .filter((g) => !group || g.group === group)
          .map((g) => (
            <g
              key={g.group}
              fill={`hsl(${(Number(g.group) * 137.5) % 360} 52% 34%)`}
              opacity=".65"
            >
              <title>{`Klaster ${g.group}`}</title>
              {g.points.map(([x, y], i) => (
                <circle
                  key={i}
                  r="2.1"
                  cx={36 + (566 * (x - xmin)) / (xmax - xmin)}
                  cy={199 - (186 * (y - ymin)) / (ymax - ymin)}
                />
              ))}
            </g>
          ))}
      </svg>
      <p className="meta">
        {points.length} titik dari proyeksi publik. Dua komponen hanya
        menampilkan sebagian variasi teks.{" "}
        <a href={main + "/hasil_unsupervised/dashboard.html"}>
          Dashboard eksperimen
        </a>
      </p>
      <Table
        rows={data.profiles
          .filter((g) => !group || g.group === group)
          .map((g) => ({ ...g, share: fmt(g.share * 100) + "%" }))}
        columns={{
          group: "Klaster",
          count: "Halaman",
          indicator: "Indikator paling sering",
          share: "Halaman dengan indikator",
        }}
      />
    </>
  );
}
