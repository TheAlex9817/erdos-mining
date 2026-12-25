#!/usr/bin/env python3
"""Fetch and record live frontier sources for Erdos problem #942 (2026-12-25).

Read-only. Writes a plain-text audit to stdout (logs/source_checks.txt).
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


print("== Live source checks for Erdos #942 (2026-12-25) ==")
html = get("https://mathmining.xyz")
raw = re.search(r"const RAW=`([^`]*)`", html).group(1)
noo_match = re.search(r"const NOORIG=(\{.*?\});", html, re.S).group(1)
try:
    noo_d = json.loads(noo_match)
except Exception:
    noo_d = {}
rows = [line for line in raw.splitlines() if "|942|" in line]
print("MathMining const RAW: total rows", len(raw.splitlines()))
print("MathMining rows for problem 942:", rows)
for r in rows:
    sid = r.split("|")[0]
    print(f"MathMining {sid} in NOORIG:", sid in noo_d,
          repr(noo_d.get(sid)) if sid in noo_d else "")
print("MathMining NOORIG entries:", len(noo_d))
print("MathMining thealex9817 rows for 942:",
      [r for r in rows if r.split("|")[3].strip() == "thealex9817"])
print()

p = get("https://www.erdosproblems.com/942")
m = re.search(r"Let \$h\(n\)\$[^<]*", p, re.S)
print("erdosproblems/942 statement snippet:",
      re.sub(r"\s+", " ", m.group(0))[:400] if m else "not found")
ml = re.search(r"This page was last edited[^<]*", p)
print("erdosproblems/942 last edited line:", re.sub(r"\s+", " ", ml.group(0))[:120] if ml else "not found")
mi = re.search(r"More information", p)
print("erdosproblems/942 has More-information block:", bool(mi))
print()

oe1 = get("https://oeis.org/A119241")
mt = re.search(r"<title>(.*?)</title>", oe1, re.S)
print("OEIS A119241 title:", mt.group(1).strip() if mt else "")
mb = re.search(r"Last modified[^<]*", oe1)
print("OEIS A119241 last modified:", re.sub(r"\s+", " ", mb.group(0)).strip() if mb else "")
ms = re.search(r"Number of powerful numbers between consecutive squares[^<]*", oe1)
print("OEIS A119241 name:", re.sub(r"\s+", " ", ms.group(0)) if ms else "")
b1 = get("https://oeis.org/A119241/b119241.txt")
l1 = [l for l in b1.splitlines() if l.strip() and not l.startswith("#")]
print("A119241 b-file terms:", len(l1), "first:", l1[0], "last:", l1[-1])
print()

oe2 = get("https://oeis.org/A119242")
mt = re.search(r"<title>(.*?)</title>", oe2, re.S)
print("OEIS A119242 title:", mt.group(1).strip() if mt else "")
mb = re.search(r"Last modified[^<]*", oe2)
print("OEIS A119242 last modified:", re.sub(r"\s+", " ", mb.group(0)).strip() if mb else "")
b2 = get("https://oeis.org/A119242/b119242.txt")
l2 = [l for l in b2.splitlines() if l.strip() and not l.startswith("#")]
print("A119242 b-file terms:", len(l2))
print("A119242 b-file first:", l2[0], "last:", l2[-1])
mn = re.search(r"a\(n\) &gt; 10\^11 for n &gt;= 13[^<]*", oe2)
print("A119242 a(13) comment:", re.sub(r"\s+", " ", mn.group(0)) if mn else "not found")
print()

ep = get("https://erdosproblemaday.com/problem/942")
for pat in [r"OPEN", r"database updated[^<]*", r"New, 24 December 2026[^<]*",
            r"first n with 13[^<]*", r"only such n below 10\^12[^<]*", r"PARTIAL"]:
    mm = re.search(pat, ep, re.S)
    print(f"erdosproblemaday/942 match {pat!r}:",
          re.sub(r"\s+", " ", mm.group(0))[:400] if mm else None)
print()

rp = get("https://erdosproblemaday.com/report/942")
for pat in [r"Access date:[^<]*", r"h\(n\)=g\(n\)\+1[^<]*",
            r"max_\{1\\le n\\le10\^9\}h\(n\)=12[^<]*",
            r"472\\,532\\,614", r"1,171,766,332", r"d04a9b29[0-9a-f]+"]:
    mm = re.search(pat, rp, re.S)
    print(f"erdosproblemaday report/942 match {pat!r}:",
          re.sub(r"\s+", " ", mm.group(0))[:300] if mm else None)
print()

sz = get("https://erdosproblemaday.com/submission/zktpyu")
for pat in [r"VERIFIED", r"269,215,142,454", r"below 10\^12", r"2,173,105,517,385"]:
    mm = re.search(pat, sz, re.S)
    print(f"submission/zktpyu match {pat!r}:",
          re.sub(r"\s+", " ", mm.group(0))[:300] if mm else None)
print()

si = get("https://erdosproblemaday.com/submission/i7tzsg")
for pat in [r"VERIFIED", r"10\^10", r"472,532,614", r"12 times"]:
    mm = re.search(pat, si, re.S)
    print(f"submission/i7tzsg match {pat!r}:",
          re.sub(r"\s+", " ", mm.group(0))[:300] if mm else None)
