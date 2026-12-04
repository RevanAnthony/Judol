"""Desktop workflow, screenshots, shortcut and CSV export regressions."""
import argparse
import csv
import os
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

parser=argparse.ArgumentParser()
parser.add_argument("output",type=Path)
parser.add_argument("--url",default="http://127.0.0.1:3820")
args=parser.parse_args()
args.output.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE","/usr/bin/chromium"))
    for width in (1440,1920,1280):
        page=browser.new_page(viewport={"width":width,"height":1080 if width==1920 else 900})
        errors,files=[],[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.on("download",lambda f: files.append(f))
        page.goto(args.url)
        def button(s):return page.get_by_role("button",name=s,exact=True)
        def snap(name):
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert page.locator(".review").bounding_box()["x"]>=page.locator(".listpane").bounding_box()["x"]+page.locator(".listpane").bounding_box()["width"]-1
            if width!=1280:
                dest=args.output/f"{name}_{width}.png"
                if dest.exists():raise FileExistsError(dest)
                page.screenshot(path=dest)
        snap("04_kosong")
        button("Muat CSV").click()
        snap("05_muat_csv")
        page.get_by_role("dialog").get_by_role("button",name="Muat data contoh").click()
        expect(page.locator(".item")).to_have_count(4)
        expect(page.locator(".toast")).to_have_text("",timeout=6500)
        snap("01_utama")
        page.keyboard.press("n")
        expect(page.locator(".pagetiles button")).to_have_count(19)
        snap("02_domain_besar")
        active=page.locator(".pagetiles [aria-pressed=true]")
        expect(active).to_have_attribute("aria-label","Halaman 10, Promosi")
        page.keyboard.press("ArrowLeft")
        expect(active).to_have_attribute("aria-label","Halaman 9, Tidak terindikasi")
        page.keyboard.press("ArrowRight")
        page.keyboard.press("p")
        expect(page.locator(".review h2")).to_have_text("Domain 002")
        page.keyboard.press("z")
        expect(page.locator(".review h2")).to_have_text("Domain 001")
        expect(page.locator(".progres")).to_contain_text("Ditinjau 0")
        page.keyboard.press("ArrowDown")
        expect(page.locator(".pagetiles button")).to_have_count(28)
        page.keyboard.press("ArrowUp")
        expect(page.locator(".review h2")).to_have_text("Domain 001")
        page.keyboard.press("Escape")
        page.locator(".item").filter(has_text="Domain 003").click()
        expect(page.locator(".pagetiles button")).to_have_count(1)
        snap("03_domain_tunggal")
        button("Periksa sampel").click()
        page.get_by_label("Seed",exact=True).fill("42")
        button("Mulai sampel").click()
        expect(page.locator(".samplebar")).to_contain_text("Ditinjau 0 dari 5")
        snap("06_sampel")
        page.keyboard.press("r")
        page.keyboard.press("b")
        expect(page.locator(".samplebar")).to_contain_text("Ditinjau 2 dari 5")
        page.keyboard.press("z")
        expect(page.locator(".samplebar")).to_contain_text("Ditinjau 1 dari 5")
        button("Ekspor").click()
        for _ in range(100):
            if len(files)==2:break
            page.wait_for_timeout(50)
        assert len(files)==2
        f=next(x for x in files if x.suggested_filename=="keputusan_halaman.csv")
        with f.path().open(encoding="utf-8-sig") as stream:
            done=[r for r in csv.DictReader(stream) if r["keputusan_manusia"]]
        assert len(done)==1 and done[0]["sumber_antrean"]=="sampel_acak" and done[0]["keputusan_manusia"]=="Ragu"
        page.reload()
        expect(page.locator(".samplebar")).to_contain_text("Ditinjau 1 dari 5")
        button("Tentang dan keterbatasan").click()
        expect(page.get_by_role("dialog")).to_contain_text("21 dari 26 (80,77%)")
        page.keyboard.press("Escape")
        button("Muat CSV").click()
        page.locator("input[type=file]").set_input_files({"name":"uji.csv","mimeType":"text/csv","buffer":("url,doc,status\nhttps://uji.invalid,"+"kata "*300+",promosi").encode()})
        expect(page.get_by_role("dialog")).to_have_count(0)
        expect(page.locator(".item")).to_have_count(1)
        page.locator(".item").click()
        assert len(page.locator("blockquote").inner_text())==200
        button("Perluas cuplikan").click()
        assert len(page.locator("blockquote").inner_text()) in (999,1000)
        assert not errors,errors
        print(width,"px lulus",flush=True)
        page.close()
    browser.close()
