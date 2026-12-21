#!/usr/bin/env python3
"""Exact branch-and-bound for Erdos #132, n=8, profile {1,9,9,9}.

Setup: A=(0,0), B=(1,0) is the unique diametral pair; the other six points P
satisfy |PA|,|PB| in {s1,s2,s3} (the three remaining classes).  Write
u=s1^2, v=s2^2, w=s3^2 (the three classes are interchangeable, so the
search runs over the whole open cube).
A point is an item (i,j,sgn): P=(x, sgn*h), x=(u_i-u_j+1)/2, h^2=u_i-x^2.

A discrete case is a multiset of six items with at most two per (i,j) (the
two mirror points).  For a case, a configuration exists iff there is
(u,v,w) in the open cube (0,1)^3 such that
  * every pair distance squared is one of u,v,w, and
  * the class multiplicities satisfy nA_t + nB_t + k_t = 9 for t=0,1,2
    (nA_t items with i=t, nB_t items with j=t, k_t six-pairs at class t).

All arithmetic is exact fixed point with denominator D=2**K (outward
rounding).  Branch and bound subdivides the box until either a prune
applies or the box is smaller than 2**-EPS_BITS.
"""
import sys, itertools, time
from math import isqrt

K = 64
D = 1 << K
EPS_BITS = 40
Z = (0, 0)
ONE = (D, D)

