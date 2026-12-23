#!/usr/bin/env python3
"""Self-tests for the erdos107 encoding and for the exact geometry helpers.

Run from erdos/107/src:  python3 selftest.py
Everything here is exact integer/Fraction arithmetic; no solver is needed.
"""

import itertools
import sys

from erdos107 import (Encoder, convex4, enumerate_signotopes, four_subsets_of,
                      ksubsets, signotope_ok)
from points107 import (exhaustive_max_convex, general_position, in_convex_position,
                       lower_construction, orient)


def test_signotope_counts():
    expected = {4: 8, 5: 62, 6: 908}
    for n, e in expected.items():
        got = len(enumerate_signotopes(n))
        assert got == e, (n, got, e)
    print("signotope counts n=4,5,6: OK (8, 62, 908)")


def sign_of(pts):
    pts = sorted(pts)
    s = {}
    for t in itertools.combinations(range(len(pts)), 3):
        s[t] = 1 if orient(pts[t[0]], pts[t[1]], pts[t[2]]) > 0 else -1
    return s


def test_convexity_criterion():
    """On every real 4-point configuration, the signotope criterion for a
    4-set being convex must agree with the exact hull test."""
    grid = [(x, y) for x in range(5) for y in range(5)]
    checked = 0
    for pts in itertools.combinations(grid, 4):
        if len({p[0] for p in pts}) != 4:
            continue
        if not general_position(pts):
            continue
        pts = tuple(sorted(pts))
        sign = sign_of(pts)
        crit = convex4(sign, (0, 1, 2, 3))
        real = in_convex_position(pts)
        assert crit == real, (pts, crit, real)
        checked += 1
    print("4-set convexity criterion on %d real configurations: OK" % checked)


def test_real_configs_are_signotopes():
    import random
    rng = random.Random(107)
    checked = 0
    for n in (5, 6):
        while checked < 200:
            pts = set()
            while len(pts) < n:
                pts.add((rng.randrange(-50, 51), rng.randrange(-50, 51)))
            pts = tuple(sorted(pts))
            if len({p[0] for p in pts}) != n or not general_position(pts):
                continue
            sign = sign_of(pts)
            ok, why = signotope_ok(sign, n)
            assert ok, (pts, why)
            checked += 1
    print("real point sets %d are signotopes: OK" % checked)


def test_lower_construction():
    from points107 import convex_k_exists, dp_max_convex_subset
    for k in range(4, 9):
        pts = lower_construction(k)
        assert len(pts) == 2 ** (k - 2), (k, len(pts))
        assert general_position(pts), k
        dp = dp_max_convex_subset(pts)
        assert dp == k - 1, (k, dp)
        if k <= 6:
            assert not convex_k_exists(pts, k), k
        print("lower construction k=%d: %d points, DP max convex subset %d: OK"
              % (k, len(pts), dp))
    # one full exhaustive scan at the 32-point witness (second algorithm)
    pts = lower_construction(7)
    assert not convex_k_exists(pts, 7)
    print("32-point witness: exhaustive C(32,7) scan finds no convex 7-gon: OK")


def test_lower_construction_signotope_has_no_k_gon():
    """The signotope of the 32-point witness must satisfy the no-7-gon clause."""
    k = 7
    pts = lower_construction(k)
    sign = sign_of(pts)
    ok, why = signotope_ok(sign, len(pts))
    assert ok, why
    for s in ksubsets(len(pts), k):
        assert not all(convex4(sign, t) for t in four_subsets_of(s)), s
    print("32-point witness signotope has no all-convex 7-subset: OK")


def test_encoder_counts():
    enc = Encoder(8, 5)
    nv, nc = enc.nvars, enc.nclauses
    assert nv == 56 + 70 and nc == 16 * 70 + 56
    enc = Encoder(17, 6, no_a_cap=4, no_b_cup=7)
    nv, nc = enc.nvars, enc.nclauses
    assert nv == 680 + 2380
    assert nc == 16 * 2380 + 12376 + 2380 + 19448
    print("encoder variable/clause counts: OK")


def convex_set(sign, s):
    return all(convex4(sign, t) for t in itertools.combinations(s, 4))


def test_tiny_decisions_by_brute_force():
    """Brute force over ALL signotopes: 4 points can avoid a convex 4-gon,
    5 points cannot; 6 points can avoid a convex 5-gon."""
    sig4 = enumerate_signotopes(4)
    assert any(not convex_set(s, (0, 1, 2, 3)) for s in sig4)       # f(4) > 4
    sig5 = enumerate_signotopes(5)
    assert not any(all(not convex4(s, q) for q in ksubsets(5, 4))
                   for s in sig5)                                  # f(4) = 5
    # some 6-point signotope has no convex 5-set (f(5) = 9 > 6)
    sig6 = enumerate_signotopes(6)
    assert any(all(not convex_set(s, q) for q in ksubsets(6, 5)) for s in sig6)
    print("brute-force signotope decisions n=4,5,6: OK")


def main():
    test_signotope_counts()
    test_convexity_criterion()
    test_real_configs_are_signotopes()
    test_lower_construction()
    test_lower_construction_signotope_has_no_k_gon()
    test_encoder_counts()
    test_tiny_decisions_by_brute_force()
    print("ALL SELF-TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
