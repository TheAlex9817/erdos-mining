#!/usr/bin/env python3
"""k=6: partition the 924 6-subsets of [12] into 7 copies of W_12
(equivalently a 7-coloring of J(12,6) where every 5-subset's 7 extensions
are rainbow).  The 5040 copies of W_12 are complete (out/w12_copies.txt,
enumerated and verified by src/02_w12_all.py).

Search: exact cover, WLOG W_1 = copies[0] (S_12 is transitive on copies and
the problem is invariant under relabeling), anchor on the smallest uncovered
6-subset, alive-set = copies disjoint from all chosen ones (bitsets)."""
import sys, time, collections
sys.path.insert(0, 'src')
from common import Family

CAP = int(sys.argv[1]) if len(sys.argv) > 1 else 2_000_000

fam = Family(12, 6)
B = len(fam.masks)
copies = []
for line in open('out/w12_copies.txt'):
    m = 0
    for s in line.strip().split(','):
        m |= 1 << fam.rank[int(s)]
    copies.append(m)
D = len(copies)
print("copies:", D)
contain = [0] * B
for i, c in enumerate(copies):
    x = c
    while x:
        low = x & -x
        contain[low.bit_length() - 1] |= 1 << i
        x ^= low
ALL = (1 << D) - 1
FULL = (1 << B) - 1

W1 = copies[0]
prof = collections.Counter()
for c in copies[1:]:
    prof[(c & W1).bit_count()] += 1
print("intersection profile |W' cap W_1|:", sorted(prof.items()))

conflict_cache = {}
def conflict(c):
    r = conflict_cache.get(c)
    if r is None:
        r = 0
        x = c
        while x:
            low = x & -x
            r |= contain[low.bit_length() - 1]
            x ^= low
        conflict_cache[c] = r
    return r

nodes = 0
def search(alive, remaining, chosen):
    global nodes
    nodes += 1
    if remaining == 0:
        return chosen
    if nodes > CAP:
        raise RuntimeError('cap')
    e = (remaining & -remaining).bit_length() - 1
    cands = alive & contain[e]
    while cands:
        low = cands & -cands
        c = low.bit_length() - 1
        cands ^= low
        r = search(alive & ~conflict(c), remaining & ~copies[c], chosen + [c])
        if r is not None:
            return r
    return None

t0 = time.time()
try:
    sol = search(ALL & ~conflict(W1), FULL & ~W1, [0])
    print("SOLUTION:", sol)
    if sol is not None:
        u = 0
        for c in sol:
            assert u & copies[c] == 0
            u |= copies[c]
        assert u == FULL and len(set(sol)) == 7
        print("solution verified: 7 pairwise disjoint copies covering all 924 blocks")
except RuntimeError:
    print("node cap reached without decision")
print("nodes:", nodes, "time:", round(time.time() - t0, 2), "s")
