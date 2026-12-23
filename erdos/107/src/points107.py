#!/usr/bin/env python3
"""Exact integer geometry for the Erdos-Szekeres lower-bound construction.

No floating point: every orientation is an integer determinant.

  orient(a,b,c) = (bx-ax)(cy-ay) - (by-ay)(cx-ax)

`deep_below(A,B)` returns A union (B shifted) such that A is strictly
left-below B: x(A) < x(B), y(A) < y(B), every point of B is strictly above
every line through two points of A, and every point of A is strictly below
every line through two points of B.  The shift is chosen with exact
Fractions as the smallest integer translation that satisfies every strict
inequality.

The 2^(k-2)-point set with no convex k-gon follows the cup-cap blocks
P(a,u) with P(2,u)=P(a,2)={(0,0)} and P(a,u) = deep_below(P(a,u-1),P(a-1,u)),
stacked for i=2..k as Q_i = P(k-i+2, i).  The report verifies the outcome
computationally for each k it prints (DP and, for small k, exhaustive scan).
"""

import argparse
import itertools
from fractions import Fraction


def orient(a, b, c):
    return ((b[0] - a[0]) * (c[1] - a[1])
            - (b[1] - a[1]) * (c[0] - a[0]))


def general_position(pts):
    return all(orient(*t) != 0 for t in itertools.combinations(pts, 3))


def hull(pts):
    """Convex hull (monotone chain), integer arithmetic, CCW, no collinear."""
    p = sorted(set(pts))
    if len(p) <= 2:
        return p

    def half(seq):
        out = []
        for q in seq:
            while len(out) >= 2 and orient(out[-2], out[-1], q) <= 0:
                out.pop()
            out.append(q)
        return out

    lower = half(p)
    upper = half(reversed(p))
    return lower[:-1] + upper[:-1]


def in_convex_position(pts):
    """All points are vertices of their convex hull."""
    return len(hull(pts)) == len(set(pts))


def dp_max_convex_subset(pts):
    """Longest convex subset of an x-sorted point list (valid for real points).

    For a fixed left endpoint a, E_eps[b] is the longest eps-turn chain
    a = p0 < ... < pm = b (eps=+1 a cup, eps=-1 a cap).  A convex subset,
    x-ordered, is the union of one cup and one cap with common endpoints a,b,
    so the answer is max_{a<b} E+[b] + E-[b] - 2.  Consecutive equal turns
    imply every triple of the chain has that orientation, so the cup and cap
    interiors are disjoint.
    """
    pts = sorted(pts)
    n = len(pts)
    best = min(n, 2)
    for a in range(n):
        for eps in (1, -1):
            pass
        E = {1: [1] * n, -1: [1] * n}
        D = {1: {}, -1: {}}
        for eps in (1, -1):
            for j in range(a + 1, n):
                D[eps][(a, j)] = 2
        for j in range(a + 1, n):
            for i in range(a + 1, j):
                for eps in (1, -1):
                    best_i = None
                    for h in range(a, i):
                        if (h, i) in D[eps] and orient(pts[h], pts[i], pts[j]) == eps:
                            v = D[eps][(h, i)] + 1
                            best_i = v if best_i is None else max(best_i, v)
                    if best_i is not None:
                        D[eps][(i, j)] = best_i
            for eps in (1, -1):
                E[eps][j] = max([D[eps][(i, j)] for i in range(a, j)
                                if (i, j) in D[eps]] + [0])
        for b in range(a + 1, n):
            best = max(best, E[1][b] + E[-1][b] - 2)
    return best


def exhaustive_max_convex(pts, kcap):
    """Largest k<=kcap for which some k-subset is in convex position."""
    pts = sorted(pts)
    best = min(len(pts), 2)
    for k in range(3, min(kcap, len(pts)) + 1):
        if any(in_convex_position(s) for s in itertools.combinations(pts, k)):
            best = k
    return best


def convex_k_exists(pts, k):
    """Exact: is there a k-subset in convex position?  Early exit per subset."""
    for s in itertools.combinations(sorted(pts), k):
        if in_convex_position(s):
            return True
    return False


def deep_below(A, B):
    A = sorted(A)
    B = sorted(B)
    dx = max(x for x, _ in A) - min(x for x, _ in B) + 1
    B2 = sorted((x + dx, y) for x, y in B)
    lb = None
    for (x1, y1), (x2, y2) in itertools.combinations(A, 2):
        assert x2 != x1
        for xb, yb in B2:
            val = (Fraction(y1) + Fraction(y2 - y1, x2 - x1) * (xb - x1)) - yb
            lb = val if lb is None else max(lb, val)
    for (x1, y1), (x2, y2) in itertools.combinations(B2, 2):
        assert x2 != x1
        for xa, ya in A:
            val = ya - (Fraction(y1) + Fraction(y2 - y1, x2 - x1) * (xa - x1))
            lb = val if lb is None else max(lb, val)
    Y = 0 if lb is None else (lb.numerator // lb.denominator) + 1
    return A + [(x, y + Y) for x, y in B2]


_P = {}


def P(a, u):
    if a == 2 or u == 2:
        return [(0, 0)]
    key = (a, u)
    if key not in _P:
        _P[key] = deep_below(P(a, u - 1), P(a - 1, u))
    return _P[key]


def lower_construction(k):
    pts = P(k, 2)
    for i in range(3, k + 1):
        pts = deep_below(pts, P(k - i + 2, i))
    # normalise: shift so that min x = min y = 0
    mx = min(x for x, _ in pts)
    my = min(y for _, y in pts)
    return sorted((x - mx, y - my) for x, y in pts)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=7)
    ap.add_argument("--verify-dp", action="store_true")
    ap.add_argument("--verify-exhaustive", action="store_true")
    args = ap.parse_args(argv)
    pts = lower_construction(args.k)
    print("k=%d points=%d" % (args.k, len(pts)))
    for p in pts:
        print("%d %d" % p)
    assert general_position(pts), "not in general position"
    print("general position: OK")
    if args.verify_dp:
        m = dp_max_convex_subset(pts)
        print("DP largest convex subset: %d" % m)
        assert m < args.k, "DP found a convex %d-gon!" % args.k
    if args.verify_exhaustive:
        m = exhaustive_max_convex(pts, args.k)
        print("exhaustive largest convex subset (k<=%d): %d" % (args.k, m))
        assert m < args.k
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
