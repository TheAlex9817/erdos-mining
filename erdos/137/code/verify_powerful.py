#!/usr/bin/env python3
"""Independent check for Erdos #137: powerful products of consecutive integers.

Completely separate algorithm from powerful_search.cpp: each factor is fully
factored by trial division, exponents are accumulated over the k factors, and
P is powerful iff every accumulated exponent is >= 2.

Usage: verify_powerful.py [N] [KMAX]
  scans n = 1..N and k = 2..KMAX, prints hits and the planted-control result.
"""
import sys


def factor(x):
    f = {}
    d = 2
    while d * d <= x:
        while x % d == 0:
            f[d] = f.get(d, 0) + 1
            x //= d
        d += 1 if d == 2 else 2
    if x > 1:
        f[x] = f.get(x, 0) + 1
    return f


def powerful_product(n, k, broken3=False):
    tot = {}
    for i in range(k):
        for p, e in factor(n + i).items():
            tot[p] = tot.get(p, 0) + e
    for p, e in tot.items():
        if e < 2:
            if broken3 and p == 3 and e == 1:
                continue  # deliberately broken: accepts a single 3
            return False
    return True


def main():
    if len(sys.argv) > 3 and sys.argv[1] == "--ns":
        kmax = int(sys.argv[3])
        for tok in sys.argv[2].split(","):
            n = int(tok)
            for k in range(2, kmax + 1):
                ok = powerful_product(n, k)
                print(f"n={n} k={k} verdict={'POWERFUL' if ok else 'no'}")
        return
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
    KMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    hits = {k: [] for k in range(2, KMAX + 1)}
    for n in range(1, N + 1):
        for k in range(2, KMAX + 1):
            if powerful_product(n, k):
                hits[k].append(n)
    for k in range(2, KMAX + 1):
        print(f"k={k} hits={len(hits[k])} first={hits[k][:8]}")
    # planted control: the deliberately broken test (accepts a lone 3) must
    # produce hits for k = 3 while the correct test produces none
    broken = [n for n in range(1, 1000) if powerful_product(n, 3, broken3=True)]
    correct = [n for n in range(1, 1000) if powerful_product(n, 3)]
    print("broken-control k=3 first hits:", broken[:5], "correct:", correct[:5])
    assert broken and not correct, "planted control failed"


if __name__ == "__main__":
    main()
