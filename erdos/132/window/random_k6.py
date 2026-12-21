#!/usr/bin/env python3
"""Random raw k=6 (n=12) lens cases, to measure the exact search cost.
Uniform over label subsets, not over gauge orbits: a lower-bound-style sample."""
import random

k = 6; nc = k - 1
items = [(i, j, s) for i in range(nc) for j in range(nc) for s in (1, -1)]
rng = random.Random(132)
with open("cases_k6_random.txt", "w") as f:
    for _ in range(50):
        case = rng.sample(items, 2 * k - 2)
        f.write(" ".join(f"{i} {j} {s}" for (i, j, s) in case) + "\n")
print("wrote 50 random k=6 cases")
