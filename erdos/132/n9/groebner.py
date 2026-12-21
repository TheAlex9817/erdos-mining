#!/usr/bin/env python3
"""Exact lex Groebner bases over Q for Erdos #132 (any number of variables).

Monomials are exponent tuples (i, j, ...) compared lexicographically with the
FIRST variable largest.  Small ideals only (few generators, low degree), pure
Python with Fractions.
"""
from fractions import Fraction
from math import gcd, lcm


def mono_key(m):
    return m                       # lex, first variable largest


def lm(p):
    return max(p, key=mono_key)


def divides(a, b):
    return all(x <= y for x, y in zip(a, b))


def gcd_mono(a, b):
    return tuple(min(x, y) for x, y in zip(a, b))


def lcm_mono(a, b):
    return tuple(max(x, y) for x, y in zip(a, b))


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
            if divides(mg, m):
                cg = g[mg]
                shift = tuple(a - b for a, b in zip(m, mg))
                factor = c / cg
                for mm, co in g.items():
                    k = tuple(a + b for a, b in zip(mm, shift))
                    val = p.get(k, 0) - factor * co
                    if val:
                        p[k] = val
                    else:
                        p.pop(k, None)
                reduced = True
                break
        if not reduced:
            return p
    return {}


def spoly(f, g):
    mf, mg = lm(f), lm(g)
    l = lcm_mono(mf, mg)
    af = tuple(a - b for a, b in zip(l, mf))
    ag = tuple(a - b for a, b in zip(l, mg))
    cf, cg = f[mf], g[mg]
    p = {}
    for m, c in f.items():
        k = tuple(a + b for a, b in zip(m, af))
        p[k] = p.get(k, 0) + c / cf
    for m, c in g.items():
        k = tuple(a + b for a, b in zip(m, ag))
        p[k] = p.get(k, 0) - c / cg
    return {k: v for k, v in p.items() if v}


def buchberger(gens, max_steps=200000):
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
        mi, mj = lm(G[i]), lm(G[j])
        if gcd_mono(mi, mj) == tuple(0 for _ in mi):
            continue                     # product criterion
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


def variety_empty(G):
    """True iff 1 is in the ideal, i.e. some basis element is a constant."""
    for g in G:
        if len(g) == 1 and (0,) * len(next(iter(g))) in g:
            return True
    return False


def elimination(G, keep):
    """Generators of I cap Q[variables in `keep`] from a lex basis.

    keep: set of variable indices that survive (the others are eliminated).
    Only correct when the eliminated variables are LARGER in the lex order.
    """
    out = []
    for g in G:
        if all(all(e == 0 for t, e in enumerate(m) if t not in keep) for m in g):
            out.append(g)
    return out
