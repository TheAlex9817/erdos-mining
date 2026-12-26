#!/usr/bin/env python3
"""Independent Python reference implementation for Erdos #943."""
import math

def is_squarefree(n):
    if n <= 1:
        return True
    d = 2
    while d * d <= n:
        if n % d == 0:
            n //= d
            if n % d == 0:
                return False
        d += 1 if d == 2 else 2
    return True

def powerful_up_to(X):
    out = set()
    b = 1
    while b * b * b <= X:
        if is_squarefree(b):
            b3 = b * b * b
            a = 1
            while a * a * b3 <= X:
                out.add(a * a * b3)
                a += 1
        b += 1
    return sorted(out)

def count_r(X):
    P = powerful_up_to(X)
    r = [0] * (X + 1)
    nP = len(P)
    for i in range(nP):
        a = P[i]
        for j in range(i, nP):
            s = a + P[j]
            if s > X:
                break
            r[s] += 1
    return P, r
