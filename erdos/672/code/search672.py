#!/usr/bin/env python3
"""search672.py -- unpruned exact reference search for Erdos problem #672.

Independent of search672.c in algorithm and data structures:
  * no Q-pruning: every primitive AP in the box is fully factored;
  * factorization by trial division over a prime list (no SPF array);
  * exponents accumulated in a Python dict, gcd over all of them.

For each k in [KMIN, KMAX], n in [1, N], d in [1, D] with gcd(n,d) = 1:
    P = n (n+d) ... (n+(k-1)d)
    P is a perfect power  <=>  gcd of all prime exponents of P is >= 2.

Usage:
    python3 search672.py box N D KMIN KMAX
Prints hit lines "H k=<k> n=<n> d=<d> g=<g>" sorted by (k, d, n).
This is O(N*D*K*K) with Python-level factoring; use only for small boxes.
"""

import sys
from math import gcd, isqrt


def primes_upto(limit):
    sieve = bytearray([1]) * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for p in range(2, isqrt(limit) + 1):
        if sieve[p]:
            sieve[p * p :: p] = bytearray(len(sieve[p * p :: p]))
    return [i for i, v in enumerate(sieve) if v]


def factor(t, primes):
    """Exact trial-division factorization: {prime: exponent}."""
    out = {}
    for p in primes:
        if p * p > t:
            break
        while t % p == 0:
            out[p] = out.get(p, 0) + 1
            t //= p
    if t > 1:
        out[t] = out.get(t, 0) + 1
    return out


def run_box(N, D, KMIN, KMAX):
    maxT = N + (KMAX - 1) * D
    primes = primes_upto(isqrt(maxT) + 1)
    hits = []
    for d in range(1, D + 1):
        for n in range(1, N + 1):
            if gcd(n, d) != 1:
                continue
            exps = {}
            for k in range(1, KMAX + 1):
                t = n + (k - 1) * d
                for p, e in factor(t, primes).items():
                    exps[p] = exps.get(p, 0) + e
                if k >= KMIN:
                    g = 0
                    for e in exps.values():
                        g = gcd(g, e)
                    if g >= 2:
                        hits.append((k, d, n, g))
    hits.sort()
    for k, d, n, g in hits:
        print(f"H k={k} n={n} d={d} g={g}")
    return hits


def main(argv):
    if len(argv) == 6 and argv[1] == "box":
        run_box(int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5]))
        return 0
    print(__doc__, file=sys.stderr)
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv))
