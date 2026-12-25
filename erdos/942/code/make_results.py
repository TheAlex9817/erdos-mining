#!/usr/bin/env python3
"""Parse raw run logs into compact results/ tables and summary.json."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def parse_main(text):
    d = {"hist": [], "records": []}
    m = re.search(r"RANGE (\d+) (\d+) S (\d+) BMAX (\d+) Bsmall (\d+)", text)
    if m:
        d["range"] = [int(m.group(1)), int(m.group(2))]
        d["S"], d["BMAX"], d["Bsmall"] = map(int, m.groups()[2:])
    m = re.search(r"TOTAL_N (\d+) EVENTS (\d+) EXCEPTIONS (\d+)", text)
    if m:
        d["n_count"], d["events"], d["exceptions"] = map(int, m.groups())
    for line in text.splitlines():
        m = re.match(r"HIST (\d+) (\d+) FIRST (\d+)", line)
        if m:
            g, cnt, first = map(int, m.groups())
            d["hist"].append({"g": g, "live_h": g + 1, "count": cnt, "first_n": first})
        m = re.match(r"REC (\d+) (\d+)", line)
        if m:
            n, g = map(int, m.groups())
            d["records"].append({"n": n, "g": g, "live_h": g + 1})
    m = re.search(r"FNV1A64 ([0-9a-f]+)", text)
    if m:
        d["fnv1a64"] = m.group(1)
    m = re.search(r"SHA256 ([0-9a-f]+)", text)
    if m:
        d["sha256"] = m.group(1)
    return d


def parse_time(text):
    out = {}
    m = re.search(r"Maximum resident set size \(kbytes\): (\d+)", text)
    if m:
        out["max_rss_kb"] = int(m.group(1))
    m = re.search(r"Elapsed \(wall clock\) time \(h:mm:ss or m:ss\): ([0-9:.]+)", text)
    if m:
        parts = [float(x) for x in m.group(1).split(":")]
        sec = 0.0
        for p in parts:
            sec = sec * 60.0 + p
        out["elapsed_seconds"] = round(sec, 2)
    m = re.search(r"User time \(seconds\): ([0-9.]+)", text)
    if m:
        out["user_seconds"] = float(m.group(1))
    return out


def write_hist(path, hist):
    with open(path, "w") as f:
        f.write("g_open\th_live\tcount\tfirst_n\n")
        for row in hist:
            f.write(f"{row['g']}\t{row['live_h']}\t{row['count']}\t{row['first_n']}\n")


def write_records(path, recs):
    with open(path, "w") as f:
        f.write("n\tg_open\th_live\n")
        for row in recs:
            f.write(f"{row['n']}\t{row['g']}\t{row['live_h']}\n")


full_text = open(os.path.join(ROOT, "logs", "run_full_1e10.stdout.txt")).read()
full_time = open(os.path.join(ROOT, "logs", "run_full_1e10.stderr.txt")).read()
ext_text = open(os.path.join(ROOT, "logs", "run_extension_1e10.stdout.txt")).read()
ext_time = open(os.path.join(ROOT, "logs", "run_extension_1e10.stderr.txt")).read()

full = parse_main(full_text)
ext = parse_main(ext_text)
full.update(parse_time(full_time))
ext.update(parse_time(ext_time))

write_hist(os.path.join(ROOT, "results", "full_1e10_hist.tsv"), full["hist"])
write_records(os.path.join(ROOT, "results", "full_1e10_records_ge10.tsv"), full["records"])
write_hist(os.path.join(ROOT, "results", "extension_1e12_plus_1e10_hist.tsv"), ext["hist"])
write_records(os.path.join(ROOT, "results", "extension_1e12_plus_1e10_records_ge10.tsv"), ext["records"])

# single-n independent scans
single_records = {}
rec_text = open(os.path.join(ROOT, "logs", "window_exact_single_records.txt")).read()
for m in re.finditer(r"SINGLE (\d+) COUNT (\d+)", rec_text):
    single_records[int(m.group(1))] = int(m.group(2))

summary = {
    "problem": "Erdos #942 (powerful numbers in [n^2,(n+1)^2))",
    "date_utc": "2026-12-25",
    "definitions": {
        "g_open": "number of powerful m with n^2 < m < (n+1)^2 (OEIS A119241/A119242 convention)",
        "h_live": "number of powerful m with n^2 <= m < (n+1)^2; h_live = g_open + 1 (n^2 is the only endpoint square in the half-open interval)"
    },
    "full_1e10": {
        "range_n": [1, 10_000_000_000],
        "n_count": full["n_count"],
        "events": full["events"],
        "exceptions_exact_fallback": full["exceptions"],
        "max_g_open": max(r["g"] for r in full["hist"]),
        "max_h_live": max(r["live_h"] for r in full["hist"]),
        "hist": full["hist"],
        "records_ge10_count": len(full["records"]),
        "fnv1a64": full.get("fnv1a64"),
        "sha256": full.get("sha256"),
        "elapsed_seconds": full.get("elapsed_seconds"),
        "max_rss_kb": full.get("max_rss_kb")
    },
    "extension_1e12_plus_1e10": {
        "range_n": [1_000_000_000_000, 1_009_999_999_999],
        "half_open": "[1000000000000, 1010000000000)",
        "n_count": ext["n_count"],
        "events": ext["events"],
        "exceptions_exact_fallback": ext["exceptions"],
        "max_g_open": max(r["g"] for r in ext["hist"]),
        "max_h_live": max(r["live_h"] for r in ext["hist"]),
        "hist": ext["hist"],
        "records_ge10_count": len(ext["records"]),
        "records_ge10": ext["records"],
        "elapsed_seconds": ext.get("elapsed_seconds"),
        "max_rss_kb": ext.get("max_rss_kb")
    },
    "single_n_exact_scans": {
        str(n): {"g_open": g, "h_live": g + 1} for n, g in sorted(single_records.items())
    }
}
with open(os.path.join(ROOT, "results", "summary.json"), "w") as f:
    json.dump(summary, f, indent=2)
    f.write("\n")
print("wrote results tsv + summary.json")
print("full max_g", summary["full_1e10"]["max_g_open"], "ext max_g", summary["extension_1e12_plus_1e10"]["max_g_open"])
