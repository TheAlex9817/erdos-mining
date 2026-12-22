#!/usr/bin/env python3
"""Exact window statistics of subsets of the listed maximal k-distance sets.

Coordinates are the ones saved in ../structural_fix/results/maximal_sets.txt
(triangular lattice, squared distance a^2 + a b + b^2).  For each set the saved
multiplicity profile is verified, then ALL subsets with one or two points
fewer are scanned with exact (n,k,R,N,s) and:
  * W-FALSE counts subsets violating W (N <= max(s,0));
  * onerare counts subsets with exactly one rare class (a counterexample);
  * lens counts subsets with the forced even lens profile (1,n+1,...,n+1).

Run: python3 scripts/subsets.py
"""
from itertools import combinations

from exactlib import classify, convex_position, sq_profile, tri_profile


SETS = [
    ("12-point 5-distance", [(-2, 0), (-2, 1), (-2, 2), (-1, -1), (-1, 0), (-1, 1),
                             (-1, 2), (0, -1), (0, 0), (0, 1), (1, -1), (1, 0)],
     (24, 15, 12, 12, 3)),
    ("13-point 6-distance", [(-2, 1), (-1, -1), (-1, 0), (-1, 1), (-1, 2), (0, -1),
                             (0, 0), (0, 1), (1, -2), (1, -1), (1, 0), (1, 1),
                             (2, -1)], (24, 18, 15, 12, 6, 3)),
    ("9-point 4-distance A", [(-2, 0), (-2, 1), (-2, 2), (-1, -1), (-1, 0), (-1, 1),
                              (0, -1), (0, 0), (0, 1)], (16, 9, 7, 4)),
    ("9-point 4-distance B", [(-2, 0), (-2, 1), (-1, 0), (-1, 1), (-1, 2), (0, -1),
                              (0, 0), (0, 1), (1, -1)], (15, 9, 6, 6)),
    ("5-point 3-distance", [(0, 0), (0, 2), (1, 1), (2, 0), (2, 2)], (4, 4, 2)),
]


def scan(name, pts, expected, prof_fn=tri_profile, maxdrop=2):
    prof = prof_fn(pts)
    got = tuple(sorted(prof.values(), reverse=True))
    assert got == tuple(expected), (name, got, expected)
    n0 = len(pts)
    print("%s: saved profile %s verified" % (name, got))
    for d in range(1, maxdrop + 1):
        if n0 - d < 3:
            continue
        agg = {}
        for sub in combinations(pts, n0 - d):
            n = len(sub)
            p = prof_fn(sub)
            k, R, N = classify(p, n)
            s = k - n // 2
            a = agg.setdefault((n, k), dict(cnt=0, minN=N, maxN=N, minS=s,
                                           maxS=s, wf=0, wfc=0, conv=0,
                                           onerare=0, lens=0))
            a["cnt"] += 1
            a["minN"] = min(a["minN"], N)
            a["maxN"] = max(a["maxN"], N)
            a["minS"] = min(a["minS"], s)
            a["maxS"] = max(a["maxS"], s)
            cp = convex_position(sub)
            a["conv"] += cp
            if N > max(s, 0):
                a["wf"] += 1
                if cp:
                    a["wfc"] += 1
            if R == 1:
                a["onerare"] += 1
            if sorted(p.values(), reverse=True) == sorted([1] + [n + 1] * (k - 1),
                                                         reverse=True):
                a["lens"] += 1
        print("  subsets of size %d:" % (n0 - d))
        for key in sorted(agg):
            n, k = key
            a = agg[key]
            print("    n=%2d k=%2d: %5d subsets  N in [%d,%d]  s in [%d,%d]"
                  "  W-FALSE=%d (convex %d, of %d)  onerare=%d  lens=%d"
                  % (n, k, a["cnt"], a["minN"], a["maxN"], a["minS"], a["maxS"],
                     a["wf"], a["wfc"], a["conv"], a["onerare"], a["lens"]))
    print()


def main():
    for (name, pts, expected) in SETS:
        if name.startswith("5-point"):
            scan(name, pts, expected, prof_fn=sq_profile)
        else:
            scan(name, pts, expected)


if __name__ == "__main__":
    main()
