#!/usr/bin/env python3
"""Diameter-anchored exact branch and bound for Erdos #132, n = 9, k = 4.

A = (0,0), B = (1,0) is a diameter pair, so the diameter is 1 and the squared
distances of the three remaining classes are 0 < u < v < w < 1
(u_0=u, u_1=v, u_2=w, u_3=1).  Every other point P is an item (i,j,s):
    |PA|^2 = u_i,  |PB|^2 = u_j,  P = (x, s h),
    x = (u_i - u_j + 1)/2,  h^2 = u_i - x^2,  s = +-1.
A case is a 7-subset of the 32 items (at most one point per (i,j,s), and the
two mirrors are the only points with the same (i,j)).

For a box (u,v,w) in (0,1)^3 the module computes exact rational intervals
(fixed point, denominator 2^64, outward rounding) for every point and every
pair distance, and discards a box only when a NECESSARY condition fails:

  * some pair distance interval meets no class interval,
  * some pair is provably at distance 0 (coincident) or > 1 (longer than
    the diameter),
  * the 21 point-point pairs cannot be matched to the classes with the exact
    remaining multiplicities k_t = count_t - nA_t - nB_t - [t=3],
  * in the graph of pairs forced into one class: a K4 (four pairwise
    equidistant planar points do not exist) or an edge with 3 common
    neighbours (two circles meet in at most two points),
  * the triangle inequality fails on the distance intervals.
"""
import sys
from math import isqrt

D = 1 << 64
Z = (0, 0)
ONE = (D, D)


def ild(a, b):
    return (a[0] + b[0], a[1] + b[1])


def isb(a, b):
    return (a[0] - b[1], a[1] - b[0])


