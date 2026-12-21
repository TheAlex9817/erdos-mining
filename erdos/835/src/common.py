#!/usr/bin/env python3
"""Shared exact-combinatorics utilities for the Erdos #835 work (pure stdlib)."""
from itertools import combinations


def popcount(x):
    return bin(x).count("1")


def bits(x):
    out = []
    i = 0
    while x:
        if x & 1:
            out.append(i)
        x >>= 1
        i += 1
    return out


def masks_of(mask, k):
    """All k-subsets of the point mask `mask`, as point masks."""
    pts = bits(mask)
    return [sum(1 << i for i in c) for c in combinations(pts, k)]


class Family:
    """All k-subsets of range(n): point masks + rank lookup."""

    def __init__(self, n, k):
        self.n, self.k = n, k
        self.masks = [sum(1 << i for i in c) for c in combinations(range(n), k)]
        self.rank = {m: i for i, m in enumerate(self.masks)}

    def __len__(self):
        return len(self.masks)


def exact_covers(universe, sets, max_covers=None):
    """Algorithm X. universe: element bitmask; sets: list of element masks.
    Yields tuples of set indices forming an exact cover of universe."""
    sets = list(sets)
    cover = {e: [i for i, s in enumerate(sets) if (s >> e) & 1] for e in bits(universe)}
    count = 0

    def rec(remaining, chosen):
        nonlocal count
        if max_covers is not None and count >= max_covers:
            return
        if remaining == 0:
            count += 1
            yield tuple(chosen)
            return
        best = None
        r = remaining
        while r:
            e = (r & -r).bit_length() - 1
            r &= r - 1
            cand = [i for i in cover[e] if sets[i] & remaining == sets[i]]
            if best is None or len(cand) < len(best[1]):
                best = (e, cand)
                if not cand:
                    break
        if best is None:
            return
        for i in best[1]:
            yield from rec(remaining & ~sets[i], chosen + [i])

    yield from rec(universe, [])


def is_design(blocks, t, k, v):
    """True iff blocks (point masks, each of size k) form an S(t,k,v) on range(v)."""
    hit = {}
    for b in blocks:
        if popcount(b) != k:
            return False, f"block size {popcount(b)} != {k}"
        for tsub in masks_of(b, t):
            if tsub in hit:
                return False, f"t-subset {bits(tsub)} repeated"
            hit[tsub] = b
    for tsub in masks_of((1 << v) - 1, t):
        if tsub not in hit:
            return False, f"t-subset {bits(tsub)} uncovered"
    return True, None


def all_designs(n, k, t, max_covers=None):
    """All S(t,k,n) on range(n) as sorted tuples of block point masks."""
    fam = Family(n, k)
    tfam = Family(n, t)
    sets = []
    for m in fam.masks:
        s = 0
        for tsub in masks_of(m, t):
            s |= 1 << tfam.rank[tsub]
        sets.append(s)
    universe = (1 << len(tfam)) - 1
    return [tuple(sorted(fam.masks[i] for i in cov))
            for cov in exact_covers(universe, sets, max_covers=max_covers)]
