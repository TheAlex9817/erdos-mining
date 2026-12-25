#!/usr/bin/env python3
"""Independent Python verification (trial division) for Erdos #768 counts."""
import sys

def factor(n):
    f = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            f[d] = f.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f

def divisors(f):
    divs = [1]
    for p, e in f.items():
        cur = []
        pe = 1
        for _ in range(e + 1):
            for d in divs:
                cur.append(d * pe)
            pe *= p
        divs = cur
    return divs

def in_A(n):
    if n == 1:
        return True
    f = factor(n)
    primes = list(f)
    D = divisors(f)
    ok = [False] * len(primes)
    for d in D:
        if d <= 1:
            continue
        for i, p in enumerate(primes):
            if not ok[i] and d % p == 1:
                ok[i] = True
    return all(ok)

def count_upto(N):
    return sum(1 for n in range(1, N + 1) if in_A(n))

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    print(count_upto(N))
