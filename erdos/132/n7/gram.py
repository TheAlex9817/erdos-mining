#!/usr/bin/env python3
"""Exact Gram-matrix realizability test for metric colourings of K_n.

A colouring assigns a squared distance s_l to every edge; labels are ordered
s_0 < s_1 < ... and we normalise s_0 = 1.  Unknowns:
    k = 2 :  x = s_1                       (x > 1)
    k = 3 :  x = s_1,  y = s_2             (1 < x < y)
The centred Gram matrix (origin at vertex 0) is
    M_ij = s(0,i) + s(0,j) - s(i,j),   M_ii = 2 s(0,i).
A configuration is realisable in the plane iff M is PSD of rank <= 2 for
some (x[,y]) inside the triangle-inequality cone.  PSD + rank <= 2 is
equivalent to: all 2x2 principal minors >= 0 and all 3x3 principal minors = 0.
The cone, written in SQUARED distances, is
    x > 1 (and y > x),  x <= 4,  y <= 4,  y <= 4x,
    and, for a triangle (d1,d2,d3):  y <= x+1  or  (y-x-1)^2 <= 4x.
All arithmetic is exact rational (exact.py, groebner.py); no tolerances.
"""
from fractions import Fraction
from itertools import combinations
import exact as X
import groebner as GB


def lin(A, B, C=0):
    return X.btrim({(0, 0): Fraction(A), (1, 0): Fraction(B), (0, 1): Fraction(C)})


# ------------------------------------------------------------------ M ----
def gram_bivariate(colour, n):
    def s(e):
        return [lin(1, 0), lin(0, 1), lin(0, 0, 1)][colour[e]]

    M = [[{} for _ in range(n - 1)] for _ in range(n - 1)]
    for i in range(1, n):
        for j in range(i, n):
            v = X.bscale(s((0, i)), 2) if i == j else X.bsub(
                X.badd(s((0, i)), s((0, j))), s((i, j)))
            M[i - 1][j - 1] = v
            M[j - 1][i - 1] = v
    return M


def gram_univariate(colour, n):
    def s(e):
        return [Fraction(1), Fraction(0)] if colour[e] == 0 else [Fraction(0), Fraction(1)]

    M = [[[] for _ in range(n - 1)] for _ in range(n - 1)]
    for i in range(1, n):
        for j in range(i, n):
            v = X.uscale(s((0, i)), 2) if i == j else X.usub(
                X.uadd(s((0, i)), s((0, j))), s((i, j)))
            M[i - 1][j - 1] = v
            M[j - 1][i - 1] = v
    return M


def principal_minors_biv(M, size):
    out = []
    for idx in combinations(range(len(M)), size):
        if size == 2:
            i, j = idx
            out.append(X.bsub(X.bmul(M[i][i], M[j][j]), X.bmul(M[i][j], M[j][i])))
        elif size == 3:
            i, j, k = idx
            a = X.bsub(X.bmul(M[j][j], M[k][k]), X.bmul(M[j][k], M[k][j]))
            b = X.bsub(X.bmul(M[j][i], M[k][k]), X.bmul(M[j][k], M[k][i]))
            c = X.bsub(X.bmul(M[j][i], M[k][j]), X.bmul(M[j][j], M[k][i]))
            out.append(X.badd(X.bsub(X.bmul(M[i][i], a), X.bmul(M[i][j], b)),
                              X.bmul(M[i][k], c)))
    return out


def principal_minors_uni(M, size):
    out = []
    for idx in combinations(range(len(M)), size):
        if size == 2:
            i, j = idx
            out.append(X.usub(X.umul(M[i][i], M[j][j]), X.umul(M[i][j], M[j][i])))
        elif size == 3:
            i, j, k = idx
            a = X.usub(X.umul(M[j][j], M[k][k]), X.umul(M[j][k], M[k][j]))
            b = X.usub(X.umul(M[j][i], M[k][k]), X.umul(M[j][k], M[k][i]))
            c = X.usub(X.umul(M[j][i], M[k][j]), X.umul(M[j][j], M[k][i]))
            out.append(X.uadd(X.usub(X.umul(M[i][i], a), X.umul(M[i][j], b)),
                              X.umul(M[i][k], c)))
    return out


