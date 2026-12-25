#!/usr/bin/env python3
"""Collect FactorDB factorizations of 2^n-1 for a range of n and build a
consolidated, product-checked source table.

Network is used only if a cached raw response is absent. Every record is
checked in exact integer arithmetic: the product of the listed factors must
equal 2^n-1. No factor is trusted as prime here; primality is certified
separately by certify_and_tau.py.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path


def fetch_one(n: int, raw_dir: Path, timeout: int) -> dict:
    path = raw_dir / f"n{n:04d}.json"
    if path.exists() and path.stat().st_size > 0:
        try:
            return json.loads(path.read_text())
        except Exception:
            pass
    expr = urllib.parse.quote(f"2^{n}-1", safe="")
    url = f"http://factordb.com/api?query={expr}"
    req = urllib.request.Request(url, headers={"User-Agent": "erdos893-package/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode("utf-8", "replace")
    data = json.loads(raw)
    raw_dir.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))
    time.sleep(0.05)
    return data


def main() -> None:
    here = Path(__file__).resolve().parent
    root = here.parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--lo", type=int, default=1200)
    ap.add_argument("--hi", type=int, default=1500)
    ap.add_argument("--raw-dir", default="/tmp/opencode/893/live/fdb")
    ap.add_argument("--out", default=str(root / "results" / "factorizations_source.json"))
    ap.add_argument("--timeout", type=int, default=30)
    args = ap.parse_args()

    raw_dir = Path(args.raw_dir)
    out_path = Path(args.out)
    records = []
    status_counts: dict[str, int] = {}
    bad_products = []
    for n in range(args.lo, args.hi + 1):
        d = fetch_one(n, raw_dir, args.timeout)
        facs = [[str(int(f)), int(e)] for f, e in d.get("factors", [])]
        prod = 1
        for f, e in facs:
            prod *= int(f) ** e
        ok = prod == (2**n - 1)
        if not ok:
            bad_products.append(n)
        status = d.get("status", "?")
        status_counts[status] = status_counts.get(status, 0) + 1
        records.append(
            {
                "n": n,
                "status": status,
                "factors": facs,
                "product_ok": ok,
                "factor_count": len(facs),
                "number_digits": len(str(2**n - 1)),
            }
        )
        if (n - args.lo + 1) % 50 == 0:
            print(f"... {n} collected", flush=True)

    table = {
        "description": (
            "FactorDB factorizations of 2^n-1, queried via "
            "http://factordb.com/api?query=2^n-1 on 2026-12-25. "
            "Each record's factor product is checked exactly against 2^n-1. "
            "Primality of every factor is certified separately by PARI/GP."
        ),
        "range": [args.lo, args.hi],
        "status_counts": status_counts,
        "bad_products": bad_products,
        "records": records,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(table, separators=(",", ":")) + "\n")
    print("range", args.lo, args.hi, "records", len(records))
    print("status_counts", status_counts)
    print("bad_products", bad_products)
    print("wrote", out_path, "bytes", out_path.stat().st_size)


if __name__ == "__main__":
    main()
