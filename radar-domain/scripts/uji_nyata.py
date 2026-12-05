"""Import the repository crawl locally. Save screenshots with the review pane empty."""
import argparse
import json
import os
import time
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("--url", default="http://127.0.0.1:3820")
args = parser.parse_args()
source = Path(__file__).resolve().parents[2] / "hasil_crawling_3000/lanjut/halaman_unik.csv"
args.output.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE","/usr/bin/chromium"))
    page = b.new_page(viewport={"width":1440,"height":900})
    page.goto(args.url)
    page.get_by_role("button",name="Muat CSV").click()
    t = time.monotonic()
    page.locator("input[type=file]").set_input_files(source)
    page.wait_for_function("!document.querySelector('dialog[open]') || document.querySelector('[role=alert]')", timeout=900000)
    if page.get_by_role("alert").count():
        raise ValueError(page.get_by_role("alert").inner_text())
    elapsed = time.monotonic()-t
    result = page.evaluate("""()=>{const {rows,warning}=JSON.parse(sessionStorage.getItem('radar-domain.sesi.v3'));const counts=new Map;for(const r of rows)counts.set(r.domain,(counts.get(r.domain)||0)+1);return {pages:rows.length,domains:counts.size,singletons:[...counts.values()].filter(v=>v===1).length,warning}}""")
    print(json.dumps({**result,"seconds":round(elapsed,2)},ensure_ascii=False),flush=True)
    page.locator(".filters button").filter(has_text="Semua").click()
    expect(page.locator(".item")).to_have_count(100)
    page.get_by_text("Muat 100 domain berikutnya").click()
    expect(page.locator(".item")).to_have_count(200)
    page.get_by_role("searchbox").fill("Domain 001")
    expect(page.locator(".item")).to_have_count(1)
    page.get_by_role("searchbox").fill("")
    expect(page.locator(".reading")).to_have_count(0)
    assert all(n.startswith("Domain ") for n in page.locator(".name").all_inner_texts())
    expect(page.locator(".toast")).to_have_text("",timeout=6500)
    for width in [1440,1920]:
        path=args.output/f"07_data_nyata_{width}.png"
        if path.exists(): raise FileExistsError(path)
        page.set_viewport_size({"width":width,"height":900 if width==1440 else 1080})
        page.screenshot(path=path)
    b.close()
