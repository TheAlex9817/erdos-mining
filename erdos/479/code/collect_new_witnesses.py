#!/usr/bin/env python3
"""Collect and validate new Erdős #479 witnesses found in logs.

Reads logs/semiprime*.log for lines:
  FOUND m=<m> p=<p> q=<q> n=<n>
and logs/scan_odd_*.out for lines:
  <k> <n>
Intersects with results/frontier_unsolved_k_8e10.txt, requires n > 8e10,
n > |k|, and rechecks pow(2,n,n) == n-|k|.  Writes one smallest witness per
new k to results/new_witnesses.tsv (and any pure C-scan hits to
results/direct_scan_hits.tsv).
"""
import csv, glob, os, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
LOGS = ROOT / "logs"

unsolved = set()
for line in open(RES / "frontier_unsolved_k_8e10.txt"):
    line = line.strip()
    if line and not line.startswith("#"):
        unsolved.add(int(line))


def add(best, k, n, p, q, method):
    m = -k
    if k not in unsolved or n <= 8 * 10**10 or n <= m:
        return False
    if pow(2, n, n) != n - m:
        return False
    if k not in best or n < best[k]["n"]:
        best[k] = {"k": k, "n": n, "p": p, "q": q, "method": method}
    return True


best = {}
all_pairs = set()
for path in sorted(glob.glob(str(LOGS / "semiprime*.log"))):
    for line in open(path):
        m = re.match(r"FOUND m=(\d+) p=(\d+) q=(\d+) n=(\d+)", line)
        if m:
            mm, p, q, n = map(int, m.groups())
            k = -mm
            if add(best, k, n, p, q, "semiprime_search"):
                all_pairs.add((k, n))

direct = {}
for path in sorted(glob.glob(str(LOGS / "scan_odd_*.out"))):
    for line in open(path):
        a = line.split()
        if len(a) == 2:
            try:
                k, n = int(a[0]), int(a[1])
            except ValueError:
                continue
            if add(best, k, n, "", "", "exhaustive_odd_scan"):
                direct[k] = {"k": k, "n": n, "p": "", "q": "",
                             "method": "exhaustive_odd_scan"}
                all_pairs.add((k, n))

# Merge direct hits that also became best (or keep all verified direct hits)
for d in direct.values():
    if d["k"] in best and best[d["k"]]["n"] > d["n"]:
        best[d["k"]] = d

with open(RES / "new_witnesses.tsv", "w", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(["k", "n", "p", "q", "method"])
    for k in sorted(best, key=lambda x: (abs(x), x)):
        r = best[k]
        w.writerow([r["k"], r["n"], r["p"], r["q"], r["method"]])

with open(RES / "direct_scan_hits.tsv", "w", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(["k", "n", "p", "q", "method"])
    for k in sorted(direct, key=lambda x: (abs(x), x)):
        r = direct[k]
        w.writerow([r["k"], r["n"], "", "", "exhaustive_odd_scan"])

print(f"collected new_witnesses={len(best)} direct_scan_hits={len(direct)} "
      f"all_verified_logged_pairs={len(all_pairs)}")
