#!/usr/bin/env python3
"""Self-tests for exact.py (exact rational polynomial arithmetic)."""
from fractions import Fraction as F
import exact as X

ok = True


def check(name, cond):
    global ok
    print(f"{'OK  ' if cond else 'FAIL'} {name}")
    ok &= bool(cond)


# --- univariate basics
f = [F(-1), F(0), F(1)]          # x^2 - 1
g = [F(-1), F(1)]               # x - 1
q, r = X.udivmod(f, g)
check("udivmod x^2-1 / x-1", q == [F(1), F(1)] and r == [])
check("ugcd(x^2-1, x^2-2x+1)", X.ugcd(f, [F(1), F(-2), F(1)]) == [F(-1), F(1)])
check("uresultant(x^2-1, x-1) = 0", X.uresultant(f, g) == 0)
h = [F(1), F(1), F(1)]          # x^2 + x + 1
check("uresultant(x^2-1, x^2+x+1) = 3", X.uresultant(f, h) == F(3))
check("uresultant anti-symmetry",
      X.uresultant(g, h) == (-1) ** (1 * 2) * X.uresultant(h, g))
check("Res(x-a, p) = p(a)", X.uresultant([F(-3), F(1)], [F(2), F(1), F(4)]) == X.ueval([F(2), F(1), F(4)], F(3)))
check("Res multiplicative", X.uresultant(f, X.umul(g, h)) == X.uresultant(f, g) * X.uresultant(f, h))

# --- Sturm
p = X.umul(X.umul([F(-1), F(0), F(1)], [F(-2), F(1)]), [F(1), F(1), F(1)])  # (x^2-1)(x-2)(x^2+x+1)
check("root count (-3,3]", X.ucount_roots(X.usqfree(p), F(-3), F(3)) == 3)
check("root count (0,3]", X.ucount_roots(X.usqfree(p), F(0), F(3)) == 2)
check("root count (-3,0]", X.ucount_roots(X.usqfree(p), F(-3), F(0)) == 1)
iv = X.uisolate_roots(p)
check("isolation gives 3 intervals", len(iv) == 3)

# --- bivariate
a = {(0, 0): F(1), (1, 0): F(2), (0, 1): F(-1)}      # 1 + 2x - y
b = {(0, 0): F(3), (2, 0): F(1), (0, 2): F(5)}       # 3 + x^2 + 5y^2
prod = X.bmul(a, b)
check("bgcd(a,b)=1", X.bgcd(a, b) == {(0, 0): F(1)})
check("bgcd(a, a*b) = a up to scalar", X.bgcd(a, prod) == a)
check("bgcd(b, a*b) = b up to scalar", X.bgcd(b, prod) == b)
# resultant consistency with evaluation
r = X.bresultant_x(a, b)
for y0 in [F(0), F(1), F(-2), F(5)]:
    ae = X.beval_y(a, y0)
    be = X.beval_y(b, y0)
    ref = X.uresultant(ae + [F(0)] * (X.bdegx(a) + 1 - len(ae)),
                       be + [F(0)] * (X.bdegx(b) + 1 - len(be)))
    got = X.ueval(r, y0)
    check(f"Res eval y0={y0}", got == ref)
print("ALL OK" if ok else "FAILURES")
