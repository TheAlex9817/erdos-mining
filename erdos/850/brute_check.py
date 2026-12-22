#!/usr/bin/env python3
"""Independent brute-force check for Erdos #850 up to N.

rad is computed from a smallest-prime-factor sieve (a different algorithm
from the C program's prime-multiple sieve), then exact collisions of
(rad(n), rad(n+1), rad(n+2)) are looked up in a dict.

Usage: python3 brute_check.py N
"""
import sys


def main():
    N = int(sys.argv[1])
    spf = list(range(N + 1))
    i = 2
    while i * i <= N:
        if spf[i] == i:
            for m in range(i * i, N + 1, i):
                if spf[m] == m:
                    spf[m] = i
        i += 1
    rad = [1] * (N + 1)
    for n in range(2, N + 1):
        m, r = n, 1
        while m > 1:
            p = spf[m]
            r *= p
            while m % p == 0:
                m //= p
        rad[n] = r
    seen = {}
    cols = []
    for n in range(1, N - 1):
        key = (rad[n], rad[n + 1], rad[n + 2])
        if key in seen:
            cols.append((seen[key], n, key))
        else:
            seen[key] = n
    print(f"N={N} signatures={N - 2} distinct={len(seen)} collisions={len(cols)}")
    for x, y, key in cols:
        print(f"COLLISION x={x} y={y} sig={key}")


main()
