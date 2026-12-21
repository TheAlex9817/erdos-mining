#!/usr/bin/env python3
"""Exact Gram-matrix realizability test for metric colourings of K_n.

A colouring assigns a label 0 < 1 < ... < k-1 to every pair; label t stands
for the squared distance s_t, and s_0 = 1 is a normalisation.  Unknowns are
s_1, ..., s_{k-1} (so k = 4 uses x = s_1, y = s_2, z = s_3).

Centred Gram matrix (origin at vertex 0):
    M_ij = s(0,i) + s(0,j) - s(i,j),     M_ii = 2 s(0,i).
If the colouring is realisable by n planar points then M is PSD with
rank <= 2, which is equivalent to
    all 2x2 principal minors >= 0   and   all 3x3 principal minors = 0.

Triangle cone in squared distances: for a triangle with labels (a,b,c),
    [t,t,u] : 4 s_t - s_u >= 0
    [a<b<c] : s_c <= s_a + s_b   or   (s_c - s_a - s_b)^2 <= 4 s_a s_b
    [t,u,u] : trivial.
The decision is exact: lex Groebner bases over Q for the 3x3 minors
(empty variety => not realisable), then exact rational interval arithmetic
with root isolation (Sturm) for the surviving points.
"""
from fractions import Fraction
from itertools import combinations
import exact as X
import groebner as GB


# ------------------------------------------------- polynomial helpers ----
def vlin(k, A, B=None, C=None, D=None):
    """A + B s_1 + C s_2 + D s_3 as a polynomial dict (k-1 variables)."""
    coeffs = [A, B or 0, C or 0, D or 0][:k]
    out = {}
    for t, c in enumerate(coeffs):
        if c:
            m = tuple(0 for _ in range(k - 1))
            if t > 0:
                m = tuple(1 if q == t - 1 else 0 for q in range(k - 1))
            out[m] = out.get(m, 0) + Fraction(c)
    return {m: c for m, c in out.items() if c}


def padd(p, q):
    out = dict(p)
    for m, c in q.items():
        out[m] = out.get(m, 0) + c
    return {m: c for m, c in out.items() if c}


def psub(p, q):
    return padd(p, {m: -c for m, c in q.items()})


def pmul(p, q):
    out = {}
    for m1, c1 in p.items():
        for m2, c2 in q.items():
            m = tuple(a + b for a, b in zip(m1, m2))
            out[m] = out.get(m, 0) + c1 * c2
    return {m: c for m, c in out.items() if c}


def pscale(p, c):
    return {m: v * c for m, v in p.items() if v * c}


def ppow(p, e):
    nv = len(next(iter(p)))
    out = {tuple(0 for _ in range(nv)): Fraction(1)}
    for _ in range(e):
        out = pmul(out, p)
    return out


def peval(p, point):
    total = Fraction(0)
    for m, c in p.items():
        t = c
        for q, e in zip(point, m):
            t *= q ** e
        total += t
    return total


# ----------------------------------------------------------- Gram M ------
def gram_matrix(colour, n, k):
    def s(e):
        t = colour[e]
        if t == 0:
            return vlin(k, 1)
        return vlin(k, *([0] * t + [1]))

    M = [[{} for _ in range(n - 1)] for _ in range(n - 1)]
    for i in range(1, n):
        for j in range(i, n):
            if i == j:
                v = pscale(s((0, i)), 2)
            else:
                v = psub(padd(s((0, i)), s((0, j))), s((i, j)))
            M[i - 1][j - 1] = v
            M[j - 1][i - 1] = v
    return M


def det3(M, i, j, l):
    return psub(
        padd(pmul(M[i][i], psub(pmul(M[j][j], M[l][l]), pmul(M[j][l], M[l][j]))),
             pmul(M[i][l], psub(pmul(M[j][i], M[l][j]), pmul(M[j][j], M[l][i])))),
        pmul(M[i][j], psub(pmul(M[j][i], M[l][l]), pmul(M[j][l], M[l][i]))))


def principal_minors(M, size):
    out = []
    for idx in combinations(range(len(M)), size):
        if size == 2:
            i, j = idx
            out.append(psub(pmul(M[i][i], M[j][j]), pmul(M[i][j], M[j][i])))
        elif size == 3:
            i, j, l = idx
            out.append(det3(M, i, j, l))
    return out


# ----------------------------------------------------------- cone -------
def cone_conditions(colour, n, k):
    """(linear, disjunctions) in squared variables, see the module docstring."""
    linear = []
    for t in range(1, k):                     # 1 < s_1 < ... < s_{k-1}
        f = [0] * k
        f[t] += 1
        f[t - 1] -= 1
        linear.append((tuple(f), True))
    disj = []
    for c in range(2, n):
        for b in range(1, c):
            for a in range(b):
                labs = sorted((colour[(a, b)], colour[(a, c)], colour[(b, c)]))
                if labs[0] == labs[2] or labs[1] == labs[2]:
                    continue

                def s_of(t):
                    return vlin(k, 1) if t == 0 else vlin(k, *([0] * t + [1]))

                if labs[0] == labs[1]:        # [t,t,u]
                    u = labs[2]
                    t = labs[0]
                    st = s_of(t)
                    su = s_of(u)
                    f = psub(pscale(st, 4), su)      # 4 s_t - s_u >= 0
                    disj.append([[(f, False)]])
                else:                        # a < b < c, all distinct
                    sa, sb, sc = s_of(labs[0]), s_of(labs[1]), s_of(labs[2])
                    alt1 = psub(padd(sa, sb), sc)
                    q = psub(ppow(psub(psub(sc, sa), sb), 2), pscale(pmul(sa, sb), 4))
                    disj.append([[(alt1, False)], [(q, False)]])
    return linear, disj