# ---------------------------------------------------------------- cone ----
def cone_conditions(colour, n, k):
    """The triangle cone in squared variables.

    Returns (linear, disjunctions):
      linear     : list of (A, B, C, strict) meaning A + Bx + Cy >= 0 (> 0)
      disjunctions: list of alternatives, each a list of (poly, strict)
                   (the alternatives of one triangle are OR-ed)
    """
    linear = [(-1, 1, 0, True)]                  # x > 1
    if k == 3:
        linear.append((0, -1, 1, True))          # y > x
    disj = []
    for c in range(2, n):
        for b in range(1, c):
            for a in range(b):
                labs = sorted((colour[(a, b)], colour[(a, c)], colour[(b, c)]))
                if k == 2:
                    if labs == [0, 0, 1]:
                        linear.append((4, -1, 0, False))     # x <= 4
                else:
                    if labs == [0, 0, 1]:
                        linear.append((4, -1, 0, False))
                    elif labs == [0, 0, 2]:
                        linear.append((4, 0, -1, False))
                    elif labs == [1, 1, 2]:
                        linear.append((0, 4, -1, False))
                    elif labs == [0, 1, 2]:
                        # y <= x+1  or  (y-x-1)^2 <= 4x
                        alt1 = [(lin(1, 1, -1), False)]
                        q = X.bsub(lin(0, 4, 0), X.bmul(lin(-1, -1, 1), lin(-1, -1, 1)))
                        alt2 = [(q, False)]
                        disj.append([alt1, alt2])
    return linear, disj


# ---------------------------------------------------- 1-d interval sets ---
def cone_interval_k2(linear):
    lowers = []
    uppers = []
    for A, B, C, st in linear:
        if B == 0:
            if A < 0 or (A == 0 and st):
                return None
        elif B > 0:
            lowers.append((Fraction(-A, B), st))
        else:
            uppers.append((Fraction(-A, B), st))
    lo = lo_st = hi = hi_st = None
    for b, st in lowers:
        if lo is None or b > lo:
            lo, lo_st = b, st
        elif b == lo:
            lo_st = lo_st or st
    for b, st in uppers:
        if hi is None or b < hi:
            hi, hi_st = b, st
        elif b == hi:
            hi_st = hi_st or st
    if lo is not None and hi is not None:
        if lo > hi or (lo == hi and (lo_st or hi_st)):
            return None
    return lo, lo_st, hi, hi_st


def interval_nonempty(iv):
    lo, lo_st, hi, hi_st = iv
    if lo is None or hi is None:
        return True
    return lo < hi


def pick_rational(iv):
    lo, lo_st, hi, hi_st = iv
    if lo is None and hi is None:
        return Fraction(0)
    if lo is None:
        return hi - 1
    if hi is None:
        return lo + 1
    if lo == hi:
        return lo
    return (lo + hi) / 2


def poly_nonneg_intervals(q):
    q = X.utrim(q)
    if not q:
        return [(None, False, None, False)]
    if len(q) == 1:
        return [(None, False, None, False)] if q[0] > 0 else []
    if len(q) == 2:
        b, c = q[1], q[0]
        r = -c / b
        return [(r, False, None, False)] if b > 0 else [(None, False, r, False)]
    roots = X.uisolate_roots(X.usqfree(q))
    pts = [(lo + hi) / 2 for lo, hi in roots]
    bounds = [None] + pts + [None]
    out = []
    for t in range(len(bounds) - 1):
        lo, hi = bounds[t], bounds[t + 1]
        if lo is None and hi is None:
            smp = Fraction(0)
        elif lo is None:
            smp = hi - 1
        elif hi is None:
            smp = lo + 1
        else:
            smp = (lo + hi) / 2
        if X.ueval(q, smp) > 0:
            out.append((lo, True, hi, True))
    return out


def intersect_intervals(A, B):
    def inter(a, b):
        lo, lo_st, hi, hi_st = a
        lo2, lo_st2, hi2, hi_st2 = b
        if lo is None:
            rlo, rlo_st = lo2, lo_st2
        elif lo2 is None:
            rlo, rlo_st = lo, lo_st
        elif lo > lo2:
            rlo, rlo_st = lo, lo_st
        elif lo2 > lo:
            rlo, rlo_st = lo2, lo_st2
        else:
            rlo, rlo_st = lo, lo_st or lo_st2
        if hi is None:
            rhi, rhi_st = hi2, hi_st2
        elif hi2 is None:
            rhi, rhi_st = hi, hi_st
        elif hi < hi2:
            rhi, rhi_st = hi, hi_st
        elif hi2 < hi:
            rhi, rhi_st = hi2, hi_st2
        else:
            rhi, rhi_st = hi, hi_st or hi_st2
        if rlo is not None and rhi is not None:
            if rlo > rhi or (rlo == rhi and (rlo_st or rhi_st)):
                return None
        return (rlo, rlo_st, rhi, rhi_st)

    out = []
    for a in A:
        for b in B:
            r = inter(a, b)
            if r is not None:
                out.append(r)
    return out


