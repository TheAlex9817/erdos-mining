#!/usr/bin/env python3
"""Exact window statistics of structured families (Erdos #132, general_growth).

Families (exact arithmetic throughout):
  F1  regular N-gon                    convex; W sharp: R = k = floor(N/2)
  F2  regular N-gon minus one vertex    convex
  F3  regular N-gon plus centre         NOT convex
  F4  m x m square grid                 NOT convex for m >= 3
  F5  triangular cap                   convex (checked)
Each row: n, k, R, N, s, max multiplicity and whether W (N <= max(s,0)) holds.

Run: python3 scripts/families.py
"""
from exactlib import (convex_position, grid_points, isosceles,
                      polygon_plus_center_profile, regular_profile, sq_profile,
                      triangular_cap, tri_profile, window)


def line(name, n, prof, convex):
    w = window(n, prof)
    ok = w["N"] <= max(w["s"], 0)
    print("%-26s n=%3d k=%3d R=%3d N=%2d s=%3d maxm=%3d conv=%-3s %s"
          % (name, w["n"], w["k"], w["R"], w["N"], w["s"], w["maxm"],
             "y" if convex else "n", "W" if ok else "W-FALSE"))


def main():
    print("F1 regular N-gon (convex): W holds with equality R = k = floor(N/2)")
    for N in range(5, 201):
        prof = regular_profile(N)
        w = window(N, prof)
        assert w["R"] == w["k"] == N // 2 and w["maxm"] <= N
        if N in (5, 6, 7, 8, 9, 10, 11, 12, 13, 20, 50, 100, 199, 200):
            line("F1 regular %d-gon" % N, N, prof, True)

    print("F2 regular N-gon minus one vertex (convex)")
    for N in range(6, 121):
        prof = regular_profile(N, deleted=(0,))
        n = N - 1
        w = window(n, prof)
        assert w["maxm"] <= n and w["R"] == w["k"]
        if N in (6, 8, 10, 12, 14, 20, 50, 100, 120):
            line("F2 %d-gon - vertex" % N, n, prof, True)

    print("F3 regular N-gon plus centre (NOT convex)")
    bad = []
    for N in range(4, 121):
        prof = polygon_plus_center_profile(N)
        n = N + 1
        w = window(n, prof)
        if w["N"] > max(w["s"], 0):
            bad.append(N)
        if N in (6, 8, 12, 18, 20, 60, 120):
            line("F3 %d-gon + centre" % N, n, prof, False)
    print("    F3 fails W for N in:", bad)

    print("F4 m x m square grid (NOT convex)")
    for m in range(2, 13):
        prof = sq_profile(grid_points(m - 1))
        n = m * m
        line("F4 %dx%d grid" % (m, m), n, prof, False)

    print("F5 triangular caps (convex)")
    for r2 in (2401, 117649, 5764801, 405769, 2401 * 37 * 37):
        pts = triangular_cap(r2)
        assert convex_position(pts)
        prof = tri_profile(pts)
        n = len(pts)
        line("F5 cap r2=%d" % r2, n, prof, True)

    print("isosceles counts (proved convex bound: I <= n(n-1))")
    for r2 in (2401, 117649, 5764801, 405769):
        pts = triangular_cap(r2)
        n = len(pts)
        I = isosceles(pts, tri=True)
        assert I <= n * (n - 1)
        print("    cap r2=%d: n=%2d  I=%4d  n(n-1)=%4d  I/n^2=%.3f"
              % (r2, n, I, n * (n - 1), I / (n * n)))


if __name__ == "__main__":
    main()
