"""Exact-arithmetic helpers for the Erdos #132 quantitative certificate.

All arithmetic is exact:
  * Euclidean point sets use integer coordinates; squared distances are integers
    and two pairs are at the same distance iff their squared distances agree.
  * Triangular-lattice points use (a, b) in Z^2 with squared distance
    a^2 + a*b + b^2 (basis e1 = (1,0), e2 = (1/2, sqrt(3)/2)).  Orientation is the
    ordinary 2x2 determinant in (a, b), which has the same sign as the Euclidean
    cross product (the affine map (a,b) -> (a + b/2, b*sqrt(3)/2) has positive
    determinant sqrt(3)/2).
"""
from collections import Counter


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
    """(k, R, N) for a multiplicity counter and point count n."""
    k = len(profile)
    R = sum(1 for m in profile.values() if m <= n)
    return k, R, k - R


def summary(points):
    n = len(points)
    c = sq_profile(points)
    k, R, N = classify(c, n)
    return dict(n=n, k=k, R=R, N=N, maxm=max(c.values()) if c else 0,
                profile=sorted(c.values(), reverse=True))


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
    """True iff every point is a vertex of the convex hull (no 3 collinear)."""
    return len(hull(points)) == len(set(points))


# ---------------------------------------------------------------- triangular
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


def tri_summary(qs):
    n = len(qs)
    c = tri_profile(qs)
    k, R, N = classify(c, n)
    return dict(n=n, k=k, R=R, N=N, maxm=max(c.values()) if c else 0,
                profile=sorted(c.values(), reverse=True))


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


def isqrt(n):
    if n < 0:
        raise ValueError
    x = int(n ** 0.5)
    while x * x > n:
        x -= 1
    while (x + 1) * (x + 1) <= n:
        x += 1
    return x
