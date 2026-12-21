#!/usr/bin/env python3
"""Nullstellensatz certificates by exact linear algebra (Erdos #132 n=8).

For one case with generators f_0..f_14 (degree 12 in u,v,w) we look for the
least total degree d such that the constant polynomial 1 lies in the span of

    { m * f_i :  m monomial,  deg(m) + deg(f_i) <= d }.

If it does, the elimination that exhibits it also produces cofactors
c_i with 1 = sum_i c_i f_i, which verify_cert.py can check directly.
"""
import sys, time
from fractions import Fraction
from poly import (padd, psub, pmul, pscale, pdeg, okey_grevlex)
from bb132 import enumerate_cases
from groeb_check import case_system

def monomials_upto(nvars, maxdeg):
    out = []
    def rec(prefix, remaining, left):
        if left == 1:
            out.append(tuple(prefix + [remaining]))
            return
        for k in range(remaining + 1):
            rec(prefix + [k], remaining - k, left - 1)
    for deg in range(maxdeg + 1):
        rec([], deg, nvars)
    return out

def find_certificate(F, dmax=22, max_rows=None):
    nvars = 3
    mons = monomials_upto(nvars, dmax)
    basis = {}   # leading exponent -> (poly with leading coeff 1, cofactor list)
    order = lambda e: okey_grevlex(e)
    rows_done = 0
    for d in range(max(pdeg(f) for f in F), dmax + 1):
        mons_d = [m for m in mons if sum(m) <= d]
        for t, f in enumerate(F):
            df = pdeg(f)
            for m in mons_d:
                if sum(m) + df > d:
                    continue
                row = pmul({m: Fraction(1)}, f)
                cof = [{m: Fraction(1)} if k == t else {} for k in range(len(F))]
                rows_done += 1
                if max_rows and rows_done > max_rows:
                    return None, d
                # reduce
                while row:
                    lt = max(row, key=order)
                    if lt not in basis:
                        c = row[lt]
                        row = pscale(row, Fraction(1, c))
                        cof = [pscale(x, Fraction(1, c)) for x in cof]
                        basis[lt] = (row, cof)
                        break
                    bp, bc = basis[lt]
                    c = row[lt]
                    row = psub(row, pscale(bp, c))
                    cof = [psub(x, pscale(y, c)) for x, y in zip(cof, bc)]
        zero = (0,) * nvars
        if zero in basis:
            return basis[zero][1], d
    return None, dmax

if __name__ == "__main__":
    lo = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    dmax = int(sys.argv[3]) if len(sys.argv) > 3 else 18
    cases = enumerate_cases()
    for ci in range(lo, hi):
        F = case_system(cases[ci])
        t0 = time.time()
        cert, d = find_certificate(F, dmax)
        print(f"case {ci}: degree {d} cert {'FOUND' if cert else 'none'} [{round(time.time()-t0,2)}s]", flush=True)
