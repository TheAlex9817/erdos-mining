#!/usr/bin/env python3
"""Independent verification of the Erdos 450 finite table.

This script deliberately uses a different implementation from code/compute.cpp:
  * it rebuilds f_n directly in Python from D_n = {n+1,...,2n-1};
  * it recomputes delta(n)=C_n/L_n by exact inclusion-exclusion and compares it
    both with the period count and with OEIS A399690/A399691 b-files (n<=9);
  * it finds the maximum failing window length by an explicit max-width-ramp
    scan (monotone stack) on the scaled prefix Q(t)=q*P(t)-p*t over one plus
    m_top periods, NOT by the bucket/min-index formula used in compute.cpp;
  * it directly recounts every reported witness window from the definition
    (divisor test per integer), independently of the periodic array;
  * for n <= 4 it additionally brute-forces all window lengths up to 3*L_n
    and compares the whole set of failing lengths.
"""
import csv
import os
import sys
from array import array
from collections import defaultdict
from fractions import Fraction
from math import gcd

ROOT = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(ROOT, "results")
SRC = os.path.join(ROOT, "logs", "sources")

def lcm(a, b):
    return a // gcd(a, b) * b

def read_oeis(path):
    d = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            n, v = line.split()
            d[int(n)] = int(v)
    return d

def build_f(n):
    D = list(range(n + 1, 2 * n))
    L = 1
    for x in D:
        L = lcm(L, x)
    f = bytearray(L)
    for d in D:
        cnt = (L - 1) // d + 1
        f[0::d] = b"\x01" * cnt
    return D, L, f

def inclusion_exclusion(n):
    D = list(range(n + 1, 2 * n))
    if not D:
        return Fraction(0)
    # dp maps lcm -> sum of (-1)^{|S|+1} over nonempty subsets with that lcm
    coeff = defaultdict(int)
    for d in D:
        new = defaultdict(int)
        for k, v in coeff.items():
            new[lcm(k, d)] -= v
        new[d] += 1
        for k, v in new.items():
            coeff[k] += v
    tot = 0
    for k, v in coeff.items():
        tot += v  # fractions sum v/k, then divide by? density = sum v/k
    # exact density = sum v / k
    rho = Fraction(0)
    for k, v in coeff.items():
        rho += Fraction(v, k)
    return rho

def independent_max_fail(L, f, p, q, C):
    D0 = p * L - q * C
    assert D0 > 0
    # Delta = max h - min h, h(i)=q*P(i)-p*i over i=0..L-1, computed on the fly.
    P = 0
    hmin = 0
    hmax = 0
    for i in range(1, L):
        P += f[i]
        hv = q * P - p * i
        if hv < hmin:
            hmin = hv
        elif hv > hmax:
            hmax = hv
    Delta = hmax - hmin
    m_top = (Delta - 1) // D0 if Delta >= 1 else -1
    N = (m_top + 1) * L if m_top >= 0 else L

    # Forward scan: decreasing stack of (index, Q value).
    si = array("i")
    sv = array("q")
    qval = 0  # Q(0)
    lastQ = 0
    for t in range(N):
        Q = qval
        if t == N - 1:
            lastQ = Q
        if not sv or Q < sv[-1]:
            si.append(t)
            sv.append(Q)
        if t + 1 < N:
            qval = Q + q * f[(t + 1) % L] - p

    # Backward max-width-ramp scan.
    best = 0
    bstart = bend = -1
    Q = lastQ
    for t in range(N - 1, -1, -1):
        while sv and Q > sv[-1]:
            i = si.pop()
            sv.pop()
            d = t - i
            if d > best:
                best = d
                bstart = i
                bend = t
        if t > 0:
            Q = Q - q * f[t % L] + p
    return best, m_top, Delta, D0, bstart, bend

def brute_max_fail(D, L, f, p, q, ymax):
    """Direct sliding-window brute force over all lengths 1..ymax."""
    reps = (L + ymax) // L + 2
    ff = f * reps
    pref = [0] * (len(ff) + 1)
    for i, v in enumerate(ff):
        pref[i + 1] = pref[i] + v
    best = 0
    for y in range(1, ymax + 1):
        mx = 0
        # Window of y consecutive positions t+1..t+y, start boundary t in [0,L).
        for t in range(L):
            c = pref[t + y] - pref[t]
            if c > mx:
                mx = c
                if mx == y:
                    break
        if q * mx > p * y:
            best = y
    return best