def linear_to_ratio_polys(linear, k):
    """The same linear constraints as polynomial dicts A + B s_1 + ..."""
    out = []
    for f, st in linear:
        p = {}
        for t, c in enumerate(f):
            if c:
                m = tuple(0 for _ in range(k - 1))
                if t > 0:
                    m = tuple(1 if q == t - 1 else 0 for q in range(k - 1))
                p[m] = p.get(m, 0) + Fraction(c)
        out.append((p, st))
    return out


# ------------------------------------------------- interval arithmetic ---
def interval_mul(a, b):
    vals = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(vals), max(vals))


def interval_pow(a, e):
    out = (Fraction(1), Fraction(1))
    for _ in range(e):
        out = interval_mul(out, a)
    return out


def interval_eval(p, box):
    lo = Fraction(0)
    hi = Fraction(0)
    for m, c in p.items():
        t = (Fraction(1), Fraction(1))
        for iv, e in zip(box, m):
            t = interval_mul(t, interval_pow(iv, e))
        if c >= 0:
            lo += c * t[0]
            hi += c * t[1]
        else:
            lo += c * t[1]
            hi += c * t[0]
    return lo, hi


def bisect_root_interval(h, lo, hi):
    m = (lo + hi) / 2
    if X.ucount_roots(h, lo, m) == 1:
        return (lo, m)
    return (m, hi)


def rational_roots(p, bound=64):
    """Rational roots of a univariate rational polynomial (bounded search)."""
    p = X.utrim(p)
    if len(p) <= 1:
        return []
    den = 1
    for c in p:
        den = den * c.denominator // __import__("math").gcd(den, c.denominator)
    ip = [int(c * den) for c in p]
    while ip and ip[-1] == 0:
        ip.pop()
    if len(ip) <= 1:
        return []
    out = set()
    if ip[0] == 0:
        out.add(Fraction(0))
        while ip and ip[0] == 0:
            ip.pop(0)
        if len(ip) <= 1:
            return sorted(out)
    a0, an = abs(ip[0]), abs(ip[-1])
    nums = [d for d in range(1, bound + 1) if a0 % d == 0]
    dens = [d for d in range(1, bound + 1) if an % d == 0]
    deg = len(ip) - 1
    for num in nums:
        for deno in dens:
            for s in (1, -1):
                q = s * num
                val = ip[deg]
                dpow = 1
                for i in range(deg - 1, -1, -1):
                    dpow *= deno
                    val = val * q + ip[i] * dpow
                if val == 0:
                    out.add(Fraction(q, deno))
    return sorted(out)


# ----------------------------------------------------------- decision ----
def permute_poly(p, order):
    """Rename variables: new exponent at position q = old exponent at order[q]."""
    out = {}
    for m, c in p.items():
        nm = tuple(0 for _ in order)
        for q, o in enumerate(order):
            nm = nm[:q] + (m[o],) + nm[q + 1:]
        out[nm] = c
    return out


def univariate_gcd(polys):
    g = []
    for p in polys:
        g = X.ugcd(g, p)
    return g


def coordinate_polys(cubics, k):
    """For each variable t, the elimination polynomial I cap Q[s_t]."""
    out = {}
    nv = k - 1
    for t in range(nv):
        order = [q for q in range(nv) if q != t] + [t]
        Gt = GB.lex_basis([permute_poly(p, order) for p in cubics])
        h = []
        for g in Gt:
            if all(all(e == 0 for tt, e in enumerate(m) if tt != nv - 1) for m in g):
                # univariate in the last variable
                deg = max((m[nv - 1] for m in g), default=-1)
                u = [Fraction(0)] * (deg + 1)
                for m, c in g.items():
                    u[m[nv - 1]] += c
                h = X.ugcd(h, X.utrim(u))
        out[t] = h
    return out


