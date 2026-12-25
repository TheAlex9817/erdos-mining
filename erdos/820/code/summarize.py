#!/usr/bin/env python3
"""Summarize the final H(n)=3 list and excluded certificates."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
good = [int(x) for x in open(os.path.join(ROOT, "results", "hn3_list_1_200000.txt"))]
excl_path = os.path.join(ROOT, "results", "excluded_witnesses_1_200000.tsv")
counts_kind = {"small_prime": 0, "exact_gcd": 0}
with open(excl_path) as f:
    for line in f:
        if line.strip():
            counts_kind[line.split("\t")[1]] += 1

gaps = [(good[i + 1] - good[i], good[i], good[i + 1]) for i in range(len(good) - 1)]
max_gap = max(gaps)
milestones = [100, 1000, 10000, 50000, 100000, 150000, 200000]
by = {m: sum(1 for n in good if n <= m) for m in milestones}
summary = {
    "bound": 200000,
    "count_good": len(good),
    "count_excluded": sum(counts_kind.values()),
    "excluded_by_kind": counts_kind,
    "largest_good": good[-1],
    "smallest_good": good[0],
    "counts_at_milestones": by,
    "largest_gap": {"gap": max_gap[0], "from": max_gap[1], "to": max_gap[2]},
    "first_20": good[:20],
    "last_20": good[-20:],
}
with open(os.path.join(ROOT, "results", "counts.json"), "w") as f:
    json.dump(summary, f, indent=2)
    f.write("\n")
print(json.dumps(summary, indent=2))