# --------------------------------------------------------- point tests ----
def point_satisfies_k2(gpoly, lo, hi, minors2, linear, iv):
    """Is the root of gpoly in (lo,hi] a valid point (PSD + cone)? """
    for q in minors2:
        if X.usign_at_root(q, gpoly, lo, hi) < 0:
            return False
    for A, B, C, st in linear:
        sg = X.usign_at_root([Fraction(A), Fraction(B)], gpoly, lo, hi)
        if sg < 0 or (sg == 0 and st):
            return False
    return X.usign_at_root([Fraction(-1), Fraction(1)], gpoly, lo, hi) > 0


def decide_k2(colour, n):
    """Exact decision for k = 2 (one variable x = s_1/s_0)."""
    M = gram_univariate(colour, n)
    linear, _ = cone_conditions(colour, n, 2)
    iv = cone_interval_k2(linear)
    if iv is None:
        return ("infeasible", "triangle cone empty")
    minors2 = principal_minors_uni(M, 2)
    cubics = principal_minors_uni(M, 3) if n - 1 >= 3 else []
    g = []
    for p in cubics:
        g = X.ugcd(g, p)
        if len(g) == 1:
            break
    if cubics and len(g) == 1:
        return ("infeasible", "3x3 minors have no common root")
    if not cubics or not g:
        allowed = [(None, False, None, False)]
        for q in minors2:
            allowed = intersect_intervals(allowed, poly_nonneg_intervals(q))
        allowed = intersect_intervals(allowed, [iv])
        if any(interval_nonempty(a) for a in allowed):
            return ("feasible", pick_rational([a for a in allowed if interval_nonempty(a)][0]))
        for q in minors2:
            for lo, hi in X.uisolate_roots(X.usqfree(q)):
                if point_satisfies_k2(X.usqfree(q), lo, hi, minors2, linear, iv):
                    return ("feasible", ("root of", X.usqfree(q), lo, hi))
        return ("infeasible", "2x2 minors infeasible on the cone")
    gg = X.usqfree(g)
    for lo, hi in X.uisolate_roots(gg):
        if point_satisfies_k2(gg, lo, hi, minors2, linear, iv):
            return ("feasible", ("root of", gg, lo, hi))
    return ("infeasible", "no root of the common 3x3 factor is PSD in the cone")


# ------------------------------------------------------------ k = 3 ------
def prs_gcd_polys(polys):
    """gcd of bivariate polynomials up to a factor in Q[y]."""
    A = polys[0]
    for B in polys[1:]:
        A = prs_gcd(A, B)
        if X.bdegx(A) == 0 and X.bdegy(A) == 0:
            return A
    return A


def prs_gcd(A, B):
    while B:
        R = X.uprem(X.bcoeffs_x(A), X.bcoeffs_x(B))
        R = X.bfrom_coeffs_x([X.utrim(c) for c in R])
        if not R:
            return B
        R, _ = X.bprimitive_y(R)
        A, B = B, R
    return A


def sign_at_point(p, a, b, h, lo, hi):
    """Sign of the bivariate p at (x0, y0) where y0 is the root of h in
    (lo,hi] and x0 = -b(y0)/a(y0).  Requires a(y0) != 0."""
    d = X.bdegx(p)
    if d < 0:
        return 0
    N = []
    for k, pk in enumerate(X.bcoeffs_x(p)):
        # pk(y) * (-b)^k * a^(d-k)
        t = X.umul(pk, X.upow([-c for c in b] if b else [], k))
        t = X.umul(t, X.upow(a, d - k))
        N = X.uadd(N, t)
    sa = X.usign_at_root(a, h, lo, hi)
    if not N:
        return 0
    sn = X.usign_at_root(N, h, lo, hi)
    if d % 2 == 1 and sa < 0:
        sn = -sn
    return sn


