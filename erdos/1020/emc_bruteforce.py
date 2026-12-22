#!/usr/bin/env python3
"""Independent brute force over ALL r-uniform families on n vertices (not just
shifted ones) for small n,r, using the exact DP

    nu(mask) = max( nu(mask without lowest edge e),
                    1 + nu(mask minus e and all edges meeting e) )

over subsets of the C(n,r) edge set.  Exact by construction; used as an
adversarial positive control for emc_exact.

Reports, for every k with n >= r*k-1:
  brute(s) = max |H| with nu(H) <= k-1   vs   max(C(rk-1,r), C(n,r)-C(n-k+1,r))
and also the cases outside the formula's domain to show the domain restriction
is necessary.

Usage: emc_bruteforce.py [Emax]
"""
import sys
from itertools import combinations
from math import comb

def brute(n, r):
    edges = [sum(1 << v for v in e) for e in combinations(range(n), r)]
    E = len(edges)
    disj = []
    for i in range(E):
        d = 0
        for j in range(E):
            if edges[i] & edges[j] == 0:
                d |= 1 << j
        disj.append(d)
    size = 1 << E
    pc = [0] * size
    for m in range(1, size):
        pc[m] = pc[m >> 1] + (m & 1)
    nu = [0] * size
    for m in range(1, size):
        low = m & -m
        i = low.bit_length() - 1
        rest = m ^ low
        nu[m] = max(nu[rest], 1 + nu[rest & disj[i]])
    best = [-1] * (n + 1)
    for m in range(size):
        best[nu[m]] = max(best[nu[m]], pc[m])
    for s in range(1, n + 1):
        best[s] = max(best[s], best[s - 1])
    return best

def main():
    Emax = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    for n in range(2, 8):
        for r in range(2, n + 1):
            E = comb(n, r)
            if E > Emax:
                print(f"n={n} r={r} E={E} SKIP (2^E too large)")
                continue
            best = brute(n, r)
            for k in range(1, n + 1):
                got = best[k - 1]
                A, B = comb(r * k - 1, r), comb(n, r) - comb(n - k + 1, r)
                tag = "OK" if got == max(A, B) else "MISMATCH"
                dom = "in-domain" if n >= r * k - 1 else "OUTSIDE n>=rk-1"
                print(f"n={n} r={r} k={k} brute={got} formula={max(A,B)} {tag} [{dom}]")

if __name__ == "__main__":
    main()
