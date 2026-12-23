#!/usr/bin/env python3
"""Erdos #114 - partial computational study of lemniscate lengths.

Question (Erdos-Herzog-Piranian): among monic complex polynomials p of
degree n, is the length of {z : |p(z)| = 1} maximised by p(z) = z^n - 1?

Exact identity used (root-lift / coarea formula):
  L(p) = int_0^{2 pi} sum_j |1 / p'(z_j(theta))| dtheta,
where z_j(theta), j = 1..n, are the roots of p(z) = e^{i theta}.
Reason: on the lemniscate, theta = arg p(z) is a local parameter with
d theta/ds = |p'(z)|, and the area formula gives
int sum_j 1/|p'(z_j)| dtheta = int_lemniscate ds.

Quadrature: Gauss-Legendre on intervals split at critical angles whose
critical value lies on the unit circle (there 1/|p'| has an integrable
square-root singularity); on each interval the substitution
theta(t) = a + (b-a)(1-cos(pi t))/2 makes the integrand smooth at both ends.

This script is NUMERICAL EVIDENCE ONLY. It does not prove optimality.
"""
import argparse
import json
import math
import sys

import numpy as np

TWO_PI = 2.0 * math.pi


# ---------------------------------------------------------------- length ----
def poly_minus_const(c, w):
    cp = np.array(c, dtype=complex)
    cp[-1] -= complex(w)
    return cp


def critical_angles(c, tol=0.05):
    """(theta, m) for critical values near |w|=1; m = order of the critical
    point (p^{(m)} != 0), which sets the integrable singularity strength."""
    dp = np.polyder(c)
    if len(dp) <= 1:
        return []
    scale = max(1.0, float(np.max(np.abs(c))))
    out = []
    for z in np.roots(dp):
        w = np.polyval(c, z)
        if abs(abs(w) - 1.0) < tol:
            d = dp
            m = 1
            while abs(np.polyval(d, z)) < 1e-7 * scale and len(d) > 1:
                d = np.polyder(d)
                m += 1
            out.append((float(np.angle(w) % TWO_PI), m + 1))
    out.sort()
    return out


def quad_nodes(c, n_per_2pi=400, tol=0.05):
    """(theta, weight) grid; weight includes the dtheta/dt substitution that
    regularises the integrable singularities at critical angles."""
    cuts = critical_angles(c, tol)
    ang = [0.0] + [a for a, _ in cuts] + [TWO_PI]
    mult = [1] + [m for _, m in cuts] + [1]
    # merge near-duplicate cut angles
    A, M = [ang[0]], [mult[0]]
    for a, m in zip(ang[1:], mult[1:]):
        if a - A[-1] > 1e-9:
            A.append(a); M.append(m)
    nodes = []
    for k in range(len(A) - 1):
        a, b = A[k], A[k + 1]
        ma, mb = M[k], M[k + 1]
        mpt = max(8, int(round(n_per_2pi * (b - a) / TWO_PI)))
        x, w = np.polynomial.legendre.leggauss(mpt)
        t = 0.5 * (x + 1.0)
        ta, tb = t ** ma, (1.0 - t) ** mb
        den = ta + tb
        phi = ta / den
        dphi = (ma * t ** (ma - 1) * tb + mb * ta * (1.0 - t) ** (mb - 1)) / den ** 2
        th = a + (b - a) * phi
        nodes.append((th, 0.5 * w * (b - a) * dphi))
    return nodes


def length(c, n_per_2pi=400, tol=0.05):
    c = np.asarray(c, dtype=complex)
    dp = np.polyder(c)
    tot = 0.0
    for ths, wts in quad_nodes(c, n_per_2pi, tol):
        for th, wt in zip(ths, wts):
            w = complex(math.cos(th), math.sin(th))
            z = np.roots(poly_minus_const(c, w))
            tot += wt * float(np.sum(np.abs(1.0 / np.polyval(dp, z))))
    return tot


def exact_length_zn_minus_1(n):
    """Closed form: L(z^n-1) = 2^(1/n) sqrt(pi) Gamma(1/(2n)) / Gamma((n+1)/(2n))."""
    import mpmath as mp
    if n == 1:
        return 2 * mp.pi
    return (mp.power(2, mp.mpf(1) / n) * mp.sqrt(mp.pi)
            * mp.gamma(mp.mpf(1) / (2 * n)) / mp.gamma(mp.mpf(n + 1) / (2 * n)))


