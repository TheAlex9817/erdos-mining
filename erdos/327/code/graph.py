"""Exact graph construction for Erdos problem #327 variants.

Variant 1 (A384927): forbidden pair x<y iff (x+y) | x*y.
Variant 2 (A398582): forbidden pair x<y iff (x+y) | 2*x*y.

For x=g*a, y=g*b with gcd(a,b)=1 and a<b:
  variant 1: a+b | g,            so g = k*(a+b)
  variant 2: a+b | 2*g,          so g = k*((a+b)/gcd(a+b,2))
Every forbidden pair arises this way.  The loop bound uses only the lower
bound m >= (a+b)/2 in variant 2; this avoids the non-monotone break caused
by gcd(a+b,2).
"""
from math import gcd


def forbidden_edges(n, variant=2):
    assert variant in (1, 2)
    edges = []
    for a in range(1, n + 1):
        b = a + 1
        while True:
            d = a + b
            if variant == 1:
                if a * d > n:
                    break
                m = d
            else:
                if a * d > 2 * n:
                    break
                m = d // gcd(d, 2)
            if a * m <= n and b * m <= n and gcd(a, b) == 1:
                kmax = n // (b * m)
                for k in range(1, kmax + 1):
                    edges.append((k * m * a, k * m * b))
            b += 1
    return edges


def adjacency(n, variant=2, edges=None):
    if edges is None:
        edges = forbidden_edges(n, variant)
    adj = [set() for _ in range(n + 1)]
    for x, y in edges:
        assert 1 <= x < y <= n
        adj[x].add(y)
        adj[y].add(x)
    return adj


def is_independent(S, adj):
    S = set(S)
    for x in S:
        for y in adj[x]:
            if y in S and y > x:
                return False, (x, y)
    return True, None


def check_condition_direct(S, variant=2):
    L = sorted(set(S))
    if len(L) != len(S):
        return False, "duplicate"
    for i, x in enumerate(L):
        for y in L[i + 1:]:
            lhs = (x * y) if variant == 1 else (2 * x * y)
            if lhs % (x + y) == 0:
                return False, (x, y)
    return True, None
