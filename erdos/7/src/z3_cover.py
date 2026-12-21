#!/usr/bin/env python3
"""Exact z3 encodings for the odd covering problem (Erdos #7).

Two encodings of "do there exist residues a_m (mod m) covering all of Z":

1. ie  (inclusion-exclusion), compact, works for any lcm:
   the complement of the union has size
       |comp| = sum_{T subset S} (-1)^|T| * |intersection of classes in T|
              = sum_T (-1)^|T| * L/lcm(T) * [T is CRT-compatible]
   and the classes cover Z iff |comp| = 0.  One integer variable per
   modulus and one linear equation over the subset terms.

2. direct (one-hot SAT), only for small lcm: a Bool x_{m,a} per residue,
   exactly one per modulus, and one clause per residue mod L.
"""
from math import gcd
import json
import sys
import time

from z3 import (And, Bool, If, Int, Or, PbEq, Solver, Sum, sat, unsat)


def lcm(a, b):
    return a // gcd(a, b) * b


def lcm_list(ms):
    L = 1
    for m in ms:
        L = lcm(L, m)
    return L


def solve_ie(moduli, timeout_ms=60000, sym_break=False):
    moduli = sorted(moduli)
    k = len(moduli)
    L = lcm_list(moduli)
    a = {m: Int(f"a_{m}") for m in moduli}
    s = Solver()
    s.set(timeout=timeout_ms)
    for m in moduli:
        s.add(a[m] >= 0, a[m] < m)
    if sym_break:
        s.add(a[moduli[0]] == 0)
    terms = []
    for mask in range(1, 1 << k):
        T = [moduli[i] for i in range(k) if (mask >> i) & 1]
        w = L // lcm_list(T)
        if len(T) % 2 == 0:
            w = -w
        pairs = [(T[i], T[j]) for i in range(len(T)) for j in range(i + 1, len(T))]
        if pairs:
            compat = And([a[m] % gcd(m, m2) == a[m2] % gcd(m, m2)
                          for m, m2 in pairs])
            terms.append(If(compat, w, 0))
        else:
            terms.append(w)
    s.add(Sum(terms) == L)
    t0 = time.time()
    res = s.check()
    out = {"mode": "ie", "moduli": moduli, "L": L,
           "result": str(res), "seconds": round(time.time() - t0, 2)}
    if res == sat:
        mod = s.model()
        out["witness"] = {str(m): mod.eval(a[m]).as_long() for m in moduli}
    return out


def min_uncovered(moduli, timeout_ms=60000, sym_break=False):
    """Minimal number of uncovered residues mod L over all residue choices.

    uncovered = L - sum_{T != empty} (-1)^|T|+1 (L/lcm(T)) [T compatible].
    Binary search on the bound; any z3 "unknown" is reported and makes the
    answer conservative (an upper bound on the true minimum).
    """
    moduli = sorted(moduli)
    k = len(moduli)
    L = lcm_list(moduli)
    a = {m: Int(f"a_{m}") for m in moduli}
    s = Solver()
    s.set(timeout=timeout_ms)
    for m in moduli:
        s.add(a[m] >= 0, a[m] < m)
    if sym_break:
        s.add(a[moduli[0]] == 0)
    terms = []
    for mask in range(1, 1 << k):
        T = [moduli[i] for i in range(k) if (mask >> i) & 1]
        w = L // lcm_list(T)
        if len(T) % 2 == 0:
            w = -w
        pairs = [(T[i], T[j]) for i in range(len(T)) for j in range(i + 1, len(T))]
        if pairs:
            compat = And([a[m] % gcd(m, m2) == a[m2] % gcd(m, m2)
                          for m, m2 in pairs])
            terms.append(If(compat, w, 0))
        else:
            terms.append(w)
    total = Sum(terms)
    lo, hi = 0, L
    unknowns = 0
    t0 = time.time()
    while lo < hi:
        mid = (lo + hi) // 2
        s.push()
        s.add(total >= L - mid)
        r = s.check()
        s.pop()
        if r == sat:
            hi = mid
        else:
            if r != unsat:
                unknowns += 1
            lo = mid + 1
    return {"mode": "min", "moduli": moduli, "L": L, "min_uncovered": lo,
            "unknown_checks": unknowns,
            "seconds": round(time.time() - t0, 2)}


def solve_direct(moduli, timeout_ms=60000):
    moduli = sorted(moduli)
    L = lcm_list(moduli)
    if L > 200000:
        return {"mode": "direct", "moduli": moduli, "L": L,
                "result": "skipped", "reason": "lcm too large"}
    s = Solver()
    s.set(timeout=timeout_ms)
    x = {(m, a): Bool(f"x_{m}_{a}") for m in moduli for a in range(m)}
    for m in moduli:
        s.add(PbEq([(x[(m, a)], 1) for a in range(m)], 1))
    for r in range(L):
        s.add(Or([x[(m, r % m)] for m in moduli]))
    t0 = time.time()
    res = s.check()
    out = {"mode": "direct", "moduli": moduli, "L": L,
           "result": str(res), "seconds": round(time.time() - t0, 2)}
    if res == sat:
        mod = s.model()
        out["witness"] = {str(m): next(a for a in range(m) if mod.eval(x[(m, a)])) for m in moduli}
    return out


def main(argv):
    args = {}
    rest = argv[1:]
    for i in range(0, len(rest) - 1, 2):
        args[rest[i].lstrip("-")] = rest[i + 1]
    moduli = [int(v) for v in args["moduli"].split(",")]
    mode = args.get("mode", "ie")
    timeout_ms = int(args.get("timeout_ms", 60000))
    if mode == "ie":
        out = solve_ie(moduli, timeout_ms, bool(int(args.get("sym_break", 0))))
    elif mode == "min":
        out = min_uncovered(moduli, timeout_ms, bool(int(args.get("sym_break", 0))))
    else:
        out = solve_direct(moduli, timeout_ms)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
