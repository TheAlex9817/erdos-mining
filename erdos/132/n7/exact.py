#!/usr/bin/env python3
"""Exact rational polynomial arithmetic for the Erdos #132 n=7 verification.

Univariate polynomials: lists of Fractions, low degree first.
Bivariate polynomials: dicts {(i, j): Fraction} (i = x-degree, j = y-degree).
Everything is exact: no floating point, no tolerances.
"""
from fractions import Fraction


# ------------------------------------------------------ univariate ------
def utrim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def uadd(a, b):
    n = max(len(a), len(b))
    return utrim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
                  for i in range(n)])


def usub(a, b):
    n = max(len(a), len(b))
    return utrim([(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0)
                  for i in range(n)])


def umul(a, b):
    if not a or not b:
        return []
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x == 0:
            continue
        for j, y in enumerate(b):
            out[i + j] += x * y
    return utrim(out)


def uscale(a, c):
    return utrim([x * c for x in a])


def udivmod(a, b):
    a = utrim([Fraction(x) for x in a])
    b = utrim([Fraction(x) for x in b])
    if not b:
        raise ZeroDivisionError
    if len(a) < len(b):
        return [], a
    q = [Fraction(0)] * (len(a) - len(b) + 1)
    r = list(a)
    while len(r) >= len(b):
        c = r[-1] / b[-1]
        sh = len(r) - len(b)
        q[sh] = c
        for i, x in enumerate(b):
            r[sh + i] -= c * x
        r = utrim(r)
    return utrim(q), r


def ugcd(a, b):
    a, b = utrim(a), utrim(b)
    while b:
        a, b = b, udivmod(a, b)[1]
    if a:
        a = uscale(a, 1 / a[-1])
    return a


def uderiv(a):
    return utrim([i * a[i] for i in range(1, len(a))])


def usqfree(a):
    a = utrim(a)
    if len(a) <= 1:
        return a
    g = ugcd(a, uderiv(a))
    return udivmod(a, g)[0]


def udet(M, size):
    """Exact determinant by fraction-free Bareiss."""
    M = [row[:] for row in M]
    sign = 1
    prev = Fraction(1)
    for k in range(size - 1):
        if M[k][k] == 0:
            piv = None
            for i in range(k + 1, size):
                if M[i][k] != 0:
                    piv = i
                    break
            if piv is None:
                return Fraction(0)
            M[k], M[piv] = M[piv], M[k]
            sign = -sign
        for i in range(k + 1, size):
            for j in range(k + 1, size):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) / prev
        prev = M[k][k]
        for i in range(k + 1, size):
            M[i][k] = Fraction(0)
    return sign * M[size - 1][size - 1]


def uresultant(a, b):
    """Resultant of two univariate polynomials (Sylvester determinant)."""
    a, b = utrim(a), utrim(b)
    if not a or not b:
        return Fraction(0)
    m, n = len(a) - 1, len(b) - 1
    if m == 0 and n == 0:
        return Fraction(1)
    if m == 0:
        return a[0] ** n
    if n == 0:
        return b[0] ** m
    size = m + n
    M = [[Fraction(0)] * size for _ in range(size)]
    for i in range(n):
        for j in range(m + 1):
            M[i][i + j] = a[m - j]
    for i in range(m):
        for j in range(n + 1):
            M[n + i][i + j] = b[n - j]
    return udet(M, size)


def ueval(a, x):
    r = Fraction(0)
    for c in reversed(a):
        r = r * x + c
    return r


def usturm_chain(a):
    a = utrim(a)
    if len(a) <= 1:
        return [a]
    chain = [a, uderiv(a)]
    while chain[-1]:
        r = udivmod(chain[-2], chain[-1])[1]
        if not r:
            break
        chain.append(uscale(r, -1))
    return chain


def usign_variations(chain, x):
    signs = []
    for p in chain:
        s = ueval(p, x)
        if s != 0:
            signs.append(1 if s > 0 else -1)
    return sum(1 for i in range(1, len(signs)) if signs[i] != signs[i - 1])


