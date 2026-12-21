#!/usr/bin/env python3
"""Exact B&B v2: adds geometric-rigidity prunes.

Additional sound prunes (all necessary conditions for a genuine solution):
 * for one class t, no four points can be pairwise forced into class t
   (four pairwise equidistant points do not exist in the plane);
 * no six-pair at distance exactly 1 (the pair AB is the unique 1-pair);
 * no two points at distance exactly 0.
"forced into class t" = the pair's squared-distance interval meets only the
interval of class t.
"""
import sys, time
from bb132 import (D, ONE, Z, ild, isb, iml, isq, isq_rt, ihalf, iwidth,
                   matching_possible, region_intersects, enumerate_cases,
                   items_of, canon)

def prune2(items, box, want_tri=True):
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
            if d2[0] == D and d2[1] == D: return False   # distance exactly 1
            p = [t for t in range(3) if d2[0] <= U[t][1] and U[t][0] <= d2[1]]
            if not p: return False
            poss.append((a, b, p))
    nA = [0,0,0]; nB = [0,0,0]
    for (i, j, s) in items:
        nA[i] += 1; nB[j] += 1
    k = [9 - nA[t] - nB[t] for t in range(3)]
    if any(c < 0 or c > 15 for c in k): return False
    if not matching_possible([p for _,_,p in poss], k): return False
    # K4-at-one-class prune (four pairwise equidistant points are impossible)
    for t in range(3):
        adj = {v: set() for v in range(n)}
        for a, b, p in poss:
            if p == [t]:
                adj[a].add(b); adj[b].add(a)
        # K4 detection
        for a in range(n):
            for b in adj[a]:
                if b <= a: continue
                common = adj[a] & adj[b]
                for c in common:
                    if c <= b: continue
                    for d in common:
                        if d <= c: continue
                        if d in adj[c]:
                            return False
    if want_tri:
        pts = [(Z, Z), (ONE, Z)] + list(zip(xs, hs))
        from bb132 import dist2iv, isqrt_lo, isqrt_hi
        for a in range(8):
            for b in range(a+1, 8):
                for c in range(b+1, 8):
                    ab = dist2iv(pts[a], pts[b]); ac = dist2iv(pts[a], pts[c]); bc = dist2iv(pts[b], pts[c])
                    for (s1, s2, s3) in ((ab, ac, bc), (ac, ab, bc), (bc, ab, ac)):
                        if isqrt_lo(s1) > isqrt_hi(s2) + isqrt_hi(s3): return False
    return True

def bb_case2(items, max_nodes=2_000_000, eps_bits=40):
    stack = [((0, D), (0, D), (0, D))]
    survivors = []
    nodes = 0
    eps = D >> eps_bits
    while stack:
        box = stack.pop()
        nodes += 1
        if nodes > max_nodes: return nodes, None
        if not region_intersects(box): continue
        if not prune2(items, box): continue
        if max(iwidth(b) for b in box) <= eps:
            survivors.append(box); continue
        a = max(range(3), key=lambda t: iwidth(box[t]))
        lo, hi = box[a]; mid = (lo + hi) // 2
        b1 = list(box); b1[a] = (lo, mid)
        b2 = list(box); b2[a] = (mid, hi)
        stack.append(tuple(b2)); stack.append(tuple(b1))
    return nodes, survivors

if __name__ == "__main__":
    targets = [2, 11, 22, 26, 36, 71, 73, 158, 238, 257, 300, 404, 421, 472, 530,
               615, 617, 638, 690, 821, 832, 841, 851, 858, 864]
    cases = enumerate_cases()
    t0 = time.time()
    for ci in targets:
        items = items_of(cases[ci])
        nodes, surv = bb_case2(items, max_nodes=400000)
        print(f"case {ci}: nodes={nodes} survivors={'CAP' if surv is None else len(surv)}", flush=True)
    print("elapsed", round(time.time()-t0,1))
