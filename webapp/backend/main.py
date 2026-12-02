"""Read-only inference service for the published research baseline."""
import hashlib
import io
import json
import os
import secrets
from collections import deque
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from threading import Lock
from time import monotonic

import joblib
import sklearn
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field, field_validator

ROOT = Path(__file__).parent
# Vercel may import main.py directly from the backend root.
if __package__:
    from .inspection import inspect
else:
    from inspection import inspect

META = json.loads((ROOT / "model.json").read_text())
VERSION = "baseline_publik@" + META["sha256"]["model"][:12]
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
window = deque()
lock = Lock()

@app.middleware("http")
async def limit_body(request: Request, call_next):
    from fastapi.responses import JSONResponse
    if request.method == "POST":
        body = bytearray()
        async for chunk in request.stream():
            body.extend(chunk)
            if len(body) > 256_000:
                return JSONResponse({"detail":"Permintaan terlalu besar."}, status_code=413)
        request._body = bytes(body)
    return await call_next(request)

def authorize(authorization: str = Header(default="")):
    key = os.getenv("MODEL_API_KEY")
    if not key or not secrets.compare_digest(authorization.encode(), ("Bearer "+key).encode()):
        raise HTTPException(401, "Akses layanan ditolak.")
    with lock:
        now = monotonic()
        while window and window[0] <= now - 60:
            window.popleft()
        if len(window) >= 60:
            raise HTTPException(429, "Batas permintaan per instans tercapai.")
        window.append(now)

@lru_cache(maxsize=1)
def frozen():
    try:
        data = (ROOT/"model.joblib").read_bytes()
        if hashlib.sha256(data).hexdigest() != META["sha256"]["model"] or sklearn.__version__ != META["sklearn"]:
            raise ValueError("artifact mismatch")
        vec, clf = joblib.load(io.BytesIO(data))
        if list(clf.classes_) != ["nonpromosi","promosi"]:
            raise ValueError("class mismatch")
        return vec, clf
    except Exception as exc:
        raise HTTPException(503, "Model tidak tersedia.") from exc

class Sample(BaseModel):
    text: str = Field(min_length=1, max_length=24000)
    @field_validator("text")
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError("Teks kosong.")
        return value

class Batch(BaseModel):
    items: list[Sample] = Field(min_length=1,max_length=30)

def classify(samples):
    vec, clf = frozen()
    matrix = vec.transform([s.text[:3200] for s in samples])
    decisions = clf.decision_function(matrix)
    probabilities = clf.predict_proba(matrix)[:,1]
    names = vec.get_feature_names_out()
    results = []
    for i, sample in enumerate(samples):
        row = matrix.getrow(i)
        terms = sorted(((str(names[j]),float(x*clf.coef_[0,j])) for j,x in zip(row.indices,row.data)),key=lambda t:t[1])
        results.append(dict(label="promosi" if decisions[i]>=META["threshold"] else "nonpromosi",
            score=float(probabilities[i]),decision=float(decisions[i]),threshold=META["threshold"],
            inspection=inspect(sample.text, vec, clf, META["threshold"], decisions[i]),
            positive=[t for t in reversed(terms) if t[1]>0][:5],negative=[t for t in terms if t[1]<0][:5],
            length=min(len(sample.text),3200),truncated=len(sample.text)>3200,model=VERSION,
            checked=datetime.now(timezone.utc).isoformat(), review="Belum diperiksa"))
    return results

@app.get("/api/health")
def health():
    frozen()
    return {"status":"siap","model":VERSION}

@app.get("/api/model-info")
def info():
    vectorizer, classifier = frozen()
    return dict(model=VERSION, threshold=META["threshold"], fit=META["fit"],
                sklearn=META["sklearn"], max_chars=3200, analyzer=vectorizer.analyzer,
                ngram_range=vectorizer.ngram_range, max_features=vectorizer.max_features,
                sublinear_tf=vectorizer.sublinear_tf, loss=classifier.loss,
                class_weight=classifier.class_weight, random_state=classifier.random_state,
                sha256=META["sha256"]["model"], calibrated=False)

@app.post("/api/predict",dependencies=[Depends(authorize)])
def predict(sample: Sample):
    return classify([sample])[0]

@app.post("/api/predict-batch",dependencies=[Depends(authorize)])
def predict_batch(batch: Batch):
    return {"results":classify(batch.items)}