def ucount_roots(a, lo, hi):
    """Number of distinct real roots of squarefree a in (lo, hi]."""
    chain = usturm_chain(a)
    return usign_variations(chain, lo) - usign_variations(chain, hi)


def urefine_root(a, lo, hi, width):
    a = usqfree(a)
    while hi - lo > width:
        m = (lo + hi) / 2
        if ucount_roots(a, lo, m) == 1:
            hi = m
        else:
            lo = m
    return lo, hi


def uisolate_roots(a, width=None):
    """Isolating intervals (lo, hi] with rational endpoints, one root each,
    for the distinct real roots of a."""
    a = usqfree(a)
    if len(a) <= 1:
        return []
    if width is None:
        width = Fraction(1, 2**40)
    lc = abs(a[-1])
    bound = 1 + max((abs(c) / lc for c in a[:-1]), default=Fraction(0))
    out = []
    stack = [(-bound, bound, ucount_roots(a, -bound, bound))]
    while stack:
        l, h, cnt = stack.pop()
        if cnt == 0:
            continue
        if cnt == 1:
            if h - l > width:
                m = (l + h) / 2
                if ucount_roots(a, l, m) == 1:
                    stack.append((l, m, 1))
                else:
                    stack.append((m, h, 1))
            else:
                out.append((l, h))
            continue
        m = (l + h) / 2
        cl = ucount_roots(a, l, m)
        stack.append((l, m, cl))
        stack.append((m, h, cnt - cl))
    return sorted(out)


def usign_at_root(a, root_poly, lo, hi):
    """Sign of a at the simple real root of root_poly inside (lo, hi].

    The interval must contain exactly one root of root_poly.  If a shares
    that root the answer is 0; otherwise the interval is refined until a
    is sign-constant on it."""
    root_poly = usqfree(root_poly)
    a = usqfree(a)
    if not a:
        return 0
    g = ugcd(a, root_poly)
    if len(g) > 1 and ucount_roots(g, lo, hi) > 0:
        return 0
    while ucount_roots(a, lo, hi) > 0:
        m = (lo + hi) / 2
        if ucount_roots(root_poly, lo, m) == 1:
            hi = m
        else:
            lo = m
    v = ueval(a, hi)
    return 0 if v == 0 else (1 if v > 0 else -1)


# ------------------------------------------------------ bivariate ------
def btrim(p):
    return {k: v for k, v in p.items() if v != 0}


def badd(p, q):
    out = dict(p)
    for k, v in q.items():
        out[k] = out.get(k, 0) + v
    return btrim(out)


def bsub(p, q):
    return badd(p, {k: -v for k, v in q.items()})


def bscale(p, c):
    return btrim({k: v * c for k, v in p.items()})


def bmul(p, q):
    out = {}
    for (i, j), a in p.items():
        for (k, l), b in q.items():
            out[(i + k, j + l)] = out.get((i + k, j + l), 0) + a * b
    return btrim(out)


def bdegx(p):
    return max((i for i, j in p), default=-1)


def bdegy(p):
    return max((j for i, j in p), default=-1)


def bcoeffs_x(p):
    """Coefficient polynomials in y, indexed by x-degree."""
    dx = bdegx(p)
    out = [[] for _ in range(dx + 1)]
    for (i, j), c in p.items():
        while len(out[i]) <= j:
            out[i].append(Fraction(0))
        out[i][j] = c
    return [utrim(c) for c in out]


def bfrom_coeffs_x(coeffs):
    out = {}
    for i, c in enumerate(coeffs):
        for j, v in enumerate(c):
            if v != 0:
                out[(i, j)] = v
    return out


def beval_y(p, y0):
    out = {}
    pw = {}
    for (i, j), c in p.items():
        if j not in pw:
            pw[j] = y0 ** j
        out[i] = out.get(i, 0) + c * pw[j]
    return utrim([out.get(i, 0) for i in range(bdegx(p) + 1)])


