#!/usr/bin/env python3
"""Merge elt628 aggregate summary files (one per geng residue class).

Usage: merge_summary.py logs/elt_n11_r*.summary > logs/elt_n11.summary
"""
import re
import sys
from collections import defaultdict

FIELDS = ["graphs", "nonperfect", "pairs", "witnessed", "failed"]

tot = defaultdict(lambda: [0] * len(FIELDS))
for path in sys.argv[1:]:
    with open(path) as f:
        for line in f:
            fld = dict(re.findall(r"(\w+)=\s*(\d+)", line))
            if "n" not in fld:
                continue
            key = (int(fld["n"]), int(fld["chi"]))
            for i, name in enumerate(FIELDS):
                tot[key][i] += int(fld[name])

for key in sorted(tot):
    v = tot[key]
    print("n=%2d chi=%2d " % key
          + " ".join("%s=%d" % (name, x) for name, x in zip(FIELDS, v)))