def length_mp(coeffs, n_per_2pi=200, dps=50, tol=0.05):
    """Same quadrature nodes, mpmath arithmetic and independent polyroots."""
    import mpmath as mp
    mp.mp.dps = dps
    c = [mp.mpc(x) for x in coeffs]
    dp = [c[i] * (len(c) - 1 - i) for i in range(len(c) - 1)]

    def pval(a, z):
        s = mp.mpc(0)
        for x in a:
            s = s * z + x
        return s

    cuts = []
    for z in mp.polyroots(dp, maxsteps=200, extraprec=40):
        w = pval(c, z)
        if abs(abs(w) - 1) < tol:
            cuts.append(mp.arg(w) % (2 * mp.pi))
    cuts.sort()
    pts = [mp.mpf(0)] + cuts + [2 * mp.pi]
    merged = [pts[0]]
    for t in pts[1:]:
        if t - merged[-1] > mp.mpf('1e-9'):
            merged.append(t)
    tot = mp.mpf(0)
    for a, b in zip(merged[:-1], merged[1:]):
        m = max(8, int(round(n_per_2pi * float(b - a) / (2 * math.pi))))
        x, w = np.polynomial.legendre.leggauss(m)
        for xi, wi in zip(x, w):
            t = mp.mpf(0.5) * (xi + 1)
            th = a + (b - a) * (1 - mp.cos(mp.pi * t)) / 2
            dth = (b - a) * mp.pi / 2 * mp.sin(mp.pi * t)
            wt = mp.mpf(0.5) * mp.mpf(wi) * dth
            zs = mp.polyroots(poly_minus_const_mp(c, mp.e ** (1j * th)),
                              maxsteps=200, extraprec=40)
            s = mp.mpf(0)
            for z in zs:
                s += 1 / abs(pval(dp, z))
            tot += wt * s
    return tot


def poly_minus_const_mp(c, w):
    cp = list(c)
    cp[-1] = cp[-1] - w
    return cp


