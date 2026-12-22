#!/usr/bin/env python3
"""Independent verification for the Erdos #993 computational sweep.

Exact integer arithmetic only.  Recomputes from scratch:
  r_n = rooted unlabelled trees   (Euler transform R = x*prod (1-x^m)^-r_m)
  t_n = free unlabelled trees     (unrooting T = R - (R^2 - R(x^2))/2)
  f_n = forests on n vertices    (Euler transform of t)
For n <= 8 it also enumerates every labelled tree through all Prufer
sequences, canonicalises with AHU, computes each independence polynomial by
exhaustive subset enumeration and checks unimodality.  Positive controls:
closed forms for paths and stars.

Usage: python3 verify.py [N]
"""
import sys, heapq
from math import comb
from itertools import product

def euler_transform(a, N):
    """coefficients of prod_{m>=1} (1-x^m)^(-a[m]) up to x^N, exact ints"""
    c = [0]*(N+1); c[0] = 1
    for n in range(1, N+1):
        if a[n] == 0:
            continue
        nc = [0]*(N+1)
        for i, ci in enumerate(c):
            if not ci:
                continue
            j = 0
            while i + j*n <= N:
                mult = comb(a[n] + j - 1, j) if j else 1
                nc[i + j*n] += ci*mult
                j += 1
        c = nc
    return c

def rooted_counts(N):
    r = [0]*(N+1)
    c = [0]*(N+1); c[0] = 1
    for n in range(1, N+1):
        r[n] = c[n-1]
        nc = [0]*(N+1)
        for i, ci in enumerate(c):
            if not ci:
                continue
            j = 0
            while i + j*n <= N:
                mult = comb(r[n] + j - 1, j) if j else 1
                nc[i + j*n] += ci*mult
                j += 1
        c = nc
    return r

def free_counts(r, N):
    t = [0]*(N+1)
    for n in range(1, N+1):
        S = sum(r[i]*r[n-i] for i in range(1, n))
        if n % 2 == 0:
            S -= r[n//2]
        assert S % 2 == 0, (n, S)
        t[n] = r[n] - S//2
    return t

def forest_counts(t, N):
    return euler_transform(t, N)

def prufer_tree(seq, n):
    """Pruefer sequence -> edge list of a labelled tree on 0..n-1"""
    deg = [1]*n
    for x in seq:
        deg[x] += 1
    leaves = [i for i in range(n) if deg[i] == 1]
    heapq.heapify(leaves)
    edges = []
    for x in seq:
        leaf = heapq.heappop(leaves)
        edges.append((leaf, x))
        deg[leaf] -= 1; deg[x] -= 1
        if deg[x] == 1:
            heapq.heappush(leaves, x)
    u = heapq.heappop(leaves); v = heapq.heappop(leaves)
    edges.append((u, v))
    return edges

def ahu_key(edges, n):
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b); adj[b].append(a)
    def enc(v, par):
        ch = sorted(enc(u, v) for u in adj[v] if u != par)
        return '(' + ''.join(ch) + ')'
    return min(enc(v, -1) for v in range(n))

def indep_poly(edges, n):
    coeff = [0]*(n+1)
    for mask in range(1 << n):
        ok = True
        for a, b in edges:
            if (mask >> a) & 1 and (mask >> b) & 1:
                ok = False
                break
        if ok:
            coeff[bin(mask).count('1')] += 1
    while len(coeff) > 1 and coeff[-1] == 0:
        coeff.pop()
    return coeff

def unimodal(p):
    """weak unimodality: exists m with p0<=...<=pm>=p(m+1)>=..."""
    down = False
    for a, b in zip(p, p[1:]):
        if b < a:
            down = True
        elif b > a and down:
            return False
    return True

def brute(n):
    if n == 1:
        return 1, 0
    """all labelled trees on n vertices -> distinct unlabelled ones"""
    seqs = [()] if n == 1 else product(range(n), repeat=n-2)
    seen = {}
    for s in seqs:
        e = prufer_tree(s, n)
        k = ahu_key(e, n)
        if k not in seen:
            seen[k] = e
    bad = sum(0 if unimodal(indep_poly(e, n)) else 1 for e in seen.values())
    return len(seen), bad

def controls():
    for n in range(1, 13):
        path = [(i, i+1) for i in range(n-1)]
        p = indep_poly(path, n)
        exp = [comb(n-k+1, k) if n-k+1 >= k else 0 for k in range(n+1)]
        while len(exp) > 1 and exp[-1] == 0:
            exp.pop()
        assert p == exp, ('path', n, p, exp)
        star = [(0, i) for i in range(1, n)]
        p = indep_poly(star, n)
        s = n-1
        exp = [1, s+1] + [comb(s, k) for k in range(2, s+1)]
        assert p == exp, ('star', n, p, exp)
    # adversarial tests of the unimodality predicate itself
    assert unimodal([1, 2, 3, 2, 1])
    assert unimodal([1, 1, 1])
    assert unimodal([1, 3, 2, 2])
    assert not unimodal([1, 2, 1, 2])
    assert not unimodal([2, 1, 2])
    assert not unimodal([1, 3, 2, 3])

def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    controls()
    r = rooted_counts(N)
    t = free_counts(r, N)
    f = forest_counts(t, N)
    print('# n rooted free forests brute_distinct brute_nonunimodal')
    for n in range(1, N+1):
        b, bad = brute(n) if n <= 8 else ('-', '-')
        print(n, r[n], t[n], f[n], b, bad)

if __name__ == '__main__':
    main()
