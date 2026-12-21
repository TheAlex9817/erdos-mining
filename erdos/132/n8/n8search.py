#!/usr/bin/env python3
"""Exact B&B v3: geometric-rigidity prunes on all eight points.

Sound prunes (necessary conditions at a genuine solution):
 * interval intersection: each pair's squared distance interval meets the
   interval of at least one class; no pair at distance exactly 1 (AB is the
   unique 1-pair); no pair at distance exactly 0;
 * count matching: the six-pair class counts are k_t = 9-nA_t-nB_t;
 * rigidity: in the graph of pairs FORCED into one class t (their interval
   meets only class t), four pairwise adjacent points are impossible (max
   equidistant set in the plane has 3 points), and for every edge XY the
   common neighbours are at most 2 (two circles meet in at most 2 points);
 * triangle inequality on distance intervals.
"""
import sys, time, itertools
from n8core import (D, ONE, Z, ild, isb, iml, isq, isq_rt, ihalf, iwidth, EPS_BITS,
                   matching_possible, region_intersects, enumerate_cases,
                   items_of, dist2iv, isqrt_lo, isqrt_hi)

def matching2(poss, k):
    """Correct bipartite b-matching: each pair to one allowed class, class
    t used exactly k[t] times.  Kuhn augmenting paths with capacities."""
    n = len(poss)
    if sum(k) != n:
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

def prune3(items, box, want_tri=True, target=(9, 9, 9), forbid_unit=True, extra=()):
    U = box
    n = 6
    xs = []; hs = []
    for (i, j, s) in items:
        x = ihalf(ild(isb(U[i], U[j]), ONE))
        h2 = isb(U[i], isq(x))
        if h2[1] < 0: return False
        if h2[0] < 0: h2 = (0, h2[1])
        xs.append(x); hs.append(isq_rt(h2))
    nA = [0,0,0]; nB = [0,0,0]
    for (i, j, s) in items:
        nA[i] += 1; nB[j] += 1
    U = list(U) + [e[0] for e in extra]
    k = [target[t] - nA[t] - nB[t] for t in range(3)] + [e[1] for e in extra]
    if any(c < 0 or c > 15 for c in k): return False
    # 8 vertices: 0=A, 1=B, 2..7 = items
    V = 8
    poss = {}
    for t in range(V):
        for s in range(t+1, V):
            if t == 0 and s == 1:
                continue   # AB is the fixed 1-pair: it is not a class distance
            elif t == 0:
                d2 = U[items[s-2][0]]
            elif t == 1:
                d2 = U[items[s-2][1]]
            else:
                a, b = t-2, s-2
                d2 = ild(isq(isb(xs[a], xs[b])), ild(isq(hs[a]), isq(hs[b])))
                hh = iml(hs[a], hs[b])
                if items[a][2]*items[b][2] > 0: d2 = isb(d2, ild(hh, hh))
                else: d2 = ild(d2, ild(hh, hh))
                if d2[1] <= 0: return False
                if forbid_unit and d2[0] == D and d2[1] == D: return False
            p = [q for q in range(len(U)) if d2[0] <= U[q][1] and U[q][0] <= d2[1]]
            if not p: return False
            poss[(t, s)] = p
    # six-pair matching
    sixpairs = [poss[(t, s)] for t in range(2, V) for s in range(t+1, V)]
    if not matching2(sixpairs, k): return False
    # rigidity per class
    for q in range(3):
        adj = [set() for _ in range(V)]
        for (t, s), p in poss.items():
            if p == [q]:
                adj[t].add(s); adj[s].add(t)
        # K4
        for a in range(V):
            for b in adj[a]:
                if b <= a: continue
                common = adj[a] & adj[b]
                for c in common:
                    if c <= b: continue
                    for d in common:
                        if d <= c: continue
                        if d in adj[c]: return False
        # common neighbours of an edge <= 2
        for a in range(V):
            for b in adj[a]:
                if b <= a: continue
                if len(adj[a] & adj[b]) > 2: return False
    if want_tri:
        pts = [(Z, Z), (ONE, Z)] + list(zip(xs, hs))
        for a in range(V):
            for b in range(a+1, V):
                for c in range(b+1, V):
                    ab = dist2iv(pts[a], pts[b]); ac = dist2iv(pts[a], pts[c]); bc = dist2iv(pts[b], pts[c])
                    for (s1, s2, s3) in ((ab, ac, bc), (ac, ab, bc), (bc, ab, ac)):
                        if isqrt_lo(s1) > isqrt_hi(s2) + isqrt_hi(s3): return False
    return True

def bb_case(items, cap=2_000_000, eps_bits=40, target=(9, 9, 9), forbid_unit=True, extra=()):
    stack = [((0, D), (0, D), (0, D))]
    survivors = []
    nodes = 0
    eps = D >> eps_bits
    while stack:
        box = stack.pop()
        nodes += 1
        if nodes > cap: return nodes, None
        if not (box[0][1] > 0 and box[1][1] > 0 and box[2][1] > 0 and box[0][0] < D and box[1][0] < D and box[2][0] < D): continue
        if not prune3(items, box, target=target, forbid_unit=forbid_unit, extra=extra): continue
        if max(iwidth(b) for b in box) <= eps:
            survivors.append(box); continue
        a = max(range(3), key=lambda t: iwidth(box[t]))
        lo, hi = box[a]; mid = (lo + hi) // 2
        b1 = list(box); b1[a] = (lo, mid)
        b2 = list(box); b2[a] = (mid, hi)
        stack.append(tuple(b2)); stack.append(tuple(b1))
    return nodes, survivors

if __name__ == "__main__":
    lo = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else 870
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 400000
    eps_bits = int(sys.argv[4]) if len(sys.argv) > 4 else EPS_BITS
    cases = enumerate_cases()
    print(f"cases: {len(cases)}  eps_bits: {eps_bits}  cap: {cap}", flush=True)
    t0 = time.time()
    nsurv = 0
    for ci in range(lo, min(hi, len(cases))):
        items = items_of(cases[ci])
        nodes, surv = bb_case(items, cap=cap, eps_bits=eps_bits)
        if surv is None or surv:
            nsurv += 1
            print(f"case {ci}: nodes={nodes} survivors={'CAP' if surv is None else len(surv)}", flush=True)
            if surv:
                for b in surv[:2]:
                    print("   box", [(x[0]/D, x[1]/D) for x in b], flush=True)
        if ci % 100 == 99: print("progress", ci, flush=True)
    print("cases with survivors:", nsurv, "elapsed", round(time.time()-t0,1))

def burnside_orbits():
    """Independent count of case orbits under the 24-element gauge group."""
    pos = [(i, j, s) for i in range(3) for j in range(3) for s in (1, -1)]
    total = 0
    for pi in itertools.permutations(range(3)):
        for swap in (False, True):
            for mir in (False, True):
                seen = set(); cyc = []
                for p in pos:
                    if p in seen: continue
                    L = 0; cur = p
                    while cur not in seen:
                        seen.add(cur); L += 1
                        img = {}
                        i, j, s = cur
                        a, b = pi[i], pi[j]
                        if swap: a, b = b, a
                        if mir: s = -s
                        img[(a, b, s)] = 1
                        cur = next(iter(img))
                    cyc.append(L)
                dp = [0] * 7; dp[0] = 1
                for L in cyc:
                    nd = dp[:]
                    for t in range(L, 7): nd[t] += dp[t - L]
                    dp = nd
                total += dp[6]
    return total // 24

matching_possible = matching2
