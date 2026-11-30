"""Generate offline dashboard exclusively from published aggregates."""
import json,html
from pathlib import Path
import pandas as pd

def build(folder):
 root=Path(folder);data=root/'hasil'
 read=lambda f:pd.read_csv(data/f)
 met=read('metrik.csv');src=read('per_sumber.csv');cnt=read('konteks.csv').sort_values('halaman',ascending=False)
 crawl=json.loads((data/'crawl.json').read_text()); exp=json.loads((data/'eksplorasi.json').read_text())
 def table(df):
  return df.to_html(index=False,border=0,na_rep='—',float_format=lambda x:f'{x:.4f}'.replace('.',','))
 def bars(values):
  return ''.join(f'<div class="row"><span>{html.escape(str(k))}</span><meter min="0" max="{max(values.values())}" value="{v}">{v}</meter><b>{v}</b></div>' for k,v in values.items())
 key=met.set_index('panel').loc['uji_panel']
 panels=met[met.panel.isin(['uji_panel','audit_lama'])]
 sections=[]
 for row in panels.itertuples():
  a=src[src.panel==row.panel][['sumber','n','tn','fp','fn','tp','macro_f1']]
  sections.append(f'<section data-panel="{row.panel}"><h2>Matriks kesalahan</h2>'+table(pd.DataFrame([['Nonpromosi',row.tn,row.fp],['Promosi',row.fn,row.tp]],columns=['Acuan AI','Prediksi nonpromosi','Prediksi promosi']))+'<h2>Hasil per sumber</h2>'+table(a)+'<p>Tanda — menunjukkan bahwa panel hanya memuat satu kelas.</p></section>')
 dev=read('pengembangan_lanjutan.csv')[['varian','fitur','bobot','n','macro_f1']]
 page="""<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Audit korpus V4</title><style>
 *{box-sizing:border-box}body{font:16px/1.5 system-ui,sans-serif;max-width:920px;padding:32px 20px;margin:auto;color:#181818;background:white}h1{font-size:2.3rem}h2{margin:1.8rem 0 .5rem;font-size:1.32rem}p{max-width:75ch}table{border-collapse:collapse;min-width:55%;font-variant-numeric:tabular-nums}td,th{padding:.4em .65em;text-align:left;border-bottom:1px solid #aaa}th{color:#161616;background:#eee}.scroll{overflow-x:auto}.row{display:grid;grid-template-columns:minmax(135px,1fr) 2fr 3em;align-items:center;gap:.6em}meter{width:100%;accent-color:#383838}select{padding:.4em;font:inherit}section{overflow:auto}summary{cursor:pointer;font-weight:650}details{margin:1em 0}footer{margin:2rem 0;color:#333}
 </style><main><h1>Audit promosi judi online</h1>"""
 page+=f'<p>Panel uji utama terdiri atas {int(key.n)} halaman. Macro-F1 per halaman sebesar <b>{key.macro_f1:.4f}</b>. Acuan berasal dari penilaian AI.</p>'
 page+='<label for="panel">Pilih panel evaluasi </label><select id="panel"><option value="uji_panel">Uji V4</option><option value="audit_lama">Audit historis 805</option></select>'+''.join(sections)
 page+=f'<h2>Hasil pengumpulan halaman</h2><p>{crawl["percobaan"]} percobaan menghasilkan {crawl["snapshot_terverifikasi"]} snapshot HTML. Dari {crawl["ditelaah"]} halaman yang ditelaah, {crawl["negatif_baru"]} memenuhi definisi nonpromosi dengan kosakata serupa.</p>'+bars(dict(zip(cnt.konteks,cnt.halaman)))
 page+='<h2>Optimasi pada data pengembangan</h2><p>Setiap varian di bawah diukur pada 154 contoh validasi arsip yang sama.</p><div class="scroll">'+table(dev)+'</div>'
 page+=f'<h2>Eksplorasi seluruh korpus</h2><p>{exp["halaman"]} halaman membentuk {exp["k"]} klaster. Sebanyak {exp["pasangan_satu_cluster"]} dari {exp["pasangan_jaccard_judul"]} pasangan judul serupa berada dalam klaster yang sama. Apriori menghasilkan {exp["aturan_apriori"]} aturan.</p>'
 page+='<details><summary>Aturan asosiasi</summary><div class="scroll">'+table(read('aturan_apriori.csv').sort_values('lift',ascending=False))+'</div></details>'
 page+='<footer>Snapshot penelitian V4 · Analisis terarah · 30 November 2026</footer></main><script>const s=document.querySelector("select");function show(){document.querySelectorAll("[data-panel]").forEach(e=>e.hidden=e.dataset.panel!==s.value)}s.addEventListener("change",show);show()</script></html>'
 (root/'Dashboard.html').write_text(page)
if __name__=='__main__':build(Path(__file__).parent)