def iml(a, b):
    p0 = a[0] * b[0]
    p1 = a[0] * b[1]
    p2 = a[1] * b[0]
    p3 = a[1] * b[1]
    lo = min(p0, p1, p2, p3)
    hi = max(p0, p1, p2, p3)
    return (lo // D, -((-hi) // D))


def isq(a):
    if a[0] >= 0:
        return (a[0] * a[0] // D, -((-a[1] * a[1]) // D))
    if a[1] <= 0:
        return (a[1] * a[1] // D, -((-a[0] * a[0]) // D))
    m = max(a[0] * a[0], a[1] * a[1])
    return (0, -((-m) // D))


def isq_rt(a):
    lo = isqrt(max(a[0], 0) * D)
    hi = isqrt(max(a[1], 0) * D)
    if hi * hi < a[1] * D:
        hi += 1
    return (lo, hi)


def ihalf(a):
    return (a[0] // 2, -((-a[1]) // 2))


def iwidth(a):
    return a[1] - a[0]


def isqrt_lo(a):
    return isqrt(max(a[0], 0) * D)


def isqrt_hi(a):
    h = isqrt(max(a[1], 0) * D)
    if h * h < a[1] * D:
        h += 1
    return h


ITEMS = [(i, j, s) for i in range(4) for j in range(4) for s in (1, -1)]
IIDX = {it: t for t, it in enumerate(ITEMS)}


def dist2iv(p, q):
    dx = isb(p[0], q[0])
    dy = isb(p[1], q[1])
    return ild(isq(dx), isq(dy))


def matching(poss, k):
    """Bipartite b-matching: each pair to an allowed class, class t exactly
    k[t] times (Kuhn with capacities)."""
    n = len(poss)
    if sum(k) != n or any(c < 0 for c in k):
        return False
    cap = list(k)
    assign = [-1] * n

    def aug(p, seen):
        for t in poss[p]:
            if t in seen:
                continue
            seen.add(t)
            if cap[t] > 0:
                cap[t] -= 1
                assign[p] = t
                return True
            for q in range(n):
                if assign[q] == t and aug(q, seen):
                    assign[p] = t
                    return True
        return False
    for p in range(n):
        if not aug(p, set()):
            return False
    return True


def prune(items, box, counts, want_tri=True):
    """True iff the box may still contain a realisation."""
    U = list(box) + [ONE]
    n = 7
    xs = []
    hs = []
    for (i, j, s) in items:
        x = ihalf(ild(isb(U[i], U[j]), ONE))
        h2 = isb(U[i], isq(x))
        if h2[1] < 0:
            return False
        if h2[0] < 0:
            h2 = (0, h2[1])
        xs.append(x)
        hs.append(isq_rt(h2))
    nA = [0, 0, 0, 0]
    nB = [0, 0, 0, 0]
    for (i, j, s) in items:
        nA[i] += 1
        nB[j] += 1
    k = [counts[t] - nA[t] - nB[t] - (1 if t == 3 else 0) for t in range(4)]
    if any(c < 0 or c > 21 for c in k):
        return False
    C = [U[0], U[1], U[2], U[3]]
    # points 0=A, 1=B, 2+t = item t; all 36 pair distance intervals
    P = {}
    for t in range(n):
        P[(0, 2 + t)] = U[items[t][0]]
        P[(1, 2 + t)] = U[items[t][1]]
    P[(0, 1)] = ONE
    for a in range(2, 2 + n):
        for b in range(a + 1, 2 + n):
            t, s = a - 2, b - 2
            dx = isb(xs[t], xs[s])
            if items[t][2] * items[s][2] > 0:
                dy = isb(hs[t], hs[s])
            else:
                dy = ild(hs[t], hs[s])
            P[(a, b)] = ild(isq(dx), isq(dy))
    poss = {}
    for key, d2 in P.items():
        if key == (0, 1):
            poss[key] = [3]
            continue
        if d2[1] <= 0 or d2[0] > D:
            return False
        allowed = [q for q in range(4) if d2[0] <= C[q][1] and C[q][0] <= d2[1]]
        if not allowed:
            return False
        poss[key] = allowed
    pairs = [poss[(a, b)] for a in range(2, 2 + n) for b in range(a + 1, 2 + n)]
    if not matching(pairs, k):
        return False
    # rigidity per class on all 9 points
    for q in range(4):
        adj = [set() for _ in range(9)]
        for (a, b), allowed in poss.items():
            if allowed == [q]:
                adj[a].add(b)
                adj[b].add(a)
        for a in range(9):
            for b in adj[a]:
                if b <= a:
                    continue
                common = adj[a] & adj[b]
                for c in common:
                    if c <= b:
                        continue
                    for d in common:
                        if d <= c:
                            continue
                        if d in adj[c]:
                            return False
                if len(common) > 2:
                    return False
    if want_tri:
        SQ = {}
        for key, d2 in P.items():
            SQ[key] = (isqrt_lo(d2), isqrt_hi(d2))
        for c in range(2, 9):
            for b in range(1, c):
                bc = SQ[(b, c)]
                for a in range(b):
                    ab = SQ[(a, b)]
                    ac = SQ[(a, c)]
                    if ab[0] > ac[1] + bc[1]:
                        return False
                    if ac[0] > ab[1] + bc[1]:
                        return False
                    if bc[0] > ab[1] + ac[1]:
                        return False
    return True


def bb_case(items, counts, cap=2_000_000, eps_bits=40, want_tri=True):
    """Branch and bound over boxes (u,v,w) in (0,1)^3, u<v<w.
    Returns (nodes, survivors) with survivors None if the cap was hit."""
    stack = [((0, D), (0, D), (0, D))]
    survivors = []
    nodes = 0
    eps = D >> eps_bits
    while stack:
        box = stack.pop()
        nodes += 1
        if nodes > cap:
            return nodes, None
        # region: 0 < u < v < w < 1
        if box[0][1] <= 0 or box[2][0] >= D:
            continue
        if box[0][0] >= box[1][1] or box[1][0] >= box[2][1] or box[0][0] >= box[2][1]:
            continue
        if not prune(items, box, counts, want_tri):
            continue
        if max(iwidth(b) for b in box) <= eps:
            survivors.append(box)
            continue
        a = max(range(3), key=lambda t: iwidth(box[t]))
        lo, hi = box[a]
        mid = (lo + hi) // 2
        b1 = list(box)
        b1[a] = (lo, mid)
        b2 = list(box)
        b2[a] = (mid, hi)
        stack.append(tuple(b2))
        stack.append(tuple(b1))
    return nodes, survivors
