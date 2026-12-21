"""Independent re-verification of the k=6 conclusion using plain Python sets
(no bit tricks).  Reads out/w12_copies.txt (provably complete, see
02_w12_all.py) and checks:
  * intersection profile with copy 0
  * among all copies disjoint from copy 0, every pair intersects
    => no three pairwise disjoint copies of W_12 exist
    => no partition of the 924 blocks into 7 copies exists
       (a 7-coloring would need 7 pairwise disjoint copies).
"""
lines = [l.strip() for l in open('out/w12_copies.txt')]
copies = [frozenset(map(int, l.split(','))) for l in lines]
print("copies:", len(copies), "distinct:", len(set(copies)))
assert len(copies) == 5040
# every copy is a 5-(12,6,1) design
from itertools import combinations
mask2t = lambda b: tuple(i for i in range(12) if b >> i & 1)
pts = range(12)
all5 = set(combinations(pts, 5))
ok = True
for c in copies:
    hit = set()
    for b in c:
        for t in combinations(mask2t(b), 5):
            if t in hit: ok = False
            hit.add(t)
    ok &= (hit == all5)
print("every copy is S(5,6,12):", ok)
W0 = copies[0]
prof = {}
for c in copies[1:]:
    m = len(c & W0)
    prof[m] = prof.get(m, 0) + 1
print("profile:", sorted(prof.items()), "sum:", sum(prof.values()))
dis = [c for c in copies if not (c & W0)]
print("copies disjoint from copy 0:", len(dis))
bad = 0
for i in range(len(dis)):
    for j in range(i):
        if not (dis[i] & dis[j]):
            bad += 1
print("pairs of disjoint copies that are themselves disjoint:", bad)