def decide_k3(colour, n):
    """Exact decision for k = 3 (x = s_1/s_0, y = s_2/s_0)."""
    M = gram_bivariate(colour, n)
    linear, disj = cone_conditions(colour, n, 3)
    minors2 = principal_minors_biv(M, 2)
    cubics = principal_minors_biv(M, 3) if n - 1 >= 3 else []
    if not cubics:
        return ("unknown", "no 3x3 minors")
    G = GB.lex_basis(cubics)
    if GB.variety_empty(G):
        return ("infeasible", "1 in the ideal of 3x3 minors")
    elim = GB.elimination_y(G)
    if not elim:
        return ("unknown", "positive-dimensional variety")
    h = []
    for e in elim:
        h = X.ugcd(h, X.beval_x(e, 0))
    if len(h) <= 1:
        return ("unknown", "elimination polynomial constant")
    hs = X.usqfree(h)
    xs = [g for g in G if X.bdegx(g) > 0]
    Gxy = prs_gcd_polys(xs)
    if X.bdegx(Gxy) != 1:
        return ("unknown", ("x-degree on the variety", X.bdegx(Gxy), Gxy))
    a = X.bcoeffs_x(Gxy)[1]
    b = X.bcoeffs_x(Gxy)[0]
    found = []
    special = []
    for lo, hi in X.uisolate_roots(hs):
        if X.usign_at_root(a, hs, lo, hi) == 0:
            special.append((lo, hi))
            continue
        ok = True
        for q in minors2:
            if sign_at_point(q, a, b, hs, lo, hi) < 0:
                ok = False
                break
        if ok:
            for A, B, C, st in linear:
                sg = sign_at_point(lin(A, B, C), a, b, hs, lo, hi)
                if sg < 0 or (sg == 0 and st):
                    ok = False
                    break
        if ok:
            for alternatives in disj:
                if not any(all(sign_at_point(p, a, b, hs, lo, hi) >= 0
                               for p, st in alt) for alt in alternatives):
                    ok = False
                    break
        if ok:
            found.append((lo, hi))
    if found:
        return ("feasible", ("y root of", hs, found[0]))
    if special:
        return ("unknown", ("degenerate a(y0)=0", special, hs, a, b))
    return ("infeasible", "no point of the variety is PSD in the cone")


def decide(colour, n, k):
    return decide_k2(colour, n) if k == 2 else decide_k3(colour, n)


# ------------------------------------- exact interval point analysis ----
def swap_xy(p):
    return {(j, i): c for (i, j), c in p.items()}


def interval_mul(a, b):
    vals = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(vals), max(vals))


def interval_pow(a, e):
    out = (Fraction(1), Fraction(1))
    for _ in range(e):
        out = interval_mul(out, a)
    return out


def interval_eval(p, xiv, yiv):
    """Exact rational interval enclosing p on the box xiv x yiv."""
    lo = Fraction(0)
    hi = Fraction(0)
    for (i, j), c in p.items():
        t = interval_mul(interval_pow(xiv, i), interval_pow(yiv, j))
        if c >= 0:
            lo += c * t[0]
            hi += c * t[1]
        else:
            lo += c * t[1]
            hi += c * t[0]
    return lo, hi


def bisect_root_interval(hs, lo, hi):
    m = (lo + hi) / 2
    if X.ucount_roots(hs, lo, m) == 1:
        return lo, m
    return m, hi


def in_ideal(p, G):
    return not GB.normal_form(p, G)


def analyze_box(hs_y, hs_x, xiv, yiv, basis, conds, disj, exact_zero, max_iter=150):
    """Certify one candidate point (box around a root of h_x and of h_y).

    Returns ('no-point',) / ('infeasible', why) / ('feasible',) / ('undecided', box)."""
    for _ in range(max_iter):
        for g in basis:
            lo, hi = interval_eval(g, xiv, yiv)
            if not (lo <= 0 <= hi):
                return ("no-point",)
        st = []
        for k, (p, strict) in enumerate(conds):
            if k in exact_zero:
                st.append(-1 if strict else 1)
                continue
            lo, hi = interval_eval(p, xiv, yiv)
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
                    lo, hi = interval_eval(p, xiv, yiv)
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
            return ("infeasible", "a condition fails", [s for s in st], dst)
        if yiv[1] - yiv[0] >= xiv[1] - xiv[0]:
            yiv = bisect_root_interval(hs_y, *yiv)
        else:
            xiv = bisect_root_interval(hs_x, *xiv)
    return ("undecided", xiv, yiv)


