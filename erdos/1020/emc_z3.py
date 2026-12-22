#!/usr/bin/env python3
"""ILP/SAT attempt for ex(n, M_{r,k}) with z3 (solver-certified, not a
checkable proof).

  emc_z3.py n r k timeout_ms [shifted]
      shifted=1 adds the symmetry-breaking constraints of the shifting lemma
      (if x_e then x_f for every f <= e coordinate-wise), valid because some
      extremal family is shifted.

  lower bound: explicit family (if SAT) -> verifiable certificate written to
               z3_family_n_r_k.txt
  upper bound: UNSAT of  sum x >= value+1  -> trust in z3 only (CONDICIONAL)

  NOTE: the matching constraints are ALL k-tuples of pairwise disjoint
  r-subsets (75075 for n=13,r=4,k=3).
"""
import sys, itertools
from z3 import *

def matchings(n, r, k):
    edges = list(itertools.combinations(range(n), r))
    idx = {e: i for i, e in enumerate(edges)}
    def rec(verts, kk):
        if kk == 0:
            yield []
            return
        vs = sorted(verts)
        if len(vs) < r * kk:
            return
        first = vs[0]
        for m in rec(vs[1:], kk):          # first unused
            yield m
        for e in itertools.combinations(vs, r):  # first used in edge e
            if e[0] != first:
                break
            rest = [v for v in vs if v not in e]
            for m in rec(rest, kk - 1):
                yield [e] + m
    for m in rec(list(range(n)), k):
        yield [idx[e] for e in m]

def main():
    n, r, k, tmo = map(int, sys.argv[1:5])
    shifted = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    edges = list(itertools.combinations(range(n), r))
    E = len(edges)
    x = [Bool(f"x{i}") for i in range(E)]
    s = Solver()
    s.set("timeout", tmo)
    cnt = 0
    for m in matchings(n, r, k):
        s.add(AtMost(*( [x[i] for i in m] + [k - 1] )))
        cnt += 1
    if shifted:
        for a in range(E):
            for b in range(a):
                if all(edges[b][i] <= edges[a][i] for i in range(r)):
                    s.add(Implies(x[a], x[b]))
    from math import comb
    A = comb(r * k - 1, r)
    B = comb(n, r) - comb(n - k + 1, r)
    lo = max(A, B)
    hi = (k - 1) * comb(n - 1, r - 1)
    def card_ge(v):
        return PbGe([(x[i], 1) for i in range(E)], v)
    print(f"# n={n} r={r} k={k} edges={E} matchings={cnt} shifted={shifted} A={A} B={B} Frankl={hi}", flush=True)
    s.push(); s.add(card_ge(lo)); r1 = s.check(); print("check >= lo:", r1, flush=True)
    fam = None
    if r1 == sat:
        mm = s.model()
        fam = [i for i in range(E) if is_true(mm.eval(x[i]))]
        print("MODEL size", len(fam), flush=True)
    s.pop()
    if fam is not None:
        path = f"z3_family_{n}_{r}_{k}.txt"
        with open(path, "w") as f:
            f.write(f"{n} {r} {k}\nFAMILY {' '.join(map(str, fam))}\n")
        print("certificate written to", path, flush=True)
    s.push(); s.add(card_ge(lo + 1)); r2 = s.check(); print(f"check >= {lo+1}:", r2, flush=True); s.pop()
    if r2 == unsat:
        print(f"CERT-SOLVER ex = {lo}", flush=True)
    elif r2 == sat:
        mm = s.model()
        fam = [i for i in range(E) if is_true(mm.eval(x[i]))]
        print("COUNTEREXAMPLE size", len(fam), flush=True)
        with open(f"z3_counter_{n}_{r}_{k}.txt", "w") as f:
            f.write(f"{n} {r} {k}\nFAMILY {' '.join(map(str, fam))}\n")
    else:
        print("UNKNOWN", flush=True)

if __name__ == "__main__":
    main()
