"""H2 fails for EVERY n >= 6 (and n = 4, 5): exact certificate.

Base (n = 6), all in Q(sqrt 3):
    O = (0,0), A = (1,0), B = (1/2, sqrt3/2), C = (sqrt3/2, 1/2),
    D = (0,1), P = (1,1)
profile in increasing distance:  2 - sqrt3 (5), 1 (8), 2 (2).

Extension: add points X on the unit circle with rational coordinates and
angle in (30, 60) degrees, e.g. X(t) = ((1-t^2)/(1+t^2), 2t/(1+t^2)) with
t in Q, 2*arctan(t) in (30,60).

Why it keeps failing (PROVED):
  * |X - O| = 1;
  * every other distance from X to a point of the base is < 1:
    the base points other than O have modulus 1 (the four vertices) or
    sqrt2 (P), and X is at angular distance < 60 deg from every vertex,
    so |X - vertex| = 2 sin(theta/2) < 1;  |X - P|^2 = 3 - 2 sqrt2
    cos(45-th) < 1 because |45 - th| < 45;  |X - (1/2,1/2)| < 1 directly;
  * any two added points are < 60 deg apart, so their distance is < 1.
Hence every new distance is < 1, the only class > 1 is still the
diameter class (value 2), and d_2 = 1 gains exactly one pair per point:
    m(1) = 8 + (n - 6) = n + 2 > n.
This script checks the first instances exactly (all coordinates rational or
in Q(sqrt 3), no floating point).
"""
from fractions import Fraction as F
from exact_util import S3, profile, h2_check

h = F(1, 2)
r3h = S3(0, h)                      # sqrt(3)/2

BASE = [
    (S3(0), S3(0)),                # O
    (S3(1), S3(0)),                # A  0 deg
    (S3(h), r3h),                  # B  60 deg
    (r3h, S3(h)),                  # C  30 deg
    (S3(0), S3(1)),                # D  90 deg
    (S3(1), S3(1)),                # P = A + D
]

TS = [F(3, 10), F(1, 3), F(2, 5), F(4, 9), F(1, 2), F(5, 11), F(3, 7)]


def arc_point(t):
    x = (1 - t * t) / (1 + t * t)
    y = 2 * t / (1 + t * t)
    return (S3(x), S3(y))


def check(n):
    pts = BASE + [arc_point(t) for t in TS[:n - 6]]
    assert len(set(pts)) == n
    counts = profile(pts)
    classes = sorted(counts.items())
    mults = [m for _, m in classes]
    above = [(d, m) for d, m in classes if m and d > S3(1)]
    assert len(above) == 1 and above[0][1] == 2, above     # only the diameter
    assert mults[-2] == n + 2, mults                       # d_2 has n+2 pairs
    assert mults[-2] > n
    return mults


if __name__ == "__main__":
    print("n  profile (increasing distance)              m(d2)  m(d2)-n  H2")
    for n in range(6, 13):
        mults = check(n)
        print("%2d %-40s %4d  %5d   %s"
              % (n, mults, mults[-2], mults[-2] - n, "FAILS"))
    # the n = 7 point (1/2,1/2) is interior; also valid:
    pts = BASE + [(S3(h), S3(h))]
    mults, d2, holds = h2_check(pts)
    print("n=7 with the interior point (1/2,1/2): mults=%s m(d2)=%d H2 holds=%s"
          % (mults, d2, holds))
    print("ALL ASSERTIONS PASSED")
