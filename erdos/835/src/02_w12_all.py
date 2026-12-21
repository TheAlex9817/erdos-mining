#!/usr/bin/env python3
"""All copies of W_12 = S(5,6,12) on 12 points, provably complete.

Method: build ONE copy W (Algorithm X exact cover of the 792 5-subsets by
6-subsets).  Any other copy is pi(W) for some pi in S_12 (both are 5-designs
on the same point set, so an isomorphism pi exists).  Hence the full set is
the orbit of W under S_12, computed as the closure of {W} under a generating
set of S_12 (a transposition and a 12-cycle).  Closure under generators is
verified exhaustively, so the list is complete.
"""
import sys, time
sys.path.insert(0, 'src')
from common import Family, masks_of, exact_covers, is_design

N, K, T = 12, 6, 5
fam = Family(N, K)
tfam = Family(N, T)
sets = []
for m in fam.masks:
    s = 0
    for t in masks_of(m, T):
        s |= 1 << tfam.rank[t]
    sets.append(s)
one = next(exact_covers((1 << len(tfam)) - 1, sets))
W = frozenset(fam.masks[i] for i in one)
print("one W_12 is a design:", is_design(W, T, K, N))
print("blocks:", len(W))

block_index = {m: i for i, m in enumerate(fam.masks)}

def perm_of(p):
    # image index of each 6-subset under point permutation p
    img = [0] * len(fam.masks)
    for m, i in block_index.items():
        mm = 0
        for q in range(N):
            if m >> q & 1:
                mm |= 1 << p[q]
        img[i] = block_index[mm]
    return img

gens = []
p = list(range(N)); p[0], p[1] = p[1], p[0]           # transposition (0 1)
gens.append(perm_of(p))
p = [(i - 1) % N for i in range(N)]                    # 12-cycle i -> i-1
gens.append(perm_of(p))

def as_mask(copy):
    m = 0
    for b in copy:
        m |= 1 << block_index[b]
    return m

def apply(img, m):
    out = 0
    x = m
    while x:
        low = x & -x
        out |= 1 << img[low.bit_length() - 1]
        x ^= low
    return out

t0 = time.time()
seen = {as_mask(W)}
frontier = list(seen)
while frontier:
    nf = []
    for m in frontier:
        for g in gens:
            im = apply(g, m)
            if im not in seen:
                seen.add(im); nf.append(im)
    frontier = nf
print("copies found:", len(seen), " time:", round(time.time() - t0, 2), "s")
closed = all(apply(g, m) in seen for m in seen for g in gens)
print("closed under generators (=> complete):", closed)

masks = sorted(seen)
with open('out/w12_copies.txt', 'w') as f:
    for m in masks:
        bl = [fam.masks[i] for i in range(len(fam.masks)) if m >> i & 1]
        f.write(",".join(map(str, bl)) + "\n")
print("all entries are S(5,6,12):", all(is_design(frozenset(fam.masks[i] for i in range(len(fam.masks)) if m >> i & 1), T, K, N)[0] for m in masks))
