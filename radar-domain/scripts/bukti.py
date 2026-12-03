"""Capture the current workbench and verify review, undo and both CSV downloads."""
import argparse
import csv
import os
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("--url", default="http://127.0.0.1:3820")
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
if any(args.output.glob("*.png")):
    parser.error("Gunakan folder kosong untuk bukti baru.")

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE", "/usr/bin/chromium"))
    for width, height in [(1440, 900), (390, 844), (360, 800)]:
        page = browser.new_page(viewport=dict(width=width, height=height))
        errors, downloads = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("download", lambda d: downloads.append(d))
        page.add_init_script("window.clickCount=0; document.addEventListener('click',e=>{if(e.isTrusted)window.clickCount++},true)")
        page.goto(args.url)
        btn = page.get_by_role
        dialog = page.get_by_role("dialog")

        def snap(name):
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            scope = dialog if dialog.count() else page.locator("body")
            for el in scope.locator("button:visible,select:visible,summary:visible").all():
                box = el.bounding_box()
                assert min(box["height"],box["width"]) >= 44, (name,el.inner_text(),box)
            if width != 360:
                page.screenshot(path=args.output / f"{name}_{width}.png", full_page=not dialog.count())

        snap("05_kosong")
        btn("button",name="Muat data",exact=True).first.click()
        snap("06_muat_data")
        btn("button",name="Muat data contoh").click()
        expect(page.locator(".banner")).to_be_visible()
        expect(page.locator(".item")).to_have_count(10)
        expect(page.locator(".toast")).to_have_text("", timeout=5500)
        snap("01_utama")
        btn("button",name="Tinjau berikutnya").click()
        expect(dialog.locator(".pagebar .marker")).to_have_text("Promosi")
        snap("03_detail_promosi")
        dialog.get_by_role("button",name="Bukan promosi B",exact=True).click()
        expect(dialog.get_by_role("status")).to_have_text("Keputusan tersimpan")
        dialog.get_by_role("button",name="Ekspor",exact=True).click()
        for _ in range(100):
            if len(downloads)==2:
                break
            page.wait_for_timeout(30)
        assert page.evaluate("window.clickCount")==5 and len(downloads)==2
        assert {d.suggested_filename for d in downloads}=={"ringkasan_domain.csv","keputusan_halaman.csv"}
        rows = list(csv.DictReader(next(d for d in downloads if d.suggested_filename=="keputusan_halaman.csv").path().open(encoding="utf-8-sig")))
        reviewed=[r for r in rows if r["keputusan_manusia"]]
        assert len(reviewed)==1 and reviewed[0]["selisih"]=="ya" and reviewed[0]["waktu"] and reviewed[0]["status_asli"]=="promosi"
        page.keyboard.press("z")
        expect(dialog.get_by_role("status")).to_have_text("Keputusan diurungkan")
        for key,choice in [("p","Promosi P"),("b","Bukan promosi B"),("r","Ragu R")]:
            page.keyboard.press(key)
            expect(dialog.get_by_role("button",name=choice,exact=True)).to_have_attribute("aria-pressed","true")
        page.keyboard.press("n")
        expect(dialog.locator("h2")).to_have_text("Domain 02")
        page.keyboard.press("Escape")
        btn("button",name="Ada promosi 2").click()
        expect(page.locator(".item")).to_have_count(2)
        snap("02_filter")
        btn("button",name="Semua 10").click()
        row=page.locator(".item").filter(has_text="Domain 03")
        row.focus()
        page.keyboard.press("Enter")
        expect(dialog.locator(".pagebar .marker")).to_have_text("Perlu ditinjau")
        snap("04_detail_tunggal")
        page.keyboard.press("Escape")
        btn("button",name="Tentang dan keterbatasan").click()
        snap("07_tentang")
        page.keyboard.press("Escape")
        page.reload()
        expect(page.locator(".progress")).to_contain_text("Ditinjau 1")
        expect(page.locator(".banner")).to_be_visible()
        btn("button",name="Muat data",exact=True).click()
        page.locator("input[type=file]").set_input_files({"name":"bad.csv","mimeType":"text/csv","buffer":b"x,y\n1,2"})
        expect(dialog.get_by_role("alert")).to_contain_text("Kolom belum lengkap")
        page.locator("input[type=file]").set_input_files({"name":"ok.csv","mimeType":"text/csv","buffer":b"domain,status,tanggal\nsitus.invalid,nonpromosi,2026-01-02"})
        expect(page.locator(".banner")).to_have_count(0)
        expect(page.locator(".item .box")).to_have_count(1)
        expect(page.locator(".progress")).to_contain_text("0 dari 1")
        page.get_by_role("button",name="Muat data",exact=True).click()
        csv_data="id,domain,status\n"+"\n".join(f"{i},x.invalid,promosi" for i in range(10))
        page.locator("input[type=file]").set_input_files({"name":"ten.csv","mimeType":"text/csv","buffer":csv_data.encode()})
        btn("button",name="Tinjau berikutnya").click()
        for i in range(10):
            page.keyboard.press("b")
            if i<9:
                page.keyboard.press("n")
        page.keyboard.press("Escape")
        expect(page.locator(".diff")).to_have_text("10 keputusan berbeda dari status aplikasi.")
        assert not errors, errors
        print(f"{width} px · alur lengkap 5 klik · pintasan, urungkan dan dua ekspor lulus")
        page.close()
    browser.close()
