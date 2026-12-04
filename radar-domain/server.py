"""Same-machine service; no user records or uploaded text are persisted."""
import argparse
import json
from pathlib import Path
import sys

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import uvicorn

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "webapp"))
from backend.main import Sample, classify

class Batch(BaseModel):
    items: list[Sample] = Field(min_length=1, max_length=30)

def create_app(show_domains=False):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/api/config")
    def config():
        try:
            m = json.loads((ROOT.parent/"webapp/data/metrics.json").read_text())["panel"]["gabungan"]
            metrics = {"n": m["grup"], "f1": m["macro_f1"], "ci": m["ci_macro"], "recall": m["promosi"]["recall"]}
        except (OSError, ValueError, KeyError, TypeError):
            metrics = None
        return {"show_domains": show_domains, "metrics": metrics}

    @app.post("/api/periksa")
    async def scan(req: Request):
        if req.headers.get("origin") not in (None, str(req.base_url).rstrip("/")):
            raise HTTPException(403, "Gunakan aplikasi pada origin lokal yang sama.")
        buf = bytearray()
        async for part in req.stream():
            if len(part)+len(buf)>3_000_000:
                raise HTTPException(413, "Kurangi panjang teks dalam batch.")
            buf.extend(part)
        try:
            batch = Batch.model_validate_json(bytes(buf))
        except ValueError:
            raise HTTPException(422, "Isi 1–30 teks, maksimal 24.000 karakter per halaman.") from None
        values = classify(batch.items)
        return [{"status": v["inspection"]["label"], "skor": v["inspection"]["decision"],
                 "alasan": v["inspection"]["basis"]} for v in values]

    app.mount("/fonts", StaticFiles(directory=ROOT.parent/"webapp/public/fonts"))
    app.mount("/", StaticFiles(directory=ROOT/"dist", html=True, check_dir=False))
    return app

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tampilkan_domain", action="store_true")
    parser.add_argument("--port", type=int, default=3820)
    args = parser.parse_args()
    uvicorn.run(create_app(args.tampilkan_domain), host="127.0.0.1", port=args.port, access_log=False)
