import test from "node:test";
import assert from "node:assert/strict";
import {
  parseCSV,
  groups,
  exportData,
  snippet,
  anonymize,
  different,
} from "../src/core.ts";
import { riskFor } from "../src/config.ts";

test("CSV checks header, duplicate ID, date, status and host", () => {
  for (const value of [
    "id,x\n1,2",
    "domain,status,id\na.id,promosi,1\nb.id,promosi,1",
    "domain,status,tanggal\na.id,promosi,2026-02-31",
    "domain,status\na.id,unknown",
    "domain,status\nhttps://a.id,promosi",
  ])
    assert.throws(() => parseCSV(value));
  assert.equal(
    parseCSV('domain,teks\nA.ID.,"Isi, dengan koma"')[0].domain,
    "a.id",
  );
});
test("risk precedence and anonymous exports", () => {
  const rows = parseCSV(
    "domain,status\na.id,nonpromosi\nb.id,promosi\nb.id,nonpromosi\nc.id,konteks belum cukup",
  );
  rows[0].manual = "Ragu";
  const ranked = groups(rows, false);
  assert.deepEqual(
    ranked.map((g) => g.risk),
    ["Ada promosi", "Perlu ditinjau", "Bersih"],
  );
  assert.deepEqual(ranked[0].counts, [1, 1, 0, 0]);
  assert.equal(ranked[0].name, "Domain 02");
  assert.equal(groups(rows, true)[0].name, "b.id");
  assert.equal(riskFor(["perlu verifikasi", "promosi"]), "Ada promosi");
  const exports = exportData(ranked);
  assert.ok(exports.pages.every((p) => p.tidak_buta === "ya"));
  assert.equal(exports.domains.length, 3);
  assert.equal(JSON.stringify(exports).includes("a.id"), false);
  assert.equal(rows.filter(different).length, 1);
});
test("snippet counts code points and masks hosts", () => {
  assert.equal(Array.from(snippet("😃".repeat(210))).length, 200);
  assert.equal(
    anonymize("lihat https://a.id/x dan b.id", false),
    "lihat [situs] dan [situs]",
  );
});

test("empat status asli menjadi tiga istilah dan tetap dapat ditelusuri per ID", async () => {
  const { displayStatus } = await import("../src/config.ts");
  assert.deepEqual(Object.values(displayStatus), [
    "Promosi",
    "Aman",
    "Perlu ditinjau",
    "Perlu ditinjau",
  ]);
  const rows = parseCSV(
    "id,domain,status\na,a.id,nonpromosi\nb,b.id,perlu verifikasi",
  );
  Object.assign(rows[0], {
    manual: "Bukan promosi",
    waktu: "2026-12-03T00:00:00.000Z",
  });
  const out = exportData(groups(rows, false)).pages;
  assert.deepEqual(
    out.find((p) => p.id === "a"),
    {
      id: "a",
      domain: "Domain 01",
      status_asli: "nonpromosi",
      status_tampilan: "Aman",
      keputusan_manusia: "Bukan promosi",
      selisih: "tidak",
      tidak_buta: "ya",
      waktu: rows[0].waktu,
    },
  );
  assert.equal(out.find((p) => p.id === "b").selisih, "");
  assert.equal(out.find((p) => p.id === "b").status_asli, "perlu verifikasi");
});
