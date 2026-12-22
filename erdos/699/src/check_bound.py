#!/usr/bin/env python3
"""Checks behind the n <= j^2 bound used by search699.py.

PROVED (elementary, no computation): for 1 <= i <= j,
    C(j^2+1, i) > C(j, i)^2.
Proof: C(j^2+1,i)/C(j,i)^2 = i! * prod_{k=0}^{i-1} (j^2+1-k)/(j-k)^2
and (j^2+1-k) - (j-k)^2 = 1 + k(2j-1-k) > 0 for 0 <= k <= j-1.

CONDITIONAL derivation of n <= j^2:
  Let (n,i,j) be a counterexample (1 <= i < j <= n/2).
  V := part of C(n,i) supported on primes >= i.
  (a) V | C(j,i): from C(n,i)C(n-i,j-i) = C(n,j)C(j,i) and
      gcd(V, C(n,j)) = 1.
  (b) V > C(n,i)^(1/2)  [EEES78, LITERATURA, with finitely many
      explicit exceptions I could not consult].
  If n >= j^2+1 then, as i <= n/2,
  C(n,i) >= C(j^2+1,i) > C(j,i)^2 >= V^2 > C(n,i): contradiction.
  Hence n <= j^2.

This script checks exactly (big integers) the inequality
C(j^2+1,i) > C(j,i)^2 for all j <= J, 1 <= i <= j, and the identity
C(n,i)C(n-i,j-i) = C(n,j)C(j,i) on random triples.
"""
import random
import sys
from math import comb


def main(J=1000):
    for j in range(1, J + 1):
        c = 1  # C(j^2+1, 0)
        d = 1  # C(j, 0)
        for i in range(1, j + 1):
            c = c * (j * j + 2 - i) // i
            d = d * (j + 1 - i) // i
            if not c > d * d:
                print("FAIL at j =", j, "i =", i)
                return 1
    print("OK: C(j^2+1,i) > C(j,i)^2 for all j <=", J, "and 1 <= i <= j")
    rng = random.Random(699)
    for _ in range(200):
        n = rng.randint(4, 300)
        j = rng.randint(2, n // 2)
        i = rng.randint(1, j - 1)
        assert comb(n, i) * comb(n - i, j - i) == comb(n, j) * comb(j, i)
    print("OK: identity C(n,i)C(n-i,j-i) = C(n,j)C(j,i) on 200 random triples")
    return 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 1000))
