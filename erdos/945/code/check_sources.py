#!/usr/bin/env python3
"""Fetch and record live frontier sources for Erdos problem #945 in 2026-12-25.

Outputs text to stdout (used to create logs/source_checks.txt).  Read-only.
"""
import datetime
import hashlib
import json
import re
import urllib.request


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
        print(f"URL: {url}")
        print(f"  fetched_at_utc: {datetime.datetime.now(datetime.timezone.utc).isoformat()}")
        print(f"  http_status: {r.status}")
        print(f"  content_length: {len(data)}")
        print(f"  sha256: {hashlib.sha256(data).hexdigest()}")
        return data.decode("utf-8", "replace")


print("== Live source checks (2026-12-25) ==")
html = get("https://mathmining.xyz")
raw = re.search(r"const RAW=`([^`]*)`", html).group(1)
noo_match = re.search(r"const NOORIG=(\{.*?\});", html, re.S).group(1)
try:
    noo_d = json.loads(noo_match)
except Exception:
    noo_d = {}
rows = [line for line in raw.splitlines() if "|945|" in line]
print("MathMining const RAW: total rows", len(raw.splitlines()))
print("MathMining rows for problem 945:", rows)
print("MathMining xxk996 in NOORIG:", "xxk996" in noo_match)
print("MathMining NOORIG entries:", len(noo_d))
print("MathMining thealex9817 rows for 945:",
      [r for r in rows if r.split("|")[3].strip() == "thealex9817"])
print()

p = get("https://www.erdosproblems.com/945")
m = re.search(r"This page was last edited[^<]*", p)
print("erdosproblems/945 last edited line:", m.group(0) if m else "not found")
print()

oe = get("https://oeis.org/A048892")
mt = re.search(r"<title>(.*?)</title>", oe, re.S)
print("OEIS title:", mt.group(1).strip() if mt else "")
mb = re.search(r"Last modified[^<]*", oe)
print("OEIS last modified:", mb.group(0).strip() if mb else "")
bf = get("https://oeis.org/A048892/b048892.txt")
lines = [l for l in bf.splitlines() if l.strip() and not l.startswith("#")]
print("OEIS b-file term count:", len(lines))
print("OEIS b-file first:", lines[0])
print("OEIS b-file last:", lines[-1])
print()

ep = get("https://erdosproblemaday.com/problem/945")
for pat in [r"OPEN", r"database updated[^<]*", r"Dual exhaustive[^<]*", r"PARTIAL"]:
    mm = re.search(pat, ep, re.S)
    print(f"erdosproblemaday/945 match {pat!r}:",
          re.sub(r"\s+", " ", mm.group(0))[:300] if mm else None)
print()

rp = get("https://erdosproblemaday.com/report/945")
for pat in [r"Access and computation date:[^<]*",
            r"independently recomputed starts below agree through[^<]*",
            r"exact table for[^<]*",
            r"exactly three length-12[^<]*",
            r"no length-14 window[^<]*"]:
    mm = re.search(pat, rp, re.S)
    print(f"erdosproblemaday report/945 match {pat!r}:",
          re.sub(r"\s+", " ", mm.group(0))[:300] if mm else None)
print()

sb = get("https://erdosproblemaday.com/submission/xxk996")
for pat in [r"VERIFIED", r"F\(10\^9\)[^<]*", r"Rebuilt and reran[^<]*",
            r"OEIS A048892[^<]*"]:
    mm = re.search(pat, sb, re.S)
    print(f"erdosproblemaday submission/xxk996 match {pat!r}:",
          re.sub(r"\s+", " ", mm.group(0))[:300] if mm else None)
