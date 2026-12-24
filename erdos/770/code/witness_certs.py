#!/usr/bin/env python3
"""Build independently checkable prime-factor certificates for all minimal bad
divisors d <= N (hence for every bad n <= N, since badness is upward closed
under divisibility).

For each minimal bad d, compute G = gcd(2^d-1, 3^d-1) with CPython big ints,
find a prime factor p of G by trial division, and record
  d, p, ord_p(2), ord_p(3)
with p verified prime and pow(2,d,p) = pow(3,d,p) = 1.
"""
import math
import sys

def is_prime(n):
    if n < 2: return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % q == 0: return n == q
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else:
            return False
    return True

def smallest_prime_factor(n):
    if n % 2 == 0: return 2
    p = 3
    while p * p <= n:
        if n % p == 0: return p
        p += 2
    return n

def order(a, p):
    o = p - 1
    for q, _ in factor_small(p - 1):
        while o % q == 0 and pow(a, o // q, p) == 1:
            o //= q
    return o

def factor_small(m):
    out = []
    p = 2
    while p * p <= m:
        if m % p == 0:
            e = 0
            while m % p == 0: m //= p; e += 1
            out.append((p, e))
        p += 1 if p == 2 else 2
    if m > 1: out.append((m, 1))
    return out

def cert_one(d):
    G = math.gcd(2**d - 1, 3**d - 1)
    assert G > 1, "minimal bad divisor %d has gcd 1" % d
    p = smallest_prime_factor(G)
    assert is_prime(p) and pow(2, d, p) == 1 and pow(3, d, p) == 1
    o2, o3 = order(2, p), order(3, p)
    assert d % (o2 * o3 // math.gcd(o2, o3)) == 0
    return d, p, o2, o3

def main():
    infile, outfile = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    ds = [int(l) for l in open(infile)]
    if workers > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=workers) as ex:
            rows = list(ex.map(cert_one, ds, chunksize=8))
    else:
        rows = [cert_one(d) for d in ds]
    with open(outfile, "w") as f:
        f.write("d\tp\tord_p2\tord_p3\n")
        for d, p, o2, o3 in rows:
            f.write("%d\t%d\t%d\t%d\n" % (d, p, o2, o3))
    print("certified %d minimal bad divisors" % len(rows))

if __name__ == "__main__":
    main()
