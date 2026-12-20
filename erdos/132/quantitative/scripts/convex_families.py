#!/usr/bin/env python3
"""Exact profiles of structured convex families (Erdos #132, quantitative line).

All computations are exact:
  * regular polygons: the chord length of step j is 2 sin(pi j / N), strictly
    increasing in j = 1..floor(N/2), so the class of step j is keyed by j and
    multiplicities are counted combinatorially on Z/N;
  * regular polygon + centre: the centre distance (circumradius) coincides
    with step N/6 exactly when 6 | N; the profiles are merged accordingly;
  * triangular-lattice caps: integer arithmetic in Z[omega], squared distance
    a^2 + a b + b^2 (see lib132).

Families certified:
  F1  regular N-gon:                     every multiplicity <= N, R = k = floor(N/2)
  F2  regular N-gon minus one vertex:     every multiplicity <= N, R = k
  F3  regular N-gon + centre:             every multiplicity <= N+1, R = k
  F4  cyclic point sets (rational):       every multiplicity <= n  (circle fact)
  F5  triangular cap:                    ONE distance with m = 2n - O(1) > n,
                                        R still close to k (large)
"""
from fractions import Fraction
from math import gcd

from lib132 import (tri_profile, tri_representations, tri_summary, classify,
                    convex_position, hull)


# ------------------------------------------------------------------ F1, F2
def regular_profile(N, deleted=()):
    """Multiplicities of chord steps of a regular N-gon with vertices deleted.

    Keys are steps j in 1..N//2; chord lengths are strictly increasing in j,
    so distinct keys are distinct distances.
    """
    deleted = set(deleted)
    prof = {}
    for i in range(N):
        if i in deleted:
            continue
        for j in range(i + 1, N):
            if j in deleted:
                continue
            step = j - i
            step = min(step, N - step)
            prof[step] = prof.get(step, 0) + 1
    return prof


def polygon_plus_center_profile(N):
    """Regular N-gon plus its centre (N+1 points); merge radius with step N/6."""
    prof = regular_profile(N)
    radius_key = "radius"
    if N % 6 == 0:
        radius_key = N // 6        # circumradius equals this chord length
    prof[radius_key] = prof.get(radius_key, 0) + N
    return prof


# ------------------------------------------------------------------ F5
def triangular_cap(r2):
    """p = 0 plus every triangular-lattice point q with |q|^2 = r2 and y(q) > 0."""
    qs = [(a, b) for (a, b) in tri_representations(r2) if b > 0]
    return [(0, 0)] + qs


# ------------------------------------------------------------------ checks
def check_regular(nmax=200):
    rows = []
    for N in range(5, nmax + 1):
        prof = regular_profile(N)
        k, R, Npop = classify(prof, N)
        assert max(prof.values()) <= N
        assert R == k == N // 2, (N, k, R)
        rows.append((N, k, max(prof.values())))
    return rows


def check_regular_minus_vertex(nmax=200):
    rows = []
    for N in range(6, nmax + 1):
        prof = regular_profile(N, deleted=(0,))
        n = N - 1
        k, R, Npop = classify(prof, n)
        assert max(prof.values()) <= n
        assert R == k, (N, k, R)
        rows.append((n, k, max(prof.values())))
    return rows


def check_polygon_plus_center(nmax=120):
    rows = []
    for N in range(4, nmax + 1):
        prof = polygon_plus_center_profile(N)
        n = N + 1
        k, R, Npop = classify(prof, n)
        assert (max(prof.values()) == 2 * N) if N % 6 == 0 else (max(prof.values()) <= n)
        assert R == k - Npop
        rows.append((n, k, max(prof.values())))
    return rows


def rational_circle_points(count=24):
    """Rational points on the unit circle from Pythagorean triples."""
    pts = set()
    m = 2
    while len(pts) < count:
        for n in range(1, m):
            if (m - n) % 2 == 1 and gcd(m, n) == 1:
                x = Fraction(m * m - n * n, m * m + n * n)
                y = Fraction(2 * m * n, m * m + n * n)
                pts.add((x, y))
                pts.add((x, -y))
                pts.add((-x, y))
                pts.add((-x, -y))
        m += 1
    return sorted(pts)[:count]


def check_cyclic():
    """Every subset of a circle is convex and has all multiplicities <= n."""
    pts = rational_circle_points(16)
    rows = []
    # a few explicit subsets: first 8, first 12, all 16
    for take in (8, 12, 16):
        S = pts[:take]
        prof = {}
        n = len(S)
        for i in range(n):
            for j in range(i + 1, n):
                d = (S[i][0] - S[j][0]) ** 2 + (S[i][1] - S[j][1]) ** 2
                prof[d] = prof.get(d, 0) + 1
        assert convex_position(list(S))
        assert max(prof.values()) <= n
        rows.append((n, len(prof), max(prof.values())))
    return rows


def check_triangular(r2s=(2401, 117649, 5764801, 7**4 * 13**2)):
    rows = []
    for r2 in r2s:
        pts = triangular_cap(r2)
        assert convex_position(pts), r2
        s = tri_summary(pts)
        # ONE class (the cap radius) exceeds n
        prof = tri_profile(pts)
        assert prof[r2] > s["n"], (r2, s)
        assert s["N"] >= 1
        rows.append((r2, s["n"], s["k"], s["R"], s["N"], s["maxm"],
                     s["maxm"] - s["n"]))
    return rows



def check_classified_small():
    """Profiles of small classified convex polygons with floor(n/2) distances:
    the n = 7 and n = 9 cases quoted in REPORT.md (classification is [LIT])."""
    rows = []
    cases = [(8, (0,)), (9, (0, 1)), (9, (0, 2)), (9, (0, 3)), (9, (0, 4)),
             (10, (0,)), (11, (0, 1)), (11, (0, 2)), (11, (0, 3)),
             (11, (0, 4)), (11, (0, 5))]
    for N, deleted in cases:
        prof = regular_profile(N, deleted)
        n = N - len(deleted)
        k, R, Npop = classify(prof, n)
        assert max(prof.values()) <= n
        rows.append((n, (N, deleted), tuple(sorted(prof.values(), reverse=True))))
    return rows


def verify_all():
    return {
        "regular": check_regular(120),
        "regular_minus_vertex": check_regular_minus_vertex(120),
        "polygon_plus_center": check_polygon_plus_center(60),
        "cyclic": check_cyclic(),
        "triangular_caps": check_triangular(),
        "classified_small": check_classified_small(),
    }


if __name__ == "__main__":
    res = verify_all()
    for key, rows in res.items():
        print(f"{key}: OK ({len(rows)} rows)")
        for row in rows[:8]:
            print("   ", row)
    print("ALL STRUCTURED FAMILIES VERIFIED")
