#!/usr/bin/env python3
"""Case-count table of README.md: raw label subsets and gauge orbits."""
from math import comb
import lens

print("k  n  raw=C(2(k-1)^2,2k-2)  orbits")
for k in range(2, 9):
    nc = k-1; need = 2*k-2
    print(k, 2*k, comb(2*nc*nc, need), lens.burnside_orbits(k), flush=True)
