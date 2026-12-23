#!/usr/bin/env python3
"""Aggregate the per-chunk 13-point sweep tallies.

Each chunk file has lines "m instances accepted noncol checksum" (the checksum
is only meaningful within one chunk, so it is collected per chunk).
"""
import glob
import sys
from collections import defaultdict

inst = defaultdict(int)
acc = defaultdict(int)
noncol = defaultdict(int)
sums = defaultdict(list)
chunks = 0
for f in sorted(glob.glob("sweep13_*.txt")):
    chunks += 1
    for ln in open(f):
        if ln.startswith("#"):
            continue
        parts = ln.split()
        m, i, a, nc, sm = (int(parts[0]), int(parts[1]), int(parts[2]), int(parts[3]),
                           int(parts[4]))
        inst[m] += i
        acc[m] += a
        noncol[m] += nc
        sums[m].append(sm)
print(f"chunks={chunks}")
print("m instances accepted noncol")
for m in sorted(inst):
    print(m, inst[m], acc[m], noncol[m])
print("TOTAL children", sum(inst.values()), "accepted", sum(acc.values()),
      "noncolourable", sum(noncol.values()))
