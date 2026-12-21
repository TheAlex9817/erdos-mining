from fractions import Fraction as F
from exact_util import S3, profile, h2_check

h = F(1, 2)
r = S3(0, h)          # sqrt(3)/2
pts = [
    (S3(0), S3(0)),          # O
    (S3(1), S3(0)),          # A = e^{i0}
    (S3(h), r),              # B = e^{i60}
    (r, S3(h)),              # C = e^{i30}
    (S3(0), S3(1)),          # D = e^{i90}
    (S3(1), S3(1)),          # P = A + D
]
mults, d2, ok = h2_check(pts)
print("n =", len(pts), "k =", len(mults))
counts = profile(pts)
for d, m in sorted(counts.items()):
    print("  squared distance", d, " multiplicity", m)
print("mults (increasing distance):", mults)
print("m(d2) =", d2, " n =", len(pts), " H2 holds:", ok)
