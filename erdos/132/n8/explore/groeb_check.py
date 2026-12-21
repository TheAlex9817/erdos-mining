#!/usr/bin/env python3
"""Independent exact cross-check of selected cases via Groebner bases.

For a case the necessary system is: for every pair of the six points,
  prod_{t in {u,v,w}} [ (L - t)^2 - 4 h^2 h'^2 ] = 0,
where L = (x-x')^2 + h^2 + h'^2 and h^2 = u_i - x^2 (x = (u_i-u_j+1)/2).
(A factor vanishes iff the pair distance squared equals t or the reflected
distance does; hence the system is a superset of the true solution set.
An empty variety therefore certifies that the case has no solution.)
"""
import sys, time
from fractions import Fraction
from poly import (pvars, padd, psub, pmul, pscale, pconst, groebner,
                  okey_grevlex, ideal_is_unit)
from bb132 import enumerate_cases, items_of

def case_system(case):
    items = items_of(case)
    U = pvars(3)
    xs = []; h2s = []
    for (i, j, s) in items:
        x = pscale(padd(psub(U[i], U[j]), pconst(1)), Fraction(1, 2))
        xs.append(x)
        h2s.append(psub(U[i], pmul(x, x)))
    eqs = []
    for a in range(6):
        for b in range(a+1, 6):
            dx = psub(xs[a], xs[b])
            L = padd(pmul(dx, dx), padd(h2s[a], h2s[b]))
            hh4 = pscale(pmul(h2s[a], h2s[b]), Fraction(4))
            prod = pconst(1)
            for t in range(3):
                f = psub(pmul(psub(L, U[t]), psub(L, U[t])), hh4)
                prod = pmul(prod, f)
            eqs.append(prod)
    return eqs

if __name__ == "__main__":
    lo = int(sys.argv[1]); hi = int(sys.argv[2])
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
    cases = enumerate_cases()
    for ci in range(lo, hi):
        t0 = time.time()
        eqs = case_system(cases[ci])
        try:
            G = groebner(eqs, okey_grevlex, max_pairs=cap)
            res = "UNIT IDEAL (infeasible)" if ideal_is_unit(G) else f"basis {len(G)} non-unit"
        except RuntimeError as e:
            res = f"CAP ({e})"
        print(f"case {ci}: {res}  [{round(time.time()-t0,2)}s]", flush=True)
