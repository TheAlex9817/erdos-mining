"""Profile sweep for the small open pairs (evidence, not proof).

For a lattice patch, enumerates all n-point subsets with exactly k distinct
squared distances and tallies their profiles.  A subset with exactly one rare
class and k <= n//2 would be a COUNTEREXAMPLE to Erdos #132.  The sweep is
exhaustive for the lattice patch only: planar k-distance sets need not be
lattice subsets, so a NONE is evidence, not a proof.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from maximal_sets import tri_patch, d2_tri, search, profile


def mults_of(points, subset):
    c = profile(points, subset, d2_tri)
    return tuple(m for d, m in sorted(c.items()))


def sweep(name, points, n, k, cap=300000):
    sols, nodes, _ = search(points, d2_tri, n, k, cap=cap)
    tally = {}
    one = {}
    for s in sols:
        p = mults_of(points, s)
        tally[p] = tally.get(p, 0) + 1
        rare = sum(1 for m in p if 1 <= m <= n)
        if rare == 1:
            one[p] = one.get(p, 0) + 1
    print("%-14s n=%2d k=%d: %7d solutions, %8d nodes, %3d profiles, "
          "exactly-one-rare: %s"
          % (name, n, k, len(sols), nodes, len(tally),
             one if one else "NONE"))
    if one:
        for p, cnt in one.items():
            print("   COUNTEREXAMPLE CANDIDATE profile %s x%d" % (p, cnt))


def main():
    r2 = tri_patch(2)
    r3 = tri_patch(3)
    for (n, k) in [(10, 5), (11, 5), (12, 6)]:
        sweep("tri r=2", r2, n, k)
    for (n, k) in [(10, 5), (11, 5), (12, 6), (13, 6)]:
        sweep("tri r=3", r3, n, k)
    print()
    print("Done.")


if __name__ == "__main__":
    main()
