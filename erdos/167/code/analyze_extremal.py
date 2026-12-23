#!/usr/bin/env python3
"""Structural analysis of the graphs attaining tau = 2 nu.

For every graph in an extremal list (`<graph6> nu tau`, as written by
tuza_sweep exact --extremal-out) report:
  * connectivity and component sizes,
  * whether the graph is K4-free,
  * whether its edges can be decomposed into edge-disjoint K4/K5 blocks plus
    edges that lie in no triangle (backtracking search, exact for n <= 11).

Observed pattern only: this is not a proof that every extremal graph has that
shape, just a check on the finite list.
"""

import itertools
import subprocess
import sys

from verify_167 import parse_graph6, triangles


def components(n, edges):
    adj = {v: set() for v in range(n)}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    seen = set()
    comps = []
    for v in range(n):
        if v in seen:
            continue
        stack = [v]
        comp = []
        seen.add(v)
        while stack:
            x = stack.pop()
            comp.append(x)
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        comps.append(sorted(comp))
    return comps


def cliques(n, edges, size):
    out = []
    for vs in itertools.combinations(range(n), size):
        es = list(itertools.combinations(vs, 2))
        if all(e in edges for e in es):
            out.append(frozenset(es))
    return out


def decomposable(n, edges):
    """Edges = disjoint K4/K5 blocks + triangle-free remainder?"""
    blocks = cliques(n, edges, 4) + cliques(n, edges, 5)
    block_edges = [frozenset(b) for b in blocks]

    def rec(remaining):
        tris = triangles(n, remaining)
        if not tris:
            return True
        t = tris[0]
        for e in t:
            for b in block_edges:
                if e in b and b <= remaining:
                    if rec(remaining - b):
                        return True
        return False

    return rec(frozenset(edges))


def main():
    path = sys.argv[1]
    per_n = {}
    max_n = 0
    bad = []
    for line in open(path):
        parts = line.split()
        if not parts:
            continue
        g6, nu, tau = parts[0], int(parts[1]), int(parts[2])
        n, edges = parse_graph6(g6)
        assert tau == 2 * nu and nu > 0
        max_n = max(max_n, n)
        st = per_n.setdefault(n, [0, 0, 0, 0])  # all, connected, k4free, decomp
        st[0] += 1
        if len(components(n, edges)) == 1:
            st[1] += 1
        if not cliques(n, edges, 4):
            st[2] += 1
        if decomposable(n, edges):
            st[3] += 1
        else:
            bad.append((g6, nu, tau))
    print(" n   all  conn  K4free  K4/K5-decomp")
    for n in sorted(per_n):
        a, c, k, d = per_n[n]
        print("%2d  %4d  %4d  %6d  %6d" % (n, a, c, k, d))
    print("total extremal: %d (n <= %d)" % (sum(v[0] for v in per_n.values()), max_n))
    for g6, nu, tau in bad[:20]:
        print("NOT K4/K5-decomposable:", g6, "nu=%d tau=%d" % (nu, tau))


if __name__ == "__main__":
    main()
