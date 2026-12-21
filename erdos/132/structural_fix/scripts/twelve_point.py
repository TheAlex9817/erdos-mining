"""The unique 12-point 5-distance set and its consequences.

g(5) = 12 (Erdos-Fishburn) and the 12-point 5-distance set is UNIQUE up to
similarity (Shinohara 2008) [LITERATURA].  The exact DFS of maximal_sets.py
finds 12-point 5-distance subsets of the triangular lattice patch r=2; by
uniqueness theirs is THE profile of the unique maximum.  Consequences:

  * (12,5) cannot be a counterexample (the profile has three rare classes);
  * the 10- and 11-point subsets that keep 5 distances give exact data for
    the still open pairs (10,5), (11,5): none of them has one rare class.

The last statement is evidence only: a general 10-point 5-distance set need
not be a subset of the maximal one.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from maximal_sets import (tri_patch, d2_tri, search, profile)
from itertools import combinations


def mults_of(points, subset):
    c = profile(points, subset, d2_tri)
    return tuple(m for d, m in sorted(c.items()))


def rare_count(mults, n):
    return sum(1 for m in mults if 1 <= m <= n)


def main():
    pts = tri_patch(2)
    sols, nodes, _ = search(pts, d2_tri, 12, 5)
    print("12-point 5-distance subsets of the triangular patch r=2:")
    print("   %d solutions, %d nodes" % (len(sols), nodes))
    profs = {}
    for s in sols:
        p = mults_of(pts, s)
        profs[p] = profs.get(p, 0) + 1
    for p, cnt in sorted(profs.items()):
        print("   profile by increasing distance: %-28s x%d  rare=%d"
              % (p, cnt, rare_count(p, 12)))
    assert len(profs) == 1, profs
    the = sorted(profs)[0]
    assert rare_count(the, 12) >= 2
    print("   -> (12,5): the unique maximum has %d rare classes; no"
          % rare_count(the, 12))
    print("      counterexample with n=12, k=5 (given Shinohara's uniqueness).")
    print()

    print("subsets of the unique 12-point set that keep exactly 5 distances:")
    for size in (10, 11):
        tally = {}
        one = {}
        for s in sols[:1]:
            for sub in combinations(s, size):
                p = mults_of(pts, sub)
                if len(p) != 5:
                    continue
                tally[p] = tally.get(p, 0) + 1
                if rare_count(p, size) == 1:
                    one[p] = one.get(p, 0) + 1
        print("   n=%d: %d profiles with 5 distances" % (size, len(tally)))
        for p, cnt in sorted(tally.items(), key=lambda kv: (-rare_count(kv[0], size), kv[0]))[:8]:
            print("      %-28s x%-4d rare=%d" % (p, cnt, rare_count(p, size)))
        print("      exactly-one-rare: %s"
              % (one if one else "NONE"))
    print()

    print("all 5-distance subsets of the triangular patch r=2 (evidence):")
    for size in (10, 11):
        sols_n, nodes_n, _ = search(pts, d2_tri, size, 5, cap=500000)
        tally = {}
        one = {}
        for s in sols_n:
            p = mults_of(pts, s)
            tally[p] = tally.get(p, 0) + 1
            if rare_count(p, size) == 1:
                one[p] = one.get(p, 0) + 1
        print("   n=%d: %d solutions, %d nodes, %d profiles, exactly-one-rare: %s"
              % (size, len(sols_n), nodes_n, len(tally), one if one else "NONE"))
    print()
    print("Done.")


if __name__ == "__main__":
    main()
