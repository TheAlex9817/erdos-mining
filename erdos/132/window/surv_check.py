#!/usr/bin/env python3
"""Re-run one survivor case from the C sweep with the Python engine and print
the surviving boxes, to see whether they are degenerate (overlapping classes)."""
import sys
import lens

idx = int(sys.argv[1])
lines = open("orbits_k5.txt").readlines()
parts = list(map(int, lines[idx].split()))
items = [tuple(parts[3 * t:3 * t + 3]) for t in range(8)]
nodes, surv = lens.bb_case(items, [11] * 4, cap=200000, eps_bits=40)
print("case", idx, "items", items)
print("nodes", nodes, "survivors", None if surv is None else len(surv))
for b in (surv or [])[:6]:
    print("  box", [(x[0] / lens.D, x[1] / lens.D) for x in b])