def ild(a, b): return (a[0]+b[0], a[1]+b[1])
def isb(a, b): return (a[0]-b[1], a[1]-b[0])
def iml(a, b):
    p0 = a[0]*b[0]; p1 = a[0]*b[1]; p2 = a[1]*b[0]; p3 = a[1]*b[1]
    lo = min(p0, p1, p2, p3); hi = max(p0, p1, p2, p3)
    return (lo // D, -((-hi) // D))
def isq(a):
    if a[0] >= 0: return (a[0]*a[0] // D, -((-a[1]*a[1]) // D))
    if a[1] <= 0: return (a[1]*a[1] // D, -((-a[0]*a[0]) // D))
    m = max(a[0]*a[0], a[1]*a[1])
    return (0, -((-m) // D))
def isq_rt(a):
    lo = isqrt(max(a[0], 0) * D)
    hi = isqrt(max(a[1], 0) * D)
    if hi*hi < a[1]*D: hi += 1
    return (lo, hi)
def ihalf(a): return (a[0] // 2, -((-a[1]) // 2))
def iwidth(a): return a[1] - a[0]
def isqrt_lo(a):
    return isqrt(max(a[0], 0) * D)
def isqrt_hi(a):
    h = isqrt(max(a[1], 0) * D)
    if h*h < a[1]*D: h += 1
    return h

def dist2iv(p, q):
    dx = isb(p[0], q[0]); dy = isb(p[1], q[1])
    return ild(isq(dx), isq(dy))

def matching_possible(poss, k):
    """Is there an assignment of each pair to an allowed class with exact
    class counts k?  Bipartite b-matching, max flow on a tiny graph."""
    n = len(poss)
    if sum(k) != n: return False
    # simple augmenting path: each pair needs one unit; classes capacity k
    assign = [-1]*n
    used = [0, 0, 0]
    def try_assign(p, seen):
        for t in poss[p]:
            if t in seen: continue
            seen.add(t)
            if used[t] < k[t]:
                used[t] += 1; assign[p] = t; return True
            for q in range(n):
                if assign[q] == t:
                    if try_assign_from(q, t, seen):
                        assign[p] = t; return True
            # fallback: plain augment
        return False
    def try_assign_from(q, t, seen):
        # move q to another allowed class
        for t2 in poss[q]:
            if t2 == t or t2 in seen: continue
            seen.add(t2)
            if used[t2] < k[t2]:
                used[t2] += 1; used[t] -= 1; assign[q] = t2; return True
            for r in range(n):
                if assign[r] == t2 and try_assign_from(r, t2, seen):
                    used[t2] += 1; used[t] -= 1; assign[q] = t2; return True
        return False
    for p in range(n):
        if not try_assign(p, set()):
            return False
    return True

def prune(items, box, want_tri=True):
    U = box
    n = len(items)
    xs = []; hs = []
    for (i, j, s) in items:
        x = ihalf(ild(isb(U[i], U[j]), ONE))
        h2 = isb(U[i], isq(x))
        if h2[1] < 0: return False
        if h2[0] < 0: h2 = (0, h2[1])
        xs.append(x); hs.append(isq_rt(h2))
    poss = []
    for a in range(n):
        for b in range(a+1, n):
            d2 = ild(isq(isb(xs[a], xs[b])), ild(isq(hs[a]), isq(hs[b])))
            hh = iml(hs[a], hs[b])
            if items[a][2]*items[b][2] > 0: d2 = isb(d2, ild(hh, hh))
            else: d2 = ild(d2, ild(hh, hh))
            if d2[1] <= 0: return False
            p = [t for t in range(3) if d2[0] <= U[t][1] and U[t][0] <= d2[1]]
            if not p: return False
            poss.append(p)
    nA = [0,0,0]; nB = [0,0,0]
    for (i, j, s) in items:
        nA[i] += 1; nB[j] += 1
    k = [9 - nA[t] - nB[t] for t in range(3)]
    if any(c < 0 or c > 15 for c in k): return False
    if not matching_possible(poss, k): return False
    if want_tri:
        pts = [(Z, Z), (ONE, Z)] + list(zip(xs, hs))
        for a in range(8):
            for b in range(a+1, 8):
                for c in range(b+1, 8):
                    ab = dist2iv(pts[a], pts[b]); ac = dist2iv(pts[a], pts[c]); bc = dist2iv(pts[b], pts[c])
                    for (s1, s2, s3) in ((ab, ac, bc), (ac, ab, bc), (bc, ab, ac)):
                        if isqrt_lo(s1) > isqrt_hi(s2) + isqrt_hi(s3): return False
    return True

def region_intersects(box):
    u, v, w = box
    if u[1] <= 0 or w[0] >= D: return False
    if u[0] >= v[1] or v[0] >= w[1] or u[0] >= w[1]: return False
    return True

def bb_case(items, max_nodes=2_000_000, eps_bits=EPS_BITS, want_tri=True):
    stack = [((0, D), (0, D), (0, D))]
    survivors = []
    nodes = 0
    eps = D >> eps_bits
    while stack:
        box = stack.pop()
        nodes += 1
        if nodes > max_nodes:
            return nodes, None
        if not region_intersects(box): continue
        if not prune(items, box, want_tri): continue
        if max(iwidth(b) for b in box) <= eps:
            survivors.append(box); continue
        # split widest dimension
        a = max(range(3), key=lambda t: iwidth(box[t]))
        lo, hi = box[a]
        mid = (lo + hi) // 2
        b1 = list(box); b1[a] = (lo, mid)
        b2 = list(box); b2[a] = (mid, hi)
        stack.append(tuple(b2)); stack.append(tuple(b1))
    return nodes, survivors

def canon(case):
    best = None
    for pi in itertools.permutations(range(3)):
        for swap in (False, True):
            for mir in (False, True):
                img = {}
                for (i, j, s), c in case.items():
                    a, b = pi[i], pi[j]
                    if swap: a, b = b, a
                    ss = -s if mir else s
                    img[(a, b, ss)] = img.get((a, b, ss), 0) + c
                key = tuple(sorted((k, v) for k, v in img.items() if v))
                if best is None or key < best: best = key
    return best

def enumerate_cases():
    seen = set()
    cells = [(i, j) for i in range(3) for j in range(3)]
    def rec(t, rem, cur):
        if t == 9:
            if rem != 0: return
            singles = [c for c, kk in cur if kk == 1]
            for signs in itertools.product((1, -1), repeat=len(singles)):
                case = {}; si = 0
                for (i, j), kk in cur:
                    if kk == 1:
                        case[(i, j, signs[si])] = 1; si += 1
                    elif kk == 2:
                        case[(i, j, 1)] = 1; case[(i, j, -1)] = 1
                seen.add(canon(case))
            return
        i, j = cells[t]
        for kk in range(min(2, rem)+1):
            rec(t+1, rem-kk, cur+([((i, j), kk)] if kk else []))
    rec(0, 6, [])
    return [dict(c) for c in seen]

def items_of(case):
    out = []
    for i in range(3):
        for j in range(3):
            for s in (1, -1):
                out += [(i, j, s)] * case.get((i, j, s), 0)
    return out

if __name__ == "__main__":
    lo = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 200000
    cases = enumerate_cases()
    print("cases:", len(cases), flush=True)
    t0 = time.time()
    for ci in range(lo, min(hi, len(cases))):
        case = cases[ci]
        items = items_of(case)
        nodes, surv = bb_case(items, max_nodes=cap)
        print(f"case {ci}: nodes={nodes} survivors={'CAP' if surv is None else len(surv)}", flush=True)
        if surv:
            for b in surv[:3]:
                print("   box", [(x[0]/D, x[1]/D) for x in b], flush=True)
    print("elapsed", round(time.time()-t0, 1))
