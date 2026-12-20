#!/usr/bin/env python3
"""Erdos #132: rare-distance counts of structured families (exact integer arithmetic).

All coordinates are integers, so squared distances are exact integers.
For regular polygons the multiplicities are computed combinatorially:
step j (1 <= j <= m/2) occurs m times, or m/2 times for the diameter of an even m-gon.
"""
from collections import Counter


def profile(points):
    c = Counter()
    n = len(points)
    for i in range(n):
        xi, yi = points[i]
        for j in range(i + 1, n):
            dx = xi - points[j][0]
            dy = yi - points[j][1]
            c[dx * dx + dy * dy] += 1
    return c


def rare(points):
    n = len(points)
    c = profile(points)
    return sum(1 for m in c.values() if m <= n), len(c), sorted(c.values(), reverse=True)[:8]


def grid(a, b):
    return [(x, y) for x in range(a) for y in range(b)]


def triangular(s):
    pts = []
    for y in range(s):
        for x in range(y // 2, s - (y + 1) // 2):
            pts.append((x, y))
    return pts


def poly_rare(m):
    # regular m-gon: classes m (j<m/2) and m/2 if m even
    classes = [m] * ((m - 1) // 2) + ([m // 2] if m % 2 == 0 else [])
    return sum(1 for c in classes if c <= m), len(classes)


def poly_center_rare(m):
    r, k = poly_rare(m)
    # n = m+1, center-vertex class has m pairs
    return r + (1 if m <= m + 1 else 0), k + 1


if __name__ == "__main__":
    print("family                     n    rare  #dist   top multiplicities")
    for m in range(3, 13):
        r, k = poly_rare(m)
        print(f"regular {m:>2}-gon          {m:>3}   {r:>3}   {k:>3}")
    for m in range(3, 13):
        r, k = poly_center_rare(m)
        print(f"{m:>2}-gon + centre         {m+1:>3}   {r:>3}   {k:>3}")
    for a, b in [(2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (2, 5), (3, 5), (4, 6), (5, 7), (8, 8)]:
        pts = grid(a, b)
        rr, kk, top = rare(pts)
        print(f"grid {a}x{b:<15} {a*b:>3}   {rr:>3}   {kk:>3}   {top}")
    for s in range(2, 8):
        pts = triangular(s)
        rr, kk, top = rare(pts)
        print(f"triangular side {s:<6} {len(pts):>3}   {rr:>3}   {kk:>3}   {top}")
