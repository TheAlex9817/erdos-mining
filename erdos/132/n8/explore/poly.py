#!/usr/bin/env python3
"""Exact polynomial toolkit over Q, pure Python.

- multivariate polynomials: dict {exponent tuple: Fraction}
- monomial orders lex / grlex / grevlex
- Buchberger Groebner bases
- univariate squarefree part, Sturm sequences, real root isolation
- Sylvester resultant (univariate) and polynomial-entry Bareiss determinant
"""
from fractions import Fraction
import sys

# ---------------------------------------------------------------- algebra
def _pad(e, n):
    return e + (0,) * (n - len(e)) if len(e) < n else e

def _norm(p):
    n = max((len(e) for e in p), default=0)
    out = {}
    for e, c in p.items():
        e = _pad(e, n)
        out[e] = out.get(e, 0) + c
    return {e: c for e, c in out.items() if c}

def padd(a, b):
    n = max(max((len(e) for e in a), default=0), max((len(e) for e in b), default=0))
    out = {}
    for p in (a, b):
        for e, c in p.items():
            e = _pad(e, n)
            out[e] = out.get(e, 0) + c
    return {e: c for e, c in out.items() if c}

def pneg(a): return {e: -c for e, c in a.items()}
def psub(a, b): return padd(a, pneg(b))

def pscale(a, c):
    if c == 0: return {}
    return {e: cc * c for e, cc in a.items()}

def pmul(a, b):
    n = max(max((len(e) for e in a), default=0), max((len(e) for e in b), default=0))
    out = {}
    for ea, ca in a.items():
        ea = _pad(ea, n)
        for eb, cb in b.items():
            eb2 = _pad(eb, n)
            e = tuple(x + y for x, y in zip(ea, eb2))
            out[e] = out.get(e, 0) + ca * cb
    return {e: c for e, c in out.items() if c}

def ppow(a, k):
    r = {(): Fraction(1)}
    for _ in range(k): r = pmul(r, a)
    return r

def pconst(c): return {(): Fraction(c)} if c else {}

def pvars(n):
    return [{tuple(1 if i == j else 0 for j in range(n)): Fraction(1)} for i in range(n)]

def pdeg(a): return max((sum(e) for e in a), default=-1)
def ptotal(a): return sum(a.values(), Fraction(0))

def peval(a, vals):
    out = Fraction(0)
    for e, c in a.items():
        t = c
        for v, k in enumerate(e):
            if k: t *= vals[v] ** k
        out += t
    return out

def psubs(a, var, val):
    """Substitute var -> polynomial val."""
    out = {}
    for e, c in a.items():
        k = e[var]
        rest = e[:var] + (0,) + e[var+1:] if False else e[:var] + e[var+1:]
        term = {rest: c}
        if k: term = pmul(term, ppow(val, k))
        out = padd(out, term)
    return out

# ---------------------------------------------------------------- orders
def okey_lex(e): return e
def okey_grlex(e): return (sum(e), e)
def okey_grevlex(e): return (sum(e), tuple(-x for x in reversed(e)))

def divides(a, b): return all(x <= y for x, y in zip(a, b))

def normal_form(f, G, okey):
    r = dict(f)
    while r:
        lt = max(r, key=okey)
        for g in G:
            lg = max(g, key=okey)
            if divides(lg, lt):
                e = tuple(a - b for a, b in zip(lt, lg))
                c = r[lt] / g[lg]
                r = psub(r, pmul({e: c}, g))
                break
        else:
            break
    return r

def spoly(f, g, okey):
    lf = max(f, key=okey); lg = max(g, key=okey)
    L = tuple(max(a, b) for a, b in zip(lf, lg))
    ef = tuple(a - b for a, b in zip(L, lf)); eg = tuple(a - b for a, b in zip(L, lg))
    return psub(pmul({ef: Fraction(1) / f[lf]}, f), pmul({eg: Fraction(1) / g[lg]}, g))

def groebner(F, okey=okey_grevlex, max_pairs=300000):
    G = []
    for f in F:
        if not f: continue
        r = normal_form(f, G, okey)
        if r: G.append(r)
    pairs = {(i, j) for i in range(len(G)) for j in range(i)}
    cnt = 0
    while pairs:
        i, j = pairs.pop()
        cnt += 1
        if cnt > max_pairs: raise RuntimeError("groebner pair cap")
        s = normal_form(spoly(G[i], G[j], okey), G, okey)
        if s:
            k = len(G)
            for t in range(k): pairs.add((k, t))
            G.append(s)
    # one interreduction pass
    out = []
    for t in range(len(G)):
        r = normal_form(G[t], G[:t] + G[t+1:], okey)
        if r: out.append(r)
    return out

