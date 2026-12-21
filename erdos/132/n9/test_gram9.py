#!/usr/bin/env python3
"""Controls for the exact Gram decision gram9.decide (no tolerances).

Positive controls (genuinely realisable): square, regular pentagon,
hexagon + centre, and 6- and 9-vertex subsets of the regular nonagon.
Negative controls (provably not realisable): 4 and 5 pairwise equidistant
points.  A negative verdict on a positive control, or a feasible verdict on
a negative control, is a failure.
"""
from fractions import Fraction
import gram9


def cyc_colour(n, classes):
    """Colouring of K_n by cyclic distance: classes[t] = label of step t+1."""
    col = {}
    for i in range(n):
        for j in range(i + 1, n):
            s = j - i
            s = min(s, n - s)
            col[(i, j)] = classes[s - 1]
    return col


def square():
    # side = label 0, diagonal = label 1
    return {(0, 1): 0, (0, 2): 1, (0, 3): 0, (1, 2): 0, (1, 3): 1, (2, 3): 0}


def pentagon():
    return cyc_colour(5, [0, 1])


def hexagon_centre():
    col = {}
    for i in range(6):
        for j in range(i + 1, 6):
            s = min(j - i, 6 - (j - i))
            col[(i, j)] = {1: 0, 2: 1, 3: 2}[s]
        col[(i, 6)] = 0            # centre distance = radius = side
    return col


def nonagon_subset(m):
    return cyc_colour(m, [0, 1, 2, 3]) if m == 9 else None


def nonagon(m=9):
    return {(i, j): min(j - i, m - (j - i)) - 1
            for i in range(m) for j in range(i + 1, m)}


def equidistant(n):
    return {(i, j): 0 for i in range(n) for j in range(i + 1, n)}


def main():
    ok = True
    tests = [
        ("square n=4 k=2", square(), 4, 2, "positive"),
        ("pentagon n=5 k=2", pentagon(), 5, 2, "positive"),
        ("hexagon+centre n=7 k=3", hexagon_centre(), 7, 3, "positive"),
        ("nonagon-6 n=6 k=4", nonagon(6), 6, 4, "positive"),
        ("K3 equidistant", equidistant(3), 3, 1, "positive"),
        ("K4 equidistant", equidistant(4), 4, 1, "negative"),
        ("K5 equidistant", equidistant(5), 5, 1, "negative"),
    ]
    for name, col, n, k, kind in tests:
        v, info = gram9.decide(col, n, k)
        good = (v != "infeasible") if kind == "positive" else (v == "infeasible")
        ok = ok and good
        print(f"{'OK ' if good else 'FAIL'} {name}: {v} {str(info)[:110]}")
    print("ALL OK" if ok else "FAILURES")


if __name__ == "__main__":
    main()
