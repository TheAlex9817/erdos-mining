#!/usr/bin/env python3
"""Build consolidated results and statistics from the exhaustive search logs."""
import glob
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINE = re.compile(
    r"^n=(\d+) a=(\d+) t=(\d+) divs=(\d+) cands=(\d+) divPass=(\d+) "
    r"dfsCalls=(\d+) nodes=(\d+) time=([0-9.e+-]+)s total=([0-9.e+-]+)s sol=\[(.*)\]$"
)

entries = {}
for path in sorted(glob.glob(os.path.join(ROOT, "logs", "exact_*.txt"))):
    with open(path) as f:
        for line in f:
            m = LINE.match(line.strip())
            if m:
                n = int(m.group(1))
                entries[n] = dict(
                    n=n, a=int(m.group(2)), t=int(m.group(3)),
                    divs=int(m.group(4)), cands=int(m.group(5)),
                    divPass=int(m.group(6)), dfsCalls=int(m.group(7)),
                    nodes=int(m.group(8)), time=float(m.group(9)),
                    sol=[int(x) for x in m.group(11).split(",")],
                )

ns = sorted(entries)
assert ns == list(range(2, 501)), (len(ns), ns[:3], ns[-3:])

with open(os.path.join(ROOT, "results", "a388302_bfile.txt"), "w") as f:
    f.write("# A388302 extended: exact f(n) for n=2..500 (Erdos #393)\n")
    for n in ns:
        f.write("%d %d\n" % (n, entries[n]["a"]))

with open(os.path.join(ROOT, "results", "certificates_80_500.txt"), "w") as f:
    f.write("# n a(n) t factorization (distinct integers, product = n!, max-min = a(n))\n")
    for n in range(80, 501):
        e = entries[n]
        f.write("%d %d %d %s\n" % (n, e["a"], e["t"], ",".join(map(str, e["sol"]))))

# record highs: a(n) > a(k) for all 2 <= k < n
records = []
best = -1
for n in ns:
    if entries[n]["a"] > best:
        best = entries[n]["a"]
        records.append((n, best))

new = {n: entries[n]["a"] for n in range(80, 501)}
summary = dict(
    sequence="A388302 / Erdos problem 393",
    range=[2, 500],
    n_terms=len(ns),
    known_oeis_terms=78,
    new_terms=len(new),
    max_a=max(e["a"] for e in entries.values()),
    max_a_at=[n for n in ns if entries[n]["a"] == max(e["a"] for e in entries.values())],
    record_highs=[{"n": n, "a": a} for n, a in records],
    new_values_list=[new[n] for n in sorted(new)],
    total_search_seconds=round(sum(e["time"] for e in entries.values()), 3),
    total_divisor_checks=sum(e["divs"] for e in entries.values()),
    total_dfs_calls=sum(e["dfsCalls"] for e in entries.values()),
    total_dfs_nodes=sum(e["nodes"] for e in entries.values()),
    independent_rechecks=[80, 100, 120, 150, 200],
)
with open(os.path.join(ROOT, "results", "summary.json"), "w") as f:
    json.dump(summary, f, indent=2)
    f.write("\n")

print("n_terms=%d new=%d search_sec=%.2f max_a=%d record_highs=%d"
      % (len(ns), len(new), summary["total_search_seconds"], summary["max_a"], len(records)))
print("record highs:", records)
print("a(80..100):", [new[n] for n in range(80, 101)])
print("a(491..500):", [new[n] for n in range(491, 501)])
