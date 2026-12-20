"""Exact distance-multiplicity data for structured families (Erdos #132).

Everything is computed with exact squared distances (integers or
Fractions), so no floating point is involved.

Families checked:
  * regular m-gon: k = floor(m/2) classes.  m odd: every class has
    exactly m pairs, so every class is rare and n = m = 2k+1 is the
    extremal case "2k+1 vertices, each class of multiplicity n".
    m even: m pairs for the non-diameter classes, m/2 for the diameter.
  * n = 4 glued equilateral triangles: exactly one rare class (the only
    known counterexample besides the triangle).
  * collinear arithmetic progression: class j has n-j pairs, all rare.
  * rational points on a circle: every class has <= n pairs (sanity
    check of the path/cycle lemma proved in the report).
  * m x m grids: many rare classes, and classes above n.
"""

from fractions import Fraction

import exactmath as em


# ------------------------------------------------------------ regular m-gon

def polygon_multiplicities(m):
    """Pairs of vertices of a regular m-gon grouped by chord class.

    Chord class = min angular step; equal classes have equal length and
    different classes have different length, so this is m_A(d) exactly.
    """
    counts = {}
    for i in range(m):
        for j in range(i + 1, m):
            diff = min(j - i, m - (j - i))
            counts[diff] = counts.get(diff, 0) + 1
    return counts


def polygon_report(mmax=200, verbose_file=None):
    lines = []
    for m in range(3, mmax + 1):
        c = polygon_multiplicities(m)
        assert sum(c.values()) == m * (m - 1) // 2
        assert len(c) == m // 2
        n = m
        rare = sum(1 for v in c.values() if 1 <= v <= n)
        assert rare == len(c), (m, c)
        if m % 2 == 1:
            assert all(v == m for v in c.values()), (m, c)
        else:
            assert c[m // 2] == m // 2
            assert all(v == m for j, v in c.items() if j != m // 2)
        if m % 2 == 1:
            lines.append("regular %2d-gon: k=%2d classes, all %2d pairs "
                         "(n=m, extremal)" % (m, len(c), m))
        else:
            lines.append("regular %2d-gon: k=%2d classes, %2d pairs and one "
                         "diameter class of %2d" % (m, len(c), m, m // 2))
    if verbose_file:
        with open(verbose_file, "w") as f:
            f.write("\n".join(lines) + "\n")
    print("regular polygons m=3..%d: every class is rare (count <= n); "
          "odd m: all classes have exactly n=m pairs" % mmax)
    return lines


# ------------------------------------------------- n = 4 glued triangles

def four_point_example():
    """Two equilateral triangles glued along an edge.

    Squared distances: five 1's and one 3 (the segment between the two
    apices).  Coordinates would be (0,0),(1,0),(1/2,+-sqrt(3)/2), but the
    squared-distance matrix below is all that is needed.
    """
    M = [[0, 1, 1, 1],
         [1, 0, 1, 1],
         [1, 1, 0, 3],
         [1, 1, 3, 0]]
    assert em.is_planar_edm(M)
    classes = {}
    for i in range(4):
        for j in range(i + 1, 4):
            classes[M[i][j]] = classes.get(M[i][j], 0) + 1
    n = 4
    rare = sorted(m for m in classes.values() if 1 <= m <= n)
    assert sorted(classes.values()) == [1, 5]
    assert rare == [1]
    print("n=4 glued triangles: squared-distance classes %s, rare classes %s"
          % (dict(sorted(classes.items())), rare))
    return classes


# -------------------------------------------------------------- collinear

def collinear_report(nmax=60):
    for n in range(3, nmax + 1):
        pts = [Fraction(j) for j in range(n)]
        classes = {}
        for i in range(n):
            for j in range(i + 1, n):
                d = pts[j] - pts[i]
                classes[d] = classes.get(d, 0) + 1
        assert len(classes) == n - 1
        for d, v in classes.items():
            assert v <= n - 1
    print("collinear arithmetic progressions n=3..%d: every class has "
          "n-j <= n-1 pairs, all rare" % nmax)


# ------------------------------------------------------ rational circle

def circle_report(n=12):
    """Rational points on the unit circle via t -> ((1-t^2)/(1+t^2),
    2t/(1+t^2)); exact rational squared distances."""
    ts = [Fraction(t) for t in range(1, n + 1)]
    pts = [((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)) for t in ts]
    classes = {}
    for i in range(n):
        for j in range(i + 1, n):
            dx = pts[i][0] - pts[j][0]
            dy = pts[i][1] - pts[j][1]
            d = dx * dx + dy * dy
            classes[d] = classes.get(d, 0) + 1
    worst = max(classes.values())
    assert worst <= n
    print("circle, %d rational points: %d classes, largest multiplicity %d "
          "<= n=%d" % (n, len(classes), worst, n))


# ------------------------------------------------------------------ grids

def grid_report(mmax=7):
    out = []
    for m in range(2, mmax + 1):
        pts = [(i, j) for i in range(m) for j in range(m)]
        n = len(pts)
        classes = {}
        for i in range(n):
            for j in range(i + 1, n):
                dx = pts[i][0] - pts[j][0]
                dy = pts[i][1] - pts[j][1]
                d = dx * dx + dy * dy
                classes[d] = classes.get(d, 0) + 1
        rare = sum(1 for v in classes.values() if 1 <= v <= n)
        big = sum(1 for v in classes.values() if v > n)
        out.append((m, n, len(classes), rare, big, max(classes.values())))
        print("grid %dx%d: n=%2d, k=%2d, rare=%2d, classes>n=%2d, max mult=%d"
              % (m, m, n, len(classes), rare, big, max(classes.values())))
    return out


def hexagon_center():
    """Regular hexagon of radius 1 plus its centre: 7 points, 3 distances.

    Squared distances: 1 (6 sides + 6 radii = 12 pairs), 3 (6 pairs),
    4 (3 pairs, the long diagonals).  This is a k-distance set with
    n = 2k+1 = 7 points that is NOT a regular polygon, and it has TWO
    rare classes (6 and 3), not one.
    """
    n = 7
    M = [[0] * n for _ in range(n)]
    for i in range(6):
        for j in range(i + 1, 6):
            diff = min(j - i, 6 - (j - i))
            M[i][j] = M[j][i] = {1: 1, 2: 3, 3: 4}[diff]
        M[i][6] = M[6][i] = 1
    assert em.is_planar_edm(M)
    classes = {}
    for i in range(n):
        for j in range(i + 1, n):
            classes[M[i][j]] = classes.get(M[i][j], 0) + 1
    rare = sorted(m for m in classes.values() if 1 <= m <= n)
    assert classes == {1: 12, 3: 6, 4: 3}, classes
    assert rare == [3, 6]
    print("hexagon+centre: n=7, k=3, profile %s, rare classes %s (two!)"
          % (sorted(classes.values()), rare))


def main():
    polygon_report()
    four_point_example()
    hexagon_center()
    collinear_report()
    circle_report()
    grid_report()


if __name__ == "__main__":
    main()