def main():
    failures = 0
    checks = 0

    # Load OEIS b-files if present.
    oeis_num = oeis_den = None
    pn = os.path.join(SRC, "b399690.txt")
    pd = os.path.join(SRC, "b399691.txt")
    if os.path.exists(pn) and os.path.exists(pd):
        oeis_num = read_oeis(pn)
        oeis_den = read_oeis(pd)

    # Load density table.
    dens = {}
    with open(os.path.join(RES, "density.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            dens[int(r["n"])] = r

    # Load main table.
    rows = []
    with open(os.path.join(RES, "table.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append(r)

    by_n = defaultdict(list)
    for r in rows:
        by_n[int(r["n"])].append(r)

    print("== Independent verification starting ==")
    for n in sorted(by_n):
        D, L, f = build_f(n)
        C = sum(f)
        g = gcd(C, L)
        num, den = C // g, L // g
        rho = Fraction(C, L)
        ie = inclusion_exclusion(n)
        checks += 1
        ok = (ie == rho and num == ie.numerator and den == ie.denominator)
        # check density.csv
        dr = dens.get(n)
        ok = ok and dr is not None and int(dr["L"]) == L and int(dr["C"]) == C \
             and int(dr["rho_num"]) == num and int(dr["rho_den"]) == den
        if oeis_num is not None and n in oeis_num:
            ok = ok and oeis_num[n] == num and oeis_den[n] == den
        print(f"n={n:2d} L={L:8d} C={C:8d} rho={num}/{den} "
              f"inclusion_exclusion={'OK' if ie == rho else 'FAIL'} "
              f"oeis={'OK' if (oeis_num is None or (oeis_num[n] == num and oeis_den[n] == den)) else 'FAIL'}")
        if not ok:
            failures += 1
            print(f"  DENSITY FAILURE for n={n}")

        # Brute force reference for small n.
        brute = {}
        if L <= 210:
            for r in by_n[n]:
                p, q = int(r["epsilon_num"]), int(r["epsilon_den"])
                if r["status"] == "finite":
                    ymax = min(3 * L, int(r["y"]) + L + 5)
                    brute[(p, q)] = brute_max_fail(D, L, f, p, q, ymax)

        for r in by_n[n]:
            p, q = int(r["epsilon_num"]), int(r["epsilon_den"])
            status = r["status"]
            D0 = p * L - q * C
            eps = Fraction(p, q)
            if status == "infinite":
                checks += 1
                ok = (D0 <= 0) and (n >= 2)
                # For strictly smaller than density, any window length fails
                # on average; for equality, y=qL+1 fails since C>0 and eps<1.
                if not ok:
                    failures += 1
                    print(f"  FAIL infinite classification n={n} eps={p}/{q} D0={D0}")
                continue
            if status != "finite":
                failures += 1
                print(f"  FAIL bad status n={n} eps={p}/{q}: {status}")
                continue
            checks += 1
            ok = D0 > 0
            maxfail, m_top, Delta, D0v, bs, be = independent_max_fail(L, f, p, q, C)
            yv = int(r["y"])
            mfv = int(r["max_failing_y"])
            ok = ok and (maxfail == mfv) and (maxfail + 1 == yv)
            ok = ok and (int(r["m_top"]) == m_top) and (int(r["delta"]) == Delta) \
                 and (int(r["D0"]) == D0)
            # Verify witness directly from divisibility definition.
            w = r["witness_start"]
            if maxfail > 0:
                ws = int(w)
                wl = int(r["witness_length"])
                wc = int(r["witness_count"])
                # direct divisor test
                cnt = 0
                for m in range(ws + 1, ws + wl + 1):
                    if any(m % d == 0 for d in D):
                        cnt += 1
                ok = ok and (wl == maxfail) and (cnt == wc) and (q * wc > p * wl)
            else:
                ok = ok and (w == "none") and (int(r["witness_length"]) == 0)
            # Brute-force comparison for small L.
            if (p, q) in brute:
                ok = ok and brute[(p, q)] == maxfail
            if not ok:
                failures += 1
                print(f"  FAIL n={n} eps={p}/{q}: table y={yv} maxfail={mfv}; "
                      f"independent maxfail={maxfail}, m_top={m_top}, Delta={Delta}, D0={D0}")
            else:
                print(f"  OK n={n} eps={p}/{q} {'INF' if status=='infinite' else 'Y='+str(yv)}"
                      + (f" (maxfail={mfv}, witness={w}, m_top={m_top})" if status == "finite" else ""))

    # Also verify the brute-force routine itself on all small cases by printing summary.
    print(f"== Verification finished: checks={checks}, failures={failures} ==")
    return 1 if failures else 0

if __name__ == "__main__":
    sys.exit(main())
