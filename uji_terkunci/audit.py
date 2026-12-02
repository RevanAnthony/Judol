"""Audit local, public and Git inputs without fetching seed pages."""

import argparse
import json
import tempfile
from pathlib import Path
from sumber import HERE, History, crawler, inventory

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--riwayat", action="append", type=Path, default=[])
    args = p.parse_args()
    sources = list(
        dict.fromkeys([*sorted((HERE / ".cache/riwayat").glob("*.csv")), *args.riwayat])
    )
    with tempfile.TemporaryDirectory() as d:
        h = History(crawler(Path(d)))
        result = inventory(h, sources)
        result["snapshot_lokal"] = [p.name for p in sources]
        result["cakupan"] = "BELUM_DICEK_PENUH"
        print(json.dumps(result, ensure_ascii=False, indent=2))
