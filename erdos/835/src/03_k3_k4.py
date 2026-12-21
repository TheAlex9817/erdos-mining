#!/usr/bin/env python3
"""Erdos #835 -- exact decisions for k=3 and k=4.

k=3: alpha(J(6,3)) = 4  (max 2-(6,3,1) packing; STS(6) does not exist), and
     C(6,3) = 20 > 4*4, so 4 colors cannot cover 20 vertices: chi > 4.  A direct
     DSATUR search is run as an independent check.
k=4: alpha(J(8,4)) = 14 (S(3,4,8) = AG(3,2) exists), C(8,4) = 5*14, so a
     5-coloring exists iff the 70 4-subsets split into 5 copies of AG(3,2).
     Exhaustive check over all 30 copies (C(30,5) = 142506 selections).
     Structural reduction: fixing a point, the 7 blocks through it of any
     SQS(8) are {point} u (lines of a Fano plane); a 5-partition would give 5
     Fano planes partitioning the 35 triples of 7 points (a large set
     LS(2,3,7)), which is checked exhaustively as well.
"""
import sys, itertools
sys.path.insert(0, 'src')
from common import Family, all_designs, bits

# ---------- k=3 ----------
n, k, colors = 6, 3, 4
fam = Family(n, k)
verts = fam.masks
N = len(verts)
adj = [[j for j in range(N) if j != i and (verts[i] & verts[j]).bit_count() == k - 1] for i in range(N)]

def dsatur(ncolors, node_limit=2_000_000):
    color = [-1] * N
    sat = [set() for _ in range(N)]
    nodes = 0
    def rec(colored):
        nonlocal nodes
        nodes += 1
        if nodes > node_limit:
            raise RuntimeError('node limit')
        if colored == N:
            return True
        best = max((v for v in range(N) if color[v] < 0), key=lambda v: (len(sat[v]), len(adj[v])))
        used = set(c for c in color if c >= 0)
        for c in range(ncolors):
            if c in sat[best]:
                continue
            if c not in used and any(x not in used for x in range(c)):
                continue                      # symmetry: new colors in order
            color[best] = c
            added = []
            for w in adj[best]:
                if color[w] < 0 and c not in sat[w]:
                    sat[w].add(c); added.append(w)
            if rec(colored + 1):
                return True
            for w in added:
                sat[w].remove(c)
            color[best] = -1
        return False
    try:
        ok = rec(0)
    except RuntimeError:
        return None, nodes
    return ok, nodes

ok, nodes = dsatur(colors)
print(f"k=3 DSATUR with {colors} colors: colorable={ok} nodes={nodes} (alpha=4 => 20>4*4 unSAT by counting)")

# ---------- k=4 ----------
n, k = 8, 4
fam = Family(n, k)
designs = all_designs(n, k, k - 1)
print("k=4: copies of S(3,4,8)=AG(3,2):", len(designs))
dm = []
for d in designs:
    m = 0
    for b in d:
        m |= 1 << fam.rank[b]
    dm.append(m)
ALL = (1 << len(fam)) - 1
count = 0
for sel in itertools.combinations(range(len(dm)), 5):
    u = 0
    for i in sel:
        u |= dm[i]
    if u == ALL:
        count += 1
        print("  5-partition found:", sel)
print("k=4: partitions of the 70 4-subsets into 5 copies of AG(3,2):", count)

# ---------- k=4 structural: LS(2,3,7) ----------
f7 = Family(7, 3)
fanos = all_designs(7, 3, 2)
print("Fano planes on 7 points:", len(fanos))
fm = []
for f in fanos:
    m = 0
    for b in f:
        m |= 1 << f7.rank[b]
    fm.append(m)
ALL7 = (1 << len(f7)) - 1
cnt = 0
for sel in itertools.combinations(range(len(fm)), 5):
    u = 0
    for i in sel:
        u |= fm[i]
    if u == ALL7:
        cnt += 1
        print("  LS(2,3,7) found:", sel)
print("large sets LS(2,3,7) (5 disjoint Fano planes partitioning 35 triples):", cnt)

# ---------- verify the reduction SQS(8) <-> Fano, both directions ----------
ok_a = ok_b = True
for d in designs:
    for p in range(8):
        through = [b for b in d if b >> p & 1]
        triples = [frozenset(j for j in range(8) if (b >> j & 1) and j != p) for b in through]
        # Fano: every pair of the 7 points in exactly one triple
        pairs = {}
        for t in triples:
            for pr in itertools.combinations(sorted(t), 2):
                pairs[pr] = pairs.get(pr, 0) + 1
        ok_a &= (len(triples) == 7 and len(pairs) == 21 and all(v == 1 for v in pairs.values()))
# converse: Fano -> SQS with exactly those blocks through a point
P = set(range(7))
for f in fanos:
    blocks = [frozenset({7} | set(bits(t))) for t in f] + [frozenset(P - set(bits(t))) for t in f]
    hit = {}
    for b in blocks:
        for t in itertools.combinations(sorted(b), 3):
            hit[t] = hit.get(t, 0) + 1
    ok_b &= (len(blocks) == 14 and len(hit) == 56 and all(v == 1 for v in hit.values()))
print("reduction check (a) every SQS(8) link is Fano:", ok_a)
print("reduction check (b) every Fano extends to SQS(8) with that link:", ok_b)
