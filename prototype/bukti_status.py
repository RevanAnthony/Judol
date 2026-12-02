"""Validate four scanner outcomes and capture only new screenshots."""
import csv
import os
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parent
out = Path(os.getenv("SCREENSHOT_DIR", root / "screenshot"))
out.mkdir(parents=True, exist_ok=True)
origin = os.getenv("DEMO_URL", "http://127.0.0.1:3000").rstrip("/")
with (root.parent / "demo/data_contoh.csv").open() as stream:
    samples = list(csv.DictReader(stream))
cases = [(0, "Nonpromosi"), (3, "Promosi"), (1, "Konteks belum cukup"), (2, "Perlu verifikasi manual")]
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE"))
    for device,width,height in [("desktop",1440,900),("ponsel",390,844)]:
        page = browser.new_page(viewport={"width":width,"height":height}, locale="id-ID")
        page.goto(origin + "/demo")
        for number,(idx,status) in enumerate(cases,7):
            page.get_by_label("Teks halaman").fill(samples[idx]["teks"])
            page.get_by_role("button",name="Periksa teks").click()
            result = page.locator(".checkresult")
            expect(result).to_be_focused()
            expect(result.locator(".badge")).to_have_text(status)
            expect(result.locator(".badge svg")).to_have_count(1)
            form = page.locator(".checkform").bounding_box()
            box = result.bounding_box()
            assert box["y"] >= 0 and box["y"] + box["height"] <= height
            assert (box["x"] >= form["x"] + form["width"] - 1 if device=="desktop" else box["y"] >= form["y"] + form["height"] - 1)
            page.evaluate("document.fonts.ready")
            filename = out / f"{number:02d}_{status.lower().replace(' ','_')}_{device}.png"
            if filename.exists():
                raise FileExistsError(f"Pilih SCREENSHOT_DIR lain untuk menjaga bukti lama: {filename}")
            page.screenshot(path=filename)
        page.get_by_role("button",name="Kirim ke antrean verifikasi").click()
        page.get_by_role("link",name="Lihat antrean verifikasi").click()
        expect(page.get_by_role("heading",name="Menunggu verifikasi · 2")).to_be_visible()
        page.close()
        print(device, "4 status, posisi, fokus dan pengiriman antrean lulus")
    browser.close()
