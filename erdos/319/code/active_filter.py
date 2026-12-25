#!/usr/bin/env python3
"""Necessary p-adic active-denominator filter for Erdős #319.

A denominator outside active(N) cannot occur in any signed reciprocal sum
equal to zero. Logic follows the published p-adic congruence filter used in
jcorrochanoj/erdos-problems erdos-319/src/core.py.
"""
from math import lcm

def ppowers(N):
    out = []
    for p in range(2, N + 1):
        if all(p % d for d in range(2, int(p ** 0.5) + 1)):
            q = p
            while q <= N:
                out.append((p, q))
                q *= p
    return out

def congruence(p, q, U):
    G = [n for n in U if n % q == 0]
    if not G:
        return None
    Lq = lcm(*G)
    vL = 0
    while Lq % p ** (vL + 1) == 0:
        vL += 1
    vq = 0
    while q % p ** (vq + 1) == 0:
        vq += 1
    return G, [Lq // n for n in G], p ** (vL - vq + 1)

def active(N):
    U = list(range(1, N + 1))
    while True:
        bad = set()
        for p, q in ppowers(N):
            c = congruence(p, q, [n for n in U if n not in bad])
            if not c:
                continue
            G, C, M = c
            for i, n in enumerate(G):
                R = {0}
                for j, cj in enumerate(C):
                    if j != i:
                        R = {(r + s * cj) % M for r in R for s in (-1, 0, 1)}
                        if len(R) == M:
                            break
                if (-C[i]) % M not in R:
                    bad.add(n)
        if not bad:
            return U
        U = [n for n in U if n not in bad]

if __name__ == '__main__':
    import sys
    for N in map(int, sys.argv[1:]):
        print(N, len(active(N)), *active(N))
