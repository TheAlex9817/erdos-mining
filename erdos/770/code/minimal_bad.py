#!/usr/bin/env python3
"""Compute the minimal bad divisors d <= B, i.e. d not divisible by a smaller
bad d and with gcd(2^d-1, 3^d-1) > 1.  Uses exact Python big-integer GCD."""
import math
import sys

B = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
out = sys.argv[2] if len(sys.argv) > 2 else "minimal_bad_divisors_B.txt"
minimal = []
for n in range(1, B + 1):
    if any(n % d == 0 for d in minimal):
        continue
    if math.gcd(2**n - 1, 3**n - 1) > 1:
        minimal.append(n)
with open(out, "w") as f:
    for d in minimal:
        f.write("%d\n" % d)
print("B=%d minimal=%d" % (B, len(minimal)), file=sys.stderr)
