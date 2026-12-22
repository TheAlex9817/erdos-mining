#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Exact rational certificate for a counterexample to Erdos problem #1041.

Question (Erdos-Herzog-Piranian 1958, Problem 5 p.139): for
f(z) = prod_{i=1}^n (z - z_i) with |z_i| < 1, must {z : |f(z)| < 1}
contain a path of length < 2 joining two roots of f?

The preprint "A short-path counterexample for polynomial lemniscates"
(A. Venkatesan, https://www.overleaf.com/read/ctmqrqwthkcn) constructs a
one-parameter family f_s of degree-7 polynomials and argues that for
small s every connecting path has length > 2.  This program checks the
complete claim for ONE concrete parameter, s = 1/100000, with exact
rational arithmetic (Python fractions, no floating point).

Checks (all strict inequalities on rational intervals):
  C0  structural identities of the family
      (self-inversive: F(z) = -z^7 conj F(1/conj z); scaling
       F(eps w) = -1 + eps^7 Q(w); f_s(z) = rho^7 F(z/rho) monic)
  C1  exactly one critical point of f_s lies in {|f_s| < 1}; the other
      five have |f_s| > 1.  Critical points are certified by
      Newton-Krawczyk; the signs come from
      1 - |f|^2 = 2 rho^14 eps^7 H(w),  z = rho eps w.
  C2  all seven roots of f_s have modulus rho < 1.  Seven certified
      root boxes; the Cayley transform x -> (x-i)/(x+i) turns F into a
      real polynomial -i(x+i)^7 F((x-i)/(x+i)) with 7 sign changes,
      hence all roots on the unit circle.
  C3  the two roots of the degree-2 component are zeta3, zeta6:
      certified paths inside {|f|<1} (in the w-plane, H>0) from each
      root to the critical point q.
  C4  the bottleneck lemma (Lemma 2.2 / Corollary 2.3 of the preprint)
      applied to the certified data gives length > 2 for every path
      joining the two roots.

Any failed check raises AssertionError.  Last line: ALL CHECKS PASSED.
"""

from fractions import Fraction as Fr
import math

S = Fr(1, 100000)     # parameter s of the family
H_DISK = Fr(1, 10)  # radius h of the disk criterion (scaled coordinate)
GRID = 10**72        # rounding grid for certified box endpoints

# ------------------------------------------------------------ real intervals
class I:
    __slots__ = ('lo', 'hi')
    def __init__(self, lo, hi=None):
        if hi is None:
            hi = lo
        self.lo = lo if isinstance(lo, Fr) else Fr(lo)
        self.hi = hi if isinstance(hi, Fr) else Fr(hi)
        assert self.lo <= self.hi
    def __add__(self, o):
        o = o if isinstance(o, I) else I(o)
        return I(self.lo + o.lo, self.hi + o.hi)
    __radd__ = __add__
    def __neg__(self):
        return I(-self.hi, -self.lo)
    def __sub__(self, o):
        o = o if isinstance(o, I) else I(o)
        return I(self.lo - o.hi, self.hi - o.lo)
    def __rsub__(self, o):
        return I(o) - self
    def __mul__(self, o):
        o = o if isinstance(o, I) else I(o)
        p = (self.lo*o.lo, self.lo*o.hi, self.hi*o.lo, self.hi*o.hi)
        return I(min(p), max(p))
    __rmul__ = __mul__
    def inv(self):
        assert self.lo > 0 or self.hi < 0, "interval division by one containing 0"
        return I(1/self.hi, 1/self.lo)
    def __truediv__(self, o):
        if isinstance(o, I):
            return self * o.inv()
        o = Fr(o)
        return I(self.lo/o, self.hi/o) if o > 0 else I(self.hi/o, self.lo/o)
    def width(self):
        return self.hi - self.lo
    def __repr__(self):
        return "[%.10g, %.10g]" % (float(self.lo), float(self.hi))

class CI:
    """complex interval (axis-parallel rectangle)"""
    __slots__ = ('re', 'im')
    def __init__(self, re, im=None):
        self.re = re if isinstance(re, I) else I(re)
        self.im = im if isinstance(im, I) else I(im if im is not None else 0)
    def __add__(self, o):
        return CI(self.re + o.re, self.im + o.im)
    def __sub__(self, o):
        return CI(self.re - o.re, self.im - o.im)
    def __mul__(self, o):
        return CI(self.re*o.re - self.im*o.im, self.re*o.im + self.im*o.re)
    def width(self):
        return max(self.re.width(), self.im.width())
    def __repr__(self):
        return "(%r + %r i)" % (self.re, self.im)

def exact(z):
    """exact Gaussian rational -> degenerate complex interval"""
    return CI(I(z[0]), I(z[1]))

def cmul(a, b):
    return (a[0]*b[0] - a[1]*b[1], a[0]*b[1] + a[1]*b[0])

def cinv(a):
    d = a[0]*a[0] + a[1]*a[1]
    assert d != 0
    return (a[0]/d, -a[1]/d)

def cadd(a, b):
    return (a[0] + b[0], a[1] + b[1])

def cscale(a, k):
    return (a[0]*k, a[1]*k)

# ------------------------------------------------------------ polynomials
def pd(c):
    return [(c[k][0]*k, c[k][1]*k) for k in range(1, len(c))]

def pv_exact(c, z):
    r = (Fr(0), Fr(0))
    for a in reversed(c):
        r = cadd(cmul(r, z), a)
    return r

def pv_ci(c, X):
    r = CI(I(Fr(0)), I(Fr(0)))
    for a in reversed(c):
        r = r*X + exact(a)
    return r

def poly_trim(c):
    c = list(c)
    while len(c) > 1 and c[-1] == (Fr(0), Fr(0)):
        c.pop()
    return c

# ------------------------------------------------------------ square roots
def sqrt_lo(x, prec=10**30):
    assert x >= 0
    m = math.isqrt((x.numerator*prec*prec)//x.denominator)
    return Fr(m, prec)

def sqrt_hi(x, prec=10**30):
    assert x >= 0
    m = math.isqrt((x.numerator*prec*prec)//x.denominator)
    while Fr(m, prec)*Fr(m, prec) < x:
        m += 1
    return Fr(m, prec)

# ------------------------------------------------------------ the family
def family(s):
    t = Fr(417, 40)
    A = -5 + 12*t - 3*t*t
    B = -4 + 4*t + 6*t*t
    C = t*(-8 + 15*t - 2*t*t)
    eps = s*s
    rho = 1 - s**16
    a_s = (A, -s)
    b_s = (Fr(9, 5)*s, B)
    c_s = (-C, -Fr(162, 25)*s)
    conj = lambda x: (x[0], -x[1])
    neg = lambda x: (-x[0], -x[1])
    Fc = [(Fr(0), Fr(0))]*8
    Fc[7] = (Fr(1), Fr(0))
    Fc[0] = (Fr(-1), Fr(0))
    Fc[6] = neg(cscale(conj(c_s), eps**6))
    Fc[5] = neg(cscale(conj(b_s), eps**5))
    Fc[4] = neg(cscale(conj(a_s), eps**4))
    Fc[3] = cscale(a_s, eps**4)
    Fc[2] = cscale(b_s, eps**5)
    Fc[1] = cscale(c_s, eps**6)
    fc = [(Fc[k][0]*rho**(7-k), Fc[k][1]*rho**(7-k)) for k in range(8)]
    Pc = [(Fr(0), Fr(0))]*8
    Pc[1] = (-C, Fr(0)); Pc[2] = (Fr(0), B); Pc[3] = (A, Fr(0)); Pc[7] = (Fr(1), Fr(0))
    Gc = [(Fr(0), Fr(0))]*4
    Gc[1] = (Fr(0), -Fr(162, 25)); Gc[2] = (Fr(9, 5), Fr(0)); Gc[3] = (Fr(0), Fr(-1))
    Ec = [(Fr(0), Fr(0))]*7
    Ec[4] = conj(neg(a_s)); Ec[5] = cscale(conj(neg(b_s)), s**4); Ec[6] = cscale(conj(neg(c_s)), s**8)
    Qc = []
    for k in range(8):
        v = Pc[k]
        if k < 4:
            v = cadd(v, cscale(Gc[k], s))
        if k < 7:
            v = cadd(v, cscale(Ec[k], s*s))
        Qc.append(v)
    return dict(s=s, eps=eps, rho=rho, t=t, A=A, B=B, C=C,
                Fc=Fc, fc=fc, Qc=poly_trim(Qc))

# ------------------------------------------------------------ Newton-Krawczyk
class CertFail(Exception):
    pass

def certify_root(coeffs, X, target_width, name):
    f = coeffs
    f1 = pd(f)
    for it in range(12):
        x0 = (((X.re.lo + X.re.hi)/2).limit_denominator(10**40),
              ((X.im.lo + X.im.hi)/2).limit_denominator(10**40))
        assert X.re.lo <= x0[0] <= X.re.hi and X.im.lo <= x0[1] <= X.im.hi
        fx0 = pv_exact(f, x0)
        f1x0 = pv_exact(f1, x0)
        if f1x0 == (Fr(0), Fr(0)):
            raise CertFail(name + ": zero derivative")
        inv = cinv(f1x0)
        step = cmul(fx0, inv)
        X0 = exact(x0)
        A = pv_ci(f1, X) * exact(inv)
        one = CI(I(Fr(1)), I(Fr(0)))
        K = X0 - exact(step) + (one - A)*(X - X0)
        ok = (K.re.lo > X.re.lo and K.re.hi < X.re.hi and
              K.im.lo > X.im.lo and K.im.hi < X.im.hi)
        if not ok:
            raise CertFail(name + ": Krawczyk containment failed at iter %d" % it)
        # round outward to the grid: K is contained in the rounded box
        def lo(v):
            return Fr(math.floor(v*GRID), GRID)
        def hi(v):
            return Fr(math.ceil(v*GRID), GRID)
        X = CI(I(lo(K.re.lo), hi(K.re.hi)), I(lo(K.im.lo), hi(K.im.hi)))
        if X.width() < target_width:
            return X, it + 1
    return X, 12

# ================================================================== main
def main():
    D = family(S)
    s, eps, rho = D['s'], D['eps'], D['rho']
    Fc, Qc, t, A, B = D['Fc'], D['Qc'], D['t'], D['A'], D['B']
    print("Erdos #1041 counterexample certificate - exact rational arithmetic")
    print("family: f_s(z) = rho^7 F_s(z/rho), s =", s)
    print()

    # ---------------- C0
    for k in range(8):
        assert Fc[k] == (-Fc[7-k][0], Fc[7-k][1])
    assert Fc[0] == (Fr(-1), Fr(0))
    for k in range(1, 8):
        lhs = cmul(Fc[k], (eps**k, Fr(0)))
        rhs = cscale(Qc[k], eps**7) if k < len(Qc) else (Fr(0), Fr(0))
        assert lhs == rhs
    assert D['fc'][7] == (Fr(1), Fr(0))
    print("C0 family identities (self-inversive; F(eps w) = -1 + eps^7 Q(w); monic): OK")

    def T(y):
        return y**4 - y**3 + (1-t)*y**2 + (2*t-1)*y + Fr(-8 + 15*t - 2*t*t)/7
    def bisect(lo_, hi_, it=300):
        flo = T(lo_)
        assert flo*T(hi_) < 0
        for _ in range(it):
            mid = (lo_ + hi_)/2
            fm = T(mid)
            if fm == 0:
                return mid, mid
            if flo*fm < 0:
                hi_ = mid
            else:
                lo_, flo = mid, fm
        return lo_, hi_
    y2l, y2h = bisect(Fr(4, 5), Fr(5, 6))
    Y2 = I(y2l, y2h)
    Kint = I(Fr(21))*(Y2*Y2*Y2*Y2*Y2) + I(Fr(3)*A)*Y2 + I(B)
    assert Kint.lo > 180
    K_lo = Kint.lo
    print("C0 y2 in [%.15f, %.15f], K = 21y2^5+3Ay2+B >= %.6f > 180: OK" %
          (float(y2l), float(y2h), float(K_lo)))
    print()

    # ---------------- C1 critical points
    sq = sqrt_hi(Fr(t) - Fr(1, 4))
    starts = [((Fr(0), Fr(0)), (y2l, y2h), 'iy2=q')]
    # remaining real critical points need their own brackets
    for lo_, hi_, nm in [(Fr(-18, 5), Fr(-7, 2), 'iy1'), (Fr(9, 5), Fr(11, 6), 'iy3'), (Fr(11, 6), Fr(2), 'iy4')]:
        a_, b_ = bisect(lo_, hi_)
        starts.append(((Fr(0), Fr(0)), (a_, b_), nm))
    starts += [((sq, sq), (Fr(-1, 2), Fr(-1, 2)), 'sqrt(t-1/4)-i/2'),
               ((-sq, -sq), (Fr(-1, 2), Fr(-1, 2)), '-sqrt(t-1/4)-i/2')]
    Qc1 = pd(Qc)
    constF = (rho**-14 - 1)/(2*eps**7)
    crits = []
    for (rel, reh), (iml, imh), nm in starts:
        X = CI(I(rel - Fr(1, 1000), reh + Fr(1, 1000)),
               I(iml - Fr(1, 1000), imh + Fr(1, 1000)))
        X, iters = certify_root(Qc1, X, Fr(1, 10**15), 'crit ' + nm)
        Qv = pv_ci(Qc, X)
        H = I(constF) + Qv.re - I(eps**7/2)*(Qv.re*Qv.re + Qv.im*Qv.im)
        crits.append((nm, X, H))
        print("C1 critical point %-18s certified (%d Krawczyk steps), H in %r" %
              (nm, iters, H))
    inside = [c for c in crits if c[2].lo > 0]
    outside = [c for c in crits if c[2].hi < 0]
    assert len(inside) == 1 and len(outside) == 5
    for i in range(6):
        for j in range(i+1, 6):
            Xi, Xj = crits[i][1], crits[j][1]
            assert (Xi.re.hi < Xj.re.lo or Xj.re.hi < Xi.re.lo or
                    Xi.im.hi < Xj.im.lo or Xj.im.hi < Xi.im.lo)
    print("C1 exactly one critical point inside {|f|<1}, five outside, disjoint: OK")
    qname, QBOX, HQ = inside[0]
    assert qname == 'iy2=q'
    QVAL = pv_ci(Qc, QBOX)
    v = exact((rho**7, Fr(0))) * (exact((Fr(-1), Fr(0))) + exact((eps**7, Fr(0)))*QVAL)
    re2 = v.re.lo*v.re.lo if v.re.lo >= 0 else (v.re.hi*v.re.hi if v.re.hi <= 0 else Fr(0))
    im2 = v.im.lo*v.im.lo if v.im.lo >= 0 else (v.im.hi*v.im.hi if v.im.hi <= 0 else Fr(0))
    absv_lo = sqrt_lo(re2 + im2)
    assert absv_lo > 0
    delta_up = 2*rho**14*eps**7*HQ.hi / (1 + absv_lo)
    print("C1 q = %.12f %+.12f i (certified), |v| >= %.15f, delta = 1-|v| <= %.6e" %
          (float((QBOX.re.lo+QBOX.re.hi)/2), float((QBOX.im.lo+QBOX.im.hi)/2),
           float(absv_lo), float(delta_up)))
    print()

    # ---------------- C2 roots
    roots = []
    for j in range(7):
        c_re = Fr(math.cos(2*math.pi*j/7)).limit_denominator(10**12)
        c_im = Fr(math.sin(2*math.pi*j/7)).limit_denominator(10**12)
        X = CI(I(c_re - Fr(1, 100), c_re + Fr(1, 100)),
               I(c_im - Fr(1, 100), c_im + Fr(1, 100)))
        X, iters = certify_root(Fc, X, Fr(1, 10**15), 'root %d' % j)
        roots.append(X)
        print("C2 root zeta%d certified (%d steps), |zeta%d|^2 in [%.15f, %.15f]" %
              (j, iters, j, float(X.re.lo*X.re.lo + X.im.lo*X.im.lo),
               float(X.re.hi*X.re.hi + X.im.hi*X.im.hi)))
    for i in range(7):
        for j in range(i+1, 7):
            Xi, Xj = roots[i], roots[j]
            assert (Xi.re.hi < Xj.re.lo or Xj.re.hi < Xi.re.lo or
                    Xi.im.hi < Xj.im.lo or Xj.im.hi < Xi.im.lo)
    def Rval(x):
        x = Fr(x)
        z = cmul((x, Fr(-1)), cinv((x, Fr(1))))
        Fz = pv_exact(Fc, z)
        pw = (Fr(1), Fr(0))
        for _ in range(7):
            pw = cmul(pw, (x, Fr(1)))
        g = cmul(pw, Fz)
        R = (g[1], -g[0])
        assert R[1] == 0
        return R[0]
    xs = [Fr(-10**50), Fr(-3), Fr(-7, 5), Fr(-1, 2), Fr(0), Fr(1, 2), Fr(7, 5), Fr(3)]
    signs = []
    for x in xs:
        val = Rval(x)
        assert val != 0
        signs.append(1 if val > 0 else -1)
        print("C2   x = %-10s sign(R) = %+d" % (float(x), signs[-1]))
    changes = sum(1 for i in range(7) if signs[i] != signs[i+1])
    assert changes == 7
    print("C2 7 sign changes => all 7 roots of F on |z|=1 => all roots of f have modulus rho < 1: OK")
    print()

    # ---------------- C3 corridors (w-plane, H > 0)
    u = [(Fr(math.cos(2*math.pi*j/7)).limit_denominator(10**14),
          Fr(math.sin(2*math.pi*j/7)).limit_denominator(10**14)) for j in range(7)]
    def hval(X):
        Qv = pv_ci(Qc, X)
        return I(constF) + Qv.re - I(eps**7/2)*(Qv.re*Qv.re + Qv.im*Qv.im)
    # Taylor data at q
    Ak = {}
    dd = Qc
    for k in range(1, 8):
        dd = pd(dd)
        ak = pv_ci(dd, QBOX)
        fak = Fr(1)
        for j in range(2, k+1):
            fak *= j
        Ak[k] = CI(ak.re/fak, ak.im/fak)
    Q1 = Ak[1]
    absQ1 = max(abs(Q1.re.lo), abs(Q1.re.hi)) + max(abs(Q1.im.lo), abs(Q1.im.hi))
    RMAX = Fr(2)
    RTAY = Fr(1, 10)
    def ray_cert(d, label):
        Bk = {}
        for k in range(2, 8):
            dk = (Fr(1), Fr(0))
            for _ in range(k):
                dk = cmul(dk, d)
            Bk[k] = CI(Ak[k].re*I(dk[0]) - Ak[k].im*I(dk[1]),
                       Ak[k].re*I(dk[1]) + Ak[k].im*I(dk[0]))
        lo2 = Bk[2].re.lo
        SA = Fr(0)
        for k in range(3, 8):
            SA += (max(abs(Bk[k].re.lo), abs(Bk[k].re.hi)) +
                   max(abs(Bk[k].im.lo), abs(Bk[k].im.hi))) * RTAY**(k-3)
        assert lo2 - SA*RTAY > 0, label + ': Taylor coefficient'
        assert HQ.lo - RTAY*absQ1 > 0, label + ': H(q) margin'
        r = RTAY
        n = 0
        while r < RMAX:
            r2 = min(r*Fr(101, 100), RMAX)
            W = QBOX + CI(I(r, r2)*I(d[0]), I(r, r2)*I(d[1]))
            H = hval(W)
            assert H.lo > 0, label + ': ray exits at r=%.4f' % float(r)
            r = r2
            n += 1
        return n
    nchecks = 0
    for j, d in [(3, (-2, 1)), (6, (1, -1))]:
        nchecks += ray_cert(d, 'ray d%d' % j)
        xw = (((QBOX.re.lo+QBOX.re.hi)/2 + d[0]), ((QBOX.im.lo+QBOX.im.hi)/2 + d[1]))
        P1 = CI(I(xw[0]), I(xw[1]))
        P2 = CI(I(6*u[j][0]), I(6*u[j][1]))
        for i in range(1000):
            tt = I(Fr(i, 1000), Fr(i+1, 1000))
            W = P1 + (P2 - P1)*CI(tt)
            H = hval(W)
            assert H.lo > 0, 'segment j=%d exits at t=%.4f' % (j, float(tt.lo))
            nchecks += 1
    print("C3 ray q+r*d plus segment q+2d -> 6u certified for j=3,6 (%d interval checks): OK" % nchecks)
    # radial v*zeta, v in [6, 1/eps]: M-choice bound
    M = Fr(6)
    sumM = Fr(0)
    for k in range(1, 7):
        if k < len(Qc):
            ck = Qc[k]
            sumM += (abs(ck[0]) + abs(ck[1])) / M**(7-k)
    print("C3 M-choice bound  sum |p_k|/6^(7-k) = %.6f < 1/2: OK" % float(sumM))
    assert sumM < Fr(1, 2)
    print()

    # ---------------- C4 disk criterion + length bound
    aks = []
    dd = pd(Qc)
    for k in range(6):
        dd = pd(dd)
        ak = pv_ci(dd, QBOX)
        fak = Fr(1)
        for j in range(2, k+3):
            fak *= j
        aks.append(CI(ak.re/fak, ak.im/fak))
    # k=0 term: A0/(iK) = (i a0)/K? A0 = aks[0]; a = iK; A0/a = -i A0 / K
    A0 = aks[0]
    A0a = CI(A0.im/Kint, -A0.re/Kint)
    d0 = max(abs(A0a.re.lo - 1), abs(A0a.re.hi - 1)) + max(abs(A0a.im.lo), abs(A0a.im.hi))
    sup = d0
    for k in range(1, 6):
        sup += (max(abs(aks[k].re.lo), abs(aks[k].re.hi)) +
                max(abs(aks[k].im.lo), abs(aks[k].im.hi))) / K_lo * H_DISK**k
    assert sup <= Fr(1, 4)
    print("C4 sup_{|z|<=h} |A(z)/a - 1| <= %.6e <= 1/4  (h = %s): OK" % (float(sup), H_DISK))
    assert delta_up < rho**7*eps**7*K_lo*H_DISK**2/4
    print("C4 delta <= %.6e < rho^7 eps^7 K h^2/4 = %.6e: OK" %
          (float(delta_up), float(rho**7*eps**7*K_lo*H_DISK**2/4)))
    def len_lo(j):
        Z = roots[j]
        realpart = QBOX.re*Z.re + QBOX.im*Z.im
        q2lo = (QBOX.re*QBOX.re + QBOX.im*QBOX.im).lo
        x = (Z.re*Z.re + Z.im*Z.im).lo - 2*eps*realpart.hi + eps*eps*q2lo
        assert x > 0
        return sqrt_lo(x)
    l3, l6 = len_lo(3), len_lo(6)
    corr = Fr(8, 3)*sqrt_hi(delta_up/(rho**5*eps**5*K_lo))
    lhs = rho*(l3 + l6)
    print("C4 |zeta3 - eps q| >= %.15f, |zeta6 - eps q| >= %.15f" % (float(l3), float(l6)))
    print("C4 rho(|z3-eps q|+|z6-eps q|) >= %.15f, correction <= %.6e" %
          (float(lhs), float(corr)))
    assert lhs - corr > 2
    print("C4 certified length lower bound = %.15f > 2: OK" % float(lhs - corr))
    print()
    print("ALL CHECKS PASSED")

if __name__ == '__main__':
    main()