# ------------------------------------------------------------- optimizer ----
def nelder_mead(f, x0, step=0.25, maxiter=800, tol=1e-11):
    x0 = np.asarray(x0, float)
    d = len(x0)
    sim = [x0.copy()]
    for i in range(d):
        x = x0.copy()
        x[i] += step
        sim.append(x)
    vals = [f(x) for x in sim]
    for _ in range(maxiter):
        order = np.argsort(vals)
        sim = [sim[i] for i in order]
        vals = [vals[i] for i in order]
        if abs(vals[-1] - vals[0]) < tol * (abs(vals[0]) + 1):
            break
        cen = np.mean(sim[:-1], axis=0)
        xr = cen + (cen - sim[-1])
        fr = f(xr)
        if fr < vals[0]:
            xe = cen + 2 * (cen - sim[-1])
            fe = f(xe)
            sim[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            sim[-1], vals[-1] = xr, fr
        else:
            xc = cen + 0.5 * (sim[-1] - cen)
            fc = f(xc)
            if fc < vals[-1]:
                sim[-1], vals[-1] = xc, fc
            else:
                for i in range(1, d + 1):
                    sim[i] = sim[0] + 0.5 * (sim[i] - sim[0])
                    vals[i] = f(sim[i])
    i = int(np.argmin(vals))
    return sim[i], vals[i]


def coeffs3(x):
    # p(z) = z^3 + u z + v,  u real, v complex.  All cubics up to translation;
    # rotation is fixed by taking u real.
    return np.array([1.0, 0.0, x[0], x[1] + 1j * x[2]], dtype=complex)


def coeffs4(x):
    # p(z) = z^4 + b z^2 + c z + d, b,c complex, d>0 real (rotation gauge).
    return np.array([1.0, 0.0, x[0] + 1j * x[1], x[2] + 1j * x[3],
                     math.exp(x[4])], dtype=complex)


# --------------------------------------------------------------- controls ----
def run_checks():
    import mpmath as mp
    mp.mp.dps = 30
    print('== environment ==')
    print('python', sys.version.split()[0], 'numpy', np.__version__, 'mpmath', mp.__version__)
    print()
    print('== exact/known controls: circle lemniscates must give 2*pi ==')
    for n in (1, 2, 3, 4):
        # (z - a)^n
        a = 0.3 + 0.4j
        c = np.array([math.comb(n, j) * (-a) ** j for j in range(n + 1)],
                     dtype=complex)
        L = length(c, 400)
        print(f'  (z-({a}))^{n}: L = {L:.15f}   2pi = {float(2*mp.pi):.15f}   diff = {L-float(2*mp.pi):.2e}')
    print()
    print('== z^n - 1: numerical vs closed form ==')
    for n in (1, 2, 3, 4, 5, 6):
        c = np.zeros(n + 1, dtype=complex)
        c[0] = 1
        c[-1] = -1
        L = length(c, 400)
        E = float(exact_length_zn_minus_1(n))
        print(f'  n={n}: numeric {L:.15f}  exact {E:.15f}  diff {L-E:.2e}')
    print()
    print('== invariance controls (random cubic) ==')
    rng = np.random.default_rng(20261223)
    c = np.array([1, rng.normal() + 1j * rng.normal(), rng.normal() + 1j * rng.normal(),
                  rng.normal() + 1j * rng.normal()])
    L0 = length(c, 300)
    a = 0.7 - 0.2j
    # translation: p(z - a)
    q = np.poly1d(c)
    ct = np.poly1d(q)(np.poly1d([1, -a]))  # p(z-a)
    Lt = length(ct.c, 300)
    # rotation: p(e^{i alpha} z) e^{-i n alpha}
    alpha = 0.9
    j = np.arange(len(c))
    cr = c * np.exp(-1j * alpha * j)
    Lr = length(cr, 300)
    print(f'  base {L0:.12f}  translated {Lt:.12f}  rotated {Lr:.12f}')
    print(f'  |translated-base| = {abs(Lt-L0):.2e}   |rotated-base| = {abs(Lr-L0):.2e}')
    print()
    print('== family z^n - a, a >= 0 (rotation reduces complex a to |a|) ==')
    for n in (2, 3, 4, 5):
        best = (None, -1)
        for a in np.linspace(0.05, 2.5, 50):
            c = np.zeros(n + 1, dtype=complex)
            c[0] = 1
            c[-1] = -a
            L = length(c, 200)
            if L > best[1]:
                best = (a, L)
        c1 = np.zeros(n + 1, dtype=complex); c1[0] = 1; c1[-1] = -1
        print(f'  n={n}: best a={best[0]:.3f} L={best[1]:.12f}   at a=1 L={length(c1,400):.12f}')


def run_scan2():
    print('== n=2: full space reduces to p(z)=z^2+c, c real (rotation+translation) ==')
    rows = []
    for r in np.linspace(0.0, 2.5, 51):
        c = np.array([1.0, 0.0, r], dtype=complex)
        rows.append((r, length(c, 300)))
    best = max(rows, key=lambda t: t[1])
    for r, L in rows:
        print(f'  c={r:.3f}  L={L:.12f}')
    print(f'  grid best: c={best[0]:.3f} L={best[1]:.12f}')
    # golden-section refine of -L around the grid best
    lo, hi = max(0.0, best[0] - 0.1), best[0] + 0.1

    def neg(r):
        return -length(np.array([1.0, 0.0, r], dtype=complex), 500)

    gr = (math.sqrt(5) - 1) / 2
    a, b = lo, hi
    for _ in range(40):
        x1 = b - gr * (b - a); x2 = a + gr * (b - a)
        if neg(x1) < neg(x2):
            b = x2
        else:
            a = x1
    rbest = 0.5 * (a + b)
    Lbest = length(np.array([1.0, 0.0, rbest], dtype=complex), 1200)
    L1 = length(np.array([1.0, 0.0, 1.0], dtype=complex), 1200)
    Lex = float(exact_length_zn_minus_1(2))
    print(f'  refined r*={rbest:.12f}  L={Lbest:.15f}')
    print(f'  at r=1: L={L1:.15f}   exact z^2-1: {Lex:.15f}')
    print(f'  r* - 1 = {rbest-1:.3e};  L(r*) - L(1) = {Lbest-L1:.3e}')


def run_opt3():
    print('== n=3: full space p=z^3+u z+v (all cubics mod translation), u real ==')
    c0 = np.array([1.0, 0.0, 0.0, -1.0], dtype=complex)
    L0 = length(c0, 400)
    print(f'  z^3-1: L={L0:.12f}')
    rng = np.random.default_rng(114)
    best = None
    for k in range(10):
        x0 = np.array([rng.uniform(-1.5, 1.5), rng.uniform(-2, 2), rng.uniform(-2, 2)])
        x, val = nelder_mead(lambda x: -length(coeffs3(x), 128), x0, step=0.3, maxiter=500)
        L = length(coeffs3(x), 400)
        print(f'  start {k}: x={np.round(x,6).tolist()}  L(128)={-val:.12f}  L(400)={L:.12f}')
        if best is None or L > best[2]:
            best = (x, -val, L)
    x = best[0]
    print(f'  best params u={x[0]:.12f} v={x[1]:.12f}+{x[2]:.12f}i')
    print(f'  best L = {best[2]:.15f}   vs z^3-1 = {L0:.15f}   delta = {best[2]-L0:.3e}')
    np.save('certificates/n3_best.npy', coeffs3(x))


def run_opt4():
    print('== n=4: p=z^4+b z^2+c z+d, b,c complex, d>0 (rotation gauge) ==')
    c0 = np.array([1.0, 0.0, 0.0, 0.0, -1.0], dtype=complex)
    L0 = length(c0, 400)
    print(f'  z^4-1: L={L0:.12f}')
    rng = np.random.default_rng(4114)
    best = None
    for k in range(6):
        x0 = np.array([rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5),
                       rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5),
                       rng.uniform(-1, 1)])
        x, val = nelder_mead(lambda x: -length(coeffs4(x), 96), x0, step=0.3, maxiter=450)
        L = length(coeffs4(x), 400)
        print(f'  start {k}: x={np.round(x,6).tolist()}  L(96)={-val:.12f}  L(400)={L:.12f}')
        if best is None or L > best[2]:
            best = (x, -val, L)
    x = best[0]
    print(f'  best b={x[0]:.12f}+{x[1]:.12f}i c={x[2]:.12f}+{x[3]:.12f}i d={math.exp(x[4]):.12f}')
    print(f'  best L = {best[2]:.15f}   vs z^4-1 = {L0:.15f}   delta = {best[2]-L0:.3e}')
    np.save('certificates/n4_best.npy', coeffs4(x))


