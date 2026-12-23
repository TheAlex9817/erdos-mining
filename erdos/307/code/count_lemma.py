#!/usr/bin/env python3
"""Exact computation of the smallest k with sum_{i<=k} 1/p_i >= 2.

The problem page states |P union Q| >= 60 for any solution, because
P, Q are disjoint and 2 <= A + B = sum_{p in P union Q} 1/p (AM-GM on A*B=1).
This script computes exactly how many primes that argument needs, using
Fraction arithmetic (no floating point).
"""
from fractions import Fraction


def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(n**0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = bytearray(len(sieve[i * i :: i]))
    return [i for i in range(n + 1) if sieve[i]]


ps = primes_upto(400)
s = Fraction(0)
k_min = None
for k, p in enumerate(ps, 1):
    s += Fraction(1, p)
    print(f"{k:3d} p={p:3d} partial sum = {s} = {float(s):.9f}")
    if k_min is None and s >= 2:
        k_min = k
        print(f"FIRST k with sum >= 2: k = {k}, sum = {float(s):.9f}")
        break
assert k_min is not None
assert sum((Fraction(1, p) for p in ps[: k_min - 1]), Fraction(0)) < 2
print(f"RESULT: minimal number of primes with reciprocal sum >= 2 is {k_min}")
