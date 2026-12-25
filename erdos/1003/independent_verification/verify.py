#!/usr/bin/env python3
"""Independent verifier for the Erdős #1003 restricted-list extension package.

Checks, using only the Python standard library:
  1. Exact radical classification (Theorem 1 and Theorem 2 of the cited
     restricted framework) for omega(O) <= 3 and for omega(O) = 4, 5 !| O,
     plus the fact that the 5 | O, omega(O)=4 branch has infinitely many
     admissible radicals (explaining the 5 !| O restriction).
  2. Exact independent lattice-point counts of exponent vectors
     O = prod p_i^{a_i} (a_i >= 1) up to 10^80 and 10^85 for the six radicals,
     matching (a) the published 10^80 counts in the reference repositories'
     out_a/out_b JSON, (b) the primary base-2 search, and (c) the independent
     base-3 band search.
  3. Every hit from both searches: exact radical check, exact big-int
     factorization of O and E = O +-1, exact totient comparison, and
     radical-kernel bijection certificate Su - Rv = 1.  Confirms the exact
     solution set for omega(O)=4, 5 !| O and O <= 10^85 is
     {5186, 5187, 525986, 7378371}, with no new solutions in
     (7,378,371, 10^85].
  4. Independent base-3 search over the NEW band (10^80, 10^85] finds no
     hits (and hence no solutions).
  5. OEIS A001274 prefix cross-check: enumerating all O in the six radicals
     up to 10^15 and intersecting with the complete OEIS b-file (42,499
     terms) returns exactly the same four solutions.
"""

import bisect
import json
import math
import os
import sys
import time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")

RADS = [(3003, (3, 7, 11, 13)),
        (3927, (3, 7, 11, 17)),
        (4389, (3, 7, 11, 19)),
        (5313, (3, 7, 11, 23)),
        (4641, (3, 7, 13, 17)),
        (5187, (3, 7, 13, 19))]
RAD_DICT = dict(RADS)
EXPECTED_SOLUTIONS = [5186, 5187, 525986, 7378371]
EXPECTED_OS = [(5187, -1), (5187, 1), (525987, -1), (7378371, 1)]


class Violation(Exception):
    pass


def fail(msg):
    raise Violation(msg)


# ---------- deterministic 64-bit primality and factorization ----------

def is_prime(n):
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n == p:
            return True
        if n % p == 0:
            return False
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    # Deterministic for n < 2^64; also more than enough for all hits here.
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022,
              3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


_rng_state = 0x123456789abcdef


def _next_rand():
    global _rng_state
    _rng_state = (1103515245 * _rng_state + 12345) & ((1 << 64) - 1)
    return _rng_state


def pollard_rho(n):
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    while True:
        c = _next_rand() % (n - 1) + 1
        x = _next_rand() % (n - 2) + 2
        y = x
        d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = math.gcd(abs(x - y), n)
        if d != n:
            return d