def beval_x(p, x0):
    out = {}
    for (i, j), c in p.items():
        out[j] = out.get(j, 0) + c * x0 ** i
    return utrim([out.get(j, 0) for j in range(bdegy(p) + 1)])


def upgcd_all(polys):
    g = []
    for p in polys:
        g = ugcd(g, p)
        if len(g) <= 1:
            return g
    return g


def bcontent_y(p):
    return upgcd_all(bcoeffs_x(p))


def updiv_poly_y(p, d):
    """Exact division of bivariate p by the univariate-in-y polynomial d."""
    coeffs = bcoeffs_x(p)
    out = []
    for c in coeffs:
        q, r = udivmod(c, d)
        assert not r, "inexact division"
        out.append(q)
    return bfrom_coeffs_x(out)


def bprimitive_y(p):
    c = bcontent_y(p)
    if len(c) <= 1:
        return p, [Fraction(1)]
    return updiv_poly_y(p, c), c


def uprem(a, b):
    """Pseudo-remainder of a by b (lists over the coefficient ring Q[y])."""
    a = [c for c in a]
    db = len(b) - 1
    lb = b[-1]
    while a:
        while a and a[-1] == 0:
            a.pop()
        if len(a) - 1 < db:
            break
        sh = len(a) - 1 - db
        c = a[-1]
        a = [umul(x, lb) for x in a[:-1]]
        for i, x in enumerate(b[:-1]):
            a[sh + i] = usub(a[sh + i], umul(c, x))
    return a


def bgcd(p, q):
    """Exact gcd in Q[x,y] (primitive pseudo-remainder sequence over Q[y])."""
    p, q = btrim(p), btrim(q)
    if not p:
        return q
    if not q:
        return p
    c = ugcd(bcontent_y(p), bcontent_y(q))
    P, _ = bprimitive_y(p)
    Q, _ = bprimitive_y(q)
    while Q:
        R = uprem(bcoeffs_x(P), bcoeffs_x(Q))
        R = bfrom_coeffs_x([utrim(c) for c in R])
        if not R:
            P, Q = Q, R
            break
        R, _ = bprimitive_y(R)
        P, Q = Q, R
    P, _ = bprimitive_y(P)
    g = bmul(c, P) if len(c) > 1 else P
    if g:
        lead = max(g, key=lambda m: (m[0], m[1]))
        if g[lead] < 0:
            g = bscale(g, -1)
    if bdegx(g) == 0 and bdegy(g) == 0:
        return {(0, 0): Fraction(1)} if g else g
    return g


def _leading_y_coeff(p):
    j = bdegy(p)
    for (i, jj), c in p.items():
        if jj == j and c != 0:
            return c
    return Fraction(0)


def bresultant_x(p, q):
    """Resultant in x of p, q (bivariate over Q), by evaluation/interpolation."""
    p, q = btrim(p), btrim(q)
    if not p or not q:
        return {}
    dp, dq = bdegx(p), bdegx(q)
    if dp == 0:
        return {(0, j * dq): c ** dq for (i, j), c in p.items() if i == 0}
    if dq == 0:
        return {(0, j * dp): c ** dp for (i, j), c in q.items() if i == 0}
    d = bdegy(p) * dq + bdegy(q) * dp
    pts = [Fraction(t) for t in range(d + 1)]
    vals = []
    for y0 in pts:
        a = beval_y(p, y0)
        b = beval_y(q, y0)
        a = a + [Fraction(0)] * (dp + 1 - len(a))
        b = b + [Fraction(0)] * (dq + 1 - len(b))
        vals.append(uresultant(a, b))
    return u_interpolate(pts, vals)


def u_interpolate(xs, ys):
    """Lagrange interpolation through (xs[i], ys[i])."""
    n = len(xs)
    out = []
    for i in range(n):
        num = [Fraction(1)]
        den = Fraction(1)
        for j in range(n):
            if j == i:
                continue
            num = umul(num, [-xs[j], Fraction(1)])
            den *= (xs[i] - xs[j])
        out = uadd(out, uscale(num, ys[i] / den))
    return utrim(out)
