#!/usr/bin/env python3
"""show_poly.py -- print stored minimizer/equality polygons of a certificate.

Usage: python3 show_poly.py <certificate> [MIN|EQ]

For every stored polygon: coordinates, convex-position check, and for each
vertex the squared-distance classes as  d^multiplicity.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify982 import parse_cert, coords, in_convex_position  # noqa: E402


def main():
    path = sys.argv[1]
    which = sys.argv[2] if len(sys.argv) > 2 else None
    L, n, header, stored = parse_cert(path)
    print("# %s : L=%d n=%d min_M=%s num_minimizers=%s equality=%s"
          % (path, L, n, header.get("min_M"), header.get("num_minimizers"),
             header.get("equality_cases_M_le_floor_half")))
    for typ, M, idx in stored:
        if which and typ != which:
            continue
        pts = coords(idx, L)
        print("%s M=%d convex=%s vertices=%s" % (typ, M, in_convex_position(pts), pts))
        for i in range(n):
            ds = sorted((pts[j][0] - pts[i][0]) ** 2 + (pts[j][1] - pts[i][1]) ** 2
                        for j in range(n) if j != i)
            groups = []
            for d in ds:
                if groups and groups[-1][0] == d:
                    groups[-1][1] += 1
                else:
                    groups.append([d, 1])
            print("   v%d %-9s R=%d : %s" % (i, pts[i], len(groups),
                                             "  ".join("%d^%d" % (d, k) for d, k in groups)))


if __name__ == "__main__":
    main()
