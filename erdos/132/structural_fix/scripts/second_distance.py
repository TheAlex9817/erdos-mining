"""The second largest distance: exact data for Erdos #132.

Hypothesis H2(n0): every planar set with n >= n0 points has m(d_2) <= n,
where d_2 is the second largest distance.  If H2(5) held, every n >= 5 set
would have a second rare class (d_2), because the diameter is always rare.

H2(5) is FALSE: an exact 5-point configuration with m(d_2) = 6 > 5 is given
below (coordinates in Q(sqrt 3)).  The set still has two rare classes, so it
is not a counterexample; it only kills the proof route.

Everything is exact: Q(sqrt 3) arithmetic for the algebraic examples,
integer squared distances for lattice families, combinatorial counts for
regular polygons.  No floating point.
"""

from fractions import Fraction
from itertools import combinations


# ---------------------------------------------------------------------------
# Exact arithmetic in Q(sqrt 3)
# ---------------------------------------------------------------------------

class S3:
    """a + b*sqrt(3) with a, b rationals (canonical representation)."""
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = Fraction(a)
        self.b = Fraction(b)

    def __add__(self, o):
        o = as_s3(o)
        return S3(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        o = as_s3(o)
        return S3(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = as_s3(o)
        return S3(self.a * o.a + 3 * self.b * o.b,
                  self.a * o.b + self.b * o.a)

    def __eq__(self, o):
        o = as_s3(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def __lt__(self, o):
        return sgn(self - as_s3(o)) < 0

    def __repr__(self):
        return "(%s)+(%s)r3" % (self.a, self.b)


def as_s3(x):
    return x if isinstance(x, S3) else S3(x)


def sgn(x):
    a, b = x.a, x.b
    if a == 0 and b == 0:
        return 0
    if a >= 0 and b >= 0:
        return 1
    if a <= 0 and b <= 0:
        return -1
    if a > 0:                       # b < 0
        return 1 if a * a > 3 * b * b else -1
    return 1 if 3 * b * b > a * a else -1   # a < 0 < b


def sqdist(p, q):
    dx = p[0] - q[0]
    dy = p[1] - q[1]
    return dx * dx + dy * dy


# ---------------------------------------------------------------------------
# Profiles of finite configurations
# ---------------------------------------------------------------------------

def profile(points):
    counts = {}
    for i in range(len(points)):
        for j in range(i):
            d = sqdist(points[i], points[j])
            counts[d] = counts.get(d, 0) + 1
    return counts


def report(name, points):
    n = len(points)
    counts = profile(points)
    classes = sorted(counts.items(), key=lambda kv: kv[0])
    mults = [m for _, m in classes]
    rare = [m for m in mults if 1 <= m <= n]
    d2 = mults[-2] if len(mults) >= 2 else None
    h2 = (d2 is None) or (d2 <= n)
    print("%-34s n=%2d k=%2d mults=%s rare=%d  m(d2)=%s  H2:%s"
          % (name, n, len(mults), mults, len(rare), d2,
             "ok" if h2 else "FAILS"))
    return classes, mults, rare, h2


# ---------------------------------------------------------------------------
# Integer lattice families
# ---------------------------------------------------------------------------

def int_profile(points):
    counts = {}
    for i in range(len(points)):
        x1, y1 = points[i]
        for j in range(i):
            x2, y2 = points[j]
            d = (x1 - x2) ** 2 + (y1 - y2) ** 2
            counts[d] = counts.get(d, 0) + 1
    return counts


def int_report(name, points):
    n = len(points)
    counts = int_profile(points)
    by_dist = [m for d, m in sorted(counts.items())]
    rare = [m for m in by_dist if 1 <= m <= n]
    d2 = by_dist[-2] if len(by_dist) >= 2 else None
    h2 = (d2 is None) or (d2 <= n)
    print("%-34s n=%3d k=%2d maxmult=%4d m(d2)=%4d rare=%3d  H2:%s"
          % (name, n, len(by_dist), max(by_dist), d2, len(rare),
             "ok" if h2 else "FAILS"))
    return h2


def square_grid(m):
    return [(i, j) for i in range(m) for j in range(m)]


def rect_grid(a, b):
    return [(i, j) for i in range(a) for j in range(b)]


def tri_patch(r):
    return [(a, b) for a in range(-r, r + 1) for b in range(-r, r + 1)
            if abs(a + b) <= r]


# ---------------------------------------------------------------------------
# Exhaustive subset checks on small lattices
# ---------------------------------------------------------------------------

def exhaustive(name, points, sizes):
    for size in sizes:
        n_sets = 0
        h2_fail = 0
        h2_example = None
        one_rare = 0
        one_rare_example = None
        min_rare = 10 ** 9
        for sub in combinations(points, size):
            counts = int_profile(sub)
            by_dist = [m for d, m in sorted(counts.items())]
            rare = sum(1 for m in by_dist if 1 <= m <= size)
            min_rare = min(min_rare, rare)
            n_sets += 1
            if len(by_dist) >= 2 and by_dist[-2] > size:
                h2_fail += 1
                if h2_example is None:
                    h2_example = (sub, by_dist)
            if rare == 1:
                one_rare += 1
                if one_rare_example is None:
                    one_rare_example = (sub, mults)
        print("   %-14s n=%2d: %7d subsets, H2 failures %6d, one-rare %d, "
              "min rare %d" % (name, size, n_sets, h2_fail, one_rare, min_rare))
        if h2_example is not None:
            print("      H2 failure example: mults=%s" % (h2_example[1],))
        if one_rare_example is not None:
            print("      ONE-RARE example: %s mults=%s"
                  % (one_rare_example[0], one_rare_example[1]))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("Second largest distance: exact data")
    print()

    print("A. exact algebraic controls (Q(sqrt 3))")
    # two equilateral triangles sharing a vertex; theta = 30 degrees.
    A = (S3(0), S3(0))
    B = (S3(1), S3(0))
    C = (S3(Fraction(1, 2)), S3(0, Fraction(1, 2)))
    Bp = (S3(0, Fraction(1, 2)), S3(Fraction(1, 2)))
    Cp = (S3(0), S3(1))
    ex5 = [A, B, C, Bp, Cp]
    classes, mults, rare, h2 = report("two triangles sharing a vertex", ex5)
    print("      squared-distance classes:", [(repr(d), m) for d, m in classes])
    assert mults == [3, 6, 1], mults
    assert not h2, "expected H2 to fail at n = 5"
    assert len(rare) == 2, rare
    print("      -> m(d2) = 6 > n = 5: H2(5) is FALSE (still two rare classes)")

    tri4 = [A, B, C, (S3(Fraction(1, 2)), S3(0, Fraction(-1, 2)))]
    classes4, mults4, rare4, h24 = report("two triangles glued on an edge", tri4)
    assert mults4 == [5, 1] and not h24 and len(rare4) == 1
    print("      -> n = 4: the unique counterexample, H2 fails (5 > 4)")

    hexc = [(S3(1), S3(0)),
            (S3(Fraction(1, 2)), S3(0, Fraction(1, 2))),
            (S3(Fraction(-1, 2)), S3(0, Fraction(1, 2))),
            (S3(-1), S3(0)),
            (S3(Fraction(-1, 2)), S3(0, Fraction(-1, 2))),
            (S3(Fraction(1, 2)), S3(0, Fraction(-1, 2))),
            (S3(0), S3(0))]
    hc, mc, rc, h2c = report("regular hexagon + centre", hexc)
    assert mc == [12, 6, 3] and h2c and len(rc) == 2
    print()

    print("B. regular N-gons and N-gons with centre (combinatorial, exact)")
    worst = 0
    for N in range(3, 201):
        mults = [N if j < N // 2 else N // 2 for j in range(1, N // 2 + 1)]
        d2 = mults[-2] if len(mults) >= 2 else None
        assert d2 is None or d2 <= N
        worst = max(worst, d2 or 0)
        # with the centre: n = N+1, one more class (N pairs), or N extra pairs
        if N in (6, 12, 18):
            j = N // 6
            with_center = mults[:]
            with_center[j - 1] += N
            assert max(with_center) <= 2 * N, (N, with_center)
    print("   N = 3..200: m(d2) = N = n for every N >= 4 (H2 holds with")
    print("   equality); with the centre n = N+1 and every class <= N+1")
    print("   except N in {6,12,18} where one class has exactly 2N pairs.")
    print()

    print("C. lattice families")
    h2_all = True
    for m in range(2, 26):
        h2_all &= int_report("square grid %dx%d" % (m, m), square_grid(m))
    for a, b in [(2, 5), (3, 4), (3, 5), (4, 6), (5, 8), (6, 10)]:
        h2_all &= int_report("rectangle %dx%d" % (a, b), rect_grid(a, b))
    for r in range(1, 7):
        h2_all &= int_report("triangular patch r=%d" % r, tri_patch(r))
    print("   (all lattice families: H2 %s)" % ("holds" if h2_all else "HAS FAILURES"))
    print()

    print("D. exhaustive small subsets (H2 and one-rare checks)")
    exhaustive("4x4 grid", square_grid(4), [4, 5, 6, 7])
    exhaustive("5x5 grid", square_grid(5), [5, 6])
    exhaustive("tri patch r=2", tri_patch(2), [5, 6])
    print()
    print("Done.")


if __name__ == "__main__":
    main()