def analyze_box(hs, box, basis, conds, disj, exact_zero, max_iter=200):
    """Certify one candidate box (product of root intervals).

    Returns ('no-point',) / ('infeasible', why) / ('feasible',) / ('undecided', box)."""
    for _ in range(max_iter):
        for g in basis:
            lo, hi = interval_eval(g, box)
            if not (lo <= 0 <= hi):
                return ("no-point",)
        st = []
        for t, (p, strict) in enumerate(conds):
            if t in exact_zero:
                st.append(-1 if strict else 1)
                continue
            lo, hi = interval_eval(p, box)
            if lo > 0 or (not strict and lo >= 0):
                st.append(1)
            elif hi < 0 or (strict and hi <= 0):
                st.append(-1)
            else:
                st.append(0)
        dst = []
        for alternatives in disj:
            alt_states = []
            for alt in alternatives:
                s = 1
                for p, strict in alt:
                    lo, hi = interval_eval(p, box)
                    if lo > 0 or (not strict and lo >= 0):
                        continue
                    if hi < 0 or (strict and hi <= 0):
                        s = -1
                    else:
                        s = 0
                    break
                alt_states.append(s)
            if any(s == 1 for s in alt_states):
                dst.append(1)
            elif all(s == -1 for s in alt_states):
                dst.append(-1)
            else:
                dst.append(0)
        if all(s != 0 for s in st) and all(s != 0 for s in dst):
            if all(s == 1 for s in st) and all(s == 1 for s in dst):
                return ("feasible",)
            return ("infeasible", "a condition fails")
        widths = [hi - lo for lo, hi in box]
        t = max(range(len(box)), key=lambda q: widths[q])
        lo, hi = box[t]
        h = hs[t]
        if len(h) <= 1 or X.ucount_roots(h, lo, hi) != 1:
            return ("undecided", box)
        nb = bisect_root_interval(h, lo, hi)
        box = box[:t] + (nb,) + box[t + 1:]
    return ("undecided", box)


def decide(colour, n, k, max_iter=200, full=True):
    """Exact decision for a colouring: (verdict, information)."""
    M = gram_matrix(colour, n, k)
    linear, disj = cone_conditions(colour, n, k)
    minors2 = principal_minors(M, 2)
    cubics = principal_minors(M, 3) if n - 1 >= 3 else []
    if not cubics:
        return ("unknown", "no 3x3 minors")
    G = GB.lex_basis(cubics)
    if GB.variety_empty(G):
        return ("infeasible", "1 in the ideal of 3x3 minors")
    coords = coordinate_polys(cubics, k)
    for t, h in coords.items():
        if len(h) > 1:
            if not any(hi > 1 for lo, hi in X.uisolate_roots(X.usqfree(h))):
                return ("infeasible", f"no {t}-coordinate of the variety is > 1")
    if any(len(coords[t]) <= 1 for t in coords):
        return ("unknown", "positive-dimensional variety")
    if not full:
        return ("unknown", "variety survives the cheap filters")
    hs = {t: X.usqfree(coords[t]) for t in coords}
    basis = list(G)
    conds = [(q, False) for q in minors2] + linear_to_ratio_polys(linear, k)
    exact_zero = {t for t, (p, st) in enumerate(conds)
                  if not GB.normal_form(p, G)}
    roots = {}
    for t in hs:
        roots[t] = [iv for iv in X.uisolate_roots(hs[t], width=Fraction(1, 2 ** 30))
                    if iv[1] > 1]
    import itertools
    outcomes = []
    nv = k - 1
    for combo in itertools.product(*[roots[t] for t in range(nv)]):
        box = tuple(combo)
        rats = []
        okr = True
        for t in range(nv):
            rr = [r for r in rational_roots(hs[t]) if box[t][0] < r <= box[t][1]]
            if rr:
                rats.append(rr[0])
            else:
                okr = False
                break
        if okr:
            pt = tuple(rats)
            if all(peval(g, pt) == 0 for g in basis):
                good = True
                for p, strict in conds:
                    val = peval(p, pt)
                    if val < 0 or (strict and val == 0):
                        good = False
                        break
                if good:
                    for alternatives in disj:
                        if not any(all(peval(p, pt) >= 0 for p, st in alt)
                                   for alt in alternatives):
                            good = False
                            break
                if good:
                    return ("feasible", ("rational point", pt))
                outcomes.append(("infeasible", "condition fails at rational point"))
                continue
        outcomes.append(analyze_box(hs, box, basis, conds, disj, exact_zero,
                                    max_iter))
    cons = [o for o in outcomes if o[0] != "no-point"]
    if any(o[0] == "feasible" for o in cons):
        return ("feasible", [o for o in cons if o[0] == "feasible"])
    if cons and all(o[0] == "infeasible" for o in cons):
        return ("infeasible", f"{len(cons)} point(s) certified to violate a condition")
    if any(o[0] == "undecided" for o in cons):
        return ("unknown", [o for o in cons if o[0] == "undecided"])
    return ("unknown", "no consistent point box")


def prune_fast(colour, n, k):
    """Cheap sound prune: True iff provably not realisable."""
    M = gram_matrix(colour, n, k)
    cubics = principal_minors(M, 3) if n - 1 >= 3 else []
    if not cubics:
        return False
    G = GB.lex_basis(cubics)
    if GB.variety_empty(G):
        return True
    coords = coordinate_polys(cubics, k)
    for t, h in coords.items():
        if len(h) > 1:
            if not any(hi > 1 for lo, hi in X.uisolate_roots(X.usqfree(h))):
                return True
    return False
