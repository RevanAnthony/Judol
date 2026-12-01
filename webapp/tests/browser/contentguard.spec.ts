import {test,expect} from "@playwright/test";
test("navigation, CSV, inférence et vérification",async({page,request})=>{
 const errors:string[]=[];page.on("pageerror",e=>errors.push(e.message));
 for(const path of ["/","/dashboard","/evaluasi","/pola","/data","/domain","/verifikasi","/strategi","/penelitian","/sumber","/scanner"]){
   await page.goto(path);
   await expect(page.locator("h1")).toBeVisible();
   expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 }
 await page.getByLabel("Teks halaman",{exact:true}).fill("Peneliti memaparkan hasil studi pendidikan melalui jurnal ilmiah dan metode pembelajaran di sekolah.");
 await page.getByRole("button",{name:"Analisis konten"}).click();
 await expect(page.getByRole("heading",{name:"Hasil pemeriksaan"})).toBeVisible();
 await page.getByRole("button",{name:"Simpan teks dan hasil ke antrean lokal"}).click();
 await page.goto("/verifikasi");await page.locator("summary").filter({hasText:"prioritas"}).click();
 await page.getByLabel("Status pemeriksaan").selectOption("Tidak terbukti sebagai promosi");
 await page.getByLabel("Catatan analis").fill("Fixture uji aplikasi");await page.getByRole("button",{name:"Simpan verifikasi"}).click();
 await expect(page.getByText(/Fixture uji aplikasi/)).toBeVisible();
 await page.goto("/scanner");await page.getByRole("button",{name:"CSV",exact:true}).click();
 const input=page.locator('input[type=file]');
 await input.setInputFiles({name:"bad.csv",mimeType:"text/csv",buffer:Buffer.from("bad\na")});
 await expect(page.getByRole("status")).toContainText("kolom");
 await input.setInputFiles({name:"sample.csv",mimeType:"text/csv",buffer:Buffer.from("teks\npendidikan sekolah\nslot gacor togel bonus")});
 await page.getByRole("button",{name:"Analisis konten"}).click();
 const download=page.waitForEvent("download");await page.getByRole("button",{name:"Unduh hasil CSV"}).click();
 expect((await download).suggestedFilename()).toBe("hasil-contentguard.csv");
 expect((await request.get("/api/model-info")).ok()).toBeTruthy();
 expect((await request.get("/api/research/metrics")).ok()).toBeTruthy();
 expect((await request.get("/api/reviews")).status()).toBeGreaterThanOrEqual(400);
 expect(errors).toEqual([]);
});
