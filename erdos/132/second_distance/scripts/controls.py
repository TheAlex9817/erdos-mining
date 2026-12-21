"""Positive and negative controls for the H2 machinery, exact.

n = 4, 5, 6: H2 (m(d_2) <= n) FAILS, with coordinates in Q(sqrt 3).
n = 7: regular hexagon + centre: H2 holds with equality in the top class.

Run:  python3 scripts/controls.py
"""
from fractions import Fraction as F
from exact_util import S3, profile, h2_check

h = F(1, 2)
r = S3(0, h)                 # sqrt(3)/2


def rim(ang):
    table = {
        0: (S3(1), S3(0)),
        30: (r, S3(h)),
        60: (S3(h), r),
        90: (S3(0), S3(1)),
        120: (S3(-h), r),
        180: (S3(-1), S3(0)),
        240: (S3(-h), S3(0, -h)),
        270: (S3(0), S3(-1)),
        300: (S3(h), S3(0, -h)),
    }
    return table[ang]


O = (S3(0), S3(0))

cases = [
    ("two triangles on an edge (n=4)",
     [O, rim(0), rim(60), (S3(h), S3(0, -h))], [5, 1]),
    ("two triangles sharing a vertex (n=5)",
     [O, rim(0), rim(60), rim(30), rim(90)], [3, 6, 1]),
    ("O + rim 0,30,60,90 + P=(1,1) (n=6)",
     [O, rim(0), rim(30), rim(60), rim(90), (S3(1), S3(1))], [5, 8, 2]),
]

ok = True
for name, pts, expected in cases:
    mults, d2, holds = h2_check(pts)
    good = (mults == expected and not holds)
    ok &= good
    print("%-38s n=%d mults=%s m(d2)=%s H2 holds=%s  expected=%s %s"
          % (name, len(pts), mults, d2, holds, expected,
             "OK" if good else "MISMATCH"))

hexc = [rim(a) for a in (0, 60, 120, 180, 240, 300)] + [O]
mults, d2, holds = h2_check(hexc)
good = (mults == [12, 6, 3] and holds)
ok &= good
print("%-38s n=%d mults=%s m(d2)=%s H2 holds=%s %s"
      % ("regular hexagon + centre (n=7)", len(hexc), mults, d2, holds,
         "OK" if good else "MISMATCH"))
print("ALL CONTROLS OK" if ok else "CONTROL FAILURE")