def decide_k3(colour, n, max_iter=150, full=True):
    """Exact decision for k = 3 (x = s_1/s_0, y = s_2/s_0).

    full=False only runs the cheap sound filters (empty variety, coordinates
    of the variety that cannot exceed 1)."""
    M = gram_bivariate(colour, n)
    linear, disj = cone_conditions(colour, n, 3)
    minors2 = principal_minors_biv(M, 2)
    cubics = principal_minors_biv(M, 3)
    if not cubics:
        return ("unknown", "no 3x3 minors")
    G = GB.lex_basis(cubics)
    if GB.variety_empty(G):
        return ("infeasible", "1 in the ideal of 3x3 minors")
    Gx = GB.lex_basis([swap_xy(p) for p in cubics])
    h_y = []
    for e in GB.elimination_y(G):
        h_y = X.ugcd(h_y, X.beval_x(e, 0))
    h_x = []
    for e in GB.elimination_y(Gx):
        h_x = X.ugcd(h_x, X.beval_x(e, 0))
    for name, h in (("y", h_y), ("x", h_x)):
        if len(h) > 1:
            hs = X.usqfree(h)
            if not any(hi > 1 for lo, hi in X.uisolate_roots(hs)):
                return ("infeasible",
                        f"every {name}-coordinate of the variety is <= 1")
    if not h_y or not h_x:
        return ("unknown", "positive-dimensional variety")
    if not full:
        return ("unknown", "variety survives the cheap filters")
    hs_y = X.usqfree(h_y)
    hs_x = X.usqfree(h_x)
    basis = G + [swap_xy(g) for g in Gx]
    conds = [(q, False) for q in minors2] + [(lin(A, B, C), st) for A, B, C, st in linear]
    exact_zero = {k for k, (p, st) in enumerate(conds) if in_ideal(p, G)}
    yivs = [iv for iv in X.uisolate_roots(hs_y, width=Fraction(1, 2**30)) if iv[1] > 1]
    xivs = [iv for iv in X.uisolate_roots(hs_x, width=Fraction(1, 2**30)) if iv[1] > 1]
    outcomes = []
    rat_x = rational_roots(hs_x)
    rat_y = rational_roots(hs_y)
    for yiv in yivs:
        for xiv in xivs:
            rx = [r for r in rat_x if xiv[0] < r <= xiv[1]]
            ry = [r for r in rat_y if yiv[0] < r <= yiv[1]]
            if rx and ry:
                out = decide_rational_point(rx[0], ry[0], basis, conds, disj)
                if out is not None:
                    outcomes.append(out)
                    continue
            out = analyze_box(hs_y, hs_x, xiv, yiv, basis, conds, disj, exact_zero,
                              max_iter)
            outcomes.append(out)
    cons = [o for o in outcomes if o[0] != "no-point"]
    if any(o[0] == "feasible" for o in cons):
        return ("feasible", [o for o in cons if o[0] == "feasible"])
    if cons and all(o[0] == "infeasible" for o in cons):
        return ("infeasible", f"{len(cons)} point(s) certified to violate a condition")
    if any(o[0] == "undecided" for o in cons):
        return ("unknown", [o for o in cons if o[0] == "undecided"])
    return ("unknown", "no consistent point box")


def prune_fast(colour, n, k):
    """Cheap sound prune (empty variety / impossible coordinate range)."""
    if k == 2:
        return decide_k2(colour, n)[0] == "infeasible"
    return decide_k3(colour, n, full=False)[0] == "infeasible"


def rational_roots(p, bound=64):
    """Rational roots of a univariate rational polynomial with numerator and
    denominator at most `bound` (bounded so that huge Groebner coefficients
    cannot blow the search up; missing a root only loses an optimisation)."""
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
                p = s * num
                # integer Horner for ip(p/deno) * deno^deg
                val = ip[deg]
                dpow = 1
                for i in range(deg - 1, -1, -1):
                    dpow *= deno
                    val = val * p + ip[i] * dpow
                if val == 0:
                    out.add(Fraction(p, deno))
    return sorted(out)


def eval_biv(p, x0, y0):
    return sum(c * x0 ** i * y0 ** j for (i, j), c in p.items())


def decide_rational_point(x0, y0, basis, conds, disj):
    """Decide a point of the variety whose coordinates are rational.

    Returns None when the point is not in V(I), else a verdict.  Every value is
    evaluated exactly in Q, so this is a full decision (no intervals)."""
    if not all(eval_biv(g, x0, y0) == 0 for g in basis):
        return None
    for p, strict in conds:
        val = eval_biv(p, x0, y0)
        if val < 0 or (strict and val == 0):
            return ("infeasible", "condition fails at the rational point", (x0, y0))
    for alternatives in disj:
        ok = False
        for alt in alternatives:
            if all(eval_biv(p, x0, y0) >= 0 for p, strict in alt):
                ok = True
                break
        if not ok:
            return ("infeasible", "cone disjunction fails at the rational point", (x0, y0))
    return ("feasible", (x0, y0))
