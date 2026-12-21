"""Exact utilities for the second-largest-distance question (Erdos #132).

Coordinates live in any exact field with +,-,*,comparison: int, Fraction,
or Q(sqrt 3) (class S3 below).  No floating point anywhere.
"""
from fractions import Fraction


# ---------------------------------------------------------- Q(sqrt 3) ----
class S3:
    """a + b*sqrt(3), a, b rationals."""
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
    """Exact sign of a + b sqrt(3)."""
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


# ------------------------------------------------------------ profile ----
def profile(points):
    """dict squared distance -> number of pairs."""
    counts = {}
    for i in range(len(points)):
        for j in range(i):
            dx = points[i][0] - points[j][0]
            dy = points[i][1] - points[j][1]
            d = dx * dx + dy * dy
            counts[d] = counts.get(d, 0) + 1
    return counts


def class_mults(points):
    """multiplicities in increasing order of distance."""
    return [m for _, m in sorted(profile(points).items())]


def h2_check(points):
    """(mults, m(d2) or None, holds?).  d2 = second largest distance."""
    mults = class_mults(points)
    if len(mults) < 2:
        return mults, None, True
    d2 = mults[-2]
    return mults, d2, d2 <= len(points)


def report(name, points, out):
    mults, d2, ok = h2_check(points)
    line = ("%-34s n=%3d k=%2d mults=%s m(d2)=%s H2:%s"
            % (name, len(points), len(mults), mults, d2,
               "ok" if ok else "FAILS"))
    print(line)
    out.append(line)
    return mults, d2, ok
