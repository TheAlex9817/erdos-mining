#!/usr/bin/env python3
"""Fully independent recomputation of the census on 1..N with CPython big ints.

Uses only Python's math.gcd and integer exponentiation (no GMP, no C code).
Divisibility pruning uses the exact minimal bad divisor table (same exact
logical criterion as census.c), and every surviving n gets a full exact gcd.
"""
import math
import sys

N = int(sys.argv[1])
divfile = sys.argv[2]
statusfile = sys.argv[3]
divs = [int(l) for l in open(divfile)]
status = open(statusfile, "rb").read()
assert len(status) == N
exact = 0
mism = 0
for n in range(1, N + 1):
    if any(n % d == 0 for d in divs):
        assert status[n - 1] != 1, "pruned n marked good: %d" % n
        continue
    exact += 1
    g = math.gcd(2**n - 1, 3**n - 1)
    exp = 1 if g == 1 else 0
    if status[n - 1] != exp:
        mism += 1
        print("MISMATCH n=%d g_bits=%d status=%d" % (n, g.bit_length(), status[n - 1]))
        if mism > 10: sys.exit(1)
print("N=%d exact_gcds=%d mismatches=%d" % (N, exact, mism))
assert mism == 0
