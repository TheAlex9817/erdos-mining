#!/usr/bin/env python3
"""Erdos #366 exact reference sweep (Python stdlib only).

Question: is there n > 0 such that n is 2-full and n+1 is 3-full?
m is k-full iff p | m  =>  p^k | m for every prime p.

Facts used
  * every k-full number is generated without gaps by
        2-full: m = a^2 b^3      (any exponent e >= 2 equals 2a+3b)
        3-full: m = a^3 b^4 c^5  (any exponent e >= 3 equals 3a+4b+5c)
  * exactness: deterministic Miller-Rabin valid for n < 2^64 (fixed
    bases), Pollard-Brent rho factorization, and a smallest-prime-factor
    sieve cross-check of the predicates.

Usage: python3 sweep.py [NA] [NB]
  NA  direction A bound: all 2-full n <= NA, test n+1   (default 10**10)
  NB  direction B bound: all 3-full m <= NB, test m-1   (default 10**12)
"""

import math
import sys
import time

SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
                53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime(n):
    """Deterministic Miller-Rabin, valid for every n < 2^64."""
    if n < 2:
        return False
    for p in MR_BASES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in MR_BASES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard_brent(n):
    """Return a non-trivial factor of composite n (Brent's rho variant)."""
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    while True:
        y, r, q, g, m = 2, 1, 1, 1, 128
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = math.gcd(q, n)
                k += m
            r *= 2
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = math.gcd(abs(x - ys), n)
        if g != n:
            return g
        c += 1


def factorint(n, out=None):
    """Exact prime factorization of n, as {prime: exponent}."""
    if out is None:
        out = {}
    if n == 1:
        return out
    if is_prime(n):
        out[n] = out.get(n, 0) + 1
        return out
    d = pollard_brent(n)
    factorint(d, out)
    factorint(n // d, out)
    return out


def is_k_full(n, k):
    """Exact test: every prime p | n satisfies p^k | n."""
    if n <= 0:
        return False
    r = n
    for p in SMALL_PRIMES:
        if r % p == 0:
            e = 0
            while r % p == 0:
                r //= p
                e += 1
            if e < k:
                return False
    if r == 1:
        return True
    return all(e >= k for e in factorint(r).values())


def gen_k_full(k, bound):
    """All k-full numbers <= bound, sorted, from the canonical forms."""
    res = set()
    if k == 2:
        a = 1
        while a * a <= bound:
            a2 = a * a
            b = 1
            while a2 * b ** 3 <= bound:
                res.add(a2 * b ** 3)
                b += 1
            a += 1
    elif k == 3:
        c = 1
        while c ** 5 <= bound:
            c5 = c ** 5
            b = 1
            while b ** 4 * c5 <= bound:
                b4c5 = b ** 4 * c5
                a = 1
                while a ** 3 * b4c5 <= bound:
                    res.add(a ** 3 * b4c5)
                    a += 1
                b += 1
            c += 1
    else:
        raise ValueError(k)
    return sorted(res)


def spf_sieve(limit):
    spf = list(range(limit + 1))
    i = 2
    while i * i <= limit:
        if spf[i] == i:
            for j in range(i * i, limit + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    return spf


def min_prime_exponent(x, spf):
    best = 10 ** 9
    while x > 1:
        p = spf[x]
        e = 0
        while x % p == 0:
            x //= p
            e += 1
        best = min(best, e)
    return best


def selfcheck(xmax):
    """Compare is_k_full against SPF-sieve exponents for every x <= xmax."""
    spf = spf_sieve(xmax)
    for x in range(1, xmax + 1):
        if x == 1:
            assert is_k_full(1, 2) and is_k_full(1, 3)
            continue
        me = min_prime_exponent(x, spf)
        for k in (2, 3):
            if is_k_full(x, k) != (me >= k):
                raise AssertionError((x, k))
    return xmax


def main():
    na = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 10
    nb = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 12
    t0 = time.perf_counter()

    print("== controls (generic predicate pair) ==")
    controls = [
        (8, 3, 2, True, "documented: 8=2^3 is 3-full, 9=3^2 is 2-full"),
        (8, 2, 3, False, "reverse sense: 9 is not 3-full"),
        (12167, 3, 2, True, "documented: 12167=23^3, 12168=2^3*3^2*13^2"),
        (12167, 2, 3, False, "reverse sense: 12168 is not 3-full"),
        (288, 2, 2, True, "Golomb pair 288=2^5*3^2, 289=17^2"),
        (9800, 2, 2, True, "Golomb pair 9800=2^3*5^2*7^2, 9801=99^2"),
    ]
    for n, k1, k2, expect, why in controls:
        got = is_k_full(n, k1) and is_k_full(n + 1, k2)
        print("  n=%6d  n %d-full and n+1 %d-full -> %-5s (expected %-5s)  [%s]"
              % (n, k1, k2, got, expect, why))
        assert got == expect

    t = time.perf_counter()
    xmax = 200000
    selfcheck(xmax)
    print("== predicate self-check vs SPF sieve: agreement for all x <= %d, k in {2,3}  [%.2fs] =="
          % (xmax, time.perf_counter() - t))

    print("== direction A: all 2-full n <= %d, test n+1 for 3-full ==" % na)
    t = time.perf_counter()
    cand_a = gen_k_full(2, na)
    wit_a = [n for n in cand_a if is_k_full(n + 1, 3)]
    print("  generated %d 2-full numbers" % len(cand_a))
    print("  witnesses: %s" % (wit_a if wit_a else "none"))
    print("  [%.2fs]" % (time.perf_counter() - t))

    print("== direction B: all 3-full m <= %d, test m-1 for 2-full ==" % nb)
    t = time.perf_counter()
    cand_b = gen_k_full(3, nb)
    wit_b = [m - 1 for m in cand_b if m > 1 and is_k_full(m - 1, 2)]
    print("  generated %d 3-full numbers" % len(cand_b))
    print("  witnesses: %s" % (wit_b if wit_b else "none"))
    print("  [%.2fs]" % (time.perf_counter() - t))

    assert wit_a == wit_b
    print("total: %.2fs" % (time.perf_counter() - t0))


if __name__ == "__main__":
    main()
