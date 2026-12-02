"""Capture six pages using only the anonymous demo cases."""
import os
import tempfile
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

origin = os.getenv("DEMO_URL", "http://127.0.0.1:3000").rstrip("/")
dest = Path(os.getenv("SCREENSHOT_DIR", tempfile.mkdtemp(prefix="contentguard-alur-")))
dest.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE"))
    for name, width, height in [("desktop", 1440, 900), ("ponsel", 390, 844)]:
        context = browser.new_context(viewport={"width": width, "height": height}, locale="id-ID")
        page = context.new_page()
        errors = []
        external = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("request", lambda req: external.append(req.url) if not req.url.startswith(origin + "/") else None)
        def visit(slug):
            assert page.goto(origin + "/demo" + ("/" + slug if slug else "")).ok
            expect(page.locator(".demoapp h1")).to_be_visible()

        def save(index, slug):
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert page.evaluate("document.fonts.check('16px Titillium')")
            page.screenshot(path=dest / f"{index:02d}_{slug}_{name}.png", full_page=True)

        visit("")
        save(1, "beranda")
        visit("teks")
        expect(page).to_have_url(origin + "/demo")
        page.get_by_label("Teks halaman").fill("Perpustakaan menyediakan panduan peminjaman buku untuk siswa.")
        page.get_by_role("button", name="Periksa teks").click()
        expect(page.get_by_role("status")).to_contain_text("1 pemeriksaan selesai")
        save(2, "cek_teks")
        visit("csv")
        page.locator("input[type=file]").set_input_files({"name":"invalid.csv","mimeType":"text/csv","buffer":b"nama\nAnonim"})
        expect(page.locator(".demoapp").get_by_role("alert")).to_contain_text("kolom")
        page.get_by_role("button", name="Muat data contoh").click()
        expect(page.get_by_role("status")).to_contain_text("4 baris")
        page.get_by_role("button", name="Periksa sekarang").click()
        expect(page.get_by_role("status")).to_contain_text("4 pemeriksaan selesai")
        with page.expect_download() as dl:
            page.get_by_role("button", name="Unduh hasil CSV").click()
        assert dl.value.suggested_filename == "hasil-demo.csv"
        save(3, "unggah_csv")
        visit("verifikasi")
        expect(page.get_by_role("heading",name="Menunggu verifikasi · 2")).to_be_visible()
        page.get_by_label("Keputusan manual").first.select_option("Ragu")
        page.get_by_role("button", name="Simpan keputusan").first.click()
        expect(page.get_by_role("status")).to_contain_text("tersimpan")
        save(4, "verifikasi")
        visit("dashboard")
        expect(page.get_by_role("heading",name="Menunggu verifikasi · 1")).to_be_visible()
        expect(page.locator(".lead")).to_contain_text("5 pemeriksaan")
        save(5, "dashboard")
        visit("tentang")
        expect(page.locator(".metric")).to_be_visible()
        save(6, "tentang")
        assert not errors and not external, (errors, external)
        context.close()
        print(f"{name}: enam halaman dan alur CSV/verifikasi lulus")
    browser.close()
