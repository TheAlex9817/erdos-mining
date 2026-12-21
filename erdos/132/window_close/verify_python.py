#!/usr/bin/env python3
"""Independent check, pure Python, with the reference engine ../window/lens.py
(integer fixed point D = 2^64, no C code): re-run the 128 undecided cases with
the two-distance clique prune added on top of lens.prune, in this script.

If every case finishes with 0 undecided boxes, the 128 cases are decided by the
reference arithmetic itself, independently of lensc.c.
"""
import sys
from itertools import combinations
sys.path.insert(0, "../window")
import lens

CAP = 20000000
EPS = 40
TARGET = [11, 11, 11, 11]

def parse(path):
    out = []
    for line in open(path):
        v = list(map(int, line.split()))
        if v: out.append([tuple(v[3*t:3*t+3]) for t in range(len(v)//3)])
    return out

def poss_sets(items, box):
    pi = lens.point_intervals(items, box)
    if pi is None: return None
    U, xs, hs, pts = pi
    V = 2 + len(items)
    poss = {}
    for t in range(V):
        for s in range(t+1, V):
            if t == 0 and s == 1: continue
            d2 = lens.dist2iv(pts[t], pts[s])
            poss[(t, s)] = [q for q in range(len(U)) if d2[0] <= U[q][1] and U[q][0] <= d2[1]]
    return poss

def two_class_clique(poss, V, ncls=4, need=6):
    for t1 in range(ncls):
        for t2 in range(t1, ncls):
            for S in combinations(range(V), need):
                ok = True
                for a, b in combinations(S, 2):
                    if (a, b) == (0, 1): continue
                    if not set(poss[(a, b)]) <= {t1, t2}: ok = False; break
                if ok: return (t1, t2, S)
    return None

def bb(items, cap=CAP, eps_bits=EPS):
    dim = len(TARGET)
    stack = [tuple((0, lens.D) for _ in range(dim))]
    nodes = kills = surv = 0
    eps = lens.D >> eps_bits
    while stack:
        box = stack.pop()
        nodes += 1
        if nodes > cap: return nodes, kills, surv, True
        if not lens.prune(items, box, TARGET): continue
        poss = poss_sets(items, box)
        if poss is not None and two_class_clique(poss, 2 + len(items)):
            kills += 1
            continue
        if max(lens.iwidth(b) for b in box) <= eps:
            surv += 1; continue
        a = max(range(dim), key=lambda t: lens.iwidth(box[t]))
        lo, hi = box[a]; mid = (lo + hi)//2
        if mid <= lo or mid >= hi:
            surv += 1; continue
        b1 = list(box); b1[a] = (lo, mid)
        b2 = list(box); b2[a] = (mid, hi)
        stack.append(tuple(b2)); stack.append(tuple(b1))
    return nodes, kills, surv, False

def main():
    cases = parse("cases_undecided.txt")
    tn = tk = ts = 0
    for ci, items in enumerate(cases):
        nodes, kills, surv, capped = bb(items)
        tn += nodes; tk += kills; ts += surv
        print(f"case {ci:3d}: nodes={nodes:6d} clique_kills={kills:5d} survivors={surv} capped={int(capped)}", flush=True)
        if capped or surv: print("  NOT DECIDED", ci, flush=True)
    print(f"TOTAL 128 cases: nodes={tn} clique_kills={tk} survivors={ts}", flush=True)
    print("ALL 128 CASES DECIDED" if ts == 0 else "SOME CASES UNDECIDED", flush=True)

if __name__ == "__main__":
    main()
