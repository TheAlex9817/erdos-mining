#!/usr/bin/env python3
"""Independent verifier for certificate.json (Erdos #132, n=8, {1,9,9,9}).

This file deliberately shares no code with the search programs: it rebuilds
the fifteen polynomials of every case from the stored items and checks, with
its own exact rational polynomial arithmetic, that

    1 = sum_i  cofactor_i * f_i        in  Q[u,v,w].

No Groebner basis, no interval arithmetic, no floating point is involved.
It also checks the structural sanity of every stored case.
"""
import json, sys
from fractions import Fraction

def p_add(a, b):
    r = dict(a)
    for e, c in b.items():
        v = r.get(e, 0) + c
        if v: r[e] = v
        elif e in r: del r[e]
    return r

def p_mul(a, b):
    r = {}
    for e1, c1 in a.items():
        for e2, c2 in b.items():
            e = (e1[0]+e2[0], e1[1]+e2[1], e1[2]+e2[2])
            r[e] = r.get(e, 0) + c1*c2
    return {e: c for e, c in r.items() if c}

def p_scale(a, s):
    return {e: c*s for e, c in a.items() if c*s}

def p_pow(a, k):
    r = {(0, 0, 0): Fraction(1)}
    for _ in range(k): r = p_mul(r, a)
    return r

def p_sub(a, b):
    return p_add(a, p_scale(b, Fraction(-1)))

def var(k):
    e = [0, 0, 0]; e[k] = 1
    return {tuple(e): Fraction(1)}

def decode_poly(d):
    out = {}
    for e, n, m in d:
        e = tuple(list(e) + [0] * (3 - len(e)))
        out[e] = Fraction(n, m)
    return out

def build_polys(items):
    """Return the fifteen f_i for a case (list of six (i,j,s), 0-based)."""
    U = [var(0), var(1), var(2)]
    one = {(0, 0, 0): Fraction(1)}
    xs, h2s = [], []
    for (i, j, s) in items:
        x = p_scale(p_add(p_sub(U[i], U[j]), one), Fraction(1, 2))
        xs.append(x)
        h2s.append(p_sub(U[i], p_mul(x, x)))
    polys = []
    for a in range(6):
        for b in range(a+1, 6):
            dx = p_sub(xs[a], xs[b])
            L = p_add(p_mul(dx, dx), p_add(h2s[a], h2s[b]))
            hh4 = p_scale(p_mul(h2s[a], h2s[b]), Fraction(4))
            prod = one
            for t in range(3):
                fac = p_sub(p_mul(p_sub(L, U[t]), p_sub(L, U[t])), hh4)
                prod = p_mul(prod, fac)
            polys.append(prod)
    return polys

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "certificate.json"
    cert = json.load(open(path))
    if len(cert) != 870:
        print("FAIL: expected 870 case certificates, got", len(cert)); return 1
    for key, entry in sorted(cert.items(), key=lambda kv: int(kv[0])):
        items = [tuple(x) for x in entry["items"]]
        # structural checks
        if len(items) != 6:
            print("FAIL case", key, "not six points"); return 1
        if any(i not in range(3) or j not in range(3) or s not in (1, -1) for i, j, s in items):
            print("FAIL case", key, "bad item"); return 1
        cnt = {}
        for (i, j, s) in items: cnt[(i, j)] = cnt.get((i, j), 0) + 1
        if any(c > 2 for c in cnt.values()):
            print("FAIL case", key, "label used more than twice"); return 1
        polys = build_polys(items)
        total = {}
        for cof_d, f in zip(entry["cofactors"], polys):
            total = p_add(total, p_mul(decode_poly(cof_d), f))
        if total != {(0, 0, 0): Fraction(1)}:
            print("FAIL case", key, "identity is not 1:", total); return 1
    print("OK: all", len(cert), "cases verify 1 = sum cofactor_i * f_i exactly")
    return 0

if __name__ == "__main__":
    sys.exit(main())