def run_local5():
    print('== n=5: local check around z^5-1 (finite-difference gradient) ==')
    c0 = np.zeros(6, dtype=complex); c0[0] = 1; c0[-1] = -1
    L0 = length(c0, 400)
    print(f'  z^5-1: L={L0:.12f}')
    rng = np.random.default_rng(5114)
    h = 1e-4
    for trial in range(8):
        d = rng.normal(size=6) + 1j * rng.normal(size=6)
        d[0] = 0
        d = d / np.linalg.norm(d)
        Lp = length(c0 + h * d, 300); Lm = length(c0 - h * d, 300)
        grad = (Lp - Lm) / (2 * h)
        print(f'  dir {trial}: Lp{L} = {Lp:.12f}  Lm = {Lm:.12f}  directional derivative = {grad:+.3e}')
    print('  (a local maximum requires every directional derivative ~ 0 and both sides smaller)')


# ------------------------------------------------------------------ final ----
def run_final():
    import mpmath as mp
    mp.mp.dps = 40
    print('== convergence of the quadrature (double precision) at certificate points ==')
    cands = []
    c2 = np.array([1.0, 0.0, -1.0], dtype=complex)
    cands.append(('n2_z2-1', c2))
    c3 = np.array([1.0, 0.0, 0.0, -1.0], dtype=complex)
    cands.append(('n3_z3-1', c3))
    try:
        c3b = np.load('certificates/n3_best.npy'); cands.append(('n3_best', c3b))
    except Exception:
        pass
    c4 = np.array([1.0, 0.0, 0.0, 0.0, -1.0], dtype=complex)
    cands.append(('n4_z4-1', c4))
    try:
        c4b = np.load('certificates/n4_best.npy'); cands.append(('n4_best', c4b))
    except Exception:
        pass
    for name, c in cands:
        Ls = [length(c, nt) for nt in (100, 200, 400, 800)]
        Lm = length_mp(c, 200, 40)
        print(f'  {name}: coeffs={np.round(c.real,10).tolist()} + i {np.round(c.imag,10).tolist()}')
        print(f'    double nt=100/200/400/800: ' + ' / '.join(f'{x:.13f}' for x in Ls))
        print(f'    40-digit mpmath nt=200  : {mp.nstr(Lm, 25)}')
        print(f'    Richardson (h^2) 800    : {Ls[3] + (Ls[3]-Ls[2])/3:.15f}')
    print()
    print('== summary of the official value at z^n-1 ==')
    for n in (1, 2, 3, 4, 5):
        c = np.zeros(n + 1, dtype=complex); c[0] = 1; c[-1] = -1
        print(f'  n={n}: L(z^n-1) = {length(c, 800):.12f}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['check', 'scan2', 'opt3', 'opt4', 'local5', 'final'])
    ap.add_argument('--json', default=None)
    a = ap.parse_args()
    {'check': run_checks, 'scan2': run_scan2, 'opt3': run_opt3,
     'opt4': run_opt4, 'local5': run_local5, 'final': run_final}[a.mode]()


if __name__ == '__main__':
    main()
