#!/usr/bin/env python3
"""Validate exact reductions against OEIS b-files for n=1..60 (brute force)."""
import os, sys
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from graph import adjacency
from reductions import reduce_instance

def brute_alpha(adj, verts):
    idx = {v: i for i, v in enumerate(verts)}
    m = len(verts)
    neigh = [0] * m
    for v in verts:
        mask = 0
        for w in adj[v]:
            if w in idx:
                mask |= 1 << idx[w]
        neigh[idx[v]] = mask
    @lru_cache(None)
    def f(mask):
        if not mask:
            return 0
        lb = mask & -mask
        v = lb.bit_length() - 1
        return max(1 + f(mask & ~(neigh[v] | lb)), f(mask & ~lb))
    return f((1 << m) - 1)

root = os.path.dirname(HERE)
for variant, fname, limit in [(1, 'A384927_b-file_5000.txt', 60), (2, 'A398582_b-file_1200.txt', 60)]:
    terms = [int(l.split()[1]) for l in open(os.path.join(root, 'results', fname))]
    for n in range(1, limit + 1):
        log, verts, edges = reduce_instance(n, variant)
        radj = [set() for _ in range(len(verts) + 1)]
        for u, v in edges:
            radj[u].add(v); radj[v].add(u)
        rb = brute_alpha(radj, list(range(1, len(verts) + 1)))
        total = len(log) + rb
        if total != terms[n - 1]:
            raise SystemExit(f'FAIL variant={variant} n={n} reduced={total} bfile={terms[n-1]}')
print('PASS: reduction alpha matches OEIS b-file terms for variant 1 and 2, n=1..60')