def ideal_is_unit(G):
    return any(len(g) == 1 and () in g for g in G)

# ------------------------------------------------------------ univariate
def utrim(a):
    a = a[:]
    while a and a[-1] == 0: a.pop()
    return a

def uder(a): return utrim([a[i] * i for i in range(1, len(a))])

def udivmod(a, b):
    a = utrim(a); b = utrim(b)
    if not b: raise ZeroDivisionError
    q = [Fraction(0)] * max(0, len(a) - len(b) + 1)
    while len(a) >= len(b):
        c = a[-1] / b[-1]
        d = len(a) - len(b)
        q[d] = c
        for i in range(len(b)): a[d + i] -= c * b[i]
        a = utrim(a)
    return q, a

def ugcd(a, b):
    a = utrim(a); b = utrim(b)
    while b:
        _, r = udivmod(a, b)
        a, b = b, r
    if a:
        lc = a[-1]
        a = [c / lc for c in a]
    return a

def usquarefree(a):
    a = utrim(a)
    if len(a) <= 1: return a
    g = ugcd(a, uder(a))
    q, _ = udivmod(a, g)
    return q

def sturm_seq(a):
    a = utrim(a)
    seq = [a, uder(a)]
    while seq[-1]:
        _, r = udivmod(seq[-2], seq[-1])
        if not r: break
        seq.append([-c for c in r])
    return [s for s in seq if s]

def sign_changes_at(seq, x):
    x = Fraction(x)
    signs = []
    for s in seq:
        val = Fraction(0)
        for c in reversed(s): val = val * x + c
        if val > 0: signs.append(1)
        elif val < 0: signs.append(-1)
    cnt = 0
    for i in range(1, len(signs)):
        if signs[i] != signs[i-1]: cnt += 1
    return cnt

def isolate_roots(a, lo=Fraction(-10**9), hi=Fraction(10**9), maxdepth=400):
    a = usquarefree(a)
    if len(a) <= 1: return []
    seq = sturm_seq(a)
    n = sign_changes_at(seq, lo) - sign_changes_at(seq, hi)
    out = []
    def rec(l, r, cnt, depth):
        if cnt == 0: return
        if depth > maxdepth: raise RuntimeError("isolation depth")
        if cnt == 1 and (r - l) < Fraction(1, 2**20):
            out.append((l, r)); return
        m = (l + r) / 2
        cl = sign_changes_at(seq, l) - sign_changes_at(seq, m)
        cr = cnt - cl
        rec(l, m, cl, depth+1); rec(m, r, cr, depth+1)
    rec(lo, hi, n, 0)
    return out

# ------------------------------------------------------------ resultants
def det_bareiss(M):
    n = len(M)
    if n == 0: return Fraction(1)
    M = [row[:] for row in M]
    sign = 1
    prev = Fraction(1)
    for k in range(n - 1):
        if M[k][k] == 0:
            for r in range(k+1, n):
                if M[r][k] != 0:
                    M[k], M[r] = M[r], M[k]; sign = -sign; break
            else:
                return Fraction(0)
        for i in range(k+1, n):
            for j in range(k+1, n):
                M[i][j] = (M[i][j]*M[k][k] - M[i][k]*M[k][j]) / prev
        prev = M[k][k]
    return sign * M[n-1][n-1]

def resultant_u(f, g):
    f = utrim(f); g = utrim(g)
    if not f or not g: return Fraction(0)
    m = len(f) - 1; n = len(g) - 1
    if m == 0: return f[0] ** n
    if n == 0: return g[0] ** m
    size = m + n
    M = [[Fraction(0)]*size for _ in range(size)]
    for r in range(n):
        for i in range(m+1): M[r][r+i] = f[m-i]
    for r in range(m):
        for i in range(n+1): M[n+r][r+i] = g[n-i]
    return det_bareiss(M)

if __name__ == "__main__":
    x, y = pvars(2)
    F = [padd(pmul(x, x), psub(pmul(y, y), pconst(1))), psub(x, y)]
    G = groebner(F, okey_lex)
    for g in G: print(sorted(g.items()))
