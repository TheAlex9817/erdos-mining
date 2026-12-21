#!/usr/bin/env python3
"""Find the minimal certificate degree over GF(p) (fast pre-check).

Same row space as lin_cert but reduced modulo a prime; reports for each case
the first degree d where the constant monomial becomes a pivot.
"""
import sys, time
from fractions import Fraction
from bb132 import enumerate_cases
from groeb_check import case_system
from lin_cert import monomials_upto

P = (1 << 61) - 1  # Mersenne prime

def to_mod(f):
    out = {}
    for e, c in f.items():
        c = c % P
        if c: out[e] = int(c)
    return out

def min_degree_mod(F, dmax=20):
    mons = monomials_upto(3, dmax)
    basis = {}
    deg0 = max(max(sum(e) for e in f) for f in F)
    Fm = [to_mod(f) for f in F]
    for d in range(deg0, dmax + 1):
        mons_d = [m for m in mons if sum(m) <= d]
        for f in Fm:
            df = max(sum(e) for e in f)
            for m in mons_d:
                if sum(m) + df > d: continue
                row = {}
                for e, c in f.items():
                    ee = tuple(a+b for a, b in zip(e, m))
                    row[ee] = (row.get(ee, 0) + c) % P
                row = {e: c for e, c in row.items() if c}
                while row:
                    lt = max(row)
                    if lt not in basis:
                        inv = pow(row[lt], P-2, P)
                        basis[lt] = {e: c*inv % P for e, c in row.items()}
                        break
                    bp = basis[lt]
                    c = row[lt]
                    row = {e: (row.get(e, 0) - c*bp.get(e, 0)) % P for e in set(row) | set(bp)}
                    row = {e: v for e, v in row.items() if v}
        if (0,0,0) in basis:
            return d
    return None

if __name__ == "__main__":
    lo = int(sys.argv[1]); hi = int(sys.argv[2])
    dmax = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    cases = enumerate_cases()
    for ci in range(lo, hi):
        F = case_system(cases[ci])
        t0 = time.time()
        d = min_degree_mod(F, dmax)
        print(f"case {ci}: min degree mod p = {d}  [{round(time.time()-t0,2)}s]", flush=True)
