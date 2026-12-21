#!/usr/bin/env python3
"""Nullstellensatz certificates for the 870 cases of Erdos #132 n=8 {1,9,9,9}.

For each case we compute exact cofactors c_i with  1 = sum_i c_i f_i,
where f_i are the fifteen product polynomials of the case (see groeb_check).
verify_cert.py checks this identity with plain exact polynomial arithmetic,
using neither Groebner bases nor interval arithmetic.
"""
import json, sys, time
from fractions import Fraction
from poly import padd, psub, pmul, pscale, okey_grevlex, divides
from bb132 import enumerate_cases, items_of
from groeb_check import case_system

def groebner_cof(F, okey=okey_grevlex, max_pairs=300000):
    m = len(F)
    def cadd(a, b): return tuple(padd(x, y) for x, y in zip(a, b))
    def csub(a, b): return tuple(psub(x, y) for x, y in zip(a, b))
    def cmulm(a, mono, c): return tuple(pmul({mono: c}, x) for x in a)
    G = []
    for t, f in enumerate(F):
        cof = tuple({(): Fraction(1)} if k == t else {} for k in range(m))
        G.append((f, cof))
    def nf(f, cof):
        while f:
            lt = max(f, key=okey)
            for g, cg in G:
                lg = max(g, key=okey)
                if divides(lg, lt):
                    mono = tuple(a-b for a, b in zip(lt, lg))
                    c = f[lt] / g[lg]
                    f = psub(f, pmul({mono: c}, g))
                    cof = csub(cof, cmulm(cg, mono, c))
                    break
            else:
                break
        return f, cof
    pairs = [(i, j) for i in range(len(G)) for j in range(i)]
    cnt = 0
    while pairs:
        i, j = pairs.pop()
        cnt += 1
        if cnt > max_pairs: raise RuntimeError("pair cap")
        (f, cf), (g, cg) = G[i], G[j]
        lf = max(f, key=okey); lg = max(g, key=okey)
        L = tuple(max(a, b) for a, b in zip(lf, lg))
        ef = tuple(a-b for a, b in zip(L, lf)); eg = tuple(a-b for a, b in zip(L, lg))
        cf1 = cmulm(cf, ef, Fraction(1)/f[lf])
        cg1 = cmulm(cg, eg, Fraction(1)/g[lg])
        sp = psub(pmul({ef: Fraction(1)/f[lf]}, f), pmul({eg: Fraction(1)/g[lg]}, g))
        scof = csub(cf1, cg1)
        sp, scof = nf(sp, scof)
        if sp:
            k = len(G)
            for t in range(k): pairs.append((k, t))
            G.append((sp, scof))
    return G

def unit_certificate(G):
    for g, cg in G:
        if len(g) == 1 and () in g:
            c = g[()]
            return tuple(pscale(x, 1/c) for x in cg)
    return None

def encode_poly(p):
    return [[list(e), c.numerator, c.denominator] for e, c in p.items()]

def decode_poly(d):
    return {tuple(e): Fraction(n, m) for e, n, m in d}

def main():
    lo = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else 870
    out = sys.argv[3] if len(sys.argv) > 3 else "certificate.json"
    cases = enumerate_cases()
    cert = {}
    t0 = time.time()
    for ci in range(lo, hi):
        F = case_system(cases[ci])
        G = groebner_cof(F)
        cof = unit_certificate(G)
        if cof is None:
            print("case", ci, "NOT UNIT", flush=True)
            continue
        cert[str(ci)] = {"items": [list(it) for it in items_of(cases[ci])],
                         "cofactors": [encode_poly(c) for c in cof]}
        if ci % 50 == 49: print("case", ci, flush=True)
    with open(out, "w") as fh:
        json.dump(cert, fh)
    print("wrote", out, "entries", len(cert), "elapsed", round(time.time()-t0, 1))

if __name__ == "__main__":
    main()
