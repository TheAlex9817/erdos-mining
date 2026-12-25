#!/usr/bin/env python3
"""Generate all k=2 and k=3 violations in [1,N]; used together with the C
enumerator for k=4..8 to build the initial CEGAR clause pool.
Usage: python3 gen_k23_clauses.py N out.json
"""
import sys, json
from fractions import Fraction

def edges_k2(N):
    E = set()
    for a in range(1, N + 1):
        a2 = a * a
        for d in range(1, a2 + 1):
            if a2 % d:
                continue
            b = a + d
            c = a + a2 // d
            if b < c <= N:
                E.add((a, b, c))
    return E

def edges_k3(N):
    E = set()
    for a in range(1, N // 3 + 1):
        for b in range(a + 1, N + 1):
            r1 = Fraction(1, a) - Fraction(1, b)
            if r1 <= 0:
                continue
            for c in range(b + 1, N + 1):
                r2 = r1 - Fraction(1, c)
                if r2 > 0 and r2.numerator == 1 and c < r2.denominator <= N:
                    E.add((a, b, c, r2.denominator))
    return E

if __name__ == '__main__':
    N = int(sys.argv[1])
    out = sys.argv[2]
    E = sorted(edges_k2(N) | edges_k3(N), key=lambda e: (max(e), len(e), e))
    json.dump(E, open(out, 'w'))
    print(f'N={N} k=2 clauses={len(edges_k2(N))} k=3 clauses={len(edges_k3(N))} total={len(E)}')
