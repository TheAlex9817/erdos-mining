#!/usr/bin/env python3
"""Exact lex Groebner bases over Q for the Erdos #132 n=7 verification.

Small bivariate ideals only (few generators, degree <= 6).  The elimination
ideal I cap Q[y] is read off the lex basis (x > y); a nonzero constant in
it certifies that the variety is empty.
"""
from fractions import Fraction
from math import gcd, lcm
import exact as X


def mono_key(m):
    return (m[0], m[1])          # lex with x > y


def lm(p):
    return max(p, key=mono_key)


def primitive(p):
    """Scale to primitive integer coefficients (keeps the polynomial)."""
    if not p:
        return p
    den = 1
    for c in p.values():
        den = lcm(den, c.denominator)
    num = {m: int(c * den) for m, c in p.items()}
    g = 0
    for c in num.values():
        g = gcd(g, abs(c))
    if g == 0:
        return {}
    return {m: Fraction(c // g) for m, c in num.items()}


def normal_form(p, G):
    p = dict(p)
    while p:
        m = lm(p)
        c = p[m]
        reduced = False
        for g in G:
            mg = lm(g)
            if mg[0] <= m[0] and mg[1] <= m[1]:
                cg = g[mg]
                shift = (m[0] - mg[0], m[1] - mg[1])
                factor = c / cg
                for (i, j), co in g.items():
                    k = (i + shift[0], j + shift[1])
                    v = p.get(k, 0) - factor * co
                    if v:
                        p[k] = v
                    else:
                        p.pop(k, None)
                reduced = True
                break
        if not reduced:
            return p
    return {}


def spoly(f, g):
    mf, mg = lm(f), lm(g)
    l = (max(mf[0], mg[0]), max(mf[1], mg[1]))
    af = (l[0] - mf[0], l[1] - mf[1])
    ag = (l[0] - mg[0], l[1] - mg[1])
    cf, cg = f[mf], g[mg]
    p = {}
    for m, c in f.items():
        k = (m[0] + af[0], m[1] + af[1])
        p[k] = p.get(k, 0) + c / cf
    for m, c in g.items():
        k = (m[0] + ag[0], m[1] + ag[1])
        p[k] = p.get(k, 0) - c / cg
    return X.btrim(p)


def buchberger(gens, max_steps=20000):
    G = []
    for g in gens:
        r = normal_form(g, G)
        if r:
            G.append(primitive(r))
    pairs = [(i, j) for i in range(len(G)) for j in range(i + 1, len(G))]
    steps = 0
    while pairs:
        i, j = pairs.pop(0)
        steps += 1
        if steps > max_steps:
            raise RuntimeError("Buchberger step limit")
        # product criterion
        mi, mj = lm(G[i]), lm(G[j])
        if mi[0] + mj[0] and mi[1] + mj[1]:
            l = (max(mi[0], mj[0]), max(mi[1], mj[1]))
            if l == (mi[0] + mj[0], mi[1] + mj[1]):
                continue
        s = spoly(G[i], G[j])
        r = normal_form(s, G)
        if r:
            r = primitive(r)
            G.append(r)
            n = len(G) - 1
            pairs.extend((a, n) for a in range(n))
    return G


def lex_basis(gens):
    return buchberger([g for g in gens if g])


def elimination_y(G):
    """Generators of I cap Q[y] from a lex basis (x > y)."""
    return [g for g in G if X.bdegx(g) == 0]


def variety_empty(G):
    """True iff 1 is in the ideal, i.e. some elimination generator is a
    nonzero constant."""
    for g in elimination_y(G):
        if X.bdegx(g) == 0 and X.bdegy(g) == 0 and g.get((0, 0), 0) != 0:
            return True
    # also check directly
    for g in G:
        if X.bdegx(g) == 0 and X.bdegy(g) == 0 and g.get((0, 0), 0) != 0:
            return True
    return False
