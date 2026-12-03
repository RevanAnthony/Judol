"""Capture six views and exercise a fresh local session at three widths."""
import argparse
import csv
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("--url", default="http://127.0.0.1:3820")
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
if any(args.output.glob("*.png")):
    parser.error("Pilih direktori baru agar bukti lama tetap utuh.")

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE", "/usr/bin/chromium"))
    for width, height in [(1440, 900), (390, 844), (360, 800)]:
        page = browser.new_page(viewport={"width": width, "height": height})
        errors, requests = [], []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda req: requests.append(req.url))

        def capture(name):
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, name)
            surface = page.locator("dialog[open]") if name == "02_detail" else page.locator("body")
            for target in surface.locator("button:visible,select:visible,a:visible,summary:visible").all():
                box = target.bounding_box()
                assert box["height"] >= 44 and box["width"] >= 44, (name, target.inner_text(), box)
            assert page.evaluate("document.fonts.check('16px Titillium')")
            if width != 360:
                page.screenshot(path=args.output / f"{name}_{width}.png", full_page=name != "02_detail")

        page.goto(args.url)
        expect(page.get_by_role("heading", name="Muat CSV atau data contoh")).to_be_visible()
        page.get_by_role("button", name="Muat data contoh").click()
        expect(page.get_by_text("CSV dimuat: 5 domain, 11 halaman.")).to_be_visible()
        expect(page.locator(".drow.item")).to_have_count(5)
        assert len(set(page.locator(".track .seg").evaluate_all("(els)=>els.map(el=>el.className)"))) == 4
        capture("01_radar")
        page.get_by_role("button", name="Domain 01").focus()
        page.keyboard.press("Enter")
        expect(page.get_by_role("dialog")).to_be_visible()
        expect(page.get_by_role("button", name="Tutup detail")).to_be_focused()
        capture("02_detail")
        page.get_by_label("Keputusan manusia").first.select_option("Ragu")
        page.get_by_role("button", name="Simpan keputusan").first.click()
        expect(page.get_by_text("Keputusan tersimpan · Ragu")).to_be_visible()
        page.keyboard.press("Escape")
        page.reload()
        for route, name in [("Tindak lanjut","03_tindak_lanjut"), ("Ringkasan","04_ringkasan"), ("Muat data","05_muat_data"), ("Tentang","06_tentang")]:
            page.get_by_role("link", name=route, exact=True).click()
            expect(page.locator("h1")).to_contain_text(route)
            capture(name)
            if route == "Ringkasan":
                expect(page.locator(".measure>b")).to_have_text("1")
                for button, filename in [("Ekspor domain","ringkasan_domain.csv"),("Ekspor keputusan","keputusan_halaman.csv")]:
                    with page.expect_download() as item:
                        page.get_by_role("button", name=button).click()
                    d = item.value
                    assert d.suggested_filename == filename
                    with open(d.path(), encoding="utf-8-sig") as f:
                        rows = list(csv.DictReader(f))
                    assert all(r["domain"].startswith("Domain ") for r in rows)
                    if "halaman" in filename:
                        assert len(rows) == 11 and all(r["tidak_buta"] == "ya" for r in rows)
            if route == "Tentang":
                expect(page.get_by_text("Baseline publik memperoleh", exact=False)).to_be_visible()
        page.locator("input[type=file]").set_input_files({"name":"invalid.csv","mimeType":"text/csv","buffer":b"id,x\n1,2"})
        expect(page.get_by_role("alert")).to_contain_text("Kolom belum lengkap")
        page.locator("input[type=file]").set_input_files({"name":"valid.csv","mimeType":"text/csv","buffer":b"domain,status,tanggal\na.invalid,nonpromosi,2026-01-01"})
        expect(page.get_by_text("1 dari 1 halaman nonpromosi")).to_be_visible()
        page.get_by_role("button", name="Domain 01").click()
        page.get_by_text("Riwayat tanggal halaman").click()
        expect(page.locator("time")).to_have_text("2026-01-01")
        assert not errors, errors
        assert all(u.startswith(args.url + "/") or u.startswith("blob:") for u in requests), requests
        page.close()
        print(f"{width} px OK")
    browser.close()
