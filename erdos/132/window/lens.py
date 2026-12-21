#!/usr/bin/env python3
"""Lens certificate for Erdos #132, general even n = 2k (k >= 3).

Reduction (Theorem A of ../structural/README.md): a counterexample with
n = 2k points has k distance classes, the diameter class with exactly ONE
pair and every other class with exactly n+1 = 2k+1 pairs.
Normalise the diametral pair to A=(0,0), B=(1,0).  Every other point P lies
in the lens |PA|,|PB| <= 1 and |PA|^2, |PB|^2 are two of the k-1 remaining
squared classes u_0 < ... < u_{k-2}, all in (0,1).
Label of P: (i,j,s) with |PA|^2 = u_i, |PB|^2 = u_j, s = sign(y);
P = (x, s*h), x = (u_i-u_j+1)/2, h^2 = u_i - x^2.
Same label => mirror pair, so every label is used at most twice.
A *case* is a set of n-2 = 2k-2 items (at most one per label+sign).

All arithmetic is exact fixed point, denominator D = 2^64, outward rounding.
"""
import sys, itertools, time
from math import isqrt

K_BITS = 64
D = 1 << K_BITS
Z = (0, 0)
ONE = (D, D)

def ild(a, b): return (a[0]+b[0], a[1]+b[1])
def isb(a, b): return (a[0]-b[1], a[1]-b[0])
def iml(a, b):
    p0 = a[0]*b[0]; p1 = a[0]*b[1]; p2 = a[1]*b[0]; p3 = a[1]*b[1]
    return (min(p0,p1,p2,p3)//D, -((-max(p0,p1,p2,p3))//D))
def isq(a):
    if a[0] >= 0: return (a[0]*a[0]//D, -((-a[1]*a[1])//D))
    if a[1] <= 0: return (a[1]*a[1]//D, -((-a[0]*a[0])//D))
    m = max(a[0]*a[0], a[1]*a[1])
    return (0, -((-m)//D))
def isq_rt(a):
    lo = isqrt(max(a[0],0)*D); hi = isqrt(max(a[1],0)*D)
    if hi*hi < a[1]*D: hi += 1
    return (lo, hi)
def ihalf(a): return (a[0]//2, -((-a[1])//2))
def iwidth(a): return a[1]-a[0]
def isqrt_lo(a): return isqrt(max(a[0],0)*D)
def isqrt_hi(a):
    h = isqrt(max(a[1],0)*D)
    if h*h < a[1]*D: h += 1
    return h

# ---------------------------------------------------------------- cases ----
def first_occ(case):
    """Relabel classes by order of first appearance in scan order."""
    mp = {}
    out = []
    for (i,j,s) in sorted(case):
        for idx in (i,j):
            if idx not in mp: mp[idx] = len(mp)
        out.append((mp[i], mp[j], s))
    return tuple(sorted(out))

def canon_key(case):
    """Orbit key: min first-occurrence form over id, A<->B, mirror, both."""
    sw = tuple(sorted((j,i,s) for (i,j,s) in case))
    mi = tuple(sorted((i,j,-s) for (i,j,s) in case))
    swmi = tuple(sorted((j,i,-s) for (i,j,s) in case))
    return min(first_occ(c) for c in (case, sw, mi, swmi))

def enumerate_cases(k, target=None):
    """A covering set of full cases for the gauge group
    (S_{k-1} on classes) x (A<->B) x (mirror y->-y): every orbit has at
    least one representative (classes are normalised by first appearance,
    which is idempotent).  It is not necessarily a set of orbit
    representatives: the final key only minimises over the remaining four
    elements, so an orbit may appear more than once (harmless, only slower).
    target: optional per-class pair budgets for the monotone prune
    a_t + b_t <= target[t]."""
    nc = k-1
    cells = [(i,j) for i in range(nc) for j in range(nc)]
    need = 2*k-2
    if target is None: target = [2*k+1]*nc
    out = set()
    a = [0]*nc; b = [0]*nc
    seen = [False]*nc
    state = {"nseen": 0}
    items = []
    def rec(q, rem, sign_fixed):
        if rem == 0:
            out.add(canon_key(tuple(items)))
            return
        if q == len(cells): return
        if rem > 2*(len(cells)-q): return
        i, j = cells[q]
        for c in range(0, min(2, rem)+1):
            if c and a[i]+c > target[i]: continue
            if c and b[j]+c > target[j]: continue
            newly = []
            ok = True
            nn = state["nseen"]
            if c:
                for idx in (i, j):
                    if not seen[idx] and idx not in newly:
                        if idx != nn: ok = False; break
                        newly.append(idx); nn += 1
            if not ok: continue
            for idx in newly: seen[idx] = True
            old = state["nseen"]; state["nseen"] = nn
            a[i] += c; b[j] += c
            if c == 0:
                rec(q+1, rem, sign_fixed)
            elif c == 2:
                items.append((i,j,1)); items.append((i,j,-1))
                rec(q+1, rem-2, sign_fixed)
                items.pop(); items.pop()
            else:
                for s in (1,-1):
                    items.append((i,j,s))
                    rec(q+1, rem-1, sign_fixed)
                    items.pop()
            a[i] -= c; b[j] -= c
            state["nseen"] = old
            for idx in newly: seen[idx] = False
    rec(0, need, False)
    return sorted(out)

# ------------------------------------------------------------- burnside ----
def burnside_orbits(k):
    """Independent orbit count of all (2k-2)-subsets of labels under the
    full gauge group, by Burnside."""
    nc = k-1
    need = 2*k-2
    pos = [(i,j,s) for i in range(nc) for j in range(nc) for s in (1,-1)]
    total = 0
    nperm = 0
    for pi in itertools.permutations(range(nc)):
        for swap in (False, True):
            for mir in (False, True):
                nperm += 1
                seen = set(); cyc = []
                for p0 in pos:
                    if p0 in seen: continue
                    L = 0; cur = p0
                    while cur not in seen:
                        seen.add(cur); L += 1
                        i, j, s = cur
                        a, b2 = pi[i], pi[j]
                        if swap: a, b2 = b2, a
                        if mir: s = -s
                        cur = (a, b2, s)
                    cyc.append(L)
                dp = [0]*(need+1); dp[0] = 1
                for L in cyc:
                    nd = dp[:]
                    for t in range(L, need+1): nd[t] += dp[t-L]
                    dp = nd
                total += dp[need]
    assert total % nperm == 0
    return total // nperm

# --------------------------------------------------------------- pruning ----
def matching(poss, cap):
    """Bipartite b-matching: every pair to one allowed class, class t used
    exactly cap[t] times (Kuhn augmenting paths with capacities)."""
    n = len(poss)
    if sum(cap) != n: return False
    cap = list(cap)
    assign = [-1]*n
    def aug(p, seen):
        for t in poss[p]:
            if t in seen: continue
            seen.add(t)
            if cap[t] > 0:
                cap[t] -= 1; assign[p] = t; return True
            for q in range(n):
                if assign[q] == t and aug(q, seen):
                    assign[p] = t; return True
        return False
    for p in range(n):
        if not aug(p, set()): return False
    return True

def dist2iv(p, q):
    dx = isb(p[0], q[0]); dy = isb(p[1], q[1])
    return ild(isq(dx), isq(dy))

def point_intervals(items, box):
    U = list(box)
    xs = []; hs = []
    for (i,j,s) in items:
        x = ihalf(ild(isb(U[i], U[j]), ONE))
        h2 = isb(U[i], isq(x))
        if h2[1] < 0: return None
        if h2[0] < 0: h2 = (0, h2[1])
        xs.append(x); hs.append(isq_rt(h2))
    pts = [(Z, Z), (ONE, Z)]
    for t in range(len(items)):
        if items[t][2] > 0: pts.append((xs[t], hs[t]))
        else: pts.append((xs[t], (-hs[t][1], -hs[t][0])))
    return U, xs, hs, pts

def prune(items, box, target, forbid_unit=True, extra=(), want_tri=True, want_cm=False):
    nc = len(box)
    pi = point_intervals(items, box)
    if pi is None: return False
    U, xs, hs, pts = pi
    n = len(items)
    nA = [0]*nc; nB = [0]*nc
    for (i,j,s) in items:
        nA[i] += 1; nB[j] += 1
    Uall = U + [e[0] for e in extra]
    cnt = [target[t]-nA[t]-nB[t] for t in range(nc)] + [e[1] for e in extra]
    if any(c < 0 for c in cnt): return False
    for t in range(nc):
        if U[t][1] <= 0 or U[t][0] >= D: return False
        if forbid_unit and U[t][0] >= D: return False
    if sum(cnt) != n*(n-1)//2: return False
    V = 2+n
    poss = {}
    for t in range(V):
        for s2 in range(t+1, V):
            if t == 0 and s2 == 1: continue
            d2 = dist2iv(pts[t], pts[s2])
            if s2 >= 2:
                if d2[1] <= 0: return False
                if forbid_unit and d2[0] >= D: return False
            p = [q for q in range(len(Uall)) if d2[0] <= Uall[q][1] and Uall[q][0] <= d2[1]]
            if not p: return False
            poss[(t, s2)] = p
    six = [poss[(t, s2)] for t in range(2, V) for s2 in range(t+1, V)]
    if not matching(six, cnt): return False
    for q in range(len(Uall)):
        adj = [set() for _ in range(V)]
        for (t, s2), p in poss.items():
            if p == [q]:
                adj[t].add(s2); adj[s2].add(t)
        for a in range(V):
            for b in adj[a]:
                if b <= a: continue
                common = adj[a] & adj[b]
                if len(common) > 2: return False
                cl = [c for c in common if c > b]
                for ii in range(len(cl)):
                    for jj in range(ii+1, len(cl)):
                        if cl[jj] in adj[cl[ii]]: return False
    if want_tri:
        for a in range(V):
            for b in range(a+1, V):
                for c in range(b+1, V):
                    dab = dist2iv(pts[a], pts[b])
                    dac = dist2iv(pts[a], pts[c])
                    dbc = dist2iv(pts[b], pts[c])
                    for (s1, s2, s3) in ((dab, dac, dbc), (dac, dab, dbc), (dbc, dab, dac)):
                        if isqrt_lo(s1) > isqrt_hi(s2) + isqrt_hi(s3): return False
    if want_cm:
        if not cm_prune(pts, quads_of(V)): return False
    return True

def bb_case(items, target, cap=400000, eps_bits=40, forbid_unit=True, extra=(), want_cm=False):
    dim = len(target)
    stack = [tuple((0, D) for _ in range(dim))]
    survivors = []
    nodes = 0
    eps = D >> eps_bits
    while stack:
        box = stack.pop()
        nodes += 1
        if nodes > cap: return nodes, None
        if not prune(items, box, target, forbid_unit=forbid_unit, extra=extra, want_cm=want_cm): continue
        if max(iwidth(b) for b in box) <= eps:
            survivors.append(box); continue
        a = max(range(dim), key=lambda t: iwidth(box[t]))
        lo, hi = box[a]; mid = (lo+hi)//2
        if mid <= lo or mid >= hi:
            survivors.append(box); continue
        b1 = list(box); b1[a] = (lo, mid)
        b2 = list(box); b2[a] = (mid, hi)
        stack.append(tuple(b2)); stack.append(tuple(b1))
    return nodes, survivors

# ------------------------------------------------------- Cayley-Menger ----
def cm4(pts, a, b, c, d):
    """Interval of det of the 3x3 Gram matrix of b-a, c-a, d-a.
    It must contain 0 for four points in the plane."""
    def dd(p, q): return dist2iv(pts[p], pts[q])
    dab = dd(a,b); dac = dd(a,c); dad = dd(a,d)
    dbc = dd(b,c); dbd = dd(b,d); dcd = dd(c,d)
    def h(s): return ihalf(s)
    g11 = dab; g22 = dac; g33 = dad
    g12 = h(ild(dab, isb(dac, dbc)))
    g13 = h(ild(dab, isb(dad, dbd)))
    g23 = h(ild(dac, isb(dad, dcd)))
    t1 = iml(iml(g11, g22), g33)
    t2 = iml(iml(g12, g13), g23)
    t2 = ild(t2, t2)
    t3 = iml(g11, isq(g23))
    t4 = iml(g22, isq(g13))
    t5 = iml(g33, isq(g12))
    det = isb(ild(t1, t2), ild(t3, ild(t4, t5)))
    return det, (g11, g22, g33, g12, g13, g23)

def cm_prune(pts, quads):
    for (a,b,c,d) in quads:
        det, g = cm4(pts, a, b, c, d)
        if det[0] > 0 or det[1] < 0: return False
        for (x, y, z) in ((g[0],g[1],g[3]), (g[0],g[2],g[4]), (g[1],g[2],g[5])):
            m = isb(iml(x, y), isq(z))
            if m[1] < 0: return False
    return True

_QUADS = {}
def quads_of(V, cap=None):
    if (V, cap) in _QUADS: return _QUADS[(V, cap)]
    out = []
    for a in range(V):
        for b in range(a+1, V):
            for c in range(b+1, V):
                for d in range(c+1, V):
                    out.append((a,b,c,d))
                    if cap and len(out) >= cap:
                        _QUADS[(V, cap)] = out
                        return out
    _QUADS[(V, cap)] = out
    return out
