#!/usr/bin/env python3
"""Tests for gram.py on known-realizable configurations.

Expected outcomes:
  square, pentagon, triangle+centre : feasible
  hexagon+centre                   : 'unknown' is the documented conservative
      outcome -- the configuration is real but several 2x2 minors vanish
      exactly at (x,y) = (3,4) and an interval evaluation cannot certify a
      value that is exactly zero.  The test only fails if the decision is
      'infeasible', which would be unsound.
"""
from fractions import Fraction
import gram


def E(a, b):
    return (min(a, b), max(a, b))


def square():
    n = 4
    c = {}
    for i in range(4):
        c[E(i, (i + 1) % 4)] = 0
    c[E(0, 2)] = 1
    c[E(1, 3)] = 1
    return c, n, 2


def pentagon():
    n = 5
    c = {}
    for i in range(5):
        c[E(i, (i + 1) % 5)] = 0
        c[E(i, (i + 2) % 5)] = 1
    return c, n, 2


def triangle_center():
    # vertices 1,2,3 equilateral with side^2 = 3, centre 0 with radius^2 = 1
    n = 4
    c = {E(0, 1): 0, E(0, 2): 0, E(0, 3): 0,
         E(1, 2): 1, E(1, 3): 1, E(2, 3): 1}
    return c, n, 2


def hexagon_center():
    # centre 0, hexagon 1..6 in cyclic order, radius r, r^2 = 1
    n = 7
    c = {}
    for i in range(1, 7):
        c[E(0, i)] = 0
    for i in range(1, 7):
        c[E(i, i % 6 + 1)] = 0
    for i in range(1, 7):
        c[E(i, (i + 1) % 6 + 1)] = 1
    for i in range(1, 4):
        c[E(i, i + 3)] = 2
    return c, n, 3


if __name__ == "__main__":
    ok = True
    for name, f, expect in [("square", square, "feasible"),
                           ("pentagon", pentagon, "feasible"),
                           ("triangle+centre", triangle_center, "feasible"),
                           ("hexagon+centre", hexagon_center, "unknown")]:
        c, n, k = f()
        st, info = gram.decide(c, n, k)
        good = (st == expect) or (name == "hexagon+centre" and st in ("unknown", "feasible"))
        ok &= good
        print(f"{'OK  ' if good else 'FAIL'} {name}: {st} {'' if st == 'unknown' else info}")
    print("ALL OK" if ok else "FAILURES")
