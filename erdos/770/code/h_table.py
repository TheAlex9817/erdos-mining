#!/usr/bin/env python3
"""Compute h(n) for small n: minimal l >= 3 such that some 2 <= k < l has
gcd(k^n - 1, l^n - 1) = 1 (Erdos problems #770 / #820).
Exact CPython big-integer pairwise GCDs; no heuristic."""
import math
import sys

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
out = sys.argv[2] if len(sys.argv) > 2 else "h_small.txt"
vals = []
for n in range(1, N + 1):
    pn = [0, 0]
    l = 3
    while True:
        while len(pn) <= l:
            pn.append((len(pn)) ** n - 1)
        if any(math.gcd(pn[k], pn[l]) == 1 for k in range(2, l)):
            break
        l += 1
    vals.append(l)
with open(out, "w") as f:
    for n, h in enumerate(vals, 1):
        f.write("%d %d\n" % (n, h))
print("h(1..10) =", vals[:10])
print("reference  = [3, 3, 3, 6, 3, 18, 3, 6, 3, 12]")
assert vals[:10] == [3, 3, 3, 6, 3, 18, 3, 6, 3, 12]
print("computed h(n) for n=1..%d; h(n)=3 count = %d" % (N, sum(1 for v in vals if v == 3)))