def factor_exact(n):
    if n < 1:
        fail(f"factor_exact non-positive {n}")
    out = {}
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            out[m] = out.get(m, 0) + 1
            continue
        d = pollard_rho(m)
        stack.append(d)
        stack.append(m // d)
    return out


def phi_from_factor(f):
    r = 1
    for p, e in f.items():
        r *= (p - 1) * (p ** (e - 1))
    return r


def rad_from_factor(f):
    r = 1
    for p in f:
        r *= p
    return r


def phi_exact(n):
    return phi_from_factor(factor_exact(n))


# ---------- radical classification proofs ----------

def is_prime_small(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def verify_classification():
    # (3.1): 2*phi(T) <= T + 1 necessary, from phi(O)/O <= (1+1/O)/2.
    # Theorem 1: O > 1 and 3 !| O => omega(O) >= 7.
    primes_ge5 = [5, 7, 11, 13, 17, 19]
    T = 1
    for p in primes_ge5:
        T *= p
    ph = 1
    for p in primes_ge5:
        ph *= (p - 1)
    if not (2 * ph > T + 1):
        fail("Theorem 1 k=6 inequality failed")
    if (T, ph) != (1616615, 829440):
        fail("Theorem 1 k=6 values unexpected")
    # show each smaller k also fails using smallest primes >=5
    for k in range(1, 7):
        ps = primes_ge5[:k]
        tk = math.prod(ps)
        phk = math.prod(p - 1 for p in ps)
        if not (2 * phk > tk + 1):
            fail(f"Theorem 1 failed at k={k}")
    # at k=7 adding 23 drops below 1/2 (sharpness)
    if not (Fraction(2 * 829440 * 22, 1616615 * 23) < 1):
        fail("Theorem 1 sharpness check failed")

    # omega=1: 2(p-1) <= p+1 => p <= 3 -> O=3
    # omega=2: 2*(2/3)*((q-1)/q) <= 1 + 1/(3q) -> q=5, O=15
    # omega=3:
    if not (Fraction(2 * 4 * 6 * 10, 5 * 7 * 11) > 1):
        fail("omega=3 smallest without 3 should exceed 1")
    # so 3 | T. Next if q >= 7: 3*7*11 ratio
    if not (Fraction(2 * 2 * 6 * 10, 3 * 7 * 11) > 1):
        fail("omega=3 smallest with 3 and q>=7 should exceed 1")
    beta_bound = []
    for r in range(7, 100, 2):
        if not is_prime_small(r):
            continue
        tr = 15 * r
        if 16 * (r - 1) <= tr + 1:
            beta_bound.append(r)
        if r > 25:
            break
    rad3 = [15 * r for r in beta_bound]
    if sorted(rad3) != [105, 165, 195, 255]:
        fail(f"omega=3 radicals mismatch {rad3}")

    # omega=4, 5 !| O.
    # 3 must divide T (Theorem 1 excludes 3 !| O since omega=4 < 7).
    # Next prime must be 7: 2*2/3*10/11*12/13*16/17 > 1
    if not (Fraction(2 * 2 * 10 * 12 * 16, 3 * 11 * 13 * 17) > 1):
        fail("omega=4 p2>=11 exclusion failed")
    # Third prime in {11,13}: 2*2/3*6/7*16/17*18/19 > 1
    if not (Fraction(2 * 2 * 6 * 16 * 18, 3 * 7 * 17 * 19) > 1):
        fail("omega=4 p3>=17 exclusion failed")
    r4 = []
    for r in (11, 13):
        # solve 2*2*6*(r-1)*(s-1) <= 3*7*r*s + 1 for prime s > r
        s = r + 2
        while s <= 1000:
            if is_prime_small(s):
                T4 = 3 * 7 * r * s
                ph4 = 2 * 6 * (r - 1) * (s - 1)
                if 2 * ph4 <= T4 + 1:
                    r4.append(T4)
            s += 2
        # Once inequality fails monotonically it stays failed; check one large s
    # finite bound: for r=11, s<=26; for r=13, s<=19
    for r, smax in ((11, 23), (13, 19)):
        ulist = []
        ts = 0
        for s in range(r + 2, 200, 2):
            if not is_prime_small(s):
                continue
            T4 = 3 * 7 * r * s
            ph4 = 2 * 6 * (r - 1) * (s - 1)
            if 2 * ph4 <= T4 + 1:
                ts = s
                ulist.append(s)
        # verify next prime after ts fails and monotonic decreasing ratio means all later fail
        nxt = ts + 2
        while not is_prime_small(nxt):
            nxt += 2
        Tn = 3 * 7 * r * nxt
        phn = 2 * 6 * (r - 1) * (nxt - 1)
        if 2 * phn <= Tn + 1:
            fail(f"bound monotonicity failed for r={r}")
    if sorted(r4) != [3003, 3927, 4389, 4641, 5187, 5313]:
        fail(f"omega=4 5!|O radicals mismatch {r4}")

    # 5 | O, omega=4 branch is infinite: T = 3*5*7*q for every prime q>7
    for q in (11, 13, 17, 101, 1009):
        if not is_prime_small(q):
            continue
        Tq = 3 * 5 * 7 * q
        phq = 2 * 4 * 6 * (q - 1)
        if not (2 * phq <= Tq + 1):
            fail("5|O infinite-family check failed")
    return True


# ---------- lattice counting ----------

def count_lattice(ps, limit):
    """Exact count of a_i >= 1 with prod ps[i]^a_i <= limit (4 primes)."""
    p0, p1, p2, p3 = ps
    powers3 = []
    v = p3
    while v <= limit:
        powers3.append(v)
        v *= p3
    min_rest = p1 * p2 * p3
    count = 0
    v0 = p0
    while v0 * min_rest <= limit:
        v1 = v0 * p1
        while v1 * p2 * p3 <= limit:
            v2 = v1 * p2
            while v2 * p3 <= limit:
                count += bisect.bisect_right(powers3, limit // v2)
                v2 *= p2
            v1 *= p1
        v0 *= p0
    return count


# ---------- hits and exact solutions ----------

def check_hit(O, sign, T, upper, base, phi_ps, strip_ps, collect):
    if O <= 1 or O > upper:
        fail(f"hit O={O} outside (1, 10^..]")
    if sign not in (-1, 1):
        fail(f"bad sign {sign}")
    fO = factor_exact(O)
    if rad_from_factor(fO) != T:
        fail(f"hit O={O} does not have radical {T}")
    E = O + sign
    if E <= 1:
        fail(f"hit E={E} invalid")
    phiO = phi_from_factor(fO)
    M = E
    # strip primes in phi_ps not dividing T
    radset = set(factor_exact(T).keys())
    strip = [p for p in phi_ps if p not in radset]
    for sp in strip:
        while M % sp == 0:
            M //= sp
    if M != 1 and pow(base, phiO, M) != 1:
        # Note: a solver's prefilter may additionally prune candidates, but
        # every reported hit must pass the stated base Fermat condition.
        fail(f"hit O={O} sign={sign} fails necessary base-{base} condition")
    fE = factor_exact(E)
    phiE = phi_from_factor(fE)
    if phiO == phiE:
        # Structural necessary conditions of the smooth-Fermat criterion.
        fM = factor_exact(M) if M > 1 else {}
        for p, e in fM.items():
            if e > 1:
                fail(f"cofactor M not squarefree for solution O={O}")
            if phiO % (p - 1) != 0:
                fail(f"(p-1) does not divide phi(O) for solution O={O}, p={p}")
        n = min(O, E)
        collect.add(n)
        verify_radical_kernel(n)
        return True
    return False


def verify_radical_kernel(n):
    fR = factor_exact(n)
    fS = factor_exact(n + 1)
    R = rad_from_factor(fR)
    S = rad_from_factor(fS)
    pR = 1
    for p in fR:
        pR *= (p - 1)
    pS = 1
    for p in fS:
        pS *= (p - 1)
    g = math.gcd(pR, pS)
    u = pR // g
    v = pS // g
    if n != R * v or n + 1 != S * u or S * u - R * v != 1:
        fail(f"radical-kernel certificate failed for n={n}")


def verify_oeis_prefix():
    path = os.path.join(RES, "oeis_b001274.txt")
    vals = set()
    count = 0
    with open(path) as fh:
        for line in fh:
            parts = line.split()
            if len(parts) == 2:
                count += 1
                vals.add(int(parts[1]))
    if count != 42499:
        fail(f"OEIS b-file unexpected term count {count}")
    if max(vals) >= 10 ** 15:
        fail("OEIS b-file max >= 10^15")
    found = set()
    limit = 10 ** 15
    for T, ps in RADS:
        p0, p1, p2, p3 = ps
        v0 = p0
        while v0 * p1 * p2 * p3 <= limit:
            v1 = v0 * p1
            while v1 * p2 * p3 <= limit:
                v2 = v1 * p2
                while v2 * p3 <= limit:
                    v3 = v2
                    while v3 * p3 <= limit:
                        v3 *= p3
                        for n in (v3 - 1, v3):
                            if n in vals:
                                found.add(n)
                    v2 *= p2
                v1 *= p1
            v0 *= p0
    if sorted(found) != EXPECTED_SOLUTIONS:
        fail(f"OEIS prefix restriction mismatch: {sorted(found)}")
    return count


def main():
    t0 = time.monotonic()
    verify_classification()
    print("classification: PASS")

    prim = json.load(open(os.path.join(RES, "primary_1e85.json")))
    ind = json.load(open(os.path.join(RES, "independent_band_80_85.json")))
    ref_a = json.load(open(os.path.join(RES, "reference_gudrtb_out_a.json")))
    ref_b = json.load(open(os.path.join(RES, "reference_gudrtb_out_b.json")))

    # Reference 10^80 candidate counts for the six omega=4 radicals.
    ref_a_map = {r["rad"]: r for r in ref_a["results"] if r["exp10"] == 80}
    ref_b_map = {r["rad"]: r for r in ref_b["results"] if r["exp10"] == 80}
    if set(ref_a_map) != set(T for T, _ in RADS):
        fail("reference out_a omega=4 radical set mismatch")
    if set(ref_b_map) != set(T for T, _ in RADS):
        fail("reference out_b omega=4 radical set mismatch")

    N80 = 10 ** 80
    N85 = 10 ** 85
    total80 = 0
    total85 = 0
    prim_map = {r["rad"]: r for r in prim["results"]}
    ind_map = {r["rad"]: r for r in ind["results"]}
    if set(prim_map) != set(RAD_DICT):
        fail("primary radical set mismatch")
    if set(ind_map) != set(RAD_DICT):
        fail("independent radical set mismatch")

    solutions = set()
    total_prim_hits = 0
    total_ind_hits = 0
    for T, ps in RADS:
        c80 = count_lattice(ps, N80)
        c85 = count_lattice(ps, N85)
        total80 += c80
        total85 += c85
        # references agree with independent count at 10^80
        if ref_a_map[T]["candidates"] != c80:
            fail(f"reference out_a count mismatch at 10^80 rad={T}")
        if ref_b_map[T]["candidates"] != c80:
            fail(f"reference out_b count mismatch at 10^80 rad={T}")
        # primary
        if prim_map[T]["candidates"] != c85:
            fail(f"primary count mismatch rad={T}: {prim_map[T]['candidates']} != {c85}")
        if prim_map[T]["exp10"] != 85:
            fail("primary exp10 mismatch")
        phiT = math.prod(p - 1 for p in ps)
        phi_ps = set(ps)
        x = phiT
        d = 2
        while d * d <= x:
            if x % d == 0:
                phi_ps.add(d)
                while x % d == 0:
                    x //= d
            d += 1 if d == 2 else 2
        if x > 1:
            phi_ps.add(x)
        phi_ps = sorted(phi_ps)
        for hit in prim_map[T]["hits"]:
            O = int(hit[0])
            sgn = int(hit[1])
            total_prim_hits += 1
            check_hit(O, sgn, T, N85, 2, phi_ps, None, solutions)
        # independent band
        if ind_map[T]["total_candidates"] != c85:
            fail(f"independent total count mismatch rad={T}")
        if ind_map[T]["tested_candidates"] != c85 - c80:
            fail(f"independent band count mismatch rad={T}")
        if ind.get("lo_exp") != 80 or ind.get("hi_exp") != 85:
            fail("independent band exponent mismatch")
        for hit in ind_map[T]["hits"]:
            O = int(hit[0])
            sgn = int(hit[1])
            total_ind_hits += 1
            check_hit(O, sgn, T, N85, 3, phi_ps, None, solutions)
            if O <= N80:
                fail("independent band hit below 10^80")

    if sorted(solutions) != EXPECTED_SOLUTIONS:
        fail(f"solution set mismatch: {sorted(solutions)}")
    for n in EXPECTED_SOLUTIONS:
        verify_radical_kernel(n)
    if total_ind_hits != 0:
        fail(f"independent base-3 band found hits: {total_ind_hits}")

    oeis_count = verify_oeis_prefix()
    dt = time.monotonic() - t0
    print(f"counts: 10^80 total={total80:,} (matches out_a/out_b), 10^85 total={total85:,}")
    print(f"primary hits (base 2): {total_prim_hits}")
    print(f"independent band hits (base 3, new band): {total_ind_hits}")
    print(f"solutions with omega(O)=4, 5!|O, O<=10^85: {sorted(solutions)}")
    print(f"OEIS b-file terms checked: {oeis_count}")
    print(f"RESULT: ALL CHECKS PASSED (elapsed={dt:.2f}s)")


if __name__ == "__main__":
    try:
        main()
    except Violation as e:
        print(f"VIOLATION: {e}")
        sys.exit(10)
