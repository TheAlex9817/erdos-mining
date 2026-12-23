#!/usr/bin/env python3
"""witness.py - self-certifying witness for a value sq(G) = m = omega(L(G)^2).

If every two edges of G are at distance <= 2, then L(G)^2 is the complete graph
on m = |E(G)| vertices, so sq(G) = m.  This script checks that property
directly from the graph6 string and prints the edge list as the witness.

Usage: witness.py GRAPH6
Exit code 0 with "WITNESS_OK m=<m>" when all pairs conflict, 1 otherwise.
"""
import sys
from itertools import combinations


def parse_graph6(s):
    s = s.strip()
    n = ord(s[0]) - 63
    bits = []
    for ch in s[1:]:
        val = ord(ch) - 63
        for k in range(5, -1, -1):
            bits.append((val >> k) & 1)
    edges, idx = [], 0
    for j in range(1, n):
        for i in range(j):
            if bits[idx]:
                edges.append((i, j))
            idx += 1
    return n, edges


def main():
    g6 = sys.argv[1]
    n, edges = parse_graph6(g6)
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    closed = [adj[u] | {u} for u in range(n)]
    bad = 0
    for (e1, e2) in combinations(edges, 2):
        a, b = e1
        c, d = e2
        reach = closed[a] | closed[b]
        if c not in reach and d not in reach:
            bad += 1
    print('graph6:', g6, 'n=%d m=%d' % (n, len(edges)))
    print('edges:', ' '.join('%d-%d' % e for e in edges))
    if bad == 0:
        print('all %d edge pairs are at distance <= 2: L(G)^2 = K_%d'
              % (len(edges) * (len(edges) - 1) // 2, len(edges)))
        print('WITNESS_OK m=%d' % len(edges))
        return 0
    print('non-conflicting pairs:', bad)
    return 1


if __name__ == '__main__':
    sys.exit(main())
