#!/usr/bin/env python3
"""Independent verification by multiplicative orders.

For every prime p not in {2,3}, set d_p = lcm(ord_p(2), ord_p(3)).
Then p | gcd(2^n-1, 3^n-1) <=> d_p | n.  Hence the set of bad n <= N is
exactly the union of multiples of d_p <= N over all such primes p.

This script enumerates primes p <= P (with a smallest-prime-factor sieve up
to P-1 to factor p-1), computes the two multiplicative orders by distinct
prime-power reduction, and sieves multiples of d_p.  Agreement with the
direct big-integer GCD census is an independent confirmation, and also
exhibits small prime witnesses for the bad n.
"""
import sys
import math

def run(N, P):
    limit = P
    spf = list(range(limit + 1))
    i = 2
    while i * i <= limit:
        if spf[i] == i:
            for j in range(i * i, limit + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    def factor(m):
        out = []
        while m > 1:
            p = spf[m]
            e = 0
            while m % p == 0:
                m //= p; e += 1
            out.append((p, e))
        return out

    bad = bytearray(N + 1)
    witness = [0] * (N + 1)
    pcount = 0
    for p in range(5, P + 1, 2):
        if spf[p] != p:
            continue
        pcount += 1
        fac = factor(p - 1)
        o2, o3 = p - 1, p - 1
        for q, e in fac:
            pe = q ** e
            while o2 % q == 0 and pow(2, o2 // q, p) == 1:
                o2 //= q
            while o3 % q == 0 and pow(3, o3 // q, p) == 1:
                o3 //= q
        d = o2 * o3 // math.gcd(o2, o3)
        if d <= N:
            for k in range(d, N + 1, d):
                if witness[k] == 0:
                    witness[k] = p
                bad[k] = 1
    return bad, witness, pcount

if __name__ == "__main__":
    N = int(sys.argv[1]); P = int(sys.argv[2]); census = sys.argv[3]
    bad, witness, pcount = run(N, P)
    ours = [int(l) for l in open(census)]
    good = bytearray([1]) * (N + 1)
    for n in ours:
        good[n] = 0
    mismatches = [n for n in range(1, N + 1) if (bad[n] == 0) != (good[n] == 0)]
    print("N=%d P=%d primes=%d order_sieve_bad=%d census_bad=%d mismatches=%d" %
          (N, P, pcount, sum(bad), N - len(ours), len(mismatches)))
    if mismatches:
        print("first mismatches:", mismatches[:20])
        sys.exit(1)
