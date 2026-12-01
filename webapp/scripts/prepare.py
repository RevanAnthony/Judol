"""Rebuild the allowlisted application snapshot from immutable Git objects."""
import base64
import csv
import hashlib
import io
import json
import re
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = "2b888124a690ee46d3646222aed61c0a1b7e087f"
BASE = "2c954726f8ef94844a5f7cb8ba400102ac20b4af"
VIS = "eb920406f7ef881d55a9ef1178a1a29e7328ee4d"
V11 = "ee33697369ba53ad63dfc9f85f036f0c0da3c293"
manifest = {}
baseline = "crawl_tambahan/baseline_publik/"
evaluation = "crawl_tambahan/ronde2/evaluasi_uji/"

def blob(ref, name):
    data = subprocess.check_output(["git", "show", f"{ref}:{name}"], cwd=ROOT)
    manifest[name] = dict(ref=ref, sha256=hashlib.sha256(data).hexdigest())
    return data

def rows(ref, name):
    return list(csv.DictReader(io.StringIO(blob(ref, name).decode("utf-8-sig"))))

def obj(ref, name):
    return json.loads(blob(ref, name))

def save(name, data):
    (ROOT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")

meta = obj(BASE, baseline + "metrik.json")
model = base64.b64decode(blob(BASE, baseline + "baseline_publik.joblib.b64"))
assert hashlib.sha256(model).hexdigest() == meta["sha256"]["model"]
(ROOT / "backend/model.joblib").write_bytes(model)
save("backend/model.json", meta)
panel = obj(BASE, evaluation + "metrik_ronde2.json")
assert panel["model_sha256"] == meta["sha256"]["model"]
v11 = obj(V11, "pengembangan_v9/uji_kecukupan_v11/metrik_agregat.json")
save("data/metrics.json", dict(panel=panel, folds=rows(VIS, "visualisasi/data/gambar_14.csv"),
     fit=meta["fit"], historical=v11["v9_uji_historis"], anchor=v11["anchor_cv"],
     fitStages=rows(VIS, "visualisasi/data/gambar_06.csv"), stress=v11["stress_baru_weak_AI"]["V11"]["semua"]))
extras = {r["id"]: r for r in rows(BASE,"crawl_tambahan/ronde2/metadata_ronde2.csv")}
records = []
for row in rows(BASE,evaluation+"data_final_gabungan.csv"):
    del row["url"]
    row["jenis"] = extras.get(row["id"], {}).get("sumber_jenis","Tidak tercatat")
    row["eksperimen"] = "Ronde 2" if row["id"] in extras else "Ronde 1"
    records.append(row)
save("data/records.json", records)
save("data/patterns.json",dict(summary=obj(MAIN,"hasil_unsupervised/ringkasan_unsupervised.json"),
     clusters=rows(MAIN,"hasil_unsupervised/metrik_clustering.csv"),rules=rows(MAIN,"hasil_unsupervised/aturan_apriori_utama.csv")))
save("data/case.json",[r for r in rows(MAIN,"terpadu_judol/analisis_1779a15145d8/merek_per_situs.csv") if r["situs"]=="bumbudapurkita.com"])
captions=rows(VIS,"visualisasi/captions.csv")
files=subprocess.check_output(["git","ls-tree","--full-tree","--name-only",VIS+":visualisasi/pilihan"],cwd=ROOT,text=True).splitlines()
for row in captions:
    filename=next(f for f in files if f.startswith(row["no"]+"_") and f.endswith(".svg"))
    row["file"]=filename
    dest=ROOT/"public"/"figures"/filename
    dest.parent.mkdir(exist_ok=True)
    dest.write_bytes(blob(VIS,"visualisasi/pilihan/"+filename))
save("data/figures.json",captions)
for name in ["OFL.txt","TitilliumWeb-Regular.ttf","TitilliumWeb-SemiBold.ttf","TitilliumWeb-Bold.ttf"]:
    (ROOT/"public/fonts"/name).write_bytes(blob(VIS,"visualisasi/fonts/"+name))
# Read the public Plotly payload as data; never execute embedded JavaScript.
html = blob(MAIN, "hasil_unsupervised/dashboard.html").decode()
plots = {}
decoder = json.JSONDecoder()
for match in re.finditer(r'Plotly.newPlot\(\s*"[^"]+",\s*', html):
    traces, end = decoder.raw_decode(html[match.end():])
    layout, _ = decoder.raw_decode(html[match.end()+end:].lstrip(", "))
    plots[layout["title"]["text"].split(".")[0]] = traces

def numbers(axis):
    raw = base64.b64decode(axis["bdata"])
    return [v for v, in struct.iter_unpack("<"+{"i2":"h","f4":"f","f8":"d"}[axis["dtype"]],raw)]

sizes = plots["2"][0]
heat = plots["6"][0]
rates = numbers(heat["z"])
profiles = []
for i,(group,count) in enumerate(zip(sizes["x"],numbers(sizes["y"]),strict=True)):
    features = dict(zip(heat["x"],rates[i*len(heat["x"]):(i+1)*len(heat["x"])],strict=True))
    assert heat["y"][i] == group
    top = max(features, key=features.get)
    profiles.append(dict(group=group,count=count,indicator=top,share=features[top]))
points = [dict(group=t["name"],points=list(zip(numbers(t["x"]),numbers(t["y"]),strict=True))) for t in plots["5"]]
assert sum(p["count"] for p in profiles)==3000
save("data/projection.json",dict(profiles=profiles,groups=points))
save("data/manifest.json", manifest)
