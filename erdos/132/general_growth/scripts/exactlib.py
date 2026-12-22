"""Shared exact-arithmetic helpers for the general_growth certificate.

All computations are exact:
  * Euclidean point sets use integer coordinates: squared distances are
    integers, and two pairs are at the same distance iff their squared
    distances agree.
  * Triangular-lattice points use (a, b) in Z^2 with squared distance
    a^2 + a*b + b^2 (basis e1 = (1,0), e2 = (1/2, sqrt(3)/2)); that affine map
    has positive determinant, so the ordinary 2x2 determinant in (a, b) has
    the sign of the Euclidean cross product.
  * Regular-polygon chord classes are keyed by their step j: the chord length
    2 sin(pi j / N) is strictly increasing in j = 1..N//2, so classes are
    counted combinatorially on Z/N with no real arithmetic.
"""
from collections import Counter
from math import isqrt


# ---------------------------------------------------------------- profiles
def sq_profile(points):
    """Counter of squared-distance multiplicities (integer points)."""
    c = Counter()
    n = len(points)
    for i in range(n):
        xi, yi = points[i]
        for j in range(i + 1, n):
            dx = xi - points[j][0]
            dy = yi - points[j][1]
            c[dx * dx + dy * dy] += 1
    return c


def classify(profile, n):
    """(k, R, N): number of classes, rare ones (1 <= m <= n), popular ones."""
    k = len(profile)
    R = sum(1 for m in profile.values() if m <= n)
    return k, R, k - R


def window(n, profile):
    """Window coordinates: s = k - floor(n/2) and the W quantities."""
    k, R, N = classify(profile, n)
    return dict(n=n, k=k, R=R, N=N, s=k - n // 2,
                maxm=max(profile.values()) if profile else 0)


def w_violation(n, profile):
    """N - max(s, 0); positive iff W (R >= min(k, floor(n/2))) fails."""
    w = window(n, profile)
    return w["N"] - max(w["s"], 0)


def isosceles(points, tri=False):
    """Number of isosceles triangles, counted once per apex.

    tri=True uses the triangular-lattice squared distance a^2+ab+b^2.
    """
    n = len(points)
    total = 0
    for i in range(n):
        c = Counter()
        xi, yi = points[i]
        for j in range(n):
            if i == j:
                continue
            dx = xi - points[j][0]
            dy = yi - points[j][1]
            d = dx * dx + dx * dy + dy * dy if tri else dx * dx + dy * dy
            c[d] += 1
        total += sum(r * (r - 1) // 2 for r in c.values())
    return total


# ---------------------------------------------------------------- geometry
def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def hull(points):
    """Strict convex hull: collinear boundary points are NOT kept."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    lo = []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def convex_position(points):
    """True iff every point is a strict vertex of the convex hull."""
    return len(hull(points)) == len(set(points))


# ---------------------------------------------------------------- triangular lattice
def tri_sq(q):
    a, b = q
    return a * a + a * b + b * b


def tri_profile(qs):
    c = Counter()
    for i in range(len(qs)):
        a1, b1 = qs[i]
        for j in range(i + 1, len(qs)):
            da = a1 - qs[j][0]
            db = b1 - qs[j][1]
            c[da * da + da * db + db * db] += 1
    return c


def tri_representations(r2):
    """All (a,b) with a^2 + a b + b^2 = r2, by exact integer square roots."""
    out = []
    a = 0
    while a * a <= r2:
        disc = 4 * r2 - 3 * a * a
        s = isqrt(disc)
        if s * s == disc:
            for sign in (1, -1):
                num = -a + sign * s
                if num % 2 == 0:
                    out.append((a, num // 2))
            if a != 0:
                for sign in (1, -1):
                    num = a + sign * s
                    if num % 2 == 0:
                        out.append((-a, num // 2))
        a += 1
    return sorted(set(out))


def triangular_cap(r2):
    """p = 0 plus every triangular-lattice point q with |q|^2 = r2 and y(q) > 0."""
    return [(0, 0)] + [(a, b) for (a, b) in tri_representations(r2) if b > 0]


# ---------------------------------------------------------------- grids, polygons
def grid_points(g):
    return [(x, y) for x in range(g + 1) for y in range(g + 1)]


def regular_profile(N, deleted=()):
    """Multiplicities of chord steps of a regular N-gon with vertices deleted.

    Keys are steps j in 1..N//2; chord lengths are strictly increasing in j,
    so distinct keys are distinct distances.
    """
    deleted = set(deleted)
    prof = Counter()
    for i in range(N):
        if i in deleted:
            continue
        for j in range(i + 1, N):
            if j in deleted:
                continue
            step = j - i
            prof[min(step, N - step)] += 1
    return prof


def polygon_plus_center_profile(N):
    """Regular N-gon plus its centre (N+1 points)."""
    prof = regular_profile(N)
    if N % 6 == 0:
        prof[N // 6] += N          # circumradius = chord of step N/6
    else:
        prof["radius"] += N
    return prof
